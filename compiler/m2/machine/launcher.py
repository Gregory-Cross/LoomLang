"""Start a fresh, pinned Windows executable once, inspect at its entry gate, then offer input."""
import sized_read  # before anything from image or machine
from live_channel import Channel
import contextlib
import hashlib
import ctypes as C
from ctypes import wintypes as W
from datetime import datetime, timezone
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import threading
import time
from types import ModuleType

from image import PE, frontier, GateError, agree, blob, bound, checked_file, digest, read_json, require
from machine import read_plan, write_record
from mapped import api, attest, file_id, process_identity, win
from wire import binding, m1_offer

LIMIT = 8_000_000
INTERVAL = 12.0
create_file = api("CreateFileW", W.HANDLE, W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p, W.DWORD, W.DWORD, W.HANDLE)
close_handle = api("CloseHandle", W.BOOL, W.HANDLE)


@contextlib.contextmanager
def locked_image(item):
    # FILE_SHARE_READ excludes writes and renames from file open through child exit.
    h = create_file(item["path"], 0x80000000, 1, None, 3, 0x80, None)
    if h == C.c_void_p(-1).value:
        raise GateError("INCOMPLETE", "pin selected file read-only", winerror=C.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(h, os.O_RDONLY|os.O_BINARY)
    except BaseException:
        close_handle(h)
        raise
    with os.fdopen(fd, "rb") as f:
        n = os.fstat(f.fileno()).st_size
        bound(n, 128*1024*1024, "pinned executable")
        data = f.read(n+1)
        agree(len(data), item["bytes"], "pinned executable size")
        agree(digest(data), item["sha256"], "pinned executable SHA-256")
        st = os.fstat(f.fileno())
        identity = {"device": st.st_dev, "file_index": st.st_ino, "bytes": st.st_size}
        agree(identity, file_id(item["path"]), "handle/path executable identity")
        yield data, identity


class Drainer(threading.Thread):
    def __init__(self, stream, *, limit=None):
        super().__init__(daemon=True)
        self.stream = stream
        self.limit = limit
        self.data = bytearray()
        self.n = 0  # every byte that was read, also one that the limit keeps out of data
        self.eof = False
        self.failure = None
        self.error = None

    @property
    def capped(self):
        return self.failure is not None and self.failure.record["status"] == "CAPPED"

    def run(self):
        def octets():
            while True:
                try:
                    block = self.stream.read(65536)
                except OSError as error:
                    raise GateError("INCOMPLETE", "child stream read", detail=str(error)) from error
                if not isinstance(block, bytes):
                    raise GateError("INCOMPLETE", "child stream read returned non-bytes")
                if block == b"":
                    self.eof = True
                    return
                self.n += len(block)
                yield from block
        try:
            for byte in frontier(octets(), LIMIT if self.limit is None else self.limit, "child stream bytes"):
                self.data.append(byte)
        except GateError as fault:
            self.failure = fault
            if fault.record["status"] == "INCOMPLETE":
                self.error = fault.record.get("detail") or fault.record["check"]
        except BaseException as error:
            # A stopped worker alone cannot certify the captured prefix.
            self.error = type(error).__name__
            self.failure = GateError("INCOMPLETE", "child stream worker lost", detail=self.error)


def prepared_input(plan, original, observer):
    mode = plan["input_transport"]
    if mode == "fixture-ascii-digit-0-4":
        require(observer == "fixture" and original in (b"0", b"1", b"2", b"3", b"4"), "fixture input")
        return original, {"observer": "fixture", "original_fixture": binding(original), "child_stdin": binding(original)}
    if mode == "M2-offer-1":
        from a1_emit import prepare
        a = plan["a1"]
        agree(original, checked_file(a["source"]), "A1 original")
        agree(observer, a["observer"], "A1 purchase")
        subject, wire, receipt = prepare(original, observer, a["mixed"])
        agree(subject, checked_file(plan["subject"]), "A1 subject")
        for field in ("profile", "key", "offer", "descriptor"):
            agree(receipt[field], a[field], "A1 "+field)
        from production_profile import online
        answer = {"answer": a["answer"]} if online(plan) else {"expected": a["expected"]["sha256"]}
        receipt.update(mode=a["mode"], variant=a["variant"], image=plan["image"]["sha256"],
                       **answer, child_stdin=binding(wire))
        return wire, receipt
    require(mode == "M1-offer-1", "unsupported native input transport")
    return m1_offer(original, checked_file(plan["subject"]), observer)


def write_attempt(plan, row, observer, control, cwd, challenge):
    """Write down which run this is, before anything of it can happen. The file lies beside the run's folder, so a run that is lost
    without a receipt still shows there. The same folder can't be used twice. p2_runs.account counts these files."""
    require(cwd.is_absolute(), "fresh child directory")
    path = cwd.with_name(cwd.name + ".attempt.json")
    raw = (json.dumps(dict(attempt="m2-attempt-1", row={name: row.get(name) for name in ("suite", "fixture_key", "variant", "observer", "build_mode")},
                           observer=observer, control=control, mode=plan["a1"]["mode"], source=plan["a1"]["source"]["sha256"], build=plan["build"]["sha256"],
                           image=plan["image"]["sha256"], challenge=challenge, process=os.getpid(), began=datetime.now(timezone.utc).isoformat()), sort_keys=True) + "\n").encode()
    cwd.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    return dict(binding(raw), path=str(path))


def gate_order(plan, control, row, manifest):
    """What the gate has to say to this run: None, or its functions, the entry for the receipt and the files of the row."""
    if "a1" not in plan and "gate" not in plan["g2"]:
        return None
    path = Path(__file__).resolve().parents[1] / "integration/p2_runs.py"
    raw = path.read_bytes()
    runs = ModuleType("p2_runs")
    runs.__file__ = str(path)
    exec(compile(raw, runs.__file__, "exec"), runs.__dict__)

    def load(name):
        """Bytes, or None. Each file lies beside the row's source, whose path the plan binds. The gate checks what it gets."""
        item = plan["g2"].get("export") if name == "export" else row[name]
        try:
            path = item["path"] if name == "export" else plan["a1"]["source"]["path"].replace("\\", "/")[:-len(row["source"]["path"])] + item["path"]
            return checked_file(dict(item, path=path))
        except (GateError, OSError, KeyError, TypeError):
            return None
    try:
        entry = runs.order(plan, row, manifest, control, load)
    except ValueError as error:
        raise GateError("INCOMPLETE", "kind of this run", detail=str(error)) from error
    return None if entry is None else (runs, digest(raw), entry, load, row, manifest)


def through_gate(order, plan, original, wire, image, result):
    """The bytes for the child. Without a release this raises, and no child exists yet."""
    if order is None:
        return wire
    runs, own, entry, load, row, manifest = order
    if entry["decision"] == "excepted":
        return wire
    frame = runs.ask(entry, own, wire=wire, row=row, start=original, frame=load("emitted_offer"), record=load("export"),
                     manifest=manifest, approved=plan["image"]["sha256"], image=image)
    if frame is None:
        raise GateError(entry["status"], "withheld by the gate", part=entry["part"], reason=entry["reason"], phase="gate")
    return frame


def join_worker(worker, name, seconds, phase):
    worker.join(seconds)
    if worker.is_alive():
        raise GateError("CAPPED", "worker join deadline", worker=name, phase=phase, seconds=seconds)


def close_stream(stream):
    stream.close()


def record_failure(result, error, phase):
    if isinstance(error, GateError):
        detail = dict(error.record)
    elif isinstance(error, subprocess.TimeoutExpired):
        detail = {"status": "CAPPED", "check": "child wait deadline", "seconds": error.timeout}
    else:
        detail = {"status": "INCOMPLETE", "check": type(error).__name__, "detail": str(error)}
    detail.setdefault("phase", phase)
    result.setdefault("failures", []).append(detail)


def final_receipt(result):
    failures = result.get("failures")
    if not failures:
        return result
    priority = {"MISMATCH": 3, "CAPPED": 2, "INCOMPLETE": 1}
    # max keeps the first observation on a tie. Overlay exactly one diagnostic.
    primary = max(failures, key=lambda failure: priority[failure["status"]])
    return {**result, **primary, "failures": list(failures)}


def run(plan, static, original, observer, cwd, *, control=None, stream=None):
    live = Channel()
    result = {"status": "INCOMPLETE", "input_released": False, "events": []}
    try:
        agree(plan["profile"], "m1-integrated-regular", "G2 requires production attestation")
        agree(plan["input_transport"], "M2-offer-1" if "a1" in plan else "M1-offer-1", "production offer")
        from production_profile import edition, online
        unfrozen = online(plan)
        # Only the stream comparer runs a development plan, and only when it was told to.
        agree(unfrozen, stream is not None and stream.online, "selected answer mode")
        row = None
        if "a1" in plan and not unfrozen:
            from a1_emit import expectations
            try:
                row = expectations(plan["a1"], checked_file)[0]
            except (GateError, OSError, KeyError, ValueError, TypeError, IndexError, AttributeError, RecursionError):
                result.update(comparison="harness failure", cleanup="UNCHECKED", row_pass=False)
                raise
            result["attempt"] = write_attempt(plan, row, observer, control, cwd, live.challenge)
        manifest = edition(plan)
        agree(control, manifest["control"], "selected G2 control")
        result["g2"] = plan["g2"]
        agree(manifest, static["source_set"], "approved G2 translation units")
        result.update(build=plan["build"], image=plan["image"], control=control)
        order = gate_order(plan, control, row, manifest)
        if order is not None:
            # From here on the receipt says that this run needs the gate, also if it ends before the gate is asked.
            result["gate"] = order[2]
        if stream is None:
            run_child(plan, static, original, observer, cwd, result, live, control, order)
        else:
            run_child(plan, static, original, observer, cwd, result, live, control, order, stream=stream)
    except Exception as error:
        # This boundary owns the receipt across the exit of every context manager.
        record_failure(result, error, "launch or resource teardown")
    finally:
        try:
            live.finish(result)
        except BaseException:
            if stream is not None:
                stream.cancel.set()
            raise
        if stream is not None and (result.get("failures") or result["status"] != "ATTESTED"):
            stream.cancel.set()
    return final_receipt(result)


def run_child(plan, static, original, observer, cwd, result, live, control, order, *, stream=None):
    production_decision = None
    production = plan.get("profile") == "m1-integrated-regular"
    if not production:
        agree(static["status"], "MATCH", "approved static comparison status")
        agree(static["image_sha256"], plan["image"]["sha256"], "approved static image")
    agree(plan["ready_protocol"], "inherited-pipe-R-then-block-on-stdin", "reviewed pre-entry protocol")
    wire, offer = prepared_input(plan, original, observer)
    if control == "29a":
        wire = b"{}\n"
        offer = {**offer, "child_stdin": binding(wire)}
    result["offered_wire"] = binding(wire)
    result["offered_sha256"] = digest(original)
    require(cwd.is_absolute() and not cwd.exists(), "fresh child directory")
    cwd.mkdir(parents=True)
    seconds = INTERVAL if stream is None else stream.seconds
    limit = LIMIT if stream is None else stream.limit
    limits = {"seconds": seconds, "bytes_per_stream": limit}
    if stream is not None:
        limits["stderr_bytes"] = min(LIMIT, limit)
    result.update(offer=offer, cwd=str(cwd), limits=limits)
    child = None
    readers = []
    sender = waiter = None
    transfer_lock = threading.Lock()
    def remaining(phase="child run"):
        if stream is not None:
            for name, reader in zip(("stdout", "stderr"), readers):
                if reader.failure:
                    reader.failure.record.setdefault("stream", name)
                    raise reader.failure
            if stream.cancel.is_set():
                raise GateError("INCOMPLETE", "stream cancelled", phase=phase)
        x = deadline-time.monotonic()
        if x <= 0:
            raise GateError("CAPPED", "child deadline", seconds=seconds, phase=phase)
        return x

    def wait_worker(worker, name, phase, budget):
        if stream is None:
            join_worker(worker, name, remaining(budget), phase)
            return
        while worker.is_alive():
            worker.join(min(remaining(budget), 0.01))
        remaining(budget)

    image = plan["image"]
    if control == "30":
        image = dict(image, path=str(cwd / "deliberately-absent.exe"))
        result["attempted_image"] = image["path"]
        require(not Path(image["path"]).exists(), "missing path plant")
    with locked_image(image) as (raw, start_id), contextlib.ExitStack() as stack:
        if production:
            from production_profile import decide
            production_decision = decide(plan, PE(raw))
            agree(production_decision, static.get("directory_decision"), "approved production directory decision")
            result["directory_decision"] = production_decision
            agree(static["status"], "MATCH", "approved static comparison status")
            agree(static["image_sha256"], plan["image"]["sha256"], "approved static image")
        # Hold all reviewed dependency names and file IDs through this child run.
        # This also pins a named optional dependency if Windows chooses to load it.
        dep_ids = {}
        for name, item in plan["system_modules"].items():
            _, dep_ids[name] = stack.enter_context(locked_image(item))
        result["pinned_dependencies"] = dep_ids
        # The image is locked, and no pipe and no child exist yet.
        wire = through_gate(order, plan, original, wire, raw, result)
        rr, wr = os.pipe()
        ready = stack.enter_context(os.fdopen(rr, "rb", buffering=0))
        writer = stack.enter_context(os.fdopen(wr, "wb", buffering=0))
        target = msvcrt.get_osfhandle(wr)
        env = dict(plan["subject_environment"])
        require(set(env) <= {"SystemRoot", "WINDIR"}, "unreviewed child environment")
        env["LOOM_M1_READY"] = str(target)
        si = subprocess.STARTUPINFO()
        si.lpAttributeList = {"handle_list": [target, live.open(env)]}
        approved_path = plan["image"]["path"]
        require(Path(approved_path).is_absolute(), "absolute image path")
        result.update(argv=[approved_path], environment=env, pinned_file=start_id)
        try:
            deadline = time.monotonic()+INTERVAL if stream is None else stream.deadline
            if stream is not None:
                remaining("before spawn")
            os.set_handle_inheritable(target, True)
            try:
                child = subprocess.Popen([approved_path], executable=approved_path, cwd=cwd, env=env, startupinfo=si,
                                       close_fds=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       creationflags=subprocess.CREATE_NO_WINDOW, bufsize=0)
                live.deadline = deadline
                if stream is not None:
                    stream.children["image"] = child
            finally:
                live.sent()
                os.set_handle_inheritable(target, False)
                writer.close()
            result["process"] = process_identity(child)
            result["events"].append("spawn")
            if stream is None:
                readers = [Drainer(child.stdout), Drainer(child.stderr)]
            else:
                readers = [stream.reader(child.stdout), Drainer(child.stderr, limit=limits["stderr_bytes"])]
            for reader in readers:
                reader.start()
            if control not in ("15a", "22b"):
                live.start(early=control == "14")
                if control == "14":
                    wait_worker(live.thread, "early close", "capture", "child run")
            marker = []
            read_error = []
            def receive_ready():
                try:
                    marker.append(ready.read(1))
                    marker.append(ready.read(1))
                except OSError as exc:
                    read_error.append(str(exc))
            waiter = threading.Thread(target=receive_ready, daemon=True)
            waiter.start()
            wait_worker(waiter, "ready", "pre-entry", "join ready")
            require(not read_error and marker == [b"R", b""], "trusted gate readiness/EOF", observed=[x.hex() for x in marker])
            require(child.poll() is None, "child exited before gate")
            result["events"].append("trusted-ready-stdin-withheld")
            storage = []
            if production:
                result["observation_point"] = "ready"
                result["startup_storage"] = storage
            result["loaded"] = attest(child, plan, raw, production_decision, static, storage)
            for module in result["loaded"]["modules"]:
                if module["name"] != result["loaded"]["main"]:
                    agree(module["file_identity"], dep_ids[module["name"]], "mapped/pinned dependency identity", module=module["name"])
            agree(result["loaded"]["main_file"]["file_identity"], start_id, "mapped/pinned main file identity")
            agree(result["loaded"]["process"], result["process"], "same pre-entry process")
            remaining()
            result["events"].append("verified-mapped-image")
            send_error = []
            written = [0]
            sent_hash = hashlib.sha256()
            stdin_eof = [False]
            def send():
                try:
                    with child.stdin as stream:
                        while written[0] < len(wire):
                            chunk = wire[written[0]:written[0]+65536]
                            n = stream.write(chunk)
                            if not n:
                                raise OSError("short child stdin")
                            with transfer_lock:
                                if not written[0]:
                                    result["input_released"] = True
                                    result["events"].append("release-to-same-child")
                                sent_hash.update(chunk[:n])
                                written[0] += n
                    with transfer_lock:
                        stdin_eof[0] = True
                except OSError as exc:
                    send_error.append(str(exc))
            if order is not None and result["gate"]["decision"] != "excepted":
                agree(binding(wire), result["gate"].get("frame"), "the bytes that the gate released")
            # Nobody has given the child an input yet, so any byte of it is no answer. This counts what the readers have by now. A byte that
            # still waits in a pipe is not seen here, so a zero is no proof. A count above zero is one. An image that has already ended by
            # itself, for example without storage, can take no input: the sender finds that and gives it the name that it always had.
            result["before_release"] = dict(stdout=readers[0].n, stderr=readers[1].n, live=live.total)
            if any(result["before_release"].values()) and child.poll() is None:
                raise GateError("MISMATCH", "output before the input was released", phase="pre-entry", **result["before_release"])
            result["release_authorized"] = True
            sender = threading.Thread(target=send, name="m1-stdin", daemon=True)
            sender.start()
            while child.poll() is None:
                if control == "27" and live.line.is_set() and not live.killed:
                    child.kill()
                    live.killed = True
                for name, reader in zip(("stdout", "stderr"), readers):
                    if reader.failure:
                        reader.failure.record.setdefault("stream", name)
                        raise reader.failure
                time.sleep(min(remaining(), 0.01))
            live.observed_exit()
            if control == "22b":
                live.start()
                result["late_reader_after_exit"] = True
            wait_worker(sender, "stdin", "capture", "join stdin")
            require(not send_error and written[0] == len(wire) and stdin_eof[0], "exact child stdin and EOF", sent=written[0], errors=send_error)
            agree(sent_hash.hexdigest(), digest(wire), "transferred input digest")
            for name, r in zip(("stdout", "stderr"), readers):
                wait_worker(r, name, "capture", "join "+name)
                if r.failure:
                    r.failure.record.setdefault("stream", name)
                    raise r.failure
                require(r.eof, "child stream EOF not observed", stream=name)
            remaining()
            result["completed_process"] = process_identity(child)
            agree(result["completed_process"], result["process"], "same completed process")
            result.update(status="ATTESTED", exit=child.returncode)
            result["events"].append("capture-complete")
        except Exception as error:
            if stream is not None:
                stream.cancel.set()
            record_failure(result, error, "capture")
        finally:
            if child is not None:
                def cleanup(phase, operation, *args):
                    try:
                        operation(*args)
                    except Exception as error:
                        record_failure(result, error, phase)

                claimed = False

                def stop_child():
                    nonlocal claimed
                    if child.poll() is None:
                        # Claim the kill first, so it stands if kill() raises.
                        claimed = not live.killed
                        live.killed = True
                        child.kill()

                cleanup("terminate child", stop_child)
                cleanup("wait for child", child.wait, 3 if stream is None else stream.grace)
                if child.returncode is not None:
                    # kill() ends a child with exit 1. Any other exit is the
                    # child's own: it had ended before this kill, which did
                    # nothing. Control 27's kill is not this claim.
                    if claimed and child.returncode != 1:
                        live.killed = False
                    live.observed_exit()
                workers = [("ready", waiter), ("stdin", sender), *zip(("stdout", "stderr"), readers)]
                result["worker_stopped"] = {}
                for name, worker in workers:
                    if worker is not None and worker.ident is not None:
                        cleanup("join "+name, join_worker, worker, name, 1, "cleanup")
                        result["worker_stopped"][name] = not worker.is_alive()
                if sender:
                    with transfer_lock:
                        result["actual_child_stdin"] = {"bytes": written[0], "sha256": sent_hash.hexdigest(),
                                                       "EOF": stdin_eof[0], "final": result["worker_stopped"].get("stdin", False)}
                for name, r in zip(("stdout", "stderr"), readers):
                    stopped = result["worker_stopped"].get(name, False)
                    eof = stopped and r.eof
                    if stream is not None and name == "stdout":
                        captured = dict(r.binding)
                    else:
                        data = bytes(r.data)
                        captured = {**binding(data), "hex": data.hex()}
                    error = r.error
                    if not eof and not r.capped and error is None:
                        error = "child stream EOF not observed"
                    # After a limit or a lost reader nobody knows what the child wrote. `read` is what came out of the pipe.
                    result[name] = {**captured, "capped": r.capped, "error": error, "read": r.n,
                                    "discarded": 0 if eof and r.failure is None else "unknown",
                                    "EOF": eof, "final": eof and r.failure is None}
                    if not result[name]["final"]:
                        result.update(comparison="harness failure", cleanup="UNCHECKED", row_pass=False)
                for name, pipe in (("stdin", child.stdin), ("stdout", child.stdout), ("stderr", child.stderr)):
                    if stream is not None and result["worker_stopped"].get(name) is False:
                        # Closing a pipe that a worker still reads or writes can block.
                        result.setdefault("pipes_left_open", []).append(name)
                    elif pipe is not None and not pipe.closed:
                        cleanup("close "+name, close_stream, pipe)
                result["terminal_exit"] = child.returncode
                result["elapsed_seconds"] = round(time.monotonic()-(deadline-seconds), 6)
    return result

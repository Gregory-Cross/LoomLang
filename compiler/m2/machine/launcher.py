"""Start a fresh, pinned Windows executable once, inspect at its entry gate, then offer input."""
import sized_read  # before anything from image or machine
from live_channel import Channel
import contextlib
import hashlib
import ctypes as C
from ctypes import wintypes as W
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import threading
import time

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
    def __init__(self, stream):
        super().__init__(daemon=True)
        self.stream = stream
        self.data = bytearray()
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
                yield from block
        try:
            for byte in frontier(octets(), LIMIT, "child stream bytes"):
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
        receipt.update(mode=a["mode"], variant=a["variant"], image=plan["image"]["sha256"],
                       expected=a["expected"]["sha256"], child_stdin=binding(wire))
        return wire, receipt
    require(mode == "M1-offer-1", "unsupported native input transport")
    return m1_offer(original, checked_file(plan["subject"]), observer)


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


def run(plan, static, original, observer, cwd, *, control=None):
    live = Channel()
    result = {"status": "INCOMPLETE", "input_released": False, "events": []}
    try:
        agree(plan["profile"], "m1-integrated-regular", "G2 requires production attestation")
        agree(plan["input_transport"], "M2-offer-1" if "a1" in plan else "M1-offer-1", "production offer")
        from production_profile import edition
        if "a1" in plan:
            from a1_emit import expectations
            try:
                expectations(plan["a1"], checked_file)
            except (GateError, OSError, KeyError, ValueError, TypeError, IndexError, AttributeError, RecursionError):
                result.update(comparison="harness failure", cleanup="UNCHECKED", row_pass=False)
                raise
        manifest = edition(plan)
        agree(control, manifest["control"], "selected G2 control")
        result["g2"] = plan["g2"]
        agree(manifest, static["source_set"], "approved G2 translation units")
        result.update(build=plan["build"], image=plan["image"], control=control)
        run_child(plan, static, original, observer, cwd, result, live, control)
    except Exception as error:
        # This boundary owns the receipt across the exit of every context manager.
        record_failure(result, error, "launch or resource teardown")
    finally:
        live.finish(result)
    return final_receipt(result)


def run_child(plan, static, original, observer, cwd, result, live, control):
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
    result.update(offer=offer, cwd=str(cwd), limits={"seconds": INTERVAL, "bytes_per_stream": LIMIT})
    child = None
    readers = []
    sender = waiter = None
    transfer_lock = threading.Lock()
    def remaining(phase="child run"):
        x = deadline-time.monotonic()
        if x <= 0:
            raise GateError("CAPPED", "child deadline", seconds=INTERVAL, phase=phase)
        return x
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
            deadline = time.monotonic()+INTERVAL
            os.set_handle_inheritable(target, True)
            try:
                child = subprocess.Popen([approved_path], executable=approved_path, cwd=cwd, env=env, startupinfo=si,
                                       close_fds=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       creationflags=subprocess.CREATE_NO_WINDOW, bufsize=0)
                live.deadline = deadline
            finally:
                live.sent()
                os.set_handle_inheritable(target, False)
                writer.close()
            result["process"] = process_identity(child)
            result["events"].append("spawn")
            readers = [Drainer(child.stdout), Drainer(child.stderr)]
            for reader in readers:
                reader.start()
            if control not in ("15a", "22b"):
                live.start(early=control == "14")
                if control == "14":
                    join_worker(live.thread, "early close", remaining(), "capture")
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
            join_worker(waiter, "ready", remaining("join ready"), "pre-entry")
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
            join_worker(sender, "stdin", remaining("join stdin"), "capture")
            require(not send_error and written[0] == len(wire) and stdin_eof[0], "exact child stdin and EOF", sent=written[0], errors=send_error)
            agree(sent_hash.hexdigest(), digest(wire), "transferred input digest")
            for name, r in zip(("stdout", "stderr"), readers):
                join_worker(r, name, remaining("join "+name), "capture")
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
                cleanup("wait for child", child.wait, 3)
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
                    data = bytes(r.data)
                    error = r.error
                    if not eof and not r.capped and error is None:
                        error = "child stream EOF not observed"
                    result[name] = {**binding(data), "hex": data.hex(), "capped": r.capped, "error": error,
                                    "EOF": eof, "final": eof and r.failure is None}
                    if not result[name]["final"]:
                        result.update(comparison="harness failure", cleanup="UNCHECKED", row_pass=False)
                for name, stream in (("stdin", child.stdin), ("stdout", child.stdout), ("stderr", child.stderr)):
                    if stream is not None and not stream.closed:
                        cleanup("close "+name, close_stream, stream)
                result["terminal_exit"] = child.returncode
                result["elapsed_seconds"] = round(time.monotonic()-(deadline-INTERVAL), 6)
    return result

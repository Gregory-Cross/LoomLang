"""Launches that end early still get a cleanup verdict (A-1a, Codex C's I-1). No build, no image of ours.

Run: python -B compiler/m2/development/a1_sparse.py NEW_DIR [--preimage OLD_A1_COMPARE.py]
NEW_DIR is a fresh absolute path. Windows only, like the launcher. One child runs at a time.

The receipts come from the real machine/launcher.py and live_channel.py, so the fields on each exit path are the
launcher's own. Replaced, for this test only: the child (a Python stand-in that follows child.c's order: readiness,
input, stdout, live record, stderr, exit), the module attestation, the production edition and directory decision, and
the clock where a path needs a deadline. Each path is forced at its line of launcher.py, and the test picks the
schedule where the launcher would otherwise race the child's own exit.

Parts:
  paths     one receipt per exit path, with its expected cleanup; only the healthy launch may pass its row
  paired    one change each to the readiness receipt, and to the exits of a complete and of a late receipt
  preimage  the comparer before the fix raises on every early receipt it should judge (needs --preimage, else NOT RUN)
  literals  ERRATUM-20, 20.4: the diagnostics child.c can end with before m1_program_run are exactly BEFORE_DECODE
Exit 0 when every part that ran gives its expected result, 1 otherwise."""
import contextlib
import copy
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

M2 = Path(__file__).resolve().parents[1]
M1 = M2.parent / "m1"
TABLE = M2 / "frozen" / "A1" / "batch-A"
FLOORS = M2 / "frozen" / "A1" / "addenda" / "MINIMA" / "batch-A.json"
PYTHON = getattr(sys, "_base_executable", None) or sys.executable

CHILD = r'''
import json, msvcrt, os, sys, time
b = json.load(open(sys.argv[1], encoding="utf-8"))
def pipe(name):
    return msvcrt.open_osfhandle(int(os.environ[name]), os.O_WRONLY | os.O_BINARY)
ready = pipe("LOOM_M1_READY")
if b["ready"]:
    os.write(ready, b"R")
os.close(ready)
msvcrt.setmode(0, os.O_BINARY)
if b["input"] == "eof":
    while os.read(0, 65536):
        pass
while b["input"] == "flag" and not os.path.exists(b["flag"]):
    time.sleep(0.005)
while b["hold"]:
    time.sleep(0.05)
for fd, key in ((1, "stdout"), (2, "stderr")):
    msvcrt.setmode(fd, os.O_BINARY)
data = bytes.fromhex(b["stdout"])
while data:
    data = data[os.write(1, data):]
live = pipe("LOOM_M2_LIVE")
if b["live"] is not None:
    line = dict(b["live"], challenge=os.environ["LOOM_M2_CHALLENGE"])
    os.write(live, json.dumps(line, sort_keys=True, separators=(",", ":")).encode() + b"\n")
os.close(live)
os.write(2, bytes.fromhex(b["stderr"]))
os._exit(b["exit"])
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def need(test, why):
    if not test:
        raise AssertionError(why)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def comparer(path, name):
    """a1_compare.py imports m2/machine as a package. The launcher imports m1/machine/machine.py."""
    def forget():
        for key in [k for k in sys.modules if k == "machine" or k.startswith("machine.") or k == "compare"]:
            del sys.modules[key]
    forget()
    kept = sys.path[:]
    sys.path[:] = [str(M2)] + [p for p in kept if not p.startswith(str(M2.parent))]
    try:
        return module(path, name)
    finally:
        sys.path[:] = kept
        forget()


NEW = comparer(M2 / "a1_compare.py", "a1_compare_subject")
sys.path[:0] = [str(M2 / "machine"), str(M1 / "machine"), str(M1 / "integration")]
import a1_bundle
import live_channel
import production_profile
from image import GateError
from mapped import file_id, process_identity


class Clock:
    """The launcher's clock. `late` moves it past the deadline."""
    def __init__(self):
        self.offset = 0
        self.on_sleep = None

    def monotonic(self):
        return time.monotonic() + self.offset

    def sleep(self, seconds):
        if self.on_sleep:
            self.on_sleep()
        time.sleep(seconds)

    def late(self):
        self.offset += 1000


class Bench:
    def __init__(self, root, index=0):
        self.root = root
        root.mkdir(parents=True)
        self.script = root / "child.py"
        self.script.write_text(CHILD, encoding="utf-8")
        self.row = json.loads((TABLE / "CONTROLS.json").read_bytes())["rows"][index]
        variant = {0: "AG01/AG01", 2: "AG02/AG02", 12: "AG07/AG07"}[index]
        need((self.row["variant"], self.row["observer"]) == (variant, "ordinary"), "fixture row")
        self.source_path = TABLE / self.row["source"]["path"]
        self.reference_path = TABLE / self.row["stream"]["path"]
        self.source = self.source_path.read_bytes()
        self.reference = self.reference_path.read_bytes()
        units, meta = a1_bundle.finish(self.source, "production", None, {"root": 160}, 0)
        self.meta = json.loads(a1_bundle.encode(meta))
        self.manifest = a1_bundle.encode(meta)
        subject = a1_bundle.prepare(self.source, "ordinary")[0]
        for name, data in (("manifest.json", self.manifest), ("subject.json", subject), ("program.exe", b"stand-in image"),
                           ("build.json", b"{}\n"), ("module.dll", b"stand-in module")):
            (root / name).write_bytes(data)
        a = self.row["account"]
        counts = {k: v for k, v in {**a, **a["raw_S2"]}.items() if k in NEW.COUNTERS}
        self.decoded = dict(counts, edition="M2-live-2", evidence="ok", phase="decoded", observer="ordinary",
                            subject=sha(subject), status="report" if index == 12 else "done", records_published=self.reference.count(b"\n"),
                            stdout_bytes=len(self.reference), stdout_transport="ok")
        self.zero = dict(dict.fromkeys(NEW.COUNTERS, 0), edition="M2-live-2", evidence="ok", phase="before-decode",
                         observer=None, subject=None, status="incomplete", records_published=0, stdout_transport="ok")

    def item(self, path):
        data = Path(path).read_bytes()
        return dict(path=str(path), bytes=len(data), sha256=sha(data))

    def plan(self):
        r = self.row
        image = self.item(self.root / "program.exe")
        expected = self.item(self.reference_path)
        a1 = dict(source=self.item(self.source_path), observer="ordinary", mixed=False, profile=r["profile"],
                  key=r["fixture_key"], offer=r["emitted_offer"]["sha256"], descriptor=r["edition"], mode="production",
                  variant=r["variant"], expected=expected, plant=None, frames={"root": 160}, S_fill=0,
                  controls=self.item(TABLE / "CONTROLS.json"), minima=self.item(FLOORS))
        g2 = dict(image_sha256=image["sha256"], manifest=self.item(self.root / "manifest.json"), control=None, arm=None,
                  variant=r["variant"], observer="ordinary", expected=expected)
        return dict(profile="m1-integrated-regular", input_transport="M2-offer-1",
                    ready_protocol="inherited-pipe-R-then-block-on-stdin", image=image,
                    build=self.item(self.root / "build.json"), subject=self.item(self.root / "subject.json"),
                    system_modules={"module.dll": self.item(self.root / "module.dll")}, a1=a1, g2=g2,
                    subject_environment={k: os.environ[k] for k in ("SystemRoot", "WINDIR")})

    def child(self, **change):
        b = dict(ready=True, input="eof", hold=False, exit=0, stdout=self.reference.hex(), stderr="", live=self.decoded)
        b.update(change)
        return b

    def stopped(self, text, code=3, **change):
        """A child that ends before m1_program_run."""
        return self.child(**dict(dict(stdout="", stderr=("m1 child: " + text + "\r\n").encode().hex(), exit=code,
                                      live=self.zero), **change))

    def launch(self, name, behaviour, arrange):
        """Run the installed launcher once and return the receipt as m2_run.py would write it."""
        work = self.root / name
        work.mkdir()
        flag = work / "flag"
        (work / "child.json").write_text(json.dumps(dict(behaviour, flag=str(flag))), encoding="utf-8")
        s = SimpleNamespace(clock=Clock(), plan=self.plan(), cwd=work / "cwd", original=self.source, control=None,
                            process=None, spawn=None, joins={}, loaded={}, attest=None, exits=None, identities=0)
        s.static = dict(source_set=self.meta, directory_decision={}, status="MATCH",
                        image_sha256=s.plan["image"]["sha256"])
        L = s.L = module(M2 / "machine" / "launcher.py", "launcher_" + re.sub(r"\W", "_", name))

        def popen(argv, executable, **options):
            if s.spawn:
                s.spawn()
            s.process = subprocess.Popen([PYTHON, "-I", "-S", "-B", str(self.script), str(work / "child.json")], **options)
            return s.process

        def leave():
            """Let the child end by itself, and wait until it has."""
            flag.write_bytes(b"")
            s.process.wait(30)
        s.leave = leave

        def attest(child, plan, raw, decision, static, storage):
            if s.attest:
                s.attest()
            names = dict(main="program.exe", process=process_identity(child),
                         main_file=dict(file_identity=file_id(plan["image"]["path"])),
                         modules=[dict(name="program.exe"), dict(name="module.dll", file_identity=file_id(
                             plan["system_modules"]["module.dll"]["path"]))])
            return dict(names, **s.loaded)

        join = L.join_worker
        def join_worker(worker, label, seconds, phase):
            hook = s.joins.get((label, phase))
            return hook(lambda: join(worker, label, seconds, phase)) if hook else join(worker, label, seconds, phase)

        class Channel(L.Channel):
            def observed_exit(channel):
                first = channel.exited_at is None
                super().observed_exit()
                if first and s.exits:
                    channel.thread.join(10)
                    s.exits()

        L.time = live_channel.time = s.clock
        L.subprocess = SimpleNamespace(**{k: getattr(subprocess, k) for k in (
            "STARTUPINFO", "PIPE", "CREATE_NO_WINDOW", "TimeoutExpired")}, Popen=popen)
        L.PE = lambda raw: None
        L.attest, L.join_worker, L.Channel = attest, join_worker, Channel
        production_profile.edition = lambda plan: self.meta
        production_profile.decide = lambda plan, pe: {}
        arrange(s)
        try:
            receipt = L.run(s.plan, s.static, s.original, "ordinary", s.cwd, control=s.control)
        finally:
            if s.process is not None and s.process.poll() is None:
                s.process.kill()
                s.process.wait(10)
        receipt.update(plan_sha256="1" * 64, comparison_sha256="2" * 64)
        return json.loads(json.dumps(receipt, allow_nan=False))

    def judge(self, compare, receipt):
        plan = self.plan()
        a1 = plan["a1"]
        inputs = {v["sha256"]: Path(v["path"]).read_bytes() for k, v in a1.items() if k != "frames" and isinstance(v, dict)}
        selection = dict(image=plan["image"], build=plan["build"], mode="production", variant=self.row["variant"],
                         observer="ordinary", key=self.row["fixture_key"], control=None, a1=a1, inputs=inputs,
                         manifest=plan["g2"]["manifest"], plan_sha256="1" * 64, comparison_sha256="2" * 64, mixed=False,
                         wrapper_exit=0 if receipt["status"] == "ATTESTED" else 1, actions=[], difference=None)
        try:
            return compare(self.row, selection, receipt, self.source, self.manifest, self.reference)
        except Exception as error:
            return dict(raised=type(error).__name__ + ": " + str(error))


def paths(b):
    """name, launcher.py lines, child, arrangement, expected cleanup, reason."""
    def fail(text="injected"):
        raise OSError(text)
    def setter(**change):
        def arrange(s):
            for dotted, value in change.items():
                target = s
                *front, last = dotted.split("__")
                for part in front:
                    target = target[part] if isinstance(target, dict) else getattr(target, part)
                if isinstance(target, dict):
                    target[last] = value
                else:
                    setattr(target, last, value)
        return arrange
    def after(label, act, phase="capture"):
        """Call act(s) once the named join has returned."""
        def arrange(s):
            def hook(join):
                join()
                act(s)
            s.joins[label, phase] = hook
        return arrange
    def exits(s):
        s.leave()
    def during(*more):
        """The child ends by itself while the launcher attests it."""
        def arrange(s):
            s.attest = s.leave
            for act in more:
                act(s)
        return arrange

    healthy, gone = b.child(), b.stopped("child stdin read failed", input="flag")
    ready = b.stopped("readiness pipe unavailable", ready=False, input="none")
    binary = b.stopped("binary child stdin unavailable", input="none")
    storage = b.stopped("child stdin storage unavailable", input="flag")
    holds = b.child(hold=True)
    short = b"".join(b.reference.splitlines(keepends=True)[:2])

    def attest_error(s):
        leave = s.leave
        def act():
            leave()
            raise GateError("INCOMPLETE", "EnumProcessModulesEx", winerror=299)
        s.attest = act
    def identity(number, change):
        """Change or lose the launcher's numbered reading of the child's process identity."""
        def arrange(s):
            real = s.L.process_identity
            def read(child):
                s.identities += 1
                if s.identities != number:
                    return real(child)
                return change(real(child))
            s.L.process_identity = read
        return arrange
    def channel(**methods):
        def arrange(s):
            s.L.Channel = type("Channel", (s.L.Channel,), methods)
        return arrange
    def lost_reader(channel, result):
        channel.error = "injected"
        live_channel.Channel.finish(channel, result)
    def drainer(**methods):
        def arrange(s):
            s.L.Drainer = type("Drainer", (s.L.Drainer,), methods)
        return arrange
    def lost_eof(reader):
        type(reader).__mro__[1].run(reader)
        reader.eof = False
    def raising(name):
        return lambda s: setattr(s.L, name, lambda *a, **k: fail())
    def closes(s):
        def close(stream):
            stream.close()
            fail("close")
        s.L.close_stream = close
    def teardown(s):
        real = s.L.locked_image
        @contextlib.contextmanager
        def locked(item):
            with real(item) as held:
                yield held
            if item["path"].endswith("program.exe"):
                fail("teardown")
        s.L.locked_image = locked
    def wrong_hash(s):
        s.L.hashlib = SimpleNamespace(sha256=lambda: hashlib.sha256(b"other"))
    def exit_late(s):
        s.exits = s.clock.late
    def release_late(s):
        s.clock.on_sleep = s.clock.late
    def ready_late(s):
        def hook(join):
            s.clock.late()
            raise GateError("CAPPED", "worker join deadline", worker="ready", phase="pre-entry", seconds=0)
        s.joins["ready", "pre-entry"] = hook
    def stale_attest(s):
        def act():
            s.leave()
            s.clock.late()
        s.attest = act
    def cleanup_join(s):
        def hook(join):
            join()
            raise GateError("CAPPED", "worker join deadline", worker="ready", phase="cleanup", seconds=1)
        s.joins["ready", "cleanup"] = hook

    none, off, kill = "no child", "launcher drainer off", "launcher kill"
    digests, deadline = "launcher receipt digest failure", "launcher deadline"
    U = "UNCHECKED"
    return [
        ("healthy", "321", healthy, setter(), "PASS", None),
        # No child.
        ("profile", "144", healthy, setter(plan__profile="other"), U, none),
        ("transport", "145", healthy, setter(plan__input_transport="M1-offer-1"), U, none),
        ("expectations", "150-153", healthy, setter(plan__a1__expected__sha256="0" * 64), U, none),
        ("edition", "154", healthy, lambda s: setattr(production_profile, "edition", lambda plan: fail()), U, none),
        ("control", "155", healthy, setter(control="PF1"), U, none),
        ("source-set", "157", healthy, setter(static__source_set={}), U, none),
        ("protocol", "174", healthy, setter(plan__ready_protocol="other"), U, none),
        ("offer", "175", healthy, setter(plan__a1__offer="0" * 64), U, none),
        ("directory", "181", healthy, lambda s: s.cwd.mkdir(), U, none),
        ("image", "198", healthy, setter(plan__image__sha256="0" * 64), U, none),
        ("decision", "202", healthy, setter(static__directory_decision={"other": 1}), U, none),
        ("static", "204-205", healthy, setter(static__status="MISMATCH"), U, none),
        ("dependency-pin", "210", healthy, lambda s: s.plan["system_modules"]["module.dll"].update(sha256="0" * 64), U, none),
        ("environment", "217", healthy, setter(plan__subject_environment={"OTHER": "1"}), U, none),
        ("live-pipe", "220", healthy, channel(open=lambda channel, env: fail()), U, none),
        ("spawn", "228", healthy, setter(spawn=fail), U, none),
        # A child, and launcher evidence that SPEC-G2 section 8 makes UNCHECKED.
        ("no-identity", "236", holds, identity(1, lambda real: fail()), U, off),
        ("reader-start", "240", holds, drainer(start=lambda reader: fail()), U, off),
        ("live-start", "242", holds, channel(start=lambda channel, early=False: fail()), U, off),
        ("ready-deadline", "255", b.child(ready=False, hold=True), ready_late, U, deadline),
        ("ready-killed", "256", b.child(ready=False, input="none", hold=True), setter(), U, kill),
        ("attest-killed", "263", holds, raising("attest"), U, kill),
        ("attest-deadline", "269", gone, stale_attest, U, deadline),
        ("stream-cap", "301-303", healthy, setter(L__LIMIT=100), U, digests),
        ("run-deadline", "304", holds, release_late, U, deadline),
        ("stream-lost", "317", healthy, drainer(run=lost_eof), U, digests),
        ("live-reader", "164", healthy, channel(finish=lost_reader), U, digests),
        ("other-exit", "256", b.stopped("readiness pipe unavailable", 5, ready=False, input="none"),
            after("ready", exits, "pre-entry"), U, "launcher unexpected exit"),
        # Early receipts of a child that ended by itself.
        ("ready", "256", ready, after("ready", exits, "pre-entry"), "PASS", "trusted gate readiness/EOF"),
        ("binary", "257", binary, after("ready", exits, "pre-entry"), "PASS", "child exited before gate"),
        ("attest", "263", gone, attest_error, "PASS", "EnumProcessModulesEx"),
        ("module", "264-266", gone, during(setter(loaded={"modules": [dict(name="module.dll", file_identity={})]})),
            "PASS", "mapped/pinned dependency identity"),
        ("main-file", "267", gone, during(setter(loaded={"main_file": dict(file_identity={})})),
            "PASS", "mapped/pinned main file identity"),
        ("loaded-process", "268", gone, during(setter(loaded={"process": {"pid": 0, "creation_filetime": 0}})),
            "FAIL", "same pre-entry process"),
        ("unsent", "310", storage, during(), "PASS", "exact child stdin and EOF"),
        ("unsent-decoded", "310", b.child(input="flag"), during(), "FAIL", "exact child stdin and EOF"),
        ("sender-deadline", "309", healthy, exit_late, "PASS", "child deadline"),
        ("transfer-digest", "311", healthy, wrong_hash, "FAIL", "transferred input digest"),
        ("stdout-deadline", "313", healthy, after("stdin", lambda s: s.clock.late()), "PASS", "child deadline"),
        ("drain-deadline", "318", healthy, after("stderr", lambda s: s.clock.late()), "PASS", "child deadline"),
        ("last-identity", "319", healthy, identity(2, lambda real: fail()), "PASS", "OSError"),
        ("other-process", "320", healthy, identity(2, lambda real: dict(real, creation_filetime=0)), "FAIL",
            "same completed process"),
        ("late-mismatch", "318", b.child(stdout=short.hex(), live=dict(
            b.decoded, records_published=short.count(b"\n"), stdout_bytes=len(short))),
            after("stderr", lambda s: s.clock.late()), "PASS", "child deadline"),
        ("late-storage", "318", b.child(stdout=short.hex(), exit=3, stderr=b"m1 child: record storage\r\n".hex(), live=dict(
            b.decoded, records_published=short.count(b"\n"), stdout_bytes=len(short), status="incomplete")),
            after("stderr", lambda s: s.clock.late()), "PASS", "child deadline"),
        ("late-leak", "318", b.child(live=dict(b.decoded, owners_released=b.decoded["owners_released"] - 1)),
            after("stderr", lambda s: s.clock.late()), "FAIL", "child deadline"),
        # Past line 321: the exit field is there, the attestation is not.
        ("cleanup-join", "346", healthy, cleanup_join, "PASS", "worker join deadline"),
        ("close", "365", healthy, closes, "PASS", "OSError"),
        ("teardown", "160-162", healthy, teardown, "PASS", "OSError"),
        # The same verdicts when the child is at fault on an early path.
        ("ready-leak", "256", dict(ready, live=dict(b.zero, blocks_allocated=1)), after("ready", exits, "pre-entry"),
            "FAIL", "trusted gate readiness/EOF"),
        ("ready-silent", "256", dict(ready, live=None), after("ready", exits, "pre-entry"), "FAIL",
            "trusted gate readiness/EOF"),
        ("ready-quiet-zero", "256", dict(ready, stderr="", exit=0), after("ready", exits, "pre-entry"), "FAIL",
            "trusted gate readiness/EOF"),
        ("ready-decoded", "256", b.child(ready=False, input="none"), after("ready", exits, "pre-entry"), "FAIL",
            "trusted gate readiness/EOF"),
    ]


EARLY = {"ready", "binary", "attest", "module", "main-file", "loaded-process", "unsent", "unsent-decoded",
         "sender-deadline", "transfer-digest", "stdout-deadline", "drain-deadline", "last-identity", "other-process",
         "late-mismatch", "late-storage", "late-leak",
         "ready-leak", "ready-silent", "ready-quiet-zero", "ready-decoded"}
LATE = {"cleanup-join", "close", "teardown"}


def check_path(name, cleanup, reason, receipt, got):
    if "raised" in got:
        return got["raised"]
    if (got["cleanup"], got["row_pass"]) != (cleanup, name == "healthy"):
        return "cleanup or row"
    if name == "healthy":
        return None if got["conclusion"] == "agreement" and "launch" not in got else "healthy launch"
    if cleanup == "UNCHECKED":
        return None if got["reason"] == reason and got["comparison"] == "harness failure" else "reason"
    if ("exit" in receipt) != (name in LATE) or (name in EARLY) == (name in LATE):
        return "not the intended receipt"
    launch = {k: receipt[k] for k in ("status", "check", "phase", "input_released")}
    if (got["conclusion"], got["comparison"], got["reason"], got["launch"], got["first"]) != (
            "incomplete", "incomplete", "launcher: " + reason, launch, None):
        return "incomplete launch"
    return None


def rebind(receipt, line=None, code=None, **change):
    r = copy.deepcopy(receipt)
    if line is not None:
        r["live"].update(hex=line.hex(), bytes=len(line), sha256=sha(line))
        r["capture"]["live_bytes"] = len(line)
    if code is not None:
        r.update(terminal_exit=code, exit_sha256=sha(str(code).encode()))
        r["capture"]["exit"] = code
    for dotted, value in change.items():
        target = r
        *front, last = dotted.split("__")
        for part in front:
            target = target[part]
        if value is KeyError:
            del target[last]
        else:
            target[last] = value
    return r


def paired(b, receipt):
    """Each change leaves every other binding true. Expected: a cleanup value, or the comparer's exact refusal."""
    honest = json.loads(bytes.fromhex(receipt["live"]["hex"]))
    def live(**change):
        return (json.dumps(dict(honest, **change), sort_keys=True, separators=(",", ":")) + "\n").encode()
    wire = receipt["offered_wire"]
    forged = dict(exit=3, input_released=True, completed_process=receipt["process"],
                  loaded=dict(process=receipt["process"]), actual_child_stdin=dict(wire, EOF=True, final=True))
    exits, streams = "ValueError: child termination", "ValueError: capture bytes"
    return [
        ("unchanged", receipt, "PASS"),
        ("same line rebuilt", rebind(receipt, live()), "PASS"),
        ("wrong challenge", rebind(receipt, live(challenge="0" * 32)), "FAIL"),
        ("wrong environment challenge", rebind(receipt, environment__LOOM_M2_CHALLENGE="0" * 32), "FAIL"),
        ("nonzero count", rebind(receipt, live(pool_acquired=1)), "FAIL"),
        ("balanced nonzero count", rebind(receipt, live(blocks_allocated=1, blocks_freed=1)), "FAIL"),
        ("wrong phase", rebind(receipt, live(phase="decoded")), "FAIL"),
        ("decoded identity", rebind(receipt, live(phase="decoded", observer="ordinary", subject=b.decoded["subject"])), "FAIL"),
        ("named subject", rebind(receipt, live(subject=b.decoded["subject"])), "FAIL"),
        ("bad evidence", rebind(receipt, live(evidence="negative-balance")), "FAIL"),
        ("malformed line", rebind(receipt, b"{}\n"), "FAIL"),
        ("cut line", rebind(receipt, live()[:-1]), "FAIL"),
        ("no line", rebind(receipt, b""), "FAIL"),
        ("late end of file", rebind(receipt, capture__eof_before_deadline=False), "FAIL"),
        ("killed child", rebind(receipt, capture__killed=True), "UNCHECKED"),
        ("deadline", rebind(receipt, capture__exited_before_deadline=False), "UNCHECKED"),
        ("digest not made", rebind(receipt, capture__digests_ok=False), "UNCHECKED"),
        ("missing exit digest", rebind(receipt, exit_sha256=KeyError), exits),
        ("empty exit digest", rebind(receipt, exit_sha256=None), exits),
        ("exit differs from terminal_exit", rebind(receipt, capture__exit=2), exits),
        ("terminal_exit differs", rebind(receipt, terminal_exit=2), exits),
        ("other exit, own digest", rebind(receipt, code=2), "FAIL"),
        ("stream not final", rebind(receipt, stdout__final=False), streams),
        ("stderr bytes differ", rebind(receipt, stderr__hex=""), streams),
        ("no process", rebind(receipt, process=KeyError), exits),
        ("no recorded failure", rebind(receipt, failures=[]), "ValueError: launcher failure"),
        ("attestation claimed", rebind(receipt, status="ATTESTED"), "ValueError: same child"),
        ("success fields forged", rebind(receipt, **forged), "PASS"),
    ]


def return_endings(b):
    """Choose the live value before launch. Only stale corrupts a capture."""
    terminal, right, conclusion, comparison, count = {
        "AG01": ("return", "done", "agreement", "exact agreement", 6),
        "AG02": ("allowance cut", "done", "incomplete", "fuel claim only, incomplete", 6),
        "AG07": ("pre-entry refusal", "report", "agreement", "exact agreement", 1),
    }[b.row["start"]]
    need(b.row["terminal_class"] == terminal and b.reference.count(b"\n") == count, "fixture ending")
    cases = [
        (right, right, "ok", "PASS", None),
        ("invalid", "invalid", "ok", "PASS", "live terminal status"),
        ("other-zero", "report" if right == "done" else "done", "ok", "PASS", "live terminal status"),
        ("unknown", "other", "ok", "PASS", "live terminal status"),
        ("number", 0, "ok", "PASS", "live terminal status"),
        ("absent", KeyError, "ok", "FAIL", "live edition keys"),
        ("evidence", right, "no", "FAIL", None),
    ]
    rows = []
    for name, status, evidence, cleanup, reason in cases:
        live = dict(b.decoded, evidence=evidence)
        if status is KeyError:
            del live["status"]
        else:
            live["status"] = status
        receipt = b.launch("ending-" + name, b.child(live=live), lambda s: None)
        line = bytes.fromhex(receipt["live"]["hex"])
        expected = dict(live, challenge=receipt["capture"]["challenge"])
        need(receipt["status"] == "ATTESTED" and receipt["exit"] == 0 and
             json.loads(line) == expected and receipt["live"]["sha256"] == sha(line) and
             len(line) == receipt["live"]["bytes"] == receipt["capture"]["live_bytes"],
             "coherent capture " + name)
        got = b.judge(NEW.compare, receipt)
        key = (b.row["variant"], b.row["observer"], "production")
        aggregate = NEW.selection_check([key], [got])
        passed = name == right
        need(got["matched"] == count and got["minimum"] == b.row["account"]["minima"] and
             got["cleanup"] == cleanup and got.get("reason") == reason and
             got["row_pass"] is passed and aggregate["selection_pass"] is passed and
             got["expected_ending"] is (reason is None) and
             got["comparison"] == (comparison if reason is None else "established mismatch") and
             got["conclusion"] == (conclusion if reason is None else "established mismatch"),
             "return ending " + name)
        rows.append(dict(case=name, row=got, aggregate=aggregate))
        if passed:
            stale = rebind(receipt, live__hex=line.replace(json.dumps(right).encode(), json.dumps('x' * len(right)).encode()).hex())
            refused = b.judge(NEW.compare, stale)
            need(refused.get("raised") == "ValueError: capture bytes", "stale live digest")
            rows.append(dict(case="stale", refusal=refused))
    return rows


def recorded_exits(healthy, late):
    """Every recorded copy of the exit must be an integer. In Python False == 0, True == 1 and 0.0 == 0.
    SPEC-G2 section 8 comes first: a capture exit outside the image's codes 0, 2, 3 and 4 is UNCHECKED."""
    refused = "ValueError: child termination"
    rows = [("complete, unchanged", healthy, "PASS", True),
            ("complete, exit 1 in every copy", rebind(healthy, code=1, exit=1), "UNCHECKED", False),
            ("late, unchanged", late, "PASS", False),
            ("complete, no exit", rebind(healthy, exit=KeyError), "ValueError: same child", False),
            ("late, exit differs", rebind(late, exit=2), refused, False)]
    for field in ("exit", "terminal_exit", "capture__exit"):
        for value in (False, 0.0, True, None, "0"):
            outside = field == "capture__exit" and value not in (0, 2, 3, 4)
            rows.append(("complete, %s %r" % (field, value), rebind(healthy, **{field: value}),
                         "UNCHECKED" if outside else refused, False))
        rows.append(("late, %s False" % field, rebind(late, **{field: False}), refused, False))
    return rows


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|/\*.*?\*/|//[^\n]*|\w+|\s+|->|[=!<>]=|.', re.S)


def diagnostics(text):
    """{exit: {stderr line}} for every way child.c can end before m1_program_run. Raise on an unknown shape."""
    # C splices physical lines before recognizing comments. This scanner
    # only supports sources whose physical lines are already logical lines.
    need(not re.search(r"\\[ \t\v\f]*[\r\n]", text), "physical line continuation")
    tokens = [t for t in TOKEN.findall(text) if not t.isspace() and not t.startswith(("/*", "//"))]
    def body(name):
        starts = [i for i, t in enumerate(tokens) if t == name and tokens[i + 1] == "("]
        for i in starts:
            while tokens[i] != ")":
                i += 1
            if tokens[i + 1] == "{":
                depth, j = 1, i + 2
                while depth:
                    depth += {"{": 1, "}": -1}.get(tokens[j], 0)
                    j += 1
                return tokens[i + 2:j - 1]
        raise AssertionError("no function " + name)
    def find(inside, pattern):
        """Matches of a space-separated pattern. STATUS and TEXT capture one token."""
        want = pattern.split()
        found = []
        for i in range(len(inside) - len(want) + 1):
            got = []
            for w, t in zip(want, inside[i:]):
                if w == "STATUS" and t.startswith("M1_") or w == "TEXT" and t.startswith('"'):
                    got.append(t)
                elif w != t:
                    break
            else:
                found.append(tuple(got))
        return found

    need(tokens.count("finish") == 6, "finish definition and calls")
    end = body("finish")
    # Match every token in order, including success, diagnostic and fallback.
    expected = r"""
        live_send(status, decoded);
        if (status == M1_DONE || status == M1_REPORT) return 0;
        fprintf(stderr, "m1 child: %s\n", why ? why : "unexpected program status");
        if (status == M1_INCOMPLETE) return 3;
        if (status == M1_INJECTED) return 4;
        return 2;
    """
    need(end == [t for t in TOKEN.findall(expected) if not t.isspace()], "finish decision")
    codes = {"M1_INCOMPLETE": 3, "M1_INJECTED": 4}
    other = 2

    frame, start = body("read_frame"), body("main")
    pairs = [(s, t) for t, s in find(frame, "* why = TEXT ; return STATUS ;")]
    need(len(find(frame, "return STATUS ;")) == len(pairs) + 1 and find(frame, "return STATUS ;").count(("M1_OK",)) == 1
         and frame.count("return") == len(pairs) + 1 and frame.count("why") == len(pairs), "read_frame ending")

    stop = start.index("m1_program_run")
    direct = find(start, "return finish ( STATUS , TEXT , NULL ) ;")
    need(len(direct) == len(find(start[:stop], "return finish ( STATUS , TEXT , NULL ) ;"))
         and start.count("finish") == len(direct) + 2 and start.count("return") == len(direct) + 2
         and find(start[:stop], "if ( status != M1_OK ) { free ( bytes ) ; return finish ( status , why , NULL ) ; }") == [()]
         and find(start[stop:], "int exit_code = finish ( status , why , decoded ) ;") == [()], "main endings")
    pairs += direct
    refusal = find(start[:stop], "if ( ! offer ( & w ) ) { status = w . resource_error ? STATUS : STATUS ; "
                                 "why = w . resource_error ? w . resource_error : TEXT ; } else {")
    need(len(refusal) == 1, "refusal")
    resource, invalid, envelope = refusal[0]
    pairs.append((invalid, envelope))
    assigned = [t for (t,) in find(tokens, "resource_error = TEXT ;")]
    need(len(assigned) == sum(a == "resource_error" and b == "=" for a, b in zip(tokens, tokens[1:])), "resource errors")
    pairs += [(resource, t) for t in assigned]

    # Nothing else in the file reads like a diagnostic.
    prose = {t for t in tokens if t.startswith('"') and " " in t}
    need(prose == {t for _, t in pairs} | {'"m1 child: %s\\n"', '"unexpected program status"'}, "unclassified text")
    table = {}
    for status, literal in pairs:
        need(status not in ("M1_OK", "M1_DONE", "M1_REPORT"), "success status")
        table.setdefault(codes.get(status, other), set()).add(("m1 child: " + json.loads(literal) + "\r\n").encode())
    return table


def literals():
    raw = (M2 / "integration" / "child.c").read_text(encoding="utf-8")
    def compared(text, table):
        try:
            return "same" if diagnostics(text) == {k: set(v) for k, v in table.items()} else "differs"
        except AssertionError as error:
            return "unknown shape: " + str(error)
    table = NEW.BEFORE_DECODE
    def edit(old, new):
        need(raw.count(old) == 1, "control anchor " + old)
        return raw.replace(old, new)
    fewer = {3: table[3][1:], 2: table[2]}
    extra = {3: (*table[3], b"m1 child: memory guard\r\n"), 2: table[2]}
    moved = {3: (*table[3], table[2][0]), 2: table[2][1:]}
    controls = {
        "new stop in main": (edit("    unsigned char *bytes = NULL;\n", '    if (!bytes_ok()) return finish(M1_INCOMPLETE, '
                                  '"another early stop", NULL);\n    unsigned char *bytes = NULL;\n'), table),
        "new stop in read_frame": (edit("    if (ferror(stdin)) {", '    if (!*length) { *why = "empty child stdin"; '
                                        'return M1_INVALID; }\n    if (ferror(stdin)) {'), table),
        "unexplained stop in read_frame": (edit("    if (ferror(stdin)) {", "    if (!*length) return M1_INVALID;\n"
                                                "    if (ferror(stdin)) {"), table),
        "new resource error": (edit("    size_t *count = pool ?", '    if (!pool) { w->resource_error = "no admissions"; '
                                    'return false; }\n    size_t *count = pool ?'), table),
        "changed text": (edit('"child stdin read failed"', '"child stdin read failure"'), table),
        "changed status": (edit('*why = "child stdin read failed";\n        return M1_INCOMPLETE;',
                                '*why = "child stdin read failed";\n        return M1_INVALID;'), table),
        "changed exit": (edit("if (status == M1_INCOMPLETE) return 3;", "if (status == M1_INCOMPLETE) return 5;"), table),
        "splice": (edit("    if (status == M1_INCOMPLETE) return 3;",
                        "//\\\n    if (status == M1_INCOMPLETE) return 3;"), table),
        "shadow": (edit("if (status == M1_INCOMPLETE) return 3;",
                        "if (status == M1_INCOMPLETE) { return 5; } if (status == M1_INCOMPLETE) return 3;"), table),
        "duplicate": (edit("if (status == M1_INJECTED) return 4;",
                           "if (status == M1_INJECTED) return 4; if (status == M1_INJECTED) return 4;"), table),
        "extra return": (edit("live_send(status, decoded);", "live_send(status, decoded); return 2;"), table),
        "success": (edit("M1_REPORT) return 0;", "M1_REPORT) return 1;"), table),
        "fallback": (edit("return 4;\n    return 2;", "return 4;\n    return 5;"), table),
        "table lacks one": (raw, fewer),
        "table has a later diagnostic": (raw, extra),
        "table has the other exit": (raw, moved),
    }
    found = diagnostics(raw)
    return dict(agree=compared(raw, table) == "same", count=sum(map(len, found.values())),
                found={str(k): sorted(x.decode() for x in v) for k, v in sorted(found.items())},
                controls={name: compared(*pair) for name, pair in controls.items()})


def main(argv):
    old = None
    if len(argv) == 3 and argv[1] == "--preimage":
        old = comparer(Path(argv[2]), "a1_compare_preimage")
    elif len(argv) != 1:
        raise SystemExit(__doc__)
    root = Path(argv[0])
    if not root.is_absolute() or root.exists():
        raise SystemExit("NEW_DIR must be a fresh absolute path")
    b = Bench(root)
    report = dict(paths=[], paired=[], preimage="NOT RUN" if old is None else [], failed=[])
    cases = paths(b)
    names = [c[0] for c in cases]
    need(len(names) == len(set(names)) and EARLY | LATE <= set(names), "case selection")
    receipts = {}
    for name, lines, behaviour, arrange, cleanup, reason in cases:
        receipt = receipts[name] = b.launch(name, behaviour, arrange)
        got = b.judge(NEW.compare, receipt)
        wrong = check_path(name, cleanup, reason, receipt, got)
        report["paths"].append(dict(
            path=name, launcher_lines=lines, expected=dict(cleanup=cleanup, reason=reason),
            observed={k: got[k] for k in ("cleanup", "conclusion", "comparison", "row_pass", "reason", "child_reason",
                                          "launch", "raised") if k in got},
            receipt=dict(status=receipt["status"], check=receipt.get("check"), fields=sorted(receipt),
                         input_released=receipt["input_released"], capture=receipt["capture"],
                         sent=receipt.get("actual_child_stdin")),
            result="FAIL: " + wrong if wrong else "pass"))
        if wrong:
            report["failed"].append("paths/" + name)
        if old is not None and name in EARLY | LATE:
            before = b.judge(old.compare, receipt)
            want = "KeyError: 'exit'" if name in EARLY else "ValueError: same child"
            report["preimage"].append(dict(path=name, observed=before.get("raised", "a verdict")))
            if before.get("raised") != want:
                report["failed"].append("preimage/" + name)
    changes = [(*c, False) for c in paired(b, receipts["ready"])] + recorded_exits(receipts["healthy"], receipts["teardown"])
    for name, receipt, expected, passes in changes:
        got = b.judge(NEW.compare, receipt)
        seen = got.get("raised") or got["cleanup"]
        ok = seen == expected and got.get("row_pass", False) is passes
        report["paired"].append(dict(change=name, expected=expected, observed=seen, reason=got.get("reason"),
                                     result="pass" if ok else "FAIL"))
        if not ok:
            report["failed"].append("paired/" + name)
    report["return_endings"] = return_endings(b)
    report["cut_endings"] = return_endings(Bench(root / "AG02", 2))
    report["report_endings"] = return_endings(Bench(root / "AG07", 12))
    report["literals"] = literals()
    if not report["literals"]["agree"]:
        report["failed"].append("literals")
    report["failed"] += ["literals/" + k for k, v in report["literals"]["controls"].items() if v == "same"]
    report["counts"] = dict(paths=len(report["paths"]), paired=len(report["paired"]),
                            preimage=0 if old is None else len(report["preimage"]),
                            literal_controls=len(report["literals"]["controls"]))
    print(json.dumps(report, indent=1))
    return 1 if report["failed"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

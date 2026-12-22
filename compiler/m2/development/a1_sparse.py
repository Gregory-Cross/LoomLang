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
  *_endings the live status and the conclusion of a return, an allowance cut, a refusal and a work cut, of a planted
            work cut, of the planted resource stops, and of a run whose storage runs out while the catalogue is seeded
  lost      a crash, a kill, a deadline or a full stream after right and after wrong records
  known     the comparer knows every resource text of the runtime and every terminal class of the frozen tables, and
            which frozen streams end in a stop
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
FROZEN = M2 / "frozen" / "A1"
TABLE = FROZEN / "batch-A"
CALLS = FROZEN / "batch-B"
TAILS = FROZEN / "batch-C"
POP3 = FROZEN / "addenda" / "POP3"
FLOORS = FROZEN / "addenda" / "MINIMA"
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
while b["hold"] is True:
    time.sleep(0.05)
for fd, key in ((1, "stdout"), (2, "stderr")):
    msvcrt.setmode(fd, os.O_BINARY)
data = bytes.fromhex(b["stdout"])
while data:
    data = data[os.write(1, data):]
if b["hold"] == "after":
    open(b["flag"] + ".sent", "w").close()
    while True:
        time.sleep(0.05)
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
import a1_emit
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
    def __init__(self, root, index=0, table=TABLE, plant=None, rows="CONTROLS.json", floors=None, **more):
        """more binds the further frozen files that a derived or a transport row needs."""
        self.root, self.table, self.plant, self.more = root, table, plant, more
        self.rows, self.floors = table / rows, FLOORS / (floors or table.name + ".json")
        root.mkdir(parents=True)
        self.script = root / "child.py"
        self.script.write_text(CHILD, encoding="utf-8")
        self.row = json.loads(self.rows.read_bytes())["rows"][index]
        if "healthy_minima" in more:
            base = json.loads(self.floors.read_bytes())["rows"][index]["base_source_index"]
            base = json.loads(more["healthy_controls"].read_bytes())["rows"][base]
            self.row = a1_emit.derived_row("predicate", self.row, base, "ordinary")
        variant = {(TABLE, 0): "AG01/AG01", (TABLE, 2): "AG02/AG02", (TABLE, 12): "AG07/AG07",
                   (TABLE, 132): "A13/AG01", (TABLE, 134): "A14/AG01", (TABLE, 166): "IN1/AG01",
                   (CALLS, 30): "healthy/CB1", (CALLS, 148): "CB3x/CB1",
                   (CALLS, 86): "healthy/CP1", (CALLS, 104): "ED1/AG01", (CALLS, 112): "CB3/CB1",
                   (CALLS, 118): "CP1-omit/CP1", (TAILS, 2): "G17-visit/G17", (TAILS, 45): "healthy/G34",
                   (POP3, 0): "TP2/G05"}[table, index]
        need((self.row["variant"], self.row["observer"]) == (variant, "ordinary"), "fixture row")
        need(NEW.arm(self.row) == plant, "fixture plant")
        self.mode = self.row.get("build_mode") or ("development" if plant else "production")
        actions = {"A13": ["d0.n0 allocate 3"], "A14": ["d0.n0 interrupt 4"], "IN1": ["d0.n0 reserve 3"],
                   "CB3": ["d0.n0 CB3 4"], "CB3x": ["d0.n0 CB3x 4", "d0.n2 CB3x 4"], "CP1-omit": ["d0.entry CP1-omit 4"]}
        self.stderr = b"".join(b"U7 %d %s 1\r\n" % (i, a.encode()) for i, a in enumerate(actions.get(plant, ()), 1))
        self.source_path = table / self.row["source"]["path"]
        self.reference_path = table / self.row["stream"]["path"]
        self.source = self.source_path.read_bytes()
        self.reference = self.reference_path.read_bytes()
        frames = dict.fromkeys(a1_bundle.generated(self.source), 160)
        self.units, meta = a1_bundle.finish(self.source, self.mode, plant, frames, 160 if self.mode == "development" else 0)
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
        self.whole = self.row  # A row of E2 gets the members of A-1's tables here
        self.zero = dict(dict.fromkeys(NEW.COUNTERS, 0), edition="M2-live-2", evidence="ok", phase="before-decode",
                         observer=None, subject=None, status="incomplete", records_published=0, stdout_transport="ok")

    def item(self, path):
        data = Path(path).read_bytes()
        return dict(path=str(path), bytes=len(data), sha256=sha(data))

    def plan(self):
        r = self.whole
        image = self.item(self.root / "program.exe")
        expected = self.item(self.reference_path)
        a1 = dict(source=self.item(self.source_path), observer="ordinary", mixed=False, profile=r["profile"],
                  key=r["fixture_key"], offer=r["emitted_offer"]["sha256"], descriptor=r["edition"], mode=self.mode,
                  variant=r["variant"], expected=expected, plant=self.plant, frames=self.meta["frames"],
                  S_fill=self.meta["S_fill"], controls=self.item(self.rows), minima=self.item(self.floors),
                  **{k: self.item(path) for k, path in self.more.items()})
        g2 = dict(image_sha256=image["sha256"], manifest=self.item(self.root / "manifest.json"), control=self.plant, arm=None,
                  variant=r["variant"], observer="ordinary", expected=expected)
        return dict(profile="m1-integrated-regular", input_transport="M2-offer-1",
                    ready_protocol="inherited-pipe-R-then-block-on-stdin", image=image,
                    build=self.item(self.root / "build.json"), subject=self.item(self.root / "subject.json"),
                    system_modules={"module.dll": self.item(self.root / "module.dll")}, a1=a1, g2=g2,
                    subject_environment={k: os.environ[k] for k in ("SystemRoot", "WINDIR")})

    def child(self, **change):
        b = dict(ready=True, input="eof", hold=False, exit=0, stdout=self.reference.hex(), stderr=self.stderr.hex(),
                 live=self.decoded)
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
        s = SimpleNamespace(clock=Clock(), plan=self.plan(), cwd=work / "cwd", original=self.source, control=self.plant,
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
        selection = dict(image=plan["image"], build=plan["build"], mode=self.mode, variant=self.row["variant"],
                         observer="ordinary", key=self.row["fixture_key"], control=self.plant, a1=a1, inputs=inputs,
                         manifest=plan["g2"]["manifest"], plan_sha256="1" * 64, comparison_sha256="2" * 64, mixed=False,
                         wrapper_exit=0 if receipt["status"] == "ATTESTED" else 1, actions=self.meta["actions"],
                         difference=None)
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
        "CP1": ("work cut", "done", "incomplete", "exact stream", 7),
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


def judged(b, cases):
    """name, child, expected conclusion, comparison, cleanup, row_pass and reason."""
    rows = []
    for name, behaviour, *want in cases:
        receipt = b.launch(name.replace(" ", "-"), behaviour, lambda s: None)
        got = b.judge(NEW.compare, receipt)
        seen = [got.get(k) for k in ("conclusion", "comparison", "cleanup", "row_pass", "reason")]
        ok = receipt["status"] == "ATTESTED" and seen == want
        rows.append(dict(case=name, expected=want, observed=got.get("raised", seen), result="pass" if ok else "FAIL"))
    return rows


def ended(b, text, seeded=0, code=3, records=0, **change):
    """A child that stops for storage: how much of the pool it had seeded, and how many records it had sent."""
    out = b"".join(b.reference.splitlines(keepends=True)[:records])
    counts = dict.fromkeys(NEW.COUNTERS, 0)
    counts.update(dict.fromkeys(("pool_acquired", "pool_released_at_close", "final_acquired", "final_released",
                                 "blocks_allocated", "blocks_freed"), seeded))
    live = {**b.decoded, **counts, "status": "injected" if code == 4 else "incomplete", "stdout_bytes": len(out),
            "records_published": records, **change}
    return b.child(exit=code, stdout=out.hex(), stderr=("m1 child: " + text + "\r\n").encode().hex(), live=live)


STOP, WRONG = "unplanted resource stop", "resource diagnostic or length"


def planted_cut(b):
    """compare_p2 judges a planted cut. Its cleanup fails as frozen, and a match passes only the fuel claim there too.
    If its image runs out of storage, that is no finding against the program."""
    need(b.row["terminal_class"] == "work cut" and b.row["cleanup"] == "FAIL", "planted fixture")
    mismatch, short = "established mismatch", b"".join(b.reference.splitlines(keepends=True)[:-1])
    return judged(b, [
        ("planted cut", b.child(), "incomplete", b.row["comparison"], "FAIL", True, None),
        ("planted cut, other status", b.child(live=dict(b.decoded, status="report")), mismatch, mismatch, "FAIL", False,
            "live terminal status"),
        ("planted cut, a record lost", b.child(stdout=short.hex(), live=dict(
            b.decoded, stdout_bytes=len(short), records_published=short.count(b"\n"))), mismatch, mismatch, "FAIL", False,
            "stream bytes"),
        ("planted image, seeding", ended(b, "catalogue storage"), "incomplete", "incomplete", "PASS", False, STOP),
        ("planted image, the first record", ended(b, "record storage", 1), "incomplete", "incomplete", "PASS", False, STOP),
        ("planted image, seeding after a record", ended(b, "catalogue storage", 1, records=1), mismatch, mismatch, "FAIL",
            False, "action observations"),
        ("planted image, another text", ended(b, "catalogue"), mismatch, mismatch, "FAIL", False, "action observations")])


def planted_stops(root):
    """The program returns, and its planted image stops first. The exact stream passes the row but is no agreement,
    whatever words the table has for it (DESIGN.md 8.12). compare judges the first three, compare_p2 the others."""
    rows = []
    for table, index, plant, words in ((TABLE, 132, "A13", "predicted"), (TABLE, 166, "IN1", "predicted"),
                                       (TABLE, 134, "A14", "predicted"), (CALLS, 112, "CB3", "exact stream"),
                                       (CALLS, 148, "CB3x", "exact stream")):
        b = Bench(root / plant, index, table, plant)
        need(b.row["terminal_class"] == "planted resource failure" and b.row["comparison"].startswith(words), "stop fixture")
        rows += judged(b, [
            ("planted stop " + plant, b.child(), "incomplete", b.row["comparison"], b.row["cleanup"], True, None)])
    return rows


def storage_endings(b):
    """A run that ends while it seeds the catalogue: no record, and any part of the pool, but nothing else."""
    unfinished, mismatch, seed = "incomplete", "established mismatch", "catalogue storage"
    pool = b.row["account"]["pool_acquired"]
    return judged(b, [
        ("seeding, no block", ended(b, seed), unfinished, unfinished, "PASS", False, STOP),
        ("seeding, the whole pool", ended(b, seed, pool), unfinished, unfinished, "PASS", False, STOP),
        ("seeding, a block kept", ended(b, seed, 1, blocks_freed=0), unfinished, unfinished, "FAIL", False, STOP),
        ("seeding, after a record", ended(b, seed, pool, records=1), unfinished, mismatch, "FAIL", False, WRONG),
        ("seeding, as a planted failure", ended(b, seed, code=4), unfinished, mismatch, "PASS", False, WRONG),
        ("another text", ended(b, "catalogue"), unfinished, mismatch, "FAIL", False, WRONG),
        ("the first record, the whole pool", ended(b, "record storage", pool), unfinished, unfinished, "PASS", False, STOP),
        ("the first record, no block", ended(b, "record storage"), unfinished, unfinished, "FAIL", False, STOP)])


def edited(line, *changes):
    """A canonical record with some values replaced. Each change is a path and its new value."""
    record = json.loads(line)
    for *path, last, value in changes:
        item = record
        for key in path:
            item = item[key]
        need(item[last] != value, "a change that changes nothing")
        item[last] = value
    return a1_emit.encode(record)


def transport_twin(root):
    """TP2, and the record whose write its plant makes fail."""
    b = Bench(root / "TP2", 0, POP3, "TP2", tp2_plan=FLOORS / "TP2-plan.json", healthy_controls=CALLS / "CONTROLS.json",
              healthy_stream=CALLS / "streams" / "G05-ordinary.jsonl")
    return b, b.more["healthy_stream"].read_bytes().splitlines(keepends=True)[3]


def interruptions(root, b):
    """What a record has shown stays shown, whatever ends the run afterwards, with or without a plant. A stop, or a run
    that goes on past a planned stop, shows nothing by itself."""
    unfinished, mismatch, shown = "incomplete", "established mismatch", "published records"
    split = lambda raw: raw.splitlines(keepends=True)
    def ends(b, lines, text, code=3):
        out, failed = b"".join(lines), text == "record transport"
        live = {**b.decoded, "held_before_close": 0, "held_by_walk": 0, "status": "injected" if code == 4 else "incomplete",
                "stdout_bytes": len(out), "records_published": out.count(b"\n") + failed,
                "stdout_transport": "failed" if failed else "ok"}
        return b.child(exit=code, stdout=out.hex(), stderr=("m1 child: " + text + "\r\n").encode().hex(), live=live)
    def ask(b, *cases):
        """name, records, text, exit, conclusion, comparison, reason. Cleanup passes, and the row never does."""
        return judged(b, [(name, ends(b, lines, text, code), conclusion, comparison, "PASS", False, reason)
                          for name, lines, text, code, conclusion, comparison, reason in cases])
    good, guard, kept = split(b.reference), "memory guard", (mismatch, mismatch, shown)
    wrong = edited(good[0], ("visit", 7))
    stop = split((TABLE / "streams" / "A13-ordinary.jsonl").read_bytes())  # AG01 with a guard at its add, record 4
    need(stop[:3] == good[:3] and json.loads(stop[3])["phase"] == "HostStop" and len(stop) == len(good) == 6, "guard fixture")
    rows = ask(b,
        ("a wrong record, then storage", [wrong], "record storage", 3, *kept),
        ("a wrong record, then an unknown text", [wrong], "pool storage", 3, *kept),
        ("a wrong record, then a planted exit", [wrong], "record storage", 4, *kept),
        ("a wrong record, cut off", [good[0], good[1][:20] + b"?"], "record transport", 3, *kept),
        ("a right record, cut off", [good[0], good[1][:20]], "record transport", 3, unfinished, unfinished, STOP),
        ("a record after the whole stream", good + good[-1:], "record storage", 3, *kept),
        ("a guard at an add", stop, guard, 3, unfinished, unfinished, STOP),
        ("a guard at an add, a wrong pair", stop[:3] + [edited(stop[3], ("committed_pair", [4, 0]))] + stop[4:], guard, 3, *kept),
        ("a guard at an add, a wrong projection", stop[:4] + [edited(stop[4], ("batch", "B0"))] + stop[5:], guard, 3, *kept),
        ("a guard at an add, no projection", stop[:4], guard, 3, unfinished, mismatch, "interrupted length"),
        ("a guard at an add, cut off", stop[:3] + [stop[3][:-20]], "record transport", 3, unfinished, unfinished, STOP))
    call, planted = Bench(root / "CB1", 30, CALLS), Bench(root / "CB3", 112, CALLS, "CB3")
    paid, stop = split(call.reference), split(planted.reference)
    need(stop[:4] == paid[:4] and json.loads(stop[4])["event"] == "call" and stop[4] != paid[4], "call fixture")
    deep = edited(stop[4], ("fragments", -2, "cause", "stack guard"), ("terminal", "stop", "cause", "stack guard"))
    rows += ask(call,
        ("a guard at a call", stop, guard, 3, unfinished, unfinished, STOP),
        ("a stack stop at a call", stop[:4] + [deep], "reader storage", 3, unfinished, mismatch, "stop record"))
    rows += ask(planted,
        ("past a planted stop", paid[:5], "record storage", 3, unfinished, mismatch, "stop record"),
        ("past a planted stop, a wrong record", paid[:4] + [edited(paid[4], ("balances_before", [0, 0]))], "record storage", 3, *kept))
    after = Bench(root / "A14", 134, TABLE, "A14")
    need(json.loads(split(after.reference)[3])["terminal"]["stop"]["after"] == "commit", "commit fixture")
    rows += ask(after,
        ("past a stop after a commit", good[:4], "record storage", 3, unfinished, mismatch, "stop record"),
        ("past a stop after a commit, a wrong record", good[:3] + [edited(good[3], ("visit", 7))], "record storage", 3, *kept))
    fault = Bench(root / "ED1", 104, CALLS, "ED1")
    fault.decoded = b.decoded  # the counts of a run in which the fault did not fire
    rows += ask(fault,
        ("past a planted fault", good[:4], "record storage", 3, unfinished, mismatch, "missing frozen event"))
    sent, fourth = transport_twin(root)
    rows += ask(sent,
        ("past a planted transport stop", split(sent.reference) + [fourth], "record storage", 3, unfinished, mismatch,
            "missing frozen event"),
        ("past a planted transport stop, a wrong record", split(sent.reference) + [edited(fourth, ("visit", 7))],
            "record storage", 3, *kept))
    late = Bench(root / "G17-visit", 2, TAILS, "G17-visit", rows="PREDICATES.json", floors="predicates.json",
                 healthy_controls=TAILS / "CONTROLS.json", healthy_minima=FLOORS / "batch-C.json")
    good = split(late.reference)
    show = good[:8] + [edited(good[8], ("visit", 1), ("terminal", "stop", "visit", 1))]
    need(late.row["terminal_class"] == "allowance cut" and late.row["predicate"]["first_difference_record"] == 9, "late fixture")
    whole = b"".join(show + good[9:])
    rows += judged(late, [("a planted fault at a cut", late.child(stdout=whole.hex(), live=dict(late.decoded, stdout_bytes=len(whole))),
                           mismatch, late.row["comparison"], "PASS", True, None)])
    before, paid = Bench(root / "G34", 45, TAILS), split((TABLE / "streams" / "IX0a-ordinary.jsonl").read_bytes())
    calm = split(before.reference)  # G34 is G25 with a stop scheduled before the quote. IX0a prints G25's payments
    schedule = ("start_context", "schedule", json.loads(calm[0])["start_context"]["schedule"])
    paid = [edited(x, ("start", "G34"), schedule) for x in paid[:4]]
    need(json.loads(calm[3])["terminal"]["stop"]["after"] == "before-quote" and calm[:3] == paid[:3], "schedule fixture")
    held = NEW.stop_record(json.loads(paid[3]), json.loads(calm[2])["latest_debit"], "memory guard")
    rows += ask(before,
        ("past a stop before the quote", calm[:3] + [paid[3]], "record storage", 3, unfinished, mismatch,
            "no hold"),
        ("a guard after the hold, past a stop before the quote", calm[:3] + [held], "record storage", 3, unfinished, mismatch,
            "no hold"),
        ("the same, a wrong visit", calm[:3] + [edited(held, ("visit", 7))], "record storage", 3, *kept))
    return rows + ask(late,
        ("a planted fault, then storage", show, "reader storage", 3, *kept),
        ("a planted image before its fault", good[:8], "record storage", 3, unfinished, unfinished, STOP))


def lost_launches(root, b):
    """A launch without a verdict still shows a wrong record. Only a crash in an attested launch makes it an established
    mismatch. The comparison stays a harness failure and cleanup UNCHECKED, so the two stay distinguishable."""
    split = lambda raw: raw.splitlines(keepends=True)
    good, crash = split(b.reference), dict(exit=-1073741819, live=None, stderr="")  # 0xC0000005, an access violation
    wrong, hold = edited(good[0], ("visit", 7)), dict(hold="after")
    twin, fourth = transport_twin(root)
    def plain(s):
        pass
    def late(s):
        def hook(join):
            join()
            s.clock.late()
        s.joins["stderr", "capture"] = hook
    def sent(s):  # The deadline passes once the child has sent its records.
        s.clock.on_sleep = lambda: (s.cwd.parent / "flag.sent").exists() and s.clock.late()
    def full(s):
        s.L.LIMIT = len(wrong) + 5
    ended, deadline, digests = "launcher unexpected exit", "launcher deadline", "launcher receipt digest failure"
    mismatch, shown = "established mismatch", "published records"
    rows = []
    for name, bench, lines, change, arrange, altered, *want in (
            ("a wrong record, then a crash", b, [wrong], crash, plain, {}, "ATTESTED", ended, mismatch, 0, shown),
            ("a wrong record, cut off by a crash", b, [good[0], good[1][:20] + b"?"], crash, plain, {},
                "ATTESTED", ended, mismatch, 1, shown),
            ("right records, then a crash", b, good[:3], crash, plain, {}, "ATTESTED", ended, None, 3, None),
            ("a right record, cut off by a crash", b, [good[0], good[1][:20]], crash, plain, {}, "ATTESTED", ended, None, 1, None),
            ("a planted image, a wrong record, then a crash", twin, split(twin.reference) + [edited(fourth, ("visit", 7))],
                crash, plain, {}, "ATTESTED", ended, mismatch, 3, shown),
            ("a wrong record, then a crash, not attested", b, [wrong], crash, late, {}, "CAPPED", ended, None, 0, shown),
            ("a wrong record, then a kill", b, [wrong], crash, plain, dict(capture__killed=True),
                "ATTESTED", "launcher kill", None, 0, shown),
            ("a wrong record, then the deadline", b, [wrong], hold, sent, {}, "CAPPED", deadline, None, 0, shown),
            ("right records, then the deadline", b, good[:3], hold, sent, {}, "CAPPED", deadline, None, 3, None),
            ("a wrong record, then a full stream", b, [wrong, good[1]], {}, full, {}, "CAPPED", digests, None, 0, shown)):
        receipt = bench.launch("lost-" + re.sub(r"\W+", "-", name), bench.child(stdout=b"".join(lines).hex(), **change), arrange)
        got = bench.judge(NEW.compare, rebind(receipt, **altered))
        seen = [receipt["status"]] + [got.get(k) for k in ("reason", "conclusion", "matched", "finding")]
        fixed = (got.get("comparison"), got.get("cleanup"), got.get("row_pass")) == ("harness failure", "UNCHECKED", False)
        rows.append(dict(case=name, expected=want, observed=got.get("raised", seen), exit=receipt["terminal_exit"],
                         result="pass" if seen == want and fixed else "FAIL"))
    # Three more ends, each with a check of its own.
    receipt = b.launch("lost-another-build", b.child(stdout=wrong.hex(), **crash), plain)
    got = b.judge(NEW.compare, rebind(receipt, build=dict(receipt["build"], sha256="0" * 64)))
    rows.append(dict(case="a wrong record, then a crash, of another build", observed=got.get("raised"),
                     result="pass" if got.get("raised") == "ValueError: build" else "FAIL"))
    receipt = b.launch("lost-after-exit", b.child(stdout=wrong.hex(), live=dict(b.decoded, stdout_bytes=len(wrong), records_published=1)), late)
    got = b.judge(NEW.compare, receipt)
    seen = [receipt["status"], receipt["terminal_exit"], got.get("conclusion"), got.get("row_pass"), got.get("finding")]
    rows.append(dict(case="a wrong record, then the launcher's own failure", observed=got.get("raised", seen),
                     result="pass" if seen == ["CAPPED", 0, "incomplete", False, shown] else "FAIL"))
    receipt = b.launch("lost-stderr", b.child(stdout=wrong.hex()), plain)
    failed = rebind(receipt, stderr__error="OSError", stderr__final=False, capture__digests_ok=False)
    got = b.judge(NEW.compare, failed)
    seen = [got.get(k) for k in ("reason", "conclusion", "matched", "finding", "comparison")]
    rows.append(dict(case="a wrong record, and the error stream failed", observed=got.get("raised", seen),
                     result="pass" if seen == [digests, None, 0, shown, "harness failure"] else "FAIL"))
    receipt = b.launch("lost-stderr-crash", b.child(stdout=wrong.hex(), **crash), plain)
    got = b.judge(NEW.compare, rebind(receipt, stderr__error="OSError", stderr__final=False))
    seen = [receipt["status"]] + [got.get(k) for k in ("reason", "conclusion", "matched", "finding", "comparison")]
    rows.append(dict(case="a wrong record, then a crash, and the error stream failed", observed=got.get("raised", seen),
                     result="pass" if seen == ["ATTESTED", ended, None, 0, shown, "harness failure"] else "FAIL"))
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


# m1_program_run, from its label to its end: which text a run has at exit 3 or 4.
# A fault that close meets first gives exit 2, also after a resource stop.
PROGRAM_END = """
done:
    live_transport(r.published,r.transport_stop);
    close_run(&r);
    if (r.fault) status=M1_INVALID;
    else if (r.resource || r.transport_stop) {
        status=M1_INCOMPLETE;
#if defined(A1_SEND_RECORD) || (defined(A1_FAIL_KIND) && A1_FAIL_KIND!=2)
        if (r.observation==1) status=M1_INJECTED;
#endif
        r.fault=r.transport_stop?"record transport":r.resource;
    } else if (status==M1_DONE && r.stop==HOST && !r.planted_guard && !r.controlled) {
        status=M1_INCOMPLETE;
        r.fault="memory guard";
    }
    *why=r.fault;
    return status;
}
"""
# Classes of planted runs only: compare judges them by the exit, the first difference and the frozen comparison.
PLANTED = {"internal fault after decode", "planted allocation failure", "planted resource failure", "resource fault",
           "transport stop"}
UNLAUNCHED = {"no launch", "reference tool error"}


def resource_texts(units):
    """The texts with which a decoded run of these units can end at exit 3 or 4. Raise on an unknown shape."""
    def split(text):
        text = re.sub(r"\\\r?\n", "", text)
        return [t for t in TOKEN.findall(text) if not t.isspace() and not t.startswith(("/*", "//"))]
    tokens = [t for text in units.values() for t in split(text) + ["\n"]]
    joined = "\0".join(tokens)
    need(joined.count("\0".join(split(PROGRAM_END))) == 1, "end of m1_program_run")
    found = {"record transport", "memory guard"}
    passed = calls = limits = stops = 0
    for i, t in enumerate(tokens):
        if t == "resource" and tokens[i + 1] == "=":
            value, end = tokens[i + 2:i + 4]
            need(end == ";" and (value == "reason" or value.startswith('"')), "resource text")
            passed += value == "reason"
            if value != "reason":
                found.add(json.loads(value))
        elif t == "finish_line":
            call = tokens[i + 1:tokens.index(")", i)]
            if call == ["(", "run", "*", "r", ",", "line", "*", "l", ",", "const", "char", "*", "reason"]:
                calls += 1
            else:
                need(call[:-1] == ["(", "r", ",", "l", ","] and call[-1].startswith('"'), "reason of finish_line")
                found.add(json.loads(call[-1]))
        elif t == "at_limit" and tokens[i + 1] == "=":  # the name of a printer's limit, which finish_line hands on
            value = tokens[i + 2]
            need(tokens[i + 3] == ";" and (value == "limit" or value.startswith('"')), "text of a limit")
            limits += value == "limit"
            if value != "limit":
                found.add(json.loads(value))
        elif t == "stop_at":
            call = tokens[i + 1:tokens.index(")", i)]
            if call == ["(", "line", "*", "l", ",", "const", "char", "*", "limit"]:
                stops += 1
            else:
                need(call[:-1] == ["(", "l", ","] and call[-1].startswith('"'), "text of stop_at")
                found.add(json.loads(call[-1]))
    need(passed == calls == limits == stops == 1, "one definition of finish_line and of stop_at")
    return found


# At exit 0, a frozen row that expects no mismatch ends in a stop exactly when it has one of these classes.
STOPS = {"allowance cut", "work cut", "controlled stop", "planted allocation failure", "planted resource failure"}


def stops(rows, stops=STOPS):
    """The rows whose class and stream disagree on that, and how many were read."""
    wrong = read = 0
    for folder, row in rows:
        if (row["terminal_class"] not in UNLAUNCHED | {"internal fault after decode"} and
                not row["comparison"].startswith("required mismatch")):
            read += 1
            wrong += NEW.unfinished((folder / row["stream"]["path"]).read_bytes()) != (row["terminal_class"] in stops)
    return dict(read=read, wrong=wrong)


def known(b):
    """What the comparer must know, taken once from the runtime and the frozen tables, so that no run has to meet it."""
    units = {name: raw.decode("utf-8") for name, raw in b.units.items()}
    table = {text.decode() for text in NEW.RESOURCE_ERRORS.values()}
    def texts(units, table):
        try:
            return "same" if resource_texts(units) == table else "differs"
        except AssertionError as error:
            return "unknown shape: " + str(error)
    def edit(unit, old, new):
        need(units[unit].count(old) == 1, "control anchor " + old)
        return dict(units, **{unit: units[unit].replace(old, new)})
    def classes(rows, endings):
        plain, planted = set(), set()
        for row in rows:
            if row["terminal_class"] not in UNLAUNCHED:
                (plain if NEW.arm(row) is None else planted).add(row["terminal_class"])
        return "same" if plain == endings and planted - endings == PLANTED else "differs"
    # The A-2a and A-2b rows are predictions in another form, which this comparer does not judge yet.
    tables = [(path.parent, row) for path in sorted(FROZEN.rglob("CONTROLS.json")) if path.parent not in (FROZEN / "addenda" / "E2-A2A", FROZEN / "addenda" / "E2-A2B")
              for row in json.loads(path.read_bytes())["rows"]]
    rows = [row for _, row in tables]
    endings = set(NEW.ENDINGS)
    healthy = next(row for row in rows if NEW.arm(row) is None)
    twin = next(row for row in rows if NEW.arm(row) is not None)
    return dict(
        texts=texts(units, table), found=sorted(resource_texts(units)), classes=classes(rows, endings), rows=len(rows),
        stops=stops(tables), stops_controls={kind: stops(tables, STOPS - {kind})["wrong"] for kind in sorted(STOPS)},
        controls={
            "a new text": texts(edit("m1_runtime.c", 'r.resource="catalogue storage"', 'r.resource="pool storage"'), table),
            "a new reason": texts(edit("m1_records.c", 'P("}"); return finish_line(r,l,"reader storage");',
                                       'P("}"); return finish_line(r,l,"answer storage");'), table),
            "a new limit": texts(edit("m1_records.c", 'stop_at(l,"projection depth")', 'stop_at(l,"projection height")'), table),
            "a new name for the bytes": texts(edit("m1_records.c", 'l->at_limit="projection bytes"', 'l->at_limit="projection size"'), table),
            "a text from a variable": texts(edit("m1_runtime.c", 'r.resource="catalogue storage"', "r.resource=cause"), table),
            "another end": texts(edit("m1_runtime.c", 'r.fault="memory guard";', 'r.fault="host guard";'), table),
            "the table lacks one": texts(units, table - {"catalogue storage"}),
            "the table has one more": texts(units, table | {"pool storage"}),
            "a class unknown": classes(rows, endings - {"work cut"}),
            "a class too many": classes(rows, endings | {"space cut"}),
            "a new class": classes(rows + [dict(healthy, terminal_class="space cut")], endings),
            "a new planted class": classes(rows + [dict(twin, terminal_class="space cut")], endings),
        })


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
    cut = Bench(root / "CP1", 86, CALLS)
    report["work_cut_endings"] = return_endings(cut)
    report["planted_cut_endings"] = planted_cut(Bench(root / "CP1-omit", 118, CALLS, "CP1-omit"))
    report["planted_stop_endings"] = planted_stops(root / "stops")
    report["storage_endings"] = storage_endings(b)
    report["interruptions"] = interruptions(root / "interruptions", b)
    report["lost_launches"] = lost_launches(root / "lost", b)
    report["failed"] += [part + "/" + row["case"] for part in ("planted_cut_endings", "planted_stop_endings",
                                                               "storage_endings", "interruptions", "lost_launches")
                         for row in report[part] if row["result"] != "pass"]
    report["known"] = known(cut)
    report["failed"] += ["known/" + k for k in ("texts", "classes") if report["known"][k] != "same"]
    report["failed"] += ["known/stops"] * (report["known"]["stops"]["wrong"] > 0 or not report["known"]["stops"]["read"])
    report["failed"] += ["known/stops without " + k for k, v in report["known"]["stops_controls"].items() if not v]
    report["failed"] += ["known/" + k for k, v in report["known"]["controls"].items() if v == "same"]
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

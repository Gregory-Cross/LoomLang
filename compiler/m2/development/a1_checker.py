"""Frames, the receipt digest and the launcher's kill flag (A-1, B4a). No build, no decoder, no image of ours.

Run: python -B compiler/m2/development/a1_checker.py NEW_DIR [--preimage OLD_LAUNCHER.py]
NEW_DIR is a fresh absolute path. Windows only, like the launcher. One child runs at a time.

Parts:
  frames    the reader's own functions on a constructed unit and unwind table: each frame, and a false directive refused
  compare   check_image.planned_frames on constructed records, at and around every refusal
  content   check_image.content, and one receipt that check_image.py writes itself
  kill      the real launcher with a1_sparse.py's stand-in child, at each way a kill can end
  weakened  three wrong repairs, made from the launcher's own text: each must fail a kill case
  preimage  the launcher before the repair fails exactly the cases that the repair changes (needs --preimage, else NOT RUN)
Exit 0 when every part that ran gives its expected result, 1 otherwise."""
import _winapi
import json
import struct
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a1_sparse
from a1_sparse import M2, NEW, Bench, need

CI = a1_sparse.module(M2 / "machine" / "check_image.py", "check_image_subject")
import production_assembly as RD
from image import GateError
from machine import write_record

BOUNDARY = 4000


def outcome(act):
    """None, or the refusal's record without its empty parts."""
    try:
        act()
    except GateError as error:
        return {k: v for k, v in error.record.items() if k != "difference_path"}
    return None


# One function `f` without instructions. Every directive stands at offset 0.
START, TABLE = 4096, 8192


def encode(directives):
    """The image's unwind bytes for these directives."""
    codes, frame = [], 0
    for op, arg in directives:
        if op == ".seh_pushreg":
            codes.append(struct.pack("<BB", 0, 16 * RD.UNWIND_REGISTERS.index(arg[1:])))
        elif op == ".seh_setframe":
            register, offset = arg.split(", ")
            frame = RD.UNWIND_REGISTERS.index(register[1:]) + int(offset)
            codes.append(struct.pack("<BB", 0, 3))
        elif op == ".seh_stackalloc" and int(arg) <= 128:
            codes.append(struct.pack("<BB", 0, 2 + 16 * (int(arg) // 8 - 1)))
        elif op == ".seh_stackalloc":
            codes.append(struct.pack("<BBH", 0, 1, int(arg) // 8))
    body = b"".join(reversed(codes))
    return struct.pack("<BBBB", 1, 0, len(body) // 2, frame) + body


def read(image, source):
    """What a strict check does with the unit, then the same three functions one at a time."""
    data = encode(image)
    pe = SimpleNamespace(base=0, values=lambda at, form: struct.unpack_from(form, data, at - TABLE))
    text = "\t.text\n\t.seh_proc\tf\nf:\n" + "".join("\t%s\t%s\n" % row for row in source)
    text = (text + "\t.seh_endprologue\n\t.seh_endproc\n").encode("ascii")
    parts, rows = {".text": dict(rva=START, size=0)}, {START: (START, TABLE)}
    coff = SimpleNamespace(symbols={}, names={}, sections={})

    def collect(exceptions):
        return RD.collect(text, coff, parts, {}, pe, "unit.o", b"", {}, exceptions)
    trace = collect(None)
    record = RD.compare_source(pe, "unit.o", trace, parts, {}, rows)
    strict = outcome(lambda: collect(rows))
    later = outcome(lambda: RD.check_unwind(pe, trace[3], trace[4], rows))
    return record, strict and strict["check"], later and later["check"]


def frames(report):
    push, alloc, pointer = ".seh_pushreg", ".seh_stackalloc", (".seh_setframe", "%rbp, 32")
    three = [(push, "%rbp"), (push, "%r12"), (push, "%rbx")]
    refused = "owned assembly and encoded unwind operations"
    cases = [("no directive", [], None, 8), ("three registers", three, None, 32),
             ("small allocation", [(alloc, "40")], None, 48), ("large allocation", three + [(alloc, "512")], None, 544),
             ("frame pointer", three + [(alloc, "64"), pointer], None, 96),
             ("two allocations", [(alloc, "64"), (push, "%rbx"), (alloc, "32")], None, 112),
             ("one more saved register", three + [(alloc, "512")], three + [(push, "%rsi"), (alloc, "512")], 552),
             ("one fewer saved register", three + [(alloc, "512")], three[:2] + [(alloc, "512")], 536),
             ("larger allocation", three + [(alloc, "512")], three + [(alloc, "528")], 560)]
    for name, image, source, size in cases:
        record, strict, later = read(image, image if source is None else source)
        want = None if source is None else refused
        ok = record["frames"] == {"f": size} and set(record["frames"]) == set(record["functions"]) and (strict, later) == (want, want)
        report(name, ok, frames=record["frames"], collect=strict, check_unwind=later)


def compare(report):
    def unit(**sizes):
        return dict(frames=sizes)
    def run(mode, root, fill, program, other=None):
        plan = dict(a1=dict(mode=mode)) if mode else {}
        owned = {"program.o": unit(a1_root=64, **program), "child.o": unit(main=384, **(other or {}))}
        return outcome(lambda: CI.planned_frames(plan, dict(frames=dict(root=root), S_fill=fill), dict(owned_assembly=owned)))
    def refusal(status, check, name, owner="program.o", **numbers):
        return dict(status=status, check=check, unit=owner, symbol=name, **numbers)
    dev, prod = "development", "production"
    differs, absent, reaches = "planned frame", "planned frame is absent", "owned frame reaches stack probe boundary"
    both = dict(root=160, fill=192)
    cases = [
        ("development", run(dev, 160, 192, both), None),
        ("production", run(prod, 160, 0, dict(root=160)), None),
        ("frame of 3,992", run(prod, 160, 0, dict(root=160), dict(offer=3992)), None),
        ("frame of 4,000", run(prod, 160, 0, dict(root=160), dict(offer=4000)),
            refusal("INCOMPLETE", reaches, "offer", "child.o", actual=4000, limit=BOUNDARY)),
        ("root of 3,992", run(prod, 3992, 0, dict(root=3992)), None),
        ("root of 4,000", run(prod, 4000, 0, dict(root=4000)),
            refusal("INCOMPLETE", reaches, "root", actual=4000, limit=BOUNDARY)),
        ("fill of 4,000", run(dev, 160, 4000, dict(root=160, fill=4000)),
            refusal("INCOMPLETE", reaches, "fill", actual=4000, limit=BOUNDARY)),
        ("manifest root too large", run(prod, 176, 0, dict(root=160)), refusal("MISMATCH", differs, "root", actual=160, expected=176)),
        ("manifest root too small", run(dev, 152, 192, both), refusal("MISMATCH", differs, "root", actual=160, expected=152)),
        ("manifest fill too large", run(dev, 160, 208, both), refusal("MISMATCH", differs, "fill", actual=192, expected=208)),
        ("manifest fill too small", run(dev, 160, 184, both), refusal("MISMATCH", differs, "fill", actual=192, expected=184)),
        ("no root", run(prod, 160, 0, {}), refusal("INCOMPLETE", absent, "root", actual=None, expected=160)),
        ("no fill in development", run(dev, 160, 192, dict(root=160)), refusal("INCOMPLETE", absent, "fill", actual=None, expected=192)),
        ("fill in production", run(prod, 160, 0, both), refusal("INCOMPLETE", "production unit has a fill", "fill", actual=192, expected=0)),
        ("fill frame in production", run(prod, 160, 192, dict(root=160)),
            refusal("MISMATCH", "production fill frame", "fill", actual=192, expected=0)),
        ("root and fill in another unit", run(prod, 160, 0, dict(root=160), both), None),
        ("plan without a1, numbers not compared", run(None, 1, 1, dict(root=3992)), None),
        ("plan without a1, frame of 4,000", run(None, 1, 1, dict(root=4000)),
            refusal("INCOMPLETE", reaches, "root", actual=4000, limit=BOUNDARY))]
    for name, got, want in cases:
        report(name, got == want, observed=got)
    from a1_bundle import PROBE_BOUNDARY
    report("one boundary", PROBE_BOUNDARY == BOUNDARY, observed=PROBE_BOUNDARY)


def content(report, root):
    base = dict(status="MATCH", owned_assembly={"program.o": dict(frames=dict(root=160, fill=192), functions={"f": (1, 2)})},
                decoder_invocation=dict(cwd="one"), issues=[], plan_sha256="0" * 64)
    of = lambda record: CI.content(record)["sha256"]
    same = [("another folder", dict(base, decoder_invocation=dict(cwd="two"))), ("no decoder", {k: v for k, v in base.items() if k != "decoder_invocation"}),
            ("another order", dict(reversed(base.items()))), ("a digest already there", dict(base, content="x"))]
    other = [("a frame", dict(base, owned_assembly={"program.o": dict(frames=dict(root=168, fill=192), functions={"f": (1, 2)})})),
             ("the status", dict(base, status="INCOMPLETE")), ("an issue", dict(base, issues=[1])), ("a new field", dict(base, extra=None)),
             ("a missing field", {k: v for k, v in base.items() if k != "issues"}), ("a number as text", dict(base, plan_sha256=0))]
    for name, record in same:
        report(name, of(record) == of(base))
    for name, record in other:
        report(name, of(record) != of(base))
    report("omitted names", CI.content(base)["omitted"] == ["content", "decoder_invocation"])
    # From the file alone, also for a key that JSON turns into text.
    record = dict(base, table={10: 1, 9: 2})
    record["content"] = CI.content(record)
    write_record(root / "record.json", record)
    report("taken again from the file", of(json.loads((root / "record.json").read_bytes())) == record["content"]["sha256"])
    # check_image.py writes it whatever the status.
    (root / "plan.json").write_bytes(b"{}\n")
    kept = sys.argv
    sys.argv = ["check_image.py", str(root / "plan.json"), "0" * 64, str(root / "decode"), str(root / "receipt.json")]
    try:
        code = CI.main()
    finally:
        sys.argv = kept
    written = json.loads((root / "receipt.json").read_bytes())
    report("a refused plan", code == 1 and written["status"] == "MISMATCH" and written["content"]["sha256"] == of(written), observed=written["status"])
    sound = dict(status="MATCH", owned_assembly={"program.o": dict(functions={"root": [0, 1]}, named_labels={"root": 0}, frames={"root": 168})})
    stand = dict(read_plan=lambda *_: dict(a1=dict(mode="production"), objects={"program.o": dict(symbols={"root": "code"})}),
                 edition=lambda plan: dict(frames=dict(root=160), S_fill=0), decode=lambda *_: sound)
    real = {k: getattr(CI, k) for k in stand}
    sys.argv = ["check_image.py", "plan", "0" * 64, str(root / "decode"), str(root / "frames.json")]
    try:
        for k, v in stand.items():
            setattr(CI, k, v)
        code = CI.main()
    finally:
        sys.argv = kept
        for k, v in real.items():
            setattr(CI, k, v)
    got = json.loads((root / "frames.json").read_bytes())
    report("main compares the frames", (code, got["status"], got.get("check")) == (1, "MISMATCH", "planned frame"), observed=got["status"])


def ended(s, process):
    """The child ends by itself, and Windows knows it. Python's copy of its exit stays unread."""
    (s.cwd.parent / "flag").write_bytes(b"")
    need(_winapi.WaitForSingleObject(int(process._handle), 30000) == 0, "stand-in child did not end")


def refused(s, process):
    ended(s, process)
    process.kill()


def lost(s, process):
    raise s.L.subprocess.TimeoutExpired("child", 3)


def child(**calls):
    """The n-th call of a named method of the child does calls[name][n]. Later calls are the real ones."""
    def arrange(s):
        spawn = s.L.subprocess.Popen
        def popen(argv, **options):
            process = spawn(argv, **options)
            for name, acts in calls.items():
                def call(*args, name=name, left=list(acts)):
                    stand_in = process.__dict__.pop(name)
                    act = left.pop(0)
                    try:
                        return act(s, process)
                    finally:
                        if left:
                            setattr(process, name, stand_in)
                setattr(process, name, call)
            return process
        s.L.subprocess.Popen = popen
    return arrange


def cases(b):
    """name, child, arrangement, expected exit, killed, cleanup (None: not judged), and whether the repair changes it."""
    def raises(*first):
        def act(s, process):
            for step in first:
                step(s, process)
            raise OSError("injected")
        return act
    def real(s, process):
        process.kill()
    def nothing(s, process):
        pass
    def control(*arrangements):
        """Control 27 on a child that writes its line at once."""
        def arrange(s):
            meta = dict(b.meta, control="27")
            s.control, s.static["source_set"] = "27", meta
            a1_sparse.production_profile.edition = lambda plan: meta
            class Channel(s.L.Channel):
                def start(channel, early=False):
                    super().start(early)
                    channel.line.set()
            s.L.Channel = Channel
            for act in arrangements:
                act(s)
        return arrange
    def stops(s):
        def sleep():
            raise OSError("injected")
        s.clock.on_sleep = sleep
    text = "readiness pipe unavailable"
    def leaves(code):
        return b.stopped(text, code, ready=False, input="flag")
    holds, waits = b.child(ready=False, input="none", hold=True), b.child(input="flag")
    own = child(kill=[refused])
    rows = [("own exit 3", leaves(3), own, 3, False, "PASS", True)]
    rows += [("own exit %d" % code, leaves(code), own, code, False, cleanup, True)
             for code, cleanup in ((0, "FAIL"), (2, "FAIL"), (4, "FAIL"), (5, "UNCHECKED"))]
    return rows + [
        ("own exit 1", leaves(1), own, 1, True, "UNCHECKED", False),
        ("killed", holds, child(), 1, True, "UNCHECKED", False),
        ("wait ran out", holds, child(wait=[lost]), None, True, "UNCHECKED", False),
        ("kill raised, own exit", leaves(3), child(kill=[raises(ended)]), 3, False, "PASS", False),
        ("kill raised, killed", holds, child(kill=[raises(real)]), 1, True, "UNCHECKED", True),
        ("kill raised, wait ran out", holds, child(kill=[raises(real)], wait=[lost]), None, True, "UNCHECKED", True),
        ("control 27", b.child(hold=True), control(), 1, True, None, False),
        ("control 27, own exit", waits, control(child(kill=[refused])), 0, True, None, False),
        ("control 27, then the cleanup", waits, control(stops, child(kill=[nothing, refused])), 0, True, None, False),
    ]


def launches(b, label, text, judge=False):
    """Every kill case with this launcher text: name -> (as expected, what was seen)."""
    def load(path, name):
        need(path.name == "launcher.py", "subject")
        loaded = ModuleType(name)
        loaded.__file__ = str(path)
        exec(compile(text, str(path), "exec"), loaded.__dict__)
        return loaded
    kept, a1_sparse.module = a1_sparse.module, load
    seen = {}
    try:
        for name, behaviour, arrange, code, killed, cleanup, _ in cases(b):
            receipt = b.launch(label + " " + name, behaviour, arrange)
            capture = receipt["capture"]
            got = dict(exit=capture["exit"], killed=capture["killed"], failures=[f["phase"] for f in receipt.get("failures", [])])
            ok = (got["exit"], got["killed"]) == (code, killed) and ("terminate child" in got["failures"]) == name.startswith("kill raised")
            if judge and cleanup:
                verdict = b.judge(NEW.compare, receipt)
                got.update({k: verdict.get(k) for k in ("cleanup", "row_pass", "reason", "raised") if k in verdict})
                ok = ok and (got.get("cleanup"), got.get("row_pass")) == (cleanup, False)
            seen[name] = ok, got
    finally:
        a1_sparse.module = kept
    return seen


def main(argv):
    if len(argv) not in (1, 3) or argv[1:2] not in ([], ["--preimage"]):
        raise SystemExit(__doc__)
    root = Path(argv[0])
    if not root.is_absolute() or root.exists():
        raise SystemExit("NEW_DIR must be a fresh absolute path")
    result = dict(failed=[])

    def part(name):
        rows = result[name] = []
        def report(case, ok, **details):
            rows.append(dict(case=case, result="pass" if ok else "FAIL", **details))
            if not ok:
                result["failed"].append(name + "/" + case)
        return report
    b = Bench(root)
    frames(part("frames"))
    compare(part("compare"))
    content(part("content"), root)

    text = (M2 / "machine" / "launcher.py").read_text(encoding="utf-8")
    kill = part("kill")
    for name, (ok, got) in launches(b, "kill", text, judge=True).items():
        kill(name, ok, **got)
    condition, claim = "if claimed and child.returncode != 1:", "claimed = not live.killed"
    need(text.count(condition) == 1 and text.count(claim) == 1, "repair anchors")
    weakened = part("weakened")
    for name, old, new, catches in (
            ("always clears", condition, "if claimed:", {"own exit 1", "killed", "kill raised, killed"}),
            ("clears control 27's", condition, "if child.returncode != 1:", {"control 27, own exit", "control 27, then the cleanup"}),
            ("claims control 27's", claim, "claimed = True", {"control 27, then the cleanup"})):
        wrong = {case for case, (ok, _) in launches(b, name, text.replace(old, new)).items() if not ok}
        weakened(name, wrong == catches, caught_by=sorted(wrong))
    if len(argv) == 3:
        old = launches(b, "preimage", Path(argv[2]).read_text(encoding="utf-8"))
        wrong = {case for case, (ok, _) in old.items() if not ok}
        part("preimage")("cases the repair changes", wrong == {c[0] for c in cases(b) if c[-1]}, fails=sorted(wrong))
    else:
        result["preimage"] = "NOT RUN"
    result["counts"] = {k: len(v) for k, v in result.items() if isinstance(v, list) and k != "failed"}
    print(json.dumps(result, indent=1))
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

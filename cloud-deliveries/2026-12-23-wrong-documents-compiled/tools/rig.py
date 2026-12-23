"""Build compiled programs of a start on Linux, run them, and run the reference evaluator on the same start.

The C text is the one that compiler/m2/machine/a1_bundle.py prints, unchanged. Only the compiler (gcc of the system, flags below) and the
stand-ins of ../shim for <windows.h> and <io.h> are ours. LOOM_WORK is the scratch folder, LOOM_EVALUATOR the evaluator of build_evaluator.py.
LOOM_M2 may name an edited copy of compiler/m2. From claude/cloud-2026-12-23-compiled-rules-compared (921008c9), unchanged but for these lines and MODES."""
import hashlib, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
M2 = Path(os.environ.get("LOOM_M2", REPO / "compiler/m2"))
SHIM = HERE.parent / "shim"
WORK = Path(os.environ["LOOM_WORK"])
EVALUATOR = os.environ.get("LOOM_EVALUATOR", str(WORK / "ev/evaluator"))
sys.path[:0] = [str(M2 / "machine"), str(HERE.parent / "standing")]
import a1_bundle, a1_emit  # noqa: E402
sys.setrecursionlimit(100000)
CC = ["gcc", "-std=c11", os.environ.get("LOOM_O", "-O1"), "-fno-inline", "-fno-lto", "-Wall", "-Wextra"]
FRAMES = "the image stops at its limit of frames"
MODES, OBSERVERS = ("production", "development"), ("ordinary", "linked-exact")


def raw(d):
    return a1_emit.written(d)


def cc(argv):
    p = subprocess.run([str(a) for a in argv], capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace")[:3000])
    return p.stderr


def once(folder, make):
    """Make a folder one time, also if several processes ask for it."""
    if not folder.exists():
        tmp = folder.with_name(folder.name + ".%d" % os.getpid())
        tmp.mkdir(parents=True, exist_ok=True)
        make(tmp)
        try:
            tmp.rename(folder)
        except OSError:
            subprocess.run(["rm", "-rf", tmp])
    return folder


def image(data, mode, edits=()):
    """The image of a start (bytes). ValueError: the compiler refuses the start. `edits`: planted (file, old, new), each old text once."""
    units, _ = a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0)
    for name, old, new in edits:
        if units[name].count(old.encode()) != 1:
            raise RuntimeError(f"the edit of {name} fits {units[name].count(old.encode())} times")
        units[name] = units[name].replace(old.encode(), new.encode())
    shared = {n: b.replace(b"#define A1_FILL 1\n", b"#define A1_FILL 0\n") for n, b in units.items() if n != "program.c"}  # program.c alone reads it
    key = hashlib.sha256(repr((CC, sorted(shared.items()))).encode()).hexdigest()[:16]

    def objects(at):
        for n, b in shared.items():
            (at / n).write_bytes(b)
        for c in [at / n for n in shared if n.endswith(".c")] + [SHIM / "shim.c"]:
            cc([*CC, "-I", at, "-I", SHIM, "-c", c, "-o", at / (c.stem + ".o")])
    base = once(WORK / "objects" / key, objects)

    def link(at):
        (at / "program.c").write_bytes(units["program.c"])
        cc([*CC, "-I", base, "-I", SHIM, at / "program.c", *sorted(base.glob("*.o")), "-o", at / "image"])
        (at / "program.c").unlink()
    return once(WORK / "images" / hashlib.sha256(units["program.c"] + key.encode()).hexdigest()[:20], link) / "image"


def run(program, offer, timeout=60):
    """(exit, stdout, stderr, live record or None)"""
    rr, rw = os.pipe(); lr, lw = os.pipe()
    try:
        env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)
        try:
            p = subprocess.run([str(program)], input=offer, capture_output=True, env=env, pass_fds=(rw, lw), timeout=timeout)
        except subprocess.TimeoutExpired:
            return "timeout", b"", b"", None
        os.close(rw); os.close(lw); rw = lw = None
        live = os.read(lr, 8192)
    finally:
        for fd in (rr, rw, lr, lw):
            if fd is not None:
                os.close(fd)
    return p.returncode, p.stdout, p.stderr, json.loads(live) if live.endswith(b"}\n") else None


def reference(data, observer, timeout=60):
    d = json.loads(data)
    key = d.get("fixture_key") or d["batch"] + "/" + d["start"]
    if "reading" in d:
        key += "/" + d["reading"]
    try:
        p = subprocess.run([EVALUATOR, key, observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "timeout", b"", b""
    return p.returncode, p.stdout, p.stderr


def judge(ref, got):
    """None if the compiled run agrees. With exit 2 the evaluator's printed prefix is void, so there both must refuse and the image prints nothing."""
    code, out, err = ref
    c, o, e, live = got
    if code == "timeout" or c == "timeout":
        return "timeout"
    if code == 2:
        return None if c == 2 and not o else f"the evaluator refuses ({err[:120]!r}), the image has exit {c} and {len(o)} bytes"
    if (c, o) != (code, out):
        a, b = out.splitlines(), o.splitlines()
        n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        if c == 0 and b and b'"stop":{"cause":"stack guard"}' in b[-1] and n < len(b) - 1 and json.loads(b[n]).get("event") == "call":
            return FRAMES  # the 65th frame. Equal up to that call; CONFORMANCE.md: incomplete, never agreement
        return f"exit {code}/{c}, line {n} of {len(a)}/{len(b)} differs, stderr {e[:160]!r}"
    if live is None or live["evidence"] != "ok" or live["blocks_allocated"] != live["blocks_freed"] or live["final_acquired"] != live["final_released"]:
        return f"the live record does not close: {live}"
    return None


def compare(data, modes=MODES, observers=OBSERVERS, edits=()):
    """[(mode, observer, fault)] and the evaluator's answers by observer. A refusal of the compiler is the pair ("refused", its words)."""
    refs = {o: reference(data, o) for o in observers}
    faults = []
    for mode in modes:
        try:
            program = image(data, mode, edits)
            offers = {o: a1_emit.prepare(data, o)[1] for o in observers}
        except ValueError as reason:
            faults.append((mode, "refused", str(reason)))
            continue
        for o in observers:
            fault = judge(refs[o], run(program, offers[o]))
            if fault:
                faults.append((mode, o, fault))
    return faults, refs


def pool(jobs=4):
    return ProcessPoolExecutor(jobs)

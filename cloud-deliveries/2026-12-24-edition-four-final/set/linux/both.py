"""Builds the compiled program of a start and runs it beside the evaluator. My own; only shim/ (stand-ins for a few Windows calls) is the author's.
Set LOOM_TREE (a copy of the repository with all patches), LOOM_EVALUATOR and LOOM_WORK."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TREE, WORK, EVALUATOR = Path(os.environ["LOOM_TREE"]), Path(os.environ["LOOM_WORK"]), os.environ["LOOM_EVALUATOR"]
sys.path.insert(0, str(TREE / "compiler/m2/machine"))
import a1_bundle, a1_emit  # noqa: E402
FLAGS = ["-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-I", str(HERE / "shim")]
OBSERVERS, MODES = ("ordinary", "linked-exact"), ("production", "development")


def gcc(*a):
    p = subprocess.run(["gcc", *FLAGS, *map(str, a)], capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr[:2000])


def kept(folder, make):
    if not folder.exists():
        t = folder.with_name(f"{folder.name}.{os.getpid()}"); t.mkdir(parents=True, exist_ok=True); make(t)
        try: t.rename(folder)
        except OSError: subprocess.run(["rm", "-rf", str(t)])
    return folder


def image(d, mode, plant=None):
    """The compiled program. plant = (unit, old, new): one place of the printed text is changed first."""
    units, _ = a1_bundle.bundle(a1_emit.written(d), mode, None, int(mode == "development"))
    if plant:
        unit, old, new = plant
        assert units[unit].count(old.encode()) == 1, (units[unit].count(old.encode()), old)
        units[unit] = units[unit].replace(old.encode(), new.encode())
    program = units.pop("program.c")
    units = {n: b.replace(b"#define A1_FILL 1\n", b"#define A1_FILL 0\n") for n, b in units.items()}
    key = hashlib.sha256(repr(sorted(units.items())).encode()).hexdigest()[:16]

    def objects(at):
        for n, b in units.items(): (at / n).write_bytes(b)
        for c in [n for n in units if n.endswith(".c")]: gcc("-I", at, "-c", at / c, "-o", at / (c[:-2] + ".o"))
        gcc("-c", HERE / "shim/shim.c", "-o", at / "shim.o")
    base = kept(WORK / "objects" / key, objects)

    def link(at):
        (at / "program.c").write_bytes(program); gcc("-I", base, at / "program.c", *sorted(base.glob("*.o")), "-o", at / "image")
    return kept(WORK / "images" / (key + hashlib.sha256(program).hexdigest()[:16]), link) / "image"


def compiled(path, d, observer, timeout=20):
    """(exit, stdout, stderr, the live record)"""
    offer = a1_emit.prepare(a1_emit.written(d), observer)[1]
    rr, rw = os.pipe(); lr, lw = os.pipe()
    env = {"PATH": "/usr/bin", "LOOM_M1_READY": str(rw), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32}
    try:
        p = subprocess.run([str(path)], input=offer, capture_output=True, env=env, pass_fds=(rw, lw), timeout=timeout)
        answer = [p.returncode, p.stdout, p.stderr.decode()]
    except subprocess.TimeoutExpired: answer = ["time", b"", ""]
    os.close(rw); os.close(lw); live = os.read(lr, 8192); os.close(rr); os.close(lr)
    return (*answer, json.loads(live) if live.endswith(b"}\n") else None)


def evaluated(d, observer, timeout=20):
    raw = a1_emit.written(d)
    try: p = subprocess.run([EVALUATOR, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: return "time", b"", ""
    return p.returncode, p.stdout, p.stderr.decode(errors="replace")


def difference(e, c):
    """'' if both sides agree on every byte and the image has closed its own account."""
    if e[0] == 2 or c[0] == 2: return "" if e[0] == c[0] == 2 and not c[1] else f"exit {e[0]} {e[2][:80]!r} / {c[0]} {c[2][:80]!r}"
    if (e[0], e[1]) != (c[0], c[1]):
        a, b = e[1].splitlines(), c[1].splitlines(); n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        x, y = (a[n] if n < len(a) else b""), (b[n] if n < len(b) else b""); k = next((i for i, (u, v) in enumerate(zip(x, y)) if u != v), min(len(x), len(y)))
        return f"exit {e[0]}/{c[0]} line {n} of {len(a)}/{len(b)} at {k}: {x[max(0, k-30):k+40]!r} / {y[max(0, k-30):k+40]!r} {c[2][:80]}"
    l = c[3]
    if not l or l["evidence"] != "ok" or l["blocks_allocated"] != l["blocks_freed"] or l["final_acquired"] != l["final_released"]: return f"account open: {l}"
    return ""

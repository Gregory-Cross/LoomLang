"""rig.py: builds programs of a tree with this machine's gcc and runs them beside the evaluator. Written by the reader, shares no code with the
author's tools. Environment: TREE (a tree with compiler/m2), EVAL (the evaluator's program), WORK (a new folder outside the repository).
A trial build: it makes no claim about the pinned compiler."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
sys.dont_write_bytecode = True
TREE, EVAL, WORK = (Path(os.environ[k]).resolve() for k in ("TREE", "EVAL", "WORK"))
M2 = TREE / "compiler/m2"
sys.path[:0] = [str(M2 / "machine")]
import a1_bundle, a1_emit                                                                    # noqa: E402
OBSERVERS = ("ordinary", "linked-exact")
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror", "-isystem", str(M2 / "editions/E3/tests/linux")]


def raw(document):
    return a1_emit.encode(document) if not isinstance(document, bytes) else document


def units(data, mode="production", edits=()):
    """The C units. An edit is (unit, old, new), and old must stand there once."""
    made, _ = a1_bundle.bundle(data, mode, None, 160 if mode == "development" else 0, *([None, int(os.environ["DEPTH"])] if "DEPTH" in os.environ else []))      # DEPTH: only in a tree with a depth for each program
    for name, old, new in edits:
        text = made[name].decode()
        if text.count(old) != 1:
            raise ValueError("%s: found %d times: %r" % (name, text.count(old), old[:80]))
        made[name] = text.replace(old, new).encode()
    return made


def object_of(made, name, more=()):
    key = hashlib.sha256(repr(more).encode() + b"".join(made[h] for h in sorted(made) if h.endswith(".h")) + name.encode() + made[name]).hexdigest()[:24]
    at = WORK / "objects" / key
    if not (at / "unit.o").exists():
        at.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=at.parent) as t:
            for n, b in made.items():
                if n == name or n.endswith(".h"):
                    Path(t, n).write_bytes(b)
            p = subprocess.run(["gcc", *FLAGS, *more, "-c", name, "-o", "unit.o"], cwd=t, capture_output=True, text=True)
            if p.returncode:
                raise RuntimeError("gcc: " + p.stderr[:600])
            if name == "program.c":                                  # only of use once, so it isn't kept
                kept = Path(t, "unit.o").read_bytes()
                return kept
            at.mkdir(exist_ok=True)
            half = at / ("half%d-%d" % (os.getpid(), threading.get_ident()))
            shutil.copy(Path(t, "unit.o"), half)
            half.replace(at / "unit.o")
    return at / "unit.o"


def image(made, at, more=(), link=()):
    at.mkdir(parents=True)
    parts = []
    for n in sorted(made):
        if n.endswith(".c"):
            o = object_of(made, n, tuple(more))
            if isinstance(o, bytes):
                (at / "program.o").write_bytes(o); o = at / "program.o"
            parts.append(str(o))
    p = subprocess.run(["gcc", *more, *parts, *link, "-o", str(at / "image")], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("link: " + p.stderr[:600])
    return at / "image"


def wire(data, observer):
    return a1_emit.prepare(data, observer)[1]


def run(program, offer, timeout=60, **env):
    r1, w1 = os.pipe(); r2, w2 = os.pipe()
    env = dict(PATH="/usr/bin", LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32, **env)
    try:
        p = subprocess.run([str(program)], input=offer, capture_output=True, env=env, pass_fds=(w1, w2), timeout=timeout)
        code, out, err = p.returncode, p.stdout, p.stderr.decode(errors="replace")
    except subprocess.TimeoutExpired:
        code, out, err = "timeout", b"", ""
    os.close(w1); os.close(w2)
    live = os.read(r2, 65536); os.close(r1); os.close(r2)
    try:
        live = json.loads(live)
    except ValueError:
        live = {}
    return code, out, err, live


def clean(live):
    """Every block given back, every owner too, and nothing was held when the run closed."""
    return live.get("evidence") == "ok" and live["blocks_allocated"] == live["blocks_freed"] and live["owners_acquired"] == live["owners_released"] and not live["held_before_close"]


def reference(data, observer, timeout=60):
    d = json.loads(data)
    p = subprocess.run([str(EVAL), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode(errors="replace")


def frames(out):
    return b'"cause":"stack guard"' in out.rstrip(b"\n").rsplit(b"\n", 1)[-1]


def verdict(ref, got):
    if got[0] == 0 and not clean(got[3]):
        return "LEAK"
    if got[0] == ref[0] == 0 and got[1] == ref[1] and not got[2]:
        return "equal"
    if got[0] in (0, 3) and frames(got[1]):
        return "64 frames"
    if ref[0] == 0 and got[0] == 3 and got[1] and ref[1].startswith(got[1]) and got[2].endswith((" bytes\n",)):
        return "limit: " + got[2].strip()                            # an end that says it is incomplete, after a true beginning
    if ref[0] == 2 and got[0] == 2 and not got[1]:
        return "refused"
    return "DIFFERENT"


def first_difference(a, b):
    x, y = a.split(b"\n"), b.split(b"\n")
    n = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
    p, q = (x[n:] or [b""])[0], (y[n:] or [b""])[0]
    k = next((i for i, (c, d) in enumerate(zip(p, q)) if c != d), min(len(p), len(q)))
    return dict(line=n, byte=k, evaluator=p[max(0, k - 80):k + 80].decode(errors="replace"), compiled=q[max(0, k - 80):k + 80].decode(errors="replace"))

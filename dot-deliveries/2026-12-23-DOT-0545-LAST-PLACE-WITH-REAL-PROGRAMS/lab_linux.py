"""lab.py: build programs of one tree with a chosen gcc, run them beside the evaluator, and put their machine code through the check of the image.
Environment: TREE (a tree with compiler/m2), EVAL (the evaluator that linux-quickstart.py builds), WORK (a folder outside the repository),
WINGCC (a GCC for Windows targets; asm() needs it). It makes no claim about the pinned compiler."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
TREE, WORK = Path(os.environ["TREE"]).resolve(), Path(os.environ["WORK"]).resolve()
M2 = TREE / "compiler/m2"
sys.path[:0] = [str(M2 / "machine")]
import a1_bundle, a1_emit  # Linux-only capture: separately scoped gate unavailable                                                  # noqa: E402
BOTH = ("ordinary", "linked-exact")
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]
LINUX = ["-isystem", str(M2 / "editions/E3/tests/linux")]


def data_of(doc):
    return doc if isinstance(doc, bytes) else a1_emit.encode(doc)


def texts(data, mode="production"):
    return a1_bundle.bundle(data, mode, None, 160 if mode == "development" else 0)[0]


def compiled(made, name, more):
    h = hashlib.sha256(repr(more).encode())
    for n in sorted(made):
        if n.endswith(".h") or n == name:
            h.update(n.encode() + made[n])
    at = WORK / "obj" / (h.hexdigest()[:32] + ".o")
    if name != "program.c" and at.exists():
        return at
    at.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        for n, b in made.items():
            if n == name or n.endswith(".h"):
                Path(t, n).write_bytes(b)
        p = subprocess.run(["gcc", *FLAGS, *LINUX, *more, "-c", name, "-o", "u.o"], cwd=t, capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError("gcc: " + p.stderr[:500])
        half = at.with_name("%s.%d" % (at.name, os.getpid()))
        shutil.copy(Path(t, "u.o"), half); half.replace(at)
    return at


def image(made, at, more=(), link=()):
    """Compile and link. The object of program.c is thrown away."""
    parts = [compiled(made, n, tuple(more)) for n in sorted(made) if n.endswith(".c")]
    at.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(["gcc", *more, *map(str, parts), *link, "-o", str(at)], capture_output=True, text=True)
    compiled_program = compiled_path(made, tuple(more)); compiled_program.unlink(missing_ok=True)
    if p.returncode:
        raise RuntimeError("link: " + p.stderr[:500])
    return at


def compiled_path(made, more):
    h = hashlib.sha256(repr(more).encode())
    for n in sorted(made):
        if n.endswith(".h") or n == "program.c":
            h.update(n.encode() + made[n])
    return WORK / "obj" / (h.hexdigest()[:32] + ".o")


def run(program, data, observer, seconds=60, **env):
    """Exit, stdout, stderr and what the image says of its own memory."""
    offer = a1_emit.prepare(data, observer)[1]
    r1, w1 = os.pipe(); r2, w2 = os.pipe()
    p = subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(w1, w2),
                         env=dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32, **env))
    os.close(w1); os.close(w2)
    try:
        out, err = p.communicate(offer, timeout=seconds)
    except subprocess.TimeoutExpired:
        p.kill(); p.communicate(); out, err = b"", b"timeout"
    live = os.read(r2, 1 << 16); os.close(r1); os.close(r2)
    try:
        live = json.loads(live)
    except ValueError:
        live = None
    return p.returncode, out, err.decode(errors="replace"), live


def evaluated(data, observer, seconds=60):
    d = json.loads(data)
    p = subprocess.run([os.environ["EVAL"], d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=seconds)
    return p.returncode, p.stdout, p.stderr.decode(errors="replace")


def balanced(live):
    return bool(live) and live["evidence"] == "ok" and live["blocks_allocated"] == live["blocks_freed"] and live["owners_acquired"] == live["owners_released"] and live["held_before_close"] == 0


def judge(want, got):
    if want[0] == 0:
        if got[0] == 0 and got[1] == want[1]:
            return "equal" if balanced(got[3]) and not got[2] else "equal, but not balanced"
        if b'"cause":"stack guard"' in got[1][-3000:]:
            return "stack guard"
        if got[0] == 3 and got[2] and want[1].startswith(got[1]):
            return "limit: " + got[2].strip()[-60:]
    elif got[0] == want[0] == 2 and not got[1]:
        return "refused by both"
    return "DIFFERENT"


def asm(made, gcc=None):
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        for n, b in made.items():
            if n == "program.c" or n.endswith(".h"):
                Path(t, n).write_bytes(b)
        p = subprocess.run([gcc or os.environ["WINGCC"], *FLAGS, "-S", "program.c", "-o", "-"], cwd=t, capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(p.stderr[:500])
        return p.stdout


def checked(data, made=None, gcc=None):
    """The check of the image, on the assembly text: {function: what it says}. An empty answer means that every function is taken."""
    text, said = asm(made or texts(data), gcc), {}
    for f, planned in a1_bundle.call_sites(data).items():
        lines = [x.strip() for x in text.split("\n" + f + ":\n", 1)[1].splitlines()]
        try:
            CI.checked_sites(f, CI.Body(lines[:lines.index(".seh_endproc")], dict(symbol=f)), planned)
        except CI.GateError as e:
            said[f] = e.record["check"] + " " + str(e.record.get("actual", ""))
    return said


def start(definitions, entry, value, profile="a4-pair", pool=None, declarations=(), grant=None, selection=None, name="s", schedule="no-external-interruption"):
    pool = dict(dict(zero=0, one=1, e=["tuple", []], none=["case", "option", 2, 0, "e"]), **(pool or {}))
    at = next((k for k, v in pool.items() if v == value), None)
    if at is None:
        at, pool["in"] = "in", value
    return dict(admissions={"h": at}, batch="LP", builtin_pool=["e", "none"], context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                export="b", program="P" + name, schedule=schedule, scope="serial-root"), declarations=[list(x) for x in declarations], grant=grant or dict(W=10**12, C=10**12), offered=["h"], pool=pool,
                program=dict(definitions=definitions, entry=entry), selection=selection or [entry, "entry", 1], start=name)

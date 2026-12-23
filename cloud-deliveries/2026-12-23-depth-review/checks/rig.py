"""The reviewer's own bench. TREE: a copy of the repository. WORK: a scratch folder. EVALUATOR: made by reference/ocaml/linux-quickstart.py.
Builds an image as a1_bundle prints it, with this machine's gcc (or mingw), and runs it. The Windows names come from the repository's own
stand-ins (compiler/m2/editions/E3/tests/linux). Nothing here is from the author's folder."""
import hashlib, json, os, re, struct, subprocess, sys, tempfile, threading
from pathlib import Path
sys.dont_write_bytecode = True
TREE, WORK = Path(os.environ["TREE"]).resolve(), Path(os.environ["WORK"]).resolve()
EVALUATOR = os.environ.get("EVALUATOR", "")
M2 = TREE / "compiler/m2"
sys.path[:0] = [str(M2 / "machine")]
import a1_bundle as AB, a1_emit as AE, calls as CA  # noqa: E402
PATCHED = hasattr(AB, "deepest")
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]
STAND = ["-isystem", str(M2 / "editions/E3/tests/linux")]
GCC, WIN = ["gcc", *FLAGS, *STAND], ["x86_64-w64-mingw32-gcc", *FLAGS]
OURS = re.compile(r"root|definition_\d+|fill")
OBSERVERS, MODES = ("ordinary", "linked-exact"), ("production", "development")


def do(argv, cwd=None):
    p = subprocess.run([str(a) for a in argv], cwd=cwd, capture_output=True)
    if p.returncode:
        raise SystemExit("%s\n%s" % (argv[-1], p.stderr.decode(errors="replace")[-2500:]))


def raw(d):
    return d if type(d) is bytes else AE.written(d)


def units(data, mode="production", depth=None, fill=None):
    """The seven units. `depth`: any limit, also for a tree without the patch, where the constant is replaced."""
    fill = (160 if mode == "development" else 0) if fill is None else fill
    if depth is None:
        return AB.bundle(data, mode, None, fill)
    if PATCHED:
        return AB.bundle(data, mode, None, fill, None, depth)
    before = AB.DEPTH
    AB.DEPTH = CA.DEPTH = depth
    try:
        return AB.bundle(data, mode, None, fill)
    finally:
        AB.DEPTH = CA.DEPTH = before


def frames(u, tool=GCC, unit="program.c", every=False):
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        for n, b in u.items():
            (Path(t) / n).write_bytes(b)
        do([*tool, "-I", t, "-fstack-usage", "-c", unit, "-o", "x.o"], cwd=t)
        rows = [r.split("\t") for r in (Path(t) / "x.su").read_text().splitlines()]
    out = {}
    for where, size, kind in rows:
        name = where.rsplit(":", 1)[1]
        assert kind == "static", (name, kind)
        if every or OURS.fullmatch(name):
            out[name] = int(size)
    return out


def whole(data, mode="production", tool=GCC):
    """The repository's two steps: size, then finish. Returns the units and the manifest."""
    f = frames(units(data, mode)[0], tool)
    f.pop("fill", None)
    under = frames(units(data, mode, fill=max(f.values()))[0], tool)["fill"] if mode == "development" else 0
    made, meta = AB.finish(data, mode, None, f, under)
    again = frames(made, tool)
    again.pop("fill", None)
    assert again == f, "the final image has other frames"
    return made, meta


def edited(u, edits):
    u = dict(u)
    for name, old, new in edits:
        n = u[name].count(old.encode())
        assert n == 1, (name, old[:70], n)
        u[name] = u[name].replace(old.encode(), new.encode())
    return u


def link(u, tool=GCC, extra=()):
    """The image. Units of equal text share one object. A unit that only has the #define of the depth or the fill shares it for all of them."""
    made = []
    heads = b"".join(u[h] for h in sorted(u) if h.endswith(".h"))
    for n in sorted(u):
        if not n.endswith(".c"):
            continue
        text = u[n]
        if n != "program.c":
            text = re.sub(rb"#define A1_FILL \d+\n", b"", text)
        if text.count(b"A1_DEPTH") == 1:
            text = re.sub(rb"#define A1_DEPTH \d+\n", b"", text)
        key = hashlib.sha256(repr((tool, extra)).encode() + heads + n.encode() + text).hexdigest()[:24]
        at = WORK / "o" / (key + ".o")
        if not at.exists():
            at.parent.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=WORK) as t:
                for h in u:
                    if h.endswith(".h"):
                        (Path(t) / h).write_bytes(u[h])
                (Path(t) / n).write_bytes(text)
                do([*tool, "-I", t, "-c", n, "-o", "x.o"], cwd=t)
                os.replace(Path(t) / "x.o", at)
        made.append(at)
        if n == "program.c":
            mine = at
    fd, name = tempfile.mkstemp(dir=WORK, suffix=".exe")
    os.close(fd)
    do([tool[0], *made, *extra, "-o", name])
    mine.unlink()
    return Path(name)


def run(exe, data, observer="ordinary", timeout=60, stack=None):
    """(exit, stdout, stderr, live record)."""
    offer = AE.prepare(data, observer)[1]
    r, w = os.pipe(); lr, lw = os.pipe()
    env = dict(LOOM_M1_READY=str(w), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="c" * 32)

    def limit():
        import resource
        resource.setrlimit(resource.RLIMIT_STACK, (stack, stack))
    with tempfile.TemporaryFile(dir=WORK) as o:
        p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=o, stderr=subprocess.PIPE, env=env, pass_fds=(w, lw), preexec_fn=limit if stack else None)
        os.close(w); os.close(lw)
        try:
            _, err = p.communicate(offer, timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill(); p.communicate(); err = b"TIMEOUT"
        live = os.read(lr, 8192); os.close(r); os.close(lr)
        o.seek(0)
        return p.returncode, o.read(), err.decode(errors="replace"), json.loads(live) if live.endswith(b"}\n") else {}


def account(live):
    """Nothing held before the teardown, by count and by walk; everything back after it."""
    return bool(live) and live["evidence"] == "ok" and live["held_before_close"] == live["held_by_walk"] == live["backstop_releases"] == 0 \
        and live["owners_acquired"] == live["owners_released"] and live["blocks_allocated"] == live["blocks_freed"] \
        and live["final_acquired"] == live["final_released"] and live["stdout_transport"] == "ok"


def reference(data, observer="ordinary", timeout=60):
    d = json.loads(data)
    p = subprocess.run([EVALUATOR, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode(errors="replace")


def reserve(exe):
    b = Path(exe).read_bytes(); pe = struct.unpack_from("<I", b, 60)[0]
    return struct.unpack_from("<Q", b, pe + 24 + 72)[0]

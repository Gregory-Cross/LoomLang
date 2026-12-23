"""Build compiled programs of a start on Linux as the repository does (-O0), run them, and run the evaluator on the same start.

After rig.py of claude/cloud-2026-12-23-seven-in-compiled-programs. The C text is what a1_bundle.py prints. Only gcc and the stand-ins of shim/ are ours.
LOOM_TREE: a copy of the repository whose compiler prints the program. LOOM_WORK: a scratch folder. LOOM_EVALUATOR: from build_evaluator.py.
LOOM_DOT: a folder with the deliveries 0435, 0408 .. of the contributor's branches, each under its number (data)."""
import hashlib, json, os, re, resource, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TREE = Path(os.environ["LOOM_TREE"]).resolve()
WORK = Path(os.environ["LOOM_WORK"]).resolve()
EVALUATOR = os.environ.get("LOOM_EVALUATOR", "")
DOT = Path(os.environ.get("LOOM_DOT", "."))
M2 = TREE / "compiler/m2"
sys.path[:0] = [str(M2 / "machine")]
import a1_bundle, a1_emit  # noqa: E402
sys.setrecursionlimit(100000)
LEVEL = os.environ.get("LOOM_O", "-O0")
CC = ["gcc", "-std=c11", LEVEL, "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]
WIN = ["x86_64-w64-mingw32-gcc", *CC[1:]]
MODES, OBSERVERS = ("production", "development"), ("ordinary", "linked-exact")
GENERATED = re.compile(r"root|definition_\d+|fill")


def raw(d):
    return a1_emit.written(d)


def cc(argv, cwd=None):
    p = subprocess.run([str(a) for a in argv], capture_output=True, cwd=cwd)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace")[:3000])


def sizes(units, tool=CC):
    """The bytes of each generated frame (gcc's -fstack-usage: saved registers and the return address are in it)."""
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        for n, b in units.items():
            (Path(t) / n).write_bytes(b)
        cc([*tool, "-I", t, "-fstack-usage", "-S", "program.c", "-o", "program.s"], cwd=t)
        rows = [line.split("\t") for line in (Path(t) / "program.su").read_text().splitlines()]
    got = {}
    for where, size, kind in rows:
        name = where.rsplit(":", 1)[1]
        if GENERATED.fullmatch(name):
            if kind != "static":
                raise RuntimeError(f"{name} is {kind}")
            got[name] = int(size)
    return got


def once(folder, make):
    if not folder.exists():
        tmp = folder.with_name(folder.name + ".%d" % os.getpid())
        tmp.mkdir(parents=True, exist_ok=True)
        make(tmp)
        try:
            tmp.rename(folder)
        except OSError:
            subprocess.run(["rm", "-rf", tmp])
    return folder


def edited(units, edits):
    for name, old, new in edits:
        if units[name].count(old.encode()) != 1:
            raise RuntimeError(f"the edit of {name} fits {units[name].count(old.encode())} times")
        units[name] = units[name].replace(old.encode(), new.encode())
    return units


def image(data, mode="production", edits=(), full=False, defines=(), level=None, depth=None):
    """The image of a start. ValueError: the compiler refuses it. `full`: the two steps of the repository, sizing and finish, and also its manifest.
    `depth`: another limit of open frames than the one of a sizing bundle."""
    flags = [*CC, *defines]
    if level:
        flags[flags.index(LEVEL)] = level
    meta = None
    if full:
        first, _ = a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0)
        frames = sizes(edited(first, edits))
        fill = frames.pop("fill", 0)
        for _ in range(8 if mode == "development" else 1):  # the fill's own frame is rounded up
            probe, _ = a1_bundle.bundle(data, mode, None, max(frames.values()) if mode == "development" else 0)
            now = sizes(edited(probe, edits)); new = now.pop("fill", 0)
            if (now, new) == (frames, fill):
                break
            frames, fill = now, new
        units, meta = a1_bundle.finish(data, mode, None, frames, fill if mode == "development" else 0)
    else:
        units, _ = a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0, **(dict(depth=depth) if depth else {}))
    units = edited(units, edits)
    shared = {n: re.sub(rb"#define A1_FILL \d+\n", b"#define A1_FILL 0\n", b) for n, b in units.items() if n != "program.c"}  # program.c alone reads it
    headers = [(n, b) for n, b in sorted(shared.items()) if n.endswith(".h")]
    bases = []
    for n in [n for n in sorted(shared) if n.endswith(".c")] + ["shim.c"]:
        text = shared.get(n) or (HERE / "shim/shim.c").read_bytes()
        if text.count(b"A1_DEPTH") == 1:  # only its own #define: this unit doesn't read it, so all limits share the object
            text = re.sub(rb"#define A1_DEPTH \d+\n", b"", text)

        def compiled_unit(at, n=n, text=text):
            for h, b in headers:
                (at / h).write_bytes(b)
            (at / n).write_bytes(text)
            cc([*flags, "-I", at, "-I", HERE / "shim", "-c", at / n, "-o", at / (n[:-2] + ".o")])
        bases.append(once(WORK / "objects" / hashlib.sha256(repr((flags, headers, n, text)).encode()).hexdigest()[:20], compiled_unit) / (n[:-2] + ".o"))
    base, key = bases[0].parent, repr(bases)

    def link(at):
        (at / "program.c").write_bytes(units["program.c"])
        cc([*flags, "-I", base, "-I", HERE / "shim", at / "program.c", *bases, "-lpthread", "-o", at / "image"])
        (at / "program.c").unlink()
    program = once(WORK / "images" / hashlib.sha256(units["program.c"] + key.encode()).hexdigest()[:20], link) / "image"
    return (program, meta) if full else program


def run(program, offer, timeout=120, stack=None):
    """dict(exit, out, err, live, seconds, rss). `out` is a file name whose bytes are read back whole."""
    rr, rw = os.pipe(); lr, lw = os.pipe()
    env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)

    def limits():
        if stack:
            resource.setrlimit(resource.RLIMIT_STACK, (stack, stack))
    with tempfile.TemporaryFile(dir=WORK) as i, tempfile.TemporaryFile(dir=WORK) as o, tempfile.TemporaryFile(dir=WORK) as e:
        i.write(offer); i.seek(0)
        at = time.perf_counter()
        p = subprocess.Popen([str(program)], stdin=i, stdout=o, stderr=e, env=env, pass_fds=(rw, lw), preexec_fn=limits if stack else None)
        os.close(rw); os.close(lw)
        import threading
        timer = threading.Timer(timeout, p.kill); timer.start()
        _, status, use = os.wait4(p.pid, 0)
        timer.cancel(); p.returncode = os.waitstatus_to_exitcode(status)
        seconds = time.perf_counter() - at
        live = os.read(lr, 8192); os.close(rr); os.close(lr)
        o.seek(0); e.seek(0)
        return dict(exit=p.returncode, out=o.read(), err=e.read(), live=json.loads(live) if live.endswith(b"}\n") else None, seconds=seconds, cpu=use.ru_utime + use.ru_stime, rss=use.ru_maxrss)


def compiled(d, observer="ordinary", mode="production", **more):
    data = d if type(d) is bytes else raw(d)
    keys = {k: more.pop(k) for k in ("timeout", "stack") if k in more}
    return run(image(data, mode, **more), a1_emit.prepare(data, observer)[1], **keys)


def reference(d, observer="ordinary", timeout=300):
    data = d if type(d) is bytes else raw(d)
    d = json.loads(data)
    key = d.get("fixture_key") or d["batch"] + "/" + d["start"]
    if "reading" in d:
        key += "/" + d["reading"]
    at = time.perf_counter()
    with tempfile.TemporaryFile(dir=WORK) as o:
        p = subprocess.run([EVALUATOR, key, observer, "program-stdin", str(len(data))], input=data, stdout=o, stderr=subprocess.PIPE, timeout=timeout)
        o.seek(0)
        return dict(exit=p.returncode, out=o.read(), err=p.stderr, seconds=time.perf_counter() - at)


def closed(live):
    """The run's own account. Before the teardown nothing is held, by count and by walk, so the teardown gives nothing back for the program. After it
    every block and every owner is gone, and each line was sent."""
    return bool(live) and live["evidence"] == "ok" and live["held_before_close"] == live["held_by_walk"] == live["backstop_releases"] == 0 and \
        live["blocks_allocated"] == live["blocks_freed"] and live["final_acquired"] == live["final_released"] and live["stdout_transport"] == "ok"


def ending(out):
    """The member `stop` or `result` of the projection."""
    last = json.loads(out.splitlines()[-1]) if out.endswith(b"}\n") else {}
    p = last.get("projection") or (json.loads(out.splitlines()[-2]).get("projection") if out.count(b"\n") > 1 else None) or {}
    return p.get("stop") or {k: v for k, v in p.items() if k not in ("later_readable_state", "public_actions", "available")}

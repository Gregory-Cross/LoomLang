"""Compile a given C text of a program on Linux, run it, and compare its record with the reference evaluator's.

LOOM_REPO: a copy of the repository (nothing is written there). LOOM_WORK: a scratch folder. LOOM_EVALUATOR: made by build_evaluator.py.
Only the compiler (the system's gcc) and shim/ (stand-ins for <windows.h> and <io.h>) differ from the repository's recipe. The unit's prefix of
#defines and all other units are those of a1_bundle.py. shim/, build_evaluator.py and random_starts.py are copies from
claude/cloud-2026-12-23-seven-in-compiled-programs, unchanged."""
import hashlib, json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO, WORK = Path(os.environ["LOOM_REPO"]), Path(os.environ["LOOM_WORK"])
EVALUATOR = os.environ["LOOM_EVALUATOR"]
sys.path.insert(0, str(REPO / "compiler/m2/machine"))
import a1_bundle, a1_emit  # noqa: E402
CC = ["gcc", "-std=c11", "-O1", "-fno-inline", "-fno-lto", "-Wall", "-Wextra"]
OBSERVERS = ("ordinary", "linked-exact")


def raw(d):
    return a1_emit.written(d)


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


def text(data, mode="production"):
    """The writer's own text, without the prefix."""
    return a1_emit.emit(data, mode)[0]


def units(data, mode="production"):
    u, _ = a1_bundle.bundle(data, mode, None, int(mode == "development"))
    prefix = u["program.c"][:u["program.c"].index(b'#include "a1.h"')]
    return prefix, {n: b.replace(b"#define A1_FILL 1\n", b"#define A1_FILL 0\n") for n, b in u.items() if n != "program.c"}


def build(data, c, mode="production"):
    """(path of the image or None, the compiler's words). `c` is the text to compile in place of the writer's."""
    prefix, shared = units(data, mode)
    key = hashlib.sha256(repr((CC, sorted(shared.items()))).encode()).hexdigest()[:16]

    def objects(at):
        for n, b in shared.items():
            (at / n).write_bytes(b)
        for unit in [at / n for n in shared if n.endswith(".c")] + [HERE / "shim/shim.c"]:
            subprocess.run([*CC, "-I", at, "-I", HERE / "shim", "-c", unit, "-o", at / (unit.stem + ".o")], check=True)
    base = once(WORK / "objects" / key, objects)

    def link(at):
        (at / "program.c").write_bytes(prefix + c)
        p = subprocess.run([*CC, "-I", base, "-I", HERE / "shim", at / "program.c", *sorted(base.glob("*.o")), "-o", at / "image"], capture_output=True, text=True)
        (at / "words").write_text(p.stderr)
    at = once(WORK / "images" / hashlib.sha256(prefix + c + key.encode()).hexdigest()[:24], link)
    return (at / "image" if (at / "image").exists() else None), (at / "words").read_text()


def run(image, offer, timeout=20):
    """(exit, stdout, stderr, live record or None)"""
    rr, rw = os.pipe(); lr, lw = os.pipe()
    try:
        env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)
        try:
            p = subprocess.run([str(image)], input=offer, capture_output=True, env=env, pass_fds=(rw, lw), timeout=timeout)
        except subprocess.TimeoutExpired:
            return "timeout", b"", b"", None
        os.close(rw); os.close(lw); rw = lw = None
        live = os.read(lr, 8192)
    finally:
        for fd in (rr, rw, lr, lw):
            if fd is not None:
                os.close(fd)
    return p.returncode, p.stdout, p.stderr, json.loads(live) if live.endswith(b"}\n") else None


def reference(data, observer, timeout=20):
    d = json.loads(data)
    try:
        p = subprocess.run([EVALUATOR, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "timeout", b"", b""
    return p.returncode, p.stdout, p.stderr


def verdict(ref, got):
    """`equal`, or one word for the difference. The order matters: a difference of the record comes before one of the count."""
    c, o, e, live = got
    if "timeout" in (ref[0], c):
        return "timeout"
    if ref[0] == 2:
        return "equal" if c == 2 and not o else "refusal"
    if (c, o) != ref[:2]:
        if c == 0 and b'"stop":{"cause":"stack guard"}' in o[-1500:]:
            return "64 frames"   # CONFORMANCE.md: incomplete, no disagreement
        if c == ref[0]:
            return "record is a prefix" if ref[1].startswith(o) else "record"
        return "fault" + (" after a wrong record" if not ref[1].startswith(o) else "")
    if live is None or live["evidence"] != "ok" or live["blocks_allocated"] != live["blocks_freed"] or live["final_acquired"] != live["final_released"]:
        return "count"
    if live["held_before_close"] or live["backstop_releases"]:
        return "held"   # values were still held when the run ended, and the close gave them back
    return "equal"


def judge(data, c, observers=OBSERVERS, mode="production"):
    """{observer: verdict} of the text `c` for this start, or {"compiler": words}."""
    image, words = build(data, c, mode)
    if image is None:
        return {"compiler": words[:300]}
    return {o: verdict(reference(data, o), run(image, a1_emit.prepare(data, o)[1])) for o in observers}


def pool(jobs=3):
    return ProcessPoolExecutor(jobs)

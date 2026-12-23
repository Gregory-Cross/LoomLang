"""Builds and runs compiled programs of edition 3 on Linux. The repository's emitter, bundle and C text are used as they are. Only the compiler
(gcc of this machine instead of the pinned Windows gcc), two header stand-ins (include/) and the way of starting a child are replaced.
python3 -B linux_images.py REPO e3_stops.py NEW_FOLDER     runs one of the repository's own checks in compiler/m2/development with these replacements"""
import json, os, runpy, secrets, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def child(program, wire, whole=False):
    r1, w1 = os.pipe(); r2, w2 = os.pipe()  # ready, live
    env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
    with subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w1, w2)) as p:
        os.close(w1); os.close(w2)
        with os.fdopen(r1, "rb") as f: assert f.read(2) == b"R"
        try: out, err = p.communicate(wire, timeout=60)
        except BaseException: p.kill(); raise
        with os.fdopen(r2, "rb") as f: live = f.read()
    return p.returncode, out.decode("utf-8"), err.decode("utf-8"), json.loads(live or b"{}")
def load(repo):
    m2 = Path(repo) / "compiler/m2"
    sys.path[:0] = [str(m2 / "development"), str(m2 / "machine"), str(m2)]
    import a1_offer
    a1_offer.pinned = lambda: True
    a1_offer.TOOLS = ((Path(shutil.which("gcc")), None),)
    a1_offer.FLAGS = (*a1_offer.FLAGS, "-isystem", str(HERE / "include"))
    a1_offer.child = child
    return a1_offer
if __name__ == "__main__":
    load(sys.argv[1])
    sys.argv = sys.argv[2:]
    runpy.run_path(str(Path(sys.modules["a1_offer"].__file__).parent / sys.argv[0]), run_name="__main__")

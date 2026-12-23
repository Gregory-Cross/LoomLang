"""Runs a development test of the tree with this machine's gcc in place of the pinned one, as the runner of the edition's tests does.
python3 kept.py a1_deep.py NEW_FOLDER [..]     with TREE"""
import json, os, runpy, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
M2 = Path(os.environ["TREE"]).resolve() / "compiler/m2"
sys.path[:0] = [str(M2 / "development"), str(M2 / "machine"), str(M2)]
import a1_offer  # noqa: E402
a1_offer.pinned = lambda: True
a1_offer.TOOLS = ((Path(shutil.which("gcc")), None),)
a1_offer.FLAGS = (*a1_offer.FLAGS, "-isystem", str(M2 / "editions/E3/tests/linux"))


def child(program, wire):
    """a1_offer.child without the Windows handles."""
    r, w = os.pipe(); lr, lw = os.pipe()
    env = dict(LOOM_M1_READY=str(w), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="c" * 32)
    p = subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w, lw))
    os.close(w); os.close(lw)
    try:
        out, err = p.communicate(wire, timeout=60)
    except subprocess.TimeoutExpired:
        p.kill(); out, err = p.communicate()
    live = os.read(lr, 8192); os.close(r); os.close(lr)
    return p.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace"), json.loads(live or b"{}")


a1_offer.child = child
sys.argv = sys.argv[1:]
runpy.run_path(str(M2 / "development" / sys.argv[0]), run_name="__main__")

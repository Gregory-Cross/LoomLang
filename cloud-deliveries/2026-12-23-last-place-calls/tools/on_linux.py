"""on_linux.py TEST.py ARG..  : runs a repository test on Linux. As editions/E3/tests/run.py (class Compiled) does it: this machine's gcc,
the two header stand-ins of E3/tests/linux, and a POSIX start of the child. A trial build, no claim about the pinned compiler. Writes nothing in the tree."""
import json, os, runpy, secrets, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
test = Path(sys.argv[1]).resolve()
m2 = test.parents[1]
sys.path[:0] = [str(m2 / "development"), str(m2 / "machine"), str(m2)]
import types
sys.modules["launcher"] = types.SimpleNamespace(LIMIT=8_000_000)    # the real one needs Windows; a test takes only this number
import c_forms
c_forms.pinned = lambda: True
c_forms.TOOLS = ((Path(shutil.which("gcc")), None),)
c_forms.FLAGS = (*c_forms.FLAGS, "-isystem", str(m2 / "editions/E3/tests/linux"))
import a1_offer
a1_offer.pinned = lambda: True
a1_offer.TOOLS = ((Path(shutil.which("gcc")), None),)
a1_offer.FLAGS = (*a1_offer.FLAGS, "-isystem", str(m2 / "editions/E3/tests/linux"))


def child(program, wire):
    ready, w1 = os.pipe()
    live, w2 = os.pipe()
    env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
    with subprocess.Popen([str(program)], cwd=Path(program).parent, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          env=env, pass_fds=(w1, w2)) as p:
        os.close(w1); os.close(w2)
        try:
            out, err = p.communicate(wire, timeout=60)
        finally:
            if p.poll() is None:
                p.kill(); p.wait()
    with os.fdopen(ready, "rb") as r:
        assert r.read(2) == b"R", "ready"
    with os.fdopen(live, "rb") as r:
        record = r.read()
    return p.returncode, out.decode("utf-8"), err.decode("utf-8").replace("\r\n", "\n"), json.loads(record or b"{}")


a1_offer.child = child
subprocess.CREATE_NO_WINDOW = 0                                     # creationflags=0 is what Linux takes
if __name__ == "__main__":
    sys.argv = [str(test), *sys.argv[2:]]
    if test.stem == "a1_offer":
        sys.exit(a1_offer.main())
    runpy.run_path(str(test), run_name="__main__")

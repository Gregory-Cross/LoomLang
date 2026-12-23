"""python3 on_linux.py TEST.py NEW_FOLDER [options of that test]
Runs a development test that uses a1_offer.workshop (a1_rules.py, a1_analysis.py, standing/a1_compared.py ...) on Linux, unchanged. Three things of a1_offer
are replaced from outside: the pinned compiler becomes a small script around gcc that adds the stand-ins of ../shim, the flags are ordinary, and a run
of a child uses the pipes of rig.py."""
import os, re, runpy, stat, subprocess, sys, types
from pathlib import Path
import rig

development = rig.M2 / "development"
sys.path[:0] = [str(development), str(rig.M2 / "machine"), str(rig.M2)]
launcher = types.ModuleType("launcher")  # it needs Windows. The tests that can run here take one number from it
launcher.LIMIT = eval(re.search(r"^LIMIT *= *([0-9_*<]+)", (rig.M2 / "machine/launcher.py").read_text(encoding="utf-8"), re.M)[1])
sys.modules["launcher"] = launcher
sys.path.append(str(rig.M2.parent / "m1/machine"))
import a1_offer
import c_forms

cc = rig.WORK / ("gcc-with-stand-ins-%d" % os.getpid())  # its own, since another run may be starting the same file
subprocess.CREATE_NO_WINDOW = 0
shim = rig.WORK / "shim.o"
rig.cc([*rig.CC, "-I", rig.SHIM, "-c", rig.SHIM / "shim.c", "-o", shim])
cc.write_text(f'#!/bin/sh\ncase " $* " in *" -c "*) exec gcc -I {rig.SHIM} "$@";; *) exec gcc "$@" {shim};; esac\n')
cc.chmod(cc.stat().st_mode | stat.S_IXUSR)


def child(program, wire):
    code, out, err, live = rig.run(program, wire)
    return code, out.decode("utf-8"), err.decode("utf-8"), live or {}


a1_offer.pinned = lambda: True
a1_offer.TOOLS = [(cc, None), *a1_offer.TOOLS[1:]]
a1_offer.FLAGS = c_forms.FLAGS = rig.CC[1:]
c_forms.TOOLS = a1_offer.TOOLS
a1_offer.child = child
test = Path(sys.argv[1]).resolve()
sys.argv = [str(test), *sys.argv[2:]]
runpy.run_path(str(test), run_name="__main__")

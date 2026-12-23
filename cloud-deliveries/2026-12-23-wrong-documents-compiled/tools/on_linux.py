"""python3 on_linux.py TEST.py NEW_FOLDER [options of that test]
Runs a development test that uses a1_offer.workshop (a1_rules.py, a1_analysis.py, standing/a1_compared.py ...) on Linux, unchanged. Three things of a1_offer
are replaced from outside: the pinned compiler becomes a small script around gcc that adds the stand-ins of ../shim, the flags are ordinary, and a run
of a child uses the pipes of rig.py."""
import os, runpy, stat, sys
from pathlib import Path
import rig

development = rig.M2 / "development"
sys.path[:0] = [str(development), str(rig.M2 / "machine"), str(rig.M2)]
import a1_offer

cc = rig.WORK / "gcc-with-stand-ins"
shim = rig.WORK / "shim.o"
rig.cc([*rig.CC, "-I", rig.SHIM, "-c", rig.SHIM / "shim.c", "-o", shim])
cc.write_text(f'#!/bin/sh\ncase " $* " in *" -c "*) exec gcc -I {rig.SHIM} "$@";; *) exec gcc "$@" {shim};; esac\n')
cc.chmod(cc.stat().st_mode | stat.S_IXUSR)


def child(program, wire):
    code, out, err, live = rig.run(program, wire)
    return code, out.decode("utf-8"), err.decode("utf-8"), live or {}


a1_offer.pinned = lambda: True
a1_offer.TOOLS = [(cc, None), *a1_offer.TOOLS[1:]]
a1_offer.FLAGS = rig.CC[1:]
a1_offer.child = child
test = Path(sys.argv[1]).resolve()
sys.argv = [str(test), *sys.argv[2:]]
runpy.run_path(str(test), run_name="__main__")

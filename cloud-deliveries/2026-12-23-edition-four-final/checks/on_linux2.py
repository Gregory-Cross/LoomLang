"""Runs a test of the repository that builds images (a1_offer.workshop) on Linux, unchanged.   python3 -B on_linux.py TEST.py [its arguments]
From outside: gcc with the stand-ins in place of the pinned compiler, ordinary flags, and a child run through the pipes of both.py. LOOM_TREE says whose test."""
import os, re, runpy, stat, subprocess, sys, types
from pathlib import Path
import both
M2 = both.TREE / "compiler/m2"
sys.path[:0] = [str(M2 / "development"), str(M2 / "machine"), str(M2)]
launcher = types.ModuleType("launcher"); launcher.LIMIT = eval(re.search(r"^LIMIT *= *([0-9_*<]+)", (M2 / "machine/launcher.py").read_text(encoding="utf-8"), re.M)[1]); sys.modules["launcher"] = launcher
import a1_offer, c_forms
subprocess.CREATE_NO_WINDOW = 0
work = both.WORK / f"cc-{os.getpid()}"; work.mkdir(parents=True)
both.gcc("-c", both.HERE / "shim/shim.c", "-o", work / "shim.o")
cc = work / "gcc"; cc.write_text(f'#!/bin/sh\ncase " $* " in *" -S "*) exec x86_64-w64-mingw32-gcc "$@";; *" -c "*) exec gcc -I {both.HERE}/shim "$@";; *) exec gcc "$@" {work}/shim.o;; esac\n'); cc.chmod(0o755)


def child(program, wire):
    rr, rw = os.pipe(); lr, lw = os.pipe()
    p = subprocess.run([str(program)], input=wire, capture_output=True, pass_fds=(rw, lw), timeout=100, env={"PATH": "/usr/bin", "LOOM_M1_READY": str(rw), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32})
    os.close(rw); os.close(lw); live = os.read(lr, 8192); os.close(rr); os.close(lr)
    return p.returncode, p.stdout.decode(), p.stderr.decode(), both.json.loads(live) if live.endswith(b"}\n") else {}


a1_offer.pinned = lambda: True
a1_offer.TOOLS = c_forms.TOOLS = [(cc, None), *a1_offer.TOOLS[1:]]
a1_offer.FLAGS = c_forms.FLAGS = ["-std=c11", "-O0", "-fno-inline", "-Wall", "-Wextra", "-Werror"]
a1_offer.child = child
sys.path.insert(0, str(Path(sys.argv[1]).resolve().parent))
sys.argv = sys.argv[1:]
c_forms.pinned = a1_offer.pinned
if sys.argv[0].endswith('a1_offer.py'): (sys.setrecursionlimit(50000), sys.exit(a1_offer.main()))
runpy.run_path(sys.argv[0], run_name="__main__")

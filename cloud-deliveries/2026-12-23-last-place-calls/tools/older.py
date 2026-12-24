"""older.py OLD NEW WORK : the runtime's units for editions 1 and 2, before and after: the same machine code? gcc and mingw, -O0 and -O2, both modes.
For edition 3 mingw compiles them with -Werror; their code changes, and the count says in how many units."""
import json, subprocess, sys, itertools
from pathlib import Path
old, new, work = map(Path, sys.argv[1:4]); work.mkdir()
SHIM = Path(sys.argv[4])
UNITS = "a1_runtime.c", "a1_records.c", "a1_nat.c"
FLAGS = dict(E1=[], E2=["-DLOOM_A2"], E3=["-DLOOM_A2", "-DLOOM_A3"], **(dict(E4=["-DLOOM_A2", "-DLOOM_A3", "-DLOOM_A4"]) if (old / "compiler/m2/runtime/a4_nat.c").exists() else {}))
same, differ, failed = {}, {}, []


def code(tree, unit, cc, level, edition, mode):
    out = work / "x.o"
    system = [] if "mingw" in cc else ["-isystem", str(SHIM)]
    p = subprocess.run([cc, "-std=c11", level, "-fno-inline", "-Wall", "-Wextra", "-Werror", "-DLOOM_A1=1", "-DA1_DEPTH=64", "-DA1_FILL=%d" % (mode * 64), "-DA1_DEVELOPMENT=%d" % mode,
                        *FLAGS[edition], *system, "-I", str(tree / "compiler/m2/runtime"), "-c", str(tree / "compiler/m2/runtime" / unit), "-o", str(out)], capture_output=True, text=True)
    if p.returncode:
        failed.append([str(tree.name), unit, cc, level, edition, p.stderr[:200]]); return None
    text = subprocess.run([cc.replace("gcc", "objdump"), "-dr", "-s", "-j", ".text", "-j", ".rdata", "-j", ".rodata", str(out)], capture_output=True, text=True).stdout
    return text


for edition, unit, cc, level, mode in itertools.product(FLAGS, UNITS, ("gcc", "x86_64-w64-mingw32-gcc"), ("-O0", "-O2"), (0, 1)):
    a, b = (code(t, unit, cc, level, edition, mode) for t in (old, new))
    where = same if a == b and a else differ
    where[edition] = where.get(edition, 0) + 1
print(json.dumps(dict(same=same, differ=differ, failed=failed[:5], failures=len(failed))))
sys.exit(bool(failed or differ.keys() & {"E1", "E2"}))

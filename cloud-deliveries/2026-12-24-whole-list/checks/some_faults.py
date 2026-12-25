#!/usr/bin/env python3
"""Plant the faults of one proof folder whose titles match a pattern, in one go:  python -B some_faults.py FOLDER PATTERN [PART OF]

FOLDER is reference/lean/E3-shelf or E4-shelf of a clone, after a build. The folder's own check.py does everything; this only chooses. Its --faults
WORD takes one word at a time, and checks the whole folder before each."""
import importlib.util, re, sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("check", Path(sys.argv[1]).resolve() / "checks/check.py")
C = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; spec.loader.exec_module(C)
sys.stdout.reconfigure(encoding="utf-8")
some = [f for f in C.FAULTS if re.search(sys.argv[2], f[0])]
part, of = map(int, sys.argv[3:5] or ("0", "1"))
C.FAULTS[:] = some[part::of]
print(len(C.FAULTS), "of", len(some), "chosen", flush=True)
sys.exit(C.faults())

"""part.py E3-SHELF I N : every N-th fault of that folder's own check.py from the I-th on, in the folder's own way; so N processes share them."""
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
s = importlib.util.spec_from_file_location("check", Path(sys.argv[1]).resolve() / "checks/check.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
C.FAULTS = C.FAULTS[int(sys.argv[2])::int(sys.argv[3])]
sys.exit(C.faults())

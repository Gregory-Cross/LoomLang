"""shard.py E3-SHELF I N : the folder's own faults, every N-th from I on, by the folder's own code."""
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("check", Path(sys.argv[1]).resolve() / "checks/check.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
C.FAULTS = C.FAULTS[int(sys.argv[2])::int(sys.argv[3])]; sys.exit(C.faults())

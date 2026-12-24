"""shard.py CHECK.PY I N: the faults number I, I+N, ... of that check, in the check's own way."""
import importlib.util, sys
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
f, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
s = importlib.util.spec_from_file_location("check", f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.FAULTS = m.FAULTS[i::n]; sys.exit(m.faults())

"""pp.py CHECK.py I N    every N-th planted fault from the I-th on, by faults() of the folder's own check, but for its first check of the clean folder, which was run apart. No row is skipped, and the end line must come."""
import importlib.util,sys
sys.dont_write_bytecode=True; sys.stdout.reconfigure(encoding="utf-8")
s=importlib.util.spec_from_file_location("c",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
i,n=int(sys.argv[2]),int(sys.argv[3]); real=m.check; every=len(m.FAULTS)
m.check=lambda place,*a:0 if place==m.HERE else real(place,*a)
m.FAULTS=m.FAULTS[i::n]; print(f"part {i} of {n}: {len(m.FAULTS)} of {every}",flush=True); sys.exit(m.faults())

"""faults.py FOLDER K N OUT : the K-th of N parts of a folder's planted faults, in the check's own words"""
import importlib.util as u, sys
sys.dont_write_bytecode=True; sys.stdout.reconfigure(encoding="utf-8",line_buffering=True)
s=u.spec_from_file_location("check",sys.argv[1]+"/checks/check.py"); m=u.module_from_spec(s); s.loader.exec_module(m)
m.FAULTS=m.FAULTS[int(sys.argv[2])::int(sys.argv[3])]; sys.exit(m.faults(sys.argv[4] if len(sys.argv)>4 else ""))

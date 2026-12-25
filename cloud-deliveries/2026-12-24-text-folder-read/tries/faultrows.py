"""faultrows.py FOLDER LOG I.. : these rows of the folder's own table"""
import sys,time
from pathlib import Path
sys.dont_write_bytecode=True; F=Path(sys.argv[1]); sys.path.insert(0,str(F/"checks")); import faults
for i in map(int,sys.argv[3:]):
    r=faults.FAULTS[i]; t=time.time(); ok,said=faults.fault(r)
    with open(sys.argv[2],"a") as log: print(f"{i} {'noticed' if ok else 'NOT AS DUE'}: {r[0]} | {r[1]} | {time.time()-t:.0f} s\n    {' '.join(said.split())[:200 if ok else 700]}",file=log,flush=True)

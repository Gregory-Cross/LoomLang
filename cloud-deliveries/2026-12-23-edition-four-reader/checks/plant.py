"""plant.py TREE TEST FILE OLD NEW [FILE OLD NEW ..] : each fault alone; does the test notice?"""
import subprocess,sys
from pathlib import Path
T=Path(sys.argv[1]); test=sys.argv[2]; a=sys.argv[3:]
for f,o,n in zip(a[::3],a[1::3],a[2::3]):
    p=T/f; b=p.read_bytes(); assert b.count(o.encode())==1,(f,o,b.count(o.encode()))
    p.write_bytes(b.replace(o.encode(),n.encode()))
    try: q=subprocess.run(test,shell=True,cwd=T,capture_output=True)
    finally: p.write_bytes(b)
    print("noticed" if q.returncode else "UNSEEN ",f.split("/")[-1],"|",o[:80],"->",n[:40])

import os,sys
# Coordinator asked that no new 09/11/12 target begin after existing 14 chain.
if any(x in ('Carried.Planar.Proved','Carried.Walk.Trichotomy','Carried.Poly.Proved') for x in sys.argv[4:]):
 print("NOT RUN: coordinator capacity stop before new proof root",flush=True);sys.exit(75)
from pathlib import Path
w=Path(sys.argv[1]);old=w/'rebuild-more-frozen.py'
os.execv(sys.executable,[sys.executable,'-B',str(old),*sys.argv[1:]])

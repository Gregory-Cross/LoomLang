"""PRICE.md's edgeless family on the reference evaluator: python3 flatnative.py FOLDER TOOLS n seconds"""
from hom import *
import time
n,sec=int(sys.argv[3]),int(sys.argv[4]); x=build(n,(),()); m=prog().run(x); t=time.time(); r=e3.native(doc(x),timeout=sec)
print(n,'model',m[0],m[2:],'native',r[0],r[2:],'result as claimed' if r[1]==e3.show(m[1]) else r[1] and r[1][:80],f'{time.time()-t:.0f}s of {sec}')

"""Replay first frozen checker version using unchanged case generator and prior stored prices."""
import json,sys
from pathlib import Path
from collections import Counter
from panel import cases,oracle
from library_v1 import Meter,compile_defs,decode
from formulas_v1 import price
D=Path(__file__).resolve().parent;sys.setrecursionlimit(12000)
old={(r['cohort'],*r['args']):r['checker_v1'] for r in json.loads((D/'CHECKER-V1.json').read_bytes())}
doc=compile_defs();seen=Counter();events=0
for cohort,op,args in cases():
    m=Meter(doc);res=decode(op,m.run(op,args))
    assert res==oracle(op,args) and (m.W,m.C)==price(op,args)
    if op=='check' and cohort!='bad-claim':assert [m.W,m.C]==old[(cohort,*args)]
    seen[cohort]+=1;events+=m.E
print('v1 replay',dict(seen),'events',events)

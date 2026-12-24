import argparse
from pathlib import Path
from measure import run,pi,P,T
import json
p=argparse.ArgumentParser()
p.add_argument('N',type=int);p.add_argument('evaluator',type=Path);p.add_argument('lock',type=Path)
p.add_argument('--trial',action='store_true');p.add_argument('--grant',nargs=2,type=int,default=[10**15,10**15])
a=p.parse_args()
if a.N<0:p.error('N must be natural')
try:r=run(a.N,'own',None,a.evaluator.resolve(),a.lock.resolve(),a.grant,P if not a.trial else T)
except TimeoutError:p.exit(3,'shared lock timed out before launch\n')
r.pop("expected",None);r.pop("match",None)
print(json.dumps(r,ensure_ascii=False))
raise SystemExit(0 if r['complete'] else 3)

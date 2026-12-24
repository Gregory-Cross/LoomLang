"""Count written sites (not reached events) in the 19 principal shelf programs +12 user programs."""
from pathlib import Path
from collections import Counter
import json,sys,hashlib
tree,prior=map(Path,sys.argv[1:3])
paths=sorted(tree.glob('examples/*/program.json'))+sorted(prior.glob('docs/first/*.json'))
assert len(paths)==31
rows=[]
total=Counter()
for p in paths:
 c=Counter()
 d=json.loads(p.read_text())['program']['definitions']
 for name,body in d.items():
  for x in body['sites'].values():
   k=x[0]
   if k=='prim':k='compare' if x[1]=='compare' else 'arithmetic'
   if k=='call':k='self-call' if x[1]==name else 'other-call'
   if k in ('local','literal'):k='read'
   c[k]+=1
  if 'rules' in body:c['rules']+=len(body['rules'])
 total.update(c)
 rows.append(dict(path=str(p.relative_to(tree if p.is_relative_to(tree) else prior)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),counts=dict(c)))
print(json.dumps(dict(rows=rows,totals=dict(total.most_common())),indent=2))

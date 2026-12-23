from harness import *
from cases import *
for p in ('a3a-pair','a3b-pair'):
 for k in ('builtin','duplicate','undeclared'):
  for v in (7,13):
   d=pre(p,k,v);d['pool']['input']=v
   print(json.dumps(trial(d,'ordinary')),flush=True)

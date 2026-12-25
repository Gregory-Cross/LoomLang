"""Exact source census for the paper termination/width argument; not a verifier of source semantics."""
import json,hashlib,sys
from pathlib import Path
from allow11 import analyse
from allow11_r2 import audit
b=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(b).hexdigest()=='468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf'
D=json.loads(b)['program']['definitions'];rows=[];case_count=0
for f,d in D.items():
 S=d['sites']
 for k,v in S.items():
  if v[0]=='case_of':
   expected={'truth':2,'order':3}[v[2]]
   assert {a[0] for a in v[3]}==set(range(expected)) and v[4] is None
   case_count+=1
  if v[:2] in (['prim','add'],['prim','sub']):
   rows.append(dict(body=f,site=k,op=v[1],operands=[S[z] for z in v[2]]))
  assert v[0]!='tuple'
a=audit(sys.argv[1])
print(json.dumps(dict(complete_analysis_sites=case_count,arithmetic_sites=rows,loop_entries=a['entries'],polys=a['polys']),indent=2))

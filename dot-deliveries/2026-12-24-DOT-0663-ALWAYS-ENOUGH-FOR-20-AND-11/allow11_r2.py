"""Second, tighter source count candidate. Uses original verified static syntax scan."""
import json,sys,functools
from pathlib import Path
from allow11 import analyse,M_of
def add(*ps):
 if not ps:return [0]
 return [sum(x[i] if i<len(x) else 0 for x in ps) for i in range(max(map(len,ps)))]
def mx(*ps):
 return [max(x[i] if i<len(x) else 0 for x in ps) for i in range(max(map(len,ps)))]
def audit(p):
 rows=analyse(p);D=json.loads(Path(p).read_text())['program']['definitions'];entries=[]
 for f,d in D.items():
  for k,v in d['sites'].items():
   if v[0]!='call' or v[1]==f or not rows[v[1]]['loop']:continue
   loop=rows[v[1]]['loop'];cp,bp=[D[v[1]]['parameters'].index(loop[key]) for key in ('counter','bound')]
   assert d['sites'][v[2][cp]]==['literal','zero']
   entries.append(dict(caller=f,site=k,callee=v[1],bound=d['sites'][v[2][bp]]))
 @functools.cache
 def count(f):
  d=D[f];S=d['sites']
  def cost(k):
   v=S[k];t=v[0]
   if t in ('local','literal'):return [1]
   if t=='case_of':return add(cost(v[1]),mx(*[cost(a[1]) for a in v[3]],cost(v[4]) if v[4] else [0]))
   if t=='let':return add(cost(v[1]),cost(v[2]))
   if t=='call':return add([1],*[cost(k) for k in v[2]],count(v[1]) if v[1]!=f else [0])
   if t=='prim':return add([1],*[cost(k) for k in v[2]])
   if t=='get':return add([1],cost(v[1]),cost(v[2]))
   if t=='length':return add([1],cost(v[1]))
   if t=='case':return add([1],cost(v[3]))
   raise ValueError(v)
  c=cost(d['root'])
  return add(c,[0]+c) if rows[f]['loop'] else c
 result=dict(entries=entries,polys={f:count(f) for f in D})
 assert len(entries)==17 and count('check')==[976,1037,233]
 return result
def bound2(M):
 B=(4*M+4).bit_length();K=233*M*M+1037*M+977
 return K*(5*B+4*((4*B+4).bit_length())+3),K*(B+1)
if __name__=='__main__':print(json.dumps(audit(sys.argv[1]),indent=2))

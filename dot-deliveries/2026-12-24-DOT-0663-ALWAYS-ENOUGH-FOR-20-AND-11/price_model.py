"""Independent small mathematical price reader for exact pinned 11 and 13 trees.
No native compilation/execution. Implements closed source expression forms and exact E3 rows."""
from dataclasses import dataclass
from pathlib import Path
import hashlib,json,sys
PINS={'11':'468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf','13':'239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6'}
@dataclass(frozen=True)
class Case:
 choice:str
 ordinal:int
 payload:object=()
NONE=Case('option',0)
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v) if type(v)==int else 1
def vtree(v):return v if type(v)==int else tuple(map(vtree,v))
class Model:
 def __init__(self,code,path):
  b=Path(path).read_bytes();assert hashlib.sha256(b).hexdigest()==PINS[code]
  self.j=json.loads(b);self.D=self.j['program']['definitions']; self.P={}
  def install(k):
   if k in self.P:return self.P[k]
   x=self.j['pool'][k]
   v=x if type(x)==int else tuple(install(i) for i in x[1]) if x[0]=='tuple' else Case(x[1],x[3],install(x[4]))
   self.P[k]=v;return v
  for k in self.j['pool']:install(k)
 def run(self,value):
  W=C=events=0
  def pay(w,c=0):
   nonlocal W,C,events
   W+=w;C+=c;events+=1
   if events>2_000_000:raise RuntimeError('finite diagnostic cap')
  def call(f,args,depth):
   if depth>1000:raise RuntimeError('call depth cap')
   d=self.D[f];assert len(args)==len(d['parameters'])
   env={f+'.'+a:b for a,b in zip(d['parameters'],args)}
   def expr(k,env):
    t,*v=d['sites'][k]
    if t=='local':pay(1);return env[v[0]]
    if t=='literal':pay(1);return self.P[v[0]]
    if t=='let':
     y=expr(v[0],env);return expr(v[1],dict(env,**{f+'.'+k:y}))
    if t=='get':
     a,b=[expr(x,env) for x in v];inside=type(a)==tuple and type(b)==int and 0<=b<len(a)
     pay(2+bits(b) if inside else h(a)+h(b)+1);return a[b] if inside else NONE
    if t=='length':
     a=expr(v[0],env)
     if type(a)==tuple:pay(1+bits(len(a)),bits(len(a)));return len(a)
     pay(h(a)+1);return NONE
    if t=='prim':
     a,b=[expr(x,env) for x in v[1]]
     if type(a)!=int or type(b)!=int:pay(h(a)+h(b)+1);return NONE
     A,B=bits(a),bits(b);mx=max(A,B);p=bits(2*(A+B+2));op=v[0]
     if op=='add':z=a+b;pay(A+B+3*(mx+1)+4*p,bits(z));return z
     if op=='sub':z=max(0,a-b);pay(A+B+A+4*p+2*(mx+1),bits(z));return z
     assert op=='compare';pay(A+B+4+4*p+(2*mx if A==B else 0),2)
     return Case('order',0 if a<b else 1 if a==b else 2)
    if t=='case':
     a=expr(v[2],env);pay(h(a)+2,2);return Case(v[0],v[1],a)
    if t=='case_of':
     a=expr(v[0],env)
     if not isinstance(a,Case) or a.choice!=v[1]:return NONE
     arm=next((target for ordinal,target in v[2] if ordinal==a.ordinal),v[3])
     if arm is None:return NONE # all checked source arms complete for their reached choices
     return expr(arm,dict(env,**{f+'.'+k:a.payload}))
    if t=='call':
     args=[expr(x,env) for x in v[1]];pay(1);return call(v[0],args,depth+1)
    raise ValueError(t)
   return expr(d['root'],env)
  pay(1);r=call(self.j['program']['entry'],[vtree(value)],0)
  return dict(answer=f'{r.choice}.{r.ordinal}' if isinstance(r,Case) else r,paid=[W,C],events=events)
if __name__=='__main__':
 code,source,panel=sys.argv[1:];m=Model(code,source)
 for p in json.loads(Path(panel).read_text()):
  try:r=m.run(p.get('input',p.get('values')))
  except (RuntimeError,RecursionError) as e:r=dict(incomplete=type(e).__name__)
  print(json.dumps(dict(name=p['name'],**r),separators=(',',':')))

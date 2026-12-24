"""Independent unmetered evaluator of bound source AST, finite interpreter budget. No actual Loom runtime or price."""
import sys,json,hashlib
from pathlib import Path
sys.setrecursionlimit(20000)
raw=Path(sys.argv[1]).read_bytes(); assert hashlib.sha256(raw).hexdigest()=='16086566cfa0ddadef93c8da3528cf67cc61d2853a246b70ed7eff6fe62e62d5'
doc=json.loads(raw); defs=doc['program']['definitions']; choices=dict([('option',2),('order',3),('truth',2)]+doc['declarations'])
def tup(*xs):return ('t',xs)
def case(n,j,v):return ('c',n,choices[n],j,v)
E=tup();N=case('option',0,E)
def is_t(v):return type(v)==tuple and v[0]=='t'
def is_c(v):return type(v)==tuple and v[0]=='c'
def geti(v,i):return v[1][i] if is_t(v) and type(i)==int and i<len(v[1]) else N
def zn(n):return case('zrow',0,n) if n>=0 else case('zrow',1,-n-1)
def ll(xs):
 out=E
 for x in reversed(xs):out=tup(x,out)
 return out
def poly(xs):return ll(list(map(zn,xs)))
def row(p,factors):return tup(p,ll([ll(f) for f in factors]))
def eis(f,p,s):return tup(poly(f),case('claim',1,tup(p,s)))
def mod(f,rows):return tup(poly(f),case('claim',2,ll(rows)))
pool={k: v if type(v)==int else E for k,v in doc['pool'].items()}
class Budget(Exception):pass
class Eval:
 def __init__(self):self.steps=0
 def fit(self,p,v):
  if p[0]=='var':return [(p[1],v)]
  if not is_c(v) or v[1:4]!=(p[1],choices[p[1]],p[2]):return None
  if not p[3]:return [] if v[4]==E else None
  return self.fit(p[3][0],v[4])
 def call(self,n,vs):
  f=defs[n]
  if 'rules' not in f:return self.expr(n,f['root'],dict(zip([n+'.'+p for p in f['parameters']],vs)))
  for j,r in enumerate(f['rules']):
   fitted=[self.fit(p,v) for p,v in zip(r['patterns'],vs)]
   if all(x is not None for x in fitted):
    env={n+'.r'+str(j)+'.'+k:v for xs in fitted for k,v in xs}
    return self.expr(n,r['body'],env)
  raise ValueError('unmatched')
 def expr(self,n,s,e):
  self.steps+=1
  if self.steps>5_000_000:raise Budget
  x=defs[n]['sites'][s];k=x[0]
  def g(t):return self.expr(n,t,e)
  if k=='local':return e[x[1]]
  if k=='literal':return pool[x[1]]
  if k=='let':return self.expr(n,x[2],e|{n+'.'+s:g(x[1])})
  if k=='call':return self.call(x[1],[g(t) for t in x[2]])
  if k=='prim':
   a,b=map(g,x[2])
   if type(a)!=int or type(b)!=int:return N
   return a+b if x[1]=='add' else max(0,a-b) if x[1]=='sub' else case('order',(a>b)-(a<b)+1,E)
  if k=='length':v=g(x[1]);return len(v[1]) if is_t(v) else N
  if k=='get':return geti(g(x[1]),g(x[2]))
  if k=='tuple':return tup(*map(g,x[1]))
  if k=='case':return case(x[1],x[2],g(x[3]))
  if k=='case_of':
   v=g(x[1])
   if not is_c(v) or v[1:3]!=(x[2],choices[x[2]]):return N
   for i,(j,t) in enumerate(x[3]):
    if v[3]==j:return self.expr(n,t,e|{n+'.'+s+'.b'+str(i):v[4]})
   if x[4] is None:raise ValueError('missing covered ordinal')
   return g(x[4])
  raise AssertionError(k)
quart=[1,0,-7,3,1];p2=row(2,[[1,1],[1,1,0,1]]);p3=row(3,[[1,0,1],[1,0,1]])
cases=[
 ('Eisenstein',eis([2,0,1],2,0),case('answer',1,E)),
 ('quartic',mod(quart,[p2,p3]),case('answer',2,E)),
 ('linear',mod([0,1],[row(2,[[0,1]])]),case('answer',2,E)),
 ('shifted',eis([1,1,1],3,1),case('answer',1,E)),
 ('constant',eis([1],2,0),0),
 ('nonmonic',eis([2,2],2,0),0),
 ('trailing-zero',eis([2,1,0],2,0),0),
 ('fault-p',eis([2,0,1],4,0),0),
 ('fault-shift',eis([2,0,1],2,2),0),
 ('fault-p2-divides',eis([4,0,1],2,0),0),
 ('fault-product',mod(quart,[row(2,[[0,1],[1,1,0,1]]),p3]),0),
 ('fault-reducible-factor',mod([1,0,1],[row(2,[[1,0,1]])]),0),
 ('fault-allallow-degree1',mod([1,2,1],[row(2,[[1,1],[1,1]])]),0),
]
for name,x,want in cases:
 e=Eval()
 try:
  r=e.call('main',[x]);print(name,'MATCH' if r==want else 'DIFF',repr(r),e.steps)
  assert r==want
 except (Budget,RecursionError) as z:print(name,'NOT RUN TO COMPLETION',type(z).__name__,e.steps)

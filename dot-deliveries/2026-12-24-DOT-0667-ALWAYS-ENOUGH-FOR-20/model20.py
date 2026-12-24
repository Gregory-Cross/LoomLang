"""Standard mathematical bit-operation model of the exact source graph.
No E4 evaluator or tariff. Counts reached operations under assumed natural semantics."""
import collections,dataclasses,hashlib,json,pathlib,sys
from struct20 import PIN,analyse,cap
@dataclasses.dataclass(frozen=True)
class Case:
 name:str
 tag:int
 value:object=()
NONE=Case('option',0)
def tree(v):return v if type(v)==int else tuple(map(tree,v))
def bits(n):return max(1,n.bit_length())
class Model:
 def __init__(self,path):
  self.counts=analyse(path)
  b=pathlib.Path(path).read_bytes();assert hashlib.sha256(b).hexdigest()==PIN
  j=json.loads(b);self.D=j['program']['definitions'];self.P={}
  def load(k):
   if k in self.P:return self.P[k]
   v=j['pool'][k];x=v if type(v)==int else tuple(load(a) for a in v[1]) if v[0]=='tuple' else Case(v[1],v[3],load(v[4]))
   self.P[k]=x;return x
  for k in j['pool']:load(k)
 def run(self,x):
  count=collections.Counter();calls=collections.Counter();maxwidth=0;events=0
  def observe(v):
   nonlocal maxwidth
   if type(v)==int:maxwidth=max(maxwidth,bits(v))
   elif type(v)==tuple:maxwidth=max(maxwidth,bits(len(v)))
   return v
  def tick(op):
   nonlocal events
   events+=1;count[op]+=1
   if events>5_000_000:raise RuntimeError('event cap')
  def invoke(f,args,depth=0):
   if depth>300:raise RuntimeError('depth cap')
   calls[f]+=1;d=self.D[f];S=d['sites'];env={f+'.'+a:b for a,b in zip(d['parameters'],args)}
   def e(k,env):
    t,*v=S[k]
    if t=='local':tick('read');return observe(env[v[0]])
    if t=='literal':tick('read');return observe(self.P[v[0]])
    if t=='let':a=e(v[0],env);return e(v[1],dict(env,**{f+'.'+k:a}))
    if t=='get':
     a=e(v[0],env);b=e(v[1],env);tick('get');return observe(a[b]) if type(a)==tuple and type(b)==int and b<len(a) else NONE
    if t=='length':
     a=e(v[0],env);tick('length');return observe(len(a)) if type(a)==tuple else NONE
    if t=='prim':
     op=v[0];a,b=(e(k,env) for k in v[1]);tick(op)
     if type(a)!=int or type(b)!=int:return NONE
     if op=='compare':return Case('order',0 if a<b else 1 if a==b else 2)
     if op=='add':z=a+b
     elif op=='sub':z=max(0,a-b)
     elif op=='and':z=a&b
     elif op=='or':z=a|b
     elif op=='xor':z=a^b
     elif op=='shl':
      if b>10000:raise RuntimeError('shift cap')
      z=a<<b
     elif op=='shr':z=a>>b
     else:raise ValueError(op)
     return observe(z)
    if t=='call':args=[e(k,env) for k in v[1]];tick('call');return invoke(v[0],args,depth+1)
    if t=='case':a=e(v[2],env);tick('case');return Case(v[0],v[1],a)
    if t=='case_of':
     a=e(v[0],env)
     if not isinstance(a,Case) or a.name!=v[1]:return NONE
     arm=next((z for j,z in v[2] if j==a.tag),v[3]);return NONE if arm is None else e(arm,dict(env,**{f+'.'+k:a.value}))
    raise ValueError(t)
   return e(d['root'],env)
  tick('entry');ans=invoke('main',[tree(x)])
  n,s,t,rows=x;B=max(3,n+1,bits(n+1),bits(s),bits(t),*(bits(a) for a in rows))
  bound=cap(self.counts,n,s,t)
  return dict(answer=[ans.name,ans.tag] if isinstance(ans,Case) else ans,witness=ans.value if isinstance(ans,Case) and type(ans.value)==int else None,
              events=events,width=maxwidth,B=B,vector=dict(sorted(count.items())),bound=bound,
              count_ok=all(v<=bound[k] for k,v in count.items()),width_ok=maxwidth<=B,calls=dict(calls))
if __name__=='__main__':
 m=Model(sys.argv[1]);rows=json.loads(pathlib.Path(sys.argv[2]).read_text())
 for p in rows:
  try:r=m.run(p['input'])
  except RuntimeError as e:r={'incomplete':str(e)}
  print(json.dumps({'name':p['name'],**r},separators=(',',':')),flush=True)

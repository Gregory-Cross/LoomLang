"""Independent unmetered interpreter of the exact resolved shelf syntax.
Not E3 Runs, not the reference evaluator. Replay all 811 written sites and typed values."""
from pathlib import Path
import json,sys,copy,hashlib
p=Path(sys.argv[1]);root=p/'examples/08-prime-proof-tree';prog=json.loads((root/'program.json').read_text())
def case(n,c,t,p=()):return ('case',n,c,t,p)
none=case('option',2,0)
def decode_pool(k):
 v=prog['pool'][k]
 if type(v)==int:return v
 if v[0]=='tuple':return tuple(decode_pool(x) for x in v[1])
 return case(v[1],v[2],v[3],decode_pool(v[4]))
def kind(v):return type(v)==tuple and len(v)==5 and v[0]=='case'
def as_tuple(v):return type(v)==tuple and not kind(v)
def natural(v):return type(v)==int and v>=0
def call(T,d,args):
 D=T['program']['definitions'][d]
 assert len(args)==len(D['parameters'])
 def exp(s,env):
  a=D['sites'][s];t=a[0]
  def e(x):return exp(x,env)
  if t=='local':return env[a[1]]
  if t=='literal':return decode_pool(a[1])
  if t=='let':return exp(a[2],dict(env,**{d+'.'+s:e(a[1])}))
  if t=='length':
   v=e(a[1]);return len(v) if as_tuple(v) else none
  if t=='get':
   v,i=e(a[1]),e(a[2]);return v[i] if as_tuple(v) and natural(i) and i<len(v) else none
  if t=='tuple':return tuple(map(e,a[1]))
  if t=='call':return call(T,a[1],list(map(e,a[2])))
  if t=='prim':
   u,v=map(e,a[2])
   if not(natural(u) and natural(v)):return none
   if a[1]=='add':return u+v
   if a[1]=='sub':return max(0,u-v)
   assert a[1]=='compare';return case('order',3,0 if u<v else 1 if u==v else 2)
  if t=='case_of':
   v=e(a[1]);counts=dict(T['declarations']+[['order',3],['truth',2],['option',2]])
   if kind(v) and v[1:3]==(a[2],counts[a[2]]):
    for j,b in a[3]:
     if j==v[3]:return exp(b,dict(env,**{d+'.'+s+'.b'+str(j):v[4]}))
   return none if a[4] is None else e(a[4])
  raise ValueError(a)
 return exp(D['root'],dict(zip((d+'.'+x for x in D['parameters']),args)))
def encode(c):
 if c=={'leaf':True}:return case('pcert',2,0)
 return case('pcert',2,1,(c['g'],tuple((r['q'],r['k'],r['t'],encode(r['proof'])) for r in c['factors'])))
# Reuse frozen generation and independent certificate validator, not evaluator.
s=Path(__file__).with_name('panel.py').read_text()
s=s[s.index('leaf={'):s.index('def cap():')]
from functools import lru_cache
exec(s)
yes=case('prime',1,0)
for n in range(2,102):
 for k,c in enumerate(cases(n)):
  v=call(prog,'check',[ (n,case('claim',3,0,encode(c))) ])
  y=v==yes; oracle=isprime(n); expect=valid(n,c)
  assert y==expect and (not y or oracle),(n,k,c,v)
  print(json.dumps(dict(n=n,k=k,yes=y,oracle=oracle,expected_yes=expect)),flush=True)

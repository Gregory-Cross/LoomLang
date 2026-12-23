"""Independent simple E3 value meter for hash-bound old library exact usage sample."""
import json,base64,gzip,hashlib,sys,collections
from pathlib import Path
from dataclasses import dataclass
sys.setrecursionlimit(30000)
P=Path(__file__).parent;Q=P.parent;D=next((Q/'inputs/dot-deliveries').glob('*0361*'))
@dataclass(frozen=True)
class Case:
 name:str
 j:int
 p:object
NONE=Case('option',0,())
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def unpack(x):
 if type(x)==int:return x
 if x[0]=='tuple':return tuple(map(unpack,x[1:]))
 return Case(x[1],x[2],unpack(x[3]))
def show(x):
 if type(x)==int:return str(x)
 if isinstance(x,Case):return f'{x.name}.{x.j}({show(x.p)})'
 return '⟨'+','.join(map(show,x))+'⟩'
class Cap(Exception):pass
WATCH={'frac_eqcore','frac_cmpcore','frac_z_cmp','cmp','frac_nat_eq'}
class M:
 def __init__(self,d):self.defs=d['program']['definitions'];self.pool={};self.raw=d['pool'];self.w=self.c=self.e=0;self.calls=collections.Counter();self.cost=collections.defaultdict(lambda:[0,0,0])
 def val(self,k):
  if k in self.pool:return self.pool[k]
  x=self.raw[k]
  if type(x)!=int:x=tuple(self.val(t) for t in x[1]) if x[0]=='tuple' else Case(x[1],x[3],self.val(x[4]))
  self.pool[k]=x;return x
 def pay(self,w,c):
  self.w+=w;self.c+=c;self.e+=1
  if self.e>500000:raise Cap()
 def call(self,n,args):
  d=self.defs[n]
  if n in WATCH:self.calls[n]+=1;before=(self.w,self.c,self.e)
  try:
   if 'root'in d:return self.ev(n,d,d['root'],dict(zip((n+'.'+p for p in d['parameters']),args,strict=True)))
   def mat(p,x,b,i):
    if p[0]=='var':b[n+'.r'+str(i)+'.'+p[1]]=x;return True
    return isinstance(x,Case) and x.name==p[1] and x.j==p[2] and (mat(p[3][0],x.p,b,i) if p[3] else x.p==())
   for i,r in enumerate(d['rules']):
    b={}
    if all(mat(p,x,b,i) for p,x in zip(r['patterns'],args,strict=True)):return self.ev(n,d,r['body'],b)
   raise ValueError('unmatched')
  finally:
   if n in WATCH:
    for i,x in enumerate((self.w,self.c,self.e)):self.cost[n][i]+=x-before[i]
 def ev(self,n,d,s,b):
  v=d['sites'][s];k=v[0];get=lambda t:self.ev(n,d,t,b)
  if k=='local':self.pay(1,0);return b[v[1]]
  if k=='literal':self.pay(1,0);return self.val(v[1])
  if k=='let':x=get(v[1]);return self.ev(n,d,v[2],dict(b,**{n+'.'+s:x}))
  if k=='call':
   a=list(map(get,v[2]));self.pay(1,0);return self.call(v[1],a)
  if k=='case_of':
   x=get(v[1])
   if not isinstance(x,Case) or x.name!=v[2]:return NONE
   for i,(j,t) in enumerate(v[3]):
    if x.j==j:return self.ev(n,d,t,dict(b,**{n+'.'+s+'.b'+str(i):x.p}))
   return get(v[4]) if v[4] is not None else NONE
  if k=='tuple':
   a=tuple(map(get,v[1]));self.pay(sum(map(h,a))+len(a)+1,len(a)+1);return a
  if k=='case':
   a=get(v[3]);self.pay(h(a)+2,2);return Case(v[1],v[2],a)
  if k=='length':
   a=get(v[1])
   if type(a)==tuple:self.pay(1+bits(len(a)),bits(len(a)));return len(a)
   self.pay(h(a)+1,0);return NONE
  if k=='get':
   a,i=map(get,v[1:])
   if type(a)==tuple and type(i)==int and i<len(a):self.pay(2+bits(i),0);return a[i]
   self.pay(h(a)+h(i)+1,0);return NONE
  if k=='prim':
   a,b0=map(get,v[2]);op=v[1]
   if type(a)!=int or type(b0)!=int:self.pay(h(a)+h(b0)+1,0);return NONE
   A,B=bits(a),bits(b0);m=max(A,B);p=bits(2*(A+B+2))
   if op=='add':r=a+b0;self.pay(A+B+3*(m+1)+4*p,bits(r));return r
   if op=='sub':r=max(0,a-b0);self.pay(2*A+B+2*(m+1)+4*p,bits(r));return r
   self.pay(A+B+4+4*p+(2*m if A==B else 0),2);return Case('order',(a>b0)-(a<b0)+1,())
  raise ValueError(v)
 def direct(self,n,args):
  self.pay(1,0)
  for i in range(len(args)):self.pay(1,0);self.pay(1,0);self.pay(2+bits(i),0)
  self.pay(1,0);return self.call(n,args)
def sha(b):return hashlib.sha256(b).hexdigest()
d=json.load(open(D/'LIBRARY.json'));defs=d['program']['definitions'];static={'compare_sites':sum(n[0:2]==['prim','compare'] for v in defs.values() for n in v['sites'].values()),'watched_call_sites':{k:sum(n[0:2]==['call',k] for v in defs.values() for n in v['sites'].values()) for k in WATCH},'definitions':len(defs)}
(P/'LIBRARY-STATIC.json').write_text(json.dumps(static,indent=2)+'\n')
total=collections.Counter();cost=collections.defaultdict(lambda:[0,0,0]);ok=0;count=0;hit=collections.Counter()
with open(P/'LIBRARY-USAGE.jsonl','w') as f:
 for a in json.load(open(D/'COMPARISONS-ARCHIVES.json')):
  if a['name'] not in ('new.jsonl','distinct.jsonl'):continue
  z=b''.join(base64.b64decode((D/p).read_bytes()) for p in a['parts']);assert sha(z)==a['compressed_sha256'];raw=gzip.decompress(z);assert sha(raw)==a['raw_sha256'] and len(raw)==a['raw_bytes']
  for r in map(json.loads,raw.splitlines()):
   count+=1;m=M(d)
   try:v=m.direct(r['op'],unpack(r['args']));exact=show(v)==r['shown'] and [m.w,m.c,m.e]==[r['W'],r['C'],r['E']];err=None
   except (Cap,RecursionError) as e:exact=False;err=type(e).__name__
   ok+=exact
   if exact:
    total.update(m.calls)
    for k,a0 in m.cost.items():
     hit[k]+=1
     for i,v in enumerate(a0):cost[k][i]+=v
   print(json.dumps(dict(key=r['key'],op=r['op'],exact=exact,error=err,paid=[m.w,m.c,m.e],calls=dict(m.calls),inclusive=dict(m.cost)),separators=(',',':')),file=f)
(P/'LIBRARY-USAGE-SUMMARY.json').write_text(json.dumps(dict(count=count,exact=ok,calls=dict(total),rows_with_call=dict(hit),inclusive=dict(cost),static=static),indent=2)+'\n')

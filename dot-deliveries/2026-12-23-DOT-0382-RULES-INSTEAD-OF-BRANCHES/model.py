import sys,copy,json,math
from dataclasses import dataclass
sys.setrecursionlimit(30000)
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
 if x[0]=='tuple':return tuple(unpack(y) for y in x[1:])
 if x[0]=='case':return Case(x[1],x[2],unpack(x[3]))
 raise ValueError(x)
def show(x):
 if type(x)==int:return str(x)
 if isinstance(x,Case):return f'{x.name}.{x.j}({show(x.p)})'
 return '⟨'+','.join(map(show,x))+'⟩'
class Cap(Exception):pass
class Unmatched(Exception):pass
class Meter:
 def __init__(self,doc,cap=500000):
  self.defs=doc['program']['definitions'];self.pool={};self.raw=doc['pool'];self.w=self.c=self.e=0;self.cap=cap;self.rules=0;self.fallback=0
 def val(self,k):
  if k in self.pool:return self.pool[k]
  x=self.raw[k]
  if type(x)!=int:
   if x[0]=='tuple':x=tuple(self.val(z) for z in x[1])
   else:x=Case(x[1],x[3],self.val(x[4]))
  self.pool[k]=x;return x
 def pay(self,w,c):
  self.w+=w;self.c+=c;self.e+=1
  if self.e>self.cap:raise Cap()
 def call(self,n,args):
  d=self.defs[n]
  if 'root' in d:return self.ev(n,d,d['root'],{n+'.'+k:v for k,v in zip(d['parameters'],args)})
  def match(p,v,b,i):
   if p[0]=='var':b[n+'.r'+str(i)+'.'+p[1]]=v;return True
   return isinstance(v,Case) and v.name==p[1] and v.j==p[2] and (match(p[3][0],v.p,b,i) if p[3] else v.p==())
  for i,r in enumerate(d['rules']):
   b={}
   if all(match(p,v,b,i) for p,v in zip(r['patterns'],args)):
    if r['body']=='fallbackRoot':self.fallback+=1
    elif n in ('frac_magpack','frac_z_add','frac_z_cmp','frac_z_main','frac_z_mul','frac_z_neg','frac_z_size','frac_z_sub','frac_z_mainRules') and any(r['body']=='fallbackRoot' for r in d['rules']):self.rules+=1
    return self.ev(n,d,r['body'],b)
  raise Unmatched(n)
 def ev(self,n,d,s,b):
  v=d['sites'][s];k=v[0]
  def get(t):return self.ev(n,d,t,b)
  if k=='literal':self.pay(1,0);return self.val(v[1])
  if k=='local':self.pay(1,0);return b[v[1]]
  if k=='let':
   x=get(v[1]);return self.ev(n,d,v[2],dict(b,**{n+'.'+s:x}))
  if k=='call':
   a=[get(t) for t in v[2]];self.pay(1,0);return self.call(v[1],a)
  if k=='case_of':
   x=get(v[1])
   if not isinstance(x,Case) or x.name!=v[2]:return NONE
   for i,(j,t) in enumerate(v[3]):
    if x.j==j:return self.ev(n,d,t,dict(b,**{n+'.'+s+'.b'+str(i):x.p}))
   return get(v[4]) if v[4] is not None else NONE
  if k=='tuple':
   a=tuple(get(t) for t in v[1]);self.pay(sum(map(h,a))+len(a)+1,len(a)+1);return a
  if k=='case':
   x=get(v[3]);self.pay(h(x)+2,2);return Case(v[1],v[2],x)
  if k=='length':
   x=get(v[1])
   if type(x)==tuple:self.pay(1+bits(len(x)),bits(len(x)));return len(x)
   self.pay(h(x)+1,0);return NONE
  if k=='get':
   x,i=map(get,v[1:])
   if type(x)==tuple and type(i)==int and i<len(x):self.pay(2+bits(i),0);return x[i]
   self.pay(h(x)+h(i)+1,0);return NONE
  if k=='prim':
   a,b0=map(get,v[2]);op=v[1]
   if type(a)!=int or type(b0)!=int:self.pay(h(a)+h(b0)+1,0);return NONE
   A,B=bits(a),bits(b0);m=max(A,B);p=bits(2*(A+B+2))
   if op=='add':r=a+b0;self.pay(A+B+3*(m+1)+4*p,bits(r));return r
   if op=='sub':r=max(0,a-b0);self.pay(A+B+A+4*p+2*(m+1),bits(r));return r
   if op=='compare':self.pay(A+B+4+4*p+(2*m if A==B else 0),2);return Case('order',0 if a<b0 else 1 if a==b0 else 2,())
  raise ValueError(v)
 def result(self,n,args,wrapper=False):
  self.pay(1,0)
  if wrapper:
   for i in range(len(args)):self.pay(1,0);self.pay(1,0);self.pay(2+bits(i),0)
   self.pay(1,0)
  return self.call(n,args)
 def price(self):return [self.w,self.c,self.e]

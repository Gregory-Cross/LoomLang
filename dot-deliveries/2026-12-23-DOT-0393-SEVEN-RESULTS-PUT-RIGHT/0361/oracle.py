"""Independent direct-call value oracle and deterministic 5,000-case input generator."""
import random
from fractions import Fraction
from math import gcd
from api import lib,NAMES
Case=lib.Case;z=lib.z
NONE=Case('option',0,())
def natural(x):return type(x)==int and x>=0
def signed(x):return isinstance(x,Case) and x.ch=='zrow' and x.j in (0,1) and natural(x.v)
def integer(x):return x.v if x.j==0 else -x.v-1
def ok(x):return Case('qout',0,x)
def err(k):return Case('qout',k,())
def frac(x):f=Fraction(x);return z(f.numerator),f.denominator
def status(x,raw=False):
 if type(x)!=tuple or len(x)!=2 or not signed(x[0]) or not natural(x[1]):return 2
 if x[1]==0:return 1
 if not raw and gcd(abs(integer(x[0])),x[1])!=1:return 2
 return 0
def value(x):return Fraction(integer(x[0]),x[1])
def div(a,b):
 if not b:return 0,a
 q,r=divmod(a,abs(b));return q if b>0 else -q,r
def cmp(a,b):return Case('order',1 if a==b else 0 if a<b else 2,())
def bezout(a,b):
 x,y,u,v=1,0,0,1
 while b:
  q,r=divmod(a,b);a,b=b,r;x,y,u,v=u,v,x-q*u,y-q*v
 if a==-1:x,y=-x,-y
 return x,y
def oracle(op,xs):
 if not op.startswith('frac_'):
  if op=='fromnat':return z(xs[0]) if natural(xs[0]) else NONE
  if not all(map(signed,xs)):return 0 if op=='check' else NONE
  a,*b=map(integer,xs)
  if op=='neg':return z(-a)
  if op=='size':return abs(a)
  if op=='add':return z(a+b[0])
  if op=='sub':return z(a-b[0])
  if op=='mul':return z(a*b[0])
  if op=='cmp':return cmp(a,b[0])
  if op=='div':return tuple(map(z,div(a,b[0])))
  if op=='check':return int(tuple(b[1:])==div(a,b[0]))
  raise ValueError(op)
 op=op[5:]
 if op=='fromint':return ok((xs[0],1)) if signed(xs[0]) else err(2)
 if op=='read':
  s=status(xs[0],True);return err(s) if s else ok(frac(value(xs[0])))
 if op=='gcdpublic':return gcd(*xs) if all(map(natural,xs)) else err(2)
 if op in ('harmeach','harmfinal'):
  return ok(frac(sum((Fraction(1,k)for k in range(1,xs[0]+1)),Fraction()))) if natural(xs[0]) else err(2)
 if op in ('checkadd','checkmul'):
  a,b,c,u,v=xs
  if status(a) or status(b) or status(c,True) or not signed(u) or not signed(v):return 0
  target=value(a)+value(b) if op=='checkadd' else value(a)*value(b)
  return int(target==value(c) and integer(u)*integer(c[0])+integer(v)*c[1]==1)
 s=next((status(x) for x in xs if status(x)),0)
 if s:return err(s)
 a,*b=map(value,xs)
 if op=='neg':return ok(frac(-a))
 if op=='inv':return ok(frac(1/a)) if a else err(1)
 if op=='add':return ok(frac(a+b[0]))
 if op=='sub':return ok(frac(a-b[0]))
 if op=='mul':return ok(frac(a*b[0]))
 if op=='cmp':return ok(cmp(a,b[0]))
 if op=='div':return ok(frac(a/b[0])) if b[0] else err(1)
 if op=='solve':
  b,c,d,e,f=b;det=a*d-b*c
  return err(3) if not det else ok((frac((e*d-b*f)/det),frac((a*f-e*c)/det),1))
 raise ValueError(op)
def generate():
 rng=random.Random(36120261223)
 ops=NAMES['public']
 for i in range(5000):
  op=ops[i%len(ops)];j=i//len(ops)
  n=lambda: rng.choice([0,1,-1,2,-2,7,-7,31,-32,rng.randint(-48,48)])
  rat=lambda:frac(Fraction(n(),rng.randint(1,12)))
  if not op.startswith('frac_'):
   a,b=n(),n()
   if op=='fromnat':xs=[abs(a)]
   elif op in ('neg','size'):xs=[z(a)]
   elif op=='check':qq,rr=div(a,b);xs=list(map(z,(a,b,qq,rr)))
   else:xs=[z(a),z(b)]
  else:
   k=op[5:]
   if k=='fromint':xs=[z(n())]
   elif k=='read':xs=[(z(n()),rng.randint(0,15))]
   elif k=='gcdpublic':xs=[abs(n()),abs(n())]
   elif k in ('harmeach','harmfinal'):xs=[j%7]
   elif k in ('neg','inv'):xs=[rat()]
   elif k=='solve':xs=[frac(Fraction(rng.randint(-3,3),rng.randint(1,4))) for _ in range(6)]
   elif k in ('checkadd','checkmul'):
    a,b=rat(),rat();c=frac(value(a)+value(b) if k=='checkadd' else value(a)*value(b));u,v=bezout(integer(c[0]),c[1]);xs=[a,b,c,z(u),z(v)]
   else:xs=[rat(),rat()]
  if j%5==0: # wrong kind at varying argument coordinate, including apparent zero
   k=j%len(xs);xs[k]=rng.choice([(),Case('truth',1,()),Case('zrow',0,()),Case('zrow',1,()),(z(2),0),(z(2),4)])
  elif j%7==0 and op in ('check','frac_checkadd','frac_checkmul'):xs[-1]=z(integer(xs[-1])+1)
  yield dict(key=f'N{i:04}',op=op,args=xs,expected=oracle(op,xs))

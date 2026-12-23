"""Independent integer and finite-field arithmetic oracle for monic certificate domain."""
from itertools import product
def trim(a):
 a=list(a)
 while a and a[-1]==0:a.pop()
 return a
def add(a,b):return trim([(a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0) for i in range(max(len(a),len(b)))])
def mul(a,b):
 if not a or not b:return []
 r=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):r[i+j]+=x*y
 return trim(r)
def mod(a,p):return trim([x%p for x in a])
def mono(a):return len(a)>=2 and a[-1]==1 and all(type(x)==int for x in a)
def shift(a):
 r=[]
 for x in reversed(a):r=add(mul(r,[1,1]),[x])
 return r
def rem(f,d,p):
 r=mod(f,p);d=mod(d,p)
 while len(r)>=len(d):
  k=len(r)-len(d);t=r[-1];r=mod(add(r,[0]*k+[-t*x for x in d]),p)
 return r
def irred(f,p):
 return mono(f) and all(0<=a<p for a in f) and all(rem(f,list(z)+[1],p) for d in range(1,(len(f)-1)//2+1) for z in product(range(p),repeat=d))
def degrees(fs):
 s={0}
 for f in fs:s|={x+len(f)-1 for x in list(s)}
 return s
def check(c):
 f=c['f'];kind=c['kind']
 if not mono(f):return False
 if kind=='factor':return mono(c['a']) and mono(c['b']) and mul(c['a'],c['b'])==f
 if kind=='eisenstein':
  p=c['p'];sh=c['shift']
  if p not in (2,3,5,7) or sh not in (0,1):return False
  a=shift(f) if sh else f
  return all(x%p==0 for x in a[:-1]) and a[0]%(p*p)!=0
 if kind=='mod':
  if len(f)>7 or not c['rows']:return False
  common=set(range(1,(len(f)-1)//2+1))
  for row in c['rows']:
   p,fs=row['p'],row['factors']
   if p not in (2,3,5,7) or not fs or not all(irred(a,p) for a in fs):return False
   x=[1]
   for a in fs:x=mod(mul(x,a),p)
   if x!=mod(f,p):return False
   common&=degrees(fs)
  return not common
 return False

"""Small exact polynomial mathematical certificate finder/checker; ascending integer coefficients."""
from itertools import product,combinations
from functools import lru_cache
from math import comb
P=(2,3,5,7); SHIFTS=(0,1)
def mul(a,b,mod=None):
 c=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):c[i+j]+=x*y
 return tuple(c) if mod is None else tuple(v%mod for v in c)
def shift(a,s):
 return tuple(sum(a[i]*comb(i,j)*s**(i-j) for i in range(j,len(a))) for j in range(len(a)))
def eisen(a,p,s):
 if p not in P or s not in SHIFTS or len(a)<2 or a[-1]!=1:return False
 b=shift(a,s)
 return all(x%p==0 for x in b[:-1]) and b[0]%(p*p)!=0
@lru_cache(None)
def monics(p,d):return tuple(tuple(t)+(1,) for t in product(range(p),repeat=d))
def divmod_monic(a,b,p=None):
 r=list(a);q=[0]*max(0,len(a)-len(b)+1)
 for i in range(len(q)-1,-1,-1):
  c=r[i+len(b)-1] if p is None else r[i+len(b)-1]%p
  q[i]=c
  for j,x in enumerate(b):
   r[i+j]-=c*x
   if p is not None:r[i+j]%=p
 return tuple(q),tuple(r[:len(b)-1])
def residues(a,p):return tuple(x%p for x in a)
@lru_cache(None)
def ffactors(a,p):
 assert p in P and a[-1]==1 and all(0<=x<p for x in a)
 n=len(a)-1
 if n==0:return ()
 for d in range(1,n//2+1):
  for b in monics(p,d):
   q,r=divmod_monic(a,b,p)
   if not any(r):
    return ffactors(b,p)+ffactors(q,p)
 return (a,)
def propermask(n):
 return sum(1<<k for k in range(1,n//2+1))
def degree_mask(fs):
 m=1
 for f in fs:m|=m<<(len(f)-1)
 return m
@lru_cache(None)
def mask_factor(a,p):
 return degree_mask(ffactors(a,p)) & propermask(len(a)-1)
# Independent *product census*: a proper degree is attainable iff a product
# of two monic field polynomials of those degrees equals the residue.
@lru_cache(None)
def product_masks(p,n):
 out={a:0 for a in monics(p,n)}
 for d in range(1,n//2+1):
  for a in monics(p,d):
   for b in monics(p,n-d):out[mul(a,b,p)] |= 1<<d
 return out
def finder(a):
 a=tuple(a);n=len(a)-1
 for p in P:
  for s in SHIFTS:
   if eisen(a,p,s):return {'claim':'eisenstein','prime':p,'shift':s}
 rows=[];masks=[]
 for p in P:
  fs=ffactors(residues(a,p),p);m=degree_mask(fs)&propermask(n)
  row={'prime':p,'factors':[list(f) for f in fs]}
  if m==0:return {'claim':'mod','rows':[row]}
  rows.append(row);masks.append(m)
 for i,j in combinations(range(len(rows)),2):
  if masks[i]&masks[j]==0:return {'claim':'mod','rows':[rows[i],rows[j]]}
 return None
def valid_poly(a,mod=None):
 return type(a) is list and len(a)>=2 and a[-1]==1 and all(type(x)is int and (mod is None or 0<=x<mod) for x in a)
def checker(a,c):
 """Check certificate independently of finder. For field irreducibility,
 use direct product-degree table, not the finder's division recursion."""
 if not valid_poly(a) or not isinstance(c,dict):return '0'
 a=tuple(a);n=len(a)-1;t=c.get('claim')
 if t=='factors':
  g,h=c.get('left'),c.get('right')
  if not valid_poly(g) or not valid_poly(h):return '0'
  return 'answer.0(⟨⟩)' if mul(g,h)==a else '0'
 if t=='eisenstein':
  p,s=c.get('prime'),c.get('shift')
  if p not in P or s not in SHIFTS:return '0'
  # independent shift: Horner polynomial expansion using (s+x)
  b=(1,)
  for x in reversed(a[:-1]):
   bb=list(mul(b,(s,1)));bb[0]+=x;b=tuple(bb)
  return 'answer.1(⟨⟩)' if all(x%p==0 for x in b[:-1]) and b[0]%(p*p)!=0 else '0'
 if t=='mod':
  rows=c.get('rows');allowed=propermask(n)
  if n>6 or not isinstance(rows,list) or not 1<=len(rows)<=2:return '0'
  for row in rows:
   p=row['prime'];fs=row['factors']
   if p not in P or not fs:return '0'
   if sum(len(f)-1 for f in fs)!=n:return '0'
   prod=(1,);m=1
   for f in fs:
    if not valid_poly(f,p):return '0'
    if product_masks(p,len(f)-1)[tuple(f)]:return '0'
    prod=mul(prod,f,p);m |= m<<(len(f)-1)
   if prod!=residues(a,p):return '0'
   allowed &= m
  return 'answer.2(⟨⟩)' if not allowed else '0'
 return '0'

def rational_factor_certificate(a, limit=100_000):
 """Simple exact bounded search of all possible monic proper factors of
 degrees <=half(n), using Cauchy's root radius R=1+max|a_i|. A cap returns
 None and establishes nothing; no trust in finder is needed."""
 a=tuple(a); n=len(a)-1
 if not 1<=n<=5 or a[-1]!=1:return None
 R=1+max(map(abs,a[:-1]));tested=0
 for d in range(1,n//2+1):
  ranges=[range(-comb(d,i)*R**(d-i),comb(d,i)*R**(d-i)+1) for i in range(d)]
  for z in product(*ranges):
   tested+=1
   if tested>limit:return None
   g=z+(1,);h,r=divmod_monic(a,g)
   if not any(r):
    assert mul(g,h)==a
    return {'claim':'factors','left':list(g),'right':list(h)}
 return None

def full_finder(a,limit=100_000):
 return finder(a) or rational_factor_certificate(a,limit)

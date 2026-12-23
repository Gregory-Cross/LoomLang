"""Own decision of the questions, by methods the author did not use.
Over Q: Kronecker (values at integer points, divisors, interpolation). Modulo p: a sieve of all products (no division)."""
from itertools import product,combinations
from functools import lru_cache
from fractions import Fraction
def mul(a,b,p=None):
    r=[0]*(len(a)+len(b)-1) if a and b else []
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]+=x*y
    return tuple(x%p for x in r) if p else tuple(r)
def val(f,t):
    s=0
    for c in reversed(f): s=s*t+c
    return s
def divisors(n):
    n=abs(n);d=[k for k in range(1,int(n**.5)+2) if k*k<=n and n%k==0];return sorted(set(d+[n//k for k in d]))
def divexact(f,g):
    f=list(f);q=[0]*(len(f)-len(g)+1)
    for i in range(len(q)-1,-1,-1):
        c=q[i]=f[i+len(g)-1]
        for j,y in enumerate(g): f[i+j]-=c*y
    return tuple(q) if not any(f) else None
def factor2(f):
    """one splitting (g,h) into monic integer factors of positive degree, or None; Kronecker, complete."""
    f=tuple(f);n=len(f)-1
    if n<2: return None
    pts=sorted(range(-12,13),key=lambda t:(len(divisors(val(f,t))) if val(f,t) else 0,abs(t)))
    for t in pts:
        if val(f,t)==0: return (-t,1),divexact(f,(-t,1))
    for d in range(1,n//2+1):
        P=pts[:d]
        # monic g = prod(x-P) + Lagrange interpolation of the chosen values
        base=(1,)
        for t in P: base=mul(base,(-t,1))
        L=[]
        for t in P:
            l=(Fraction(1),)
            for u in P:
                if u!=t: l=mul(l,(Fraction(-u,t-u),Fraction(1,t-u)))
            L.append(l)
        for vs in product(*[[s*q for q in divisors(val(f,t)) for s in(1,-1)] for t in P]):
            g=[base[i]+sum(v*l[i] for v,l in zip(vs,L)) for i in range(d)]
            if all(x.denominator==1 for x in map(Fraction,g)):
                g=tuple(int(x) for x in g)+(1,);h=divexact(f,g)
                if h is not None: return g,h
    return None
irreducible=lambda f:len(f)>1 and factor2(f) is None
@lru_cache(None)
def monics(p,d): return [t+(1,) for t in product(range(p),repeat=d)]
@lru_cache(None)
def reducible_mod(p,d):
    s=set()
    for k in range(1,d//2+1):
        for a in monics(p,k):
            for b in monics(p,d-k): s.add(mul(a,b,p))
    return s
def irr_mod(p,f): return len(f)>1 and f[-1]==1 and all(0<=c<p for c in f) and f not in reducible_mod(p,len(f)-1)
@lru_cache(None)
def factor_mod(p,f):
    """sorted irreducible factors, by trial multiplication (least-degree factor first)"""
    if irr_mod(p,f): return (f,)
    for k in range(1,(len(f)-1)//2+1):
        for a in monics(p,k):
            if irr_mod(p,a):
                for b in table(p,k,a).get(f,()): return tuple(sorted((a,)+factor_mod(p,b)))
@lru_cache(20000)
def _quot(p,a,f):
    f=list(f);q=[0]*(len(f)-len(a)+1)
    for i in range(len(q)-1,-1,-1):
        q[i]=f[i+len(a)-1]
        for j,y in enumerate(a): f[i+j]=(f[i+j]-q[i]*y)%p
    return tuple(q)
class table:
    def __init__(s,p,k,a): s.p=p;s.a=a
    def get(s,f,_):
        q=_quot(s.p,s.a,f);return (q,) if mul(s.a,q,s.p)==f else ()
def shift1(f):
    r=(0,)*len(f);r=list(r)
    from math import comb
    for i,c in enumerate(f):
        for j in range(i+1): r[j]+=c*comb(i,j)
    return tuple(r)
def degset(ds):
    s=set()
    for m in range(1<<len(ds)): s.add(sum(d for i,d in enumerate(ds) if m>>i&1))
    return s
def monic(f): return len(f)>1 and f[-1]==1
def valid(f,kind,*a):
    """tag that a correct checker of the stated method gives, or None"""
    f=tuple(f)
    if not monic(f): return None
    if kind=='fac': return 0 if monic(a[0]) and monic(a[1]) and mul(a[0],a[1])==f else None
    if kind=='eis':
        p,s=a
        if p not in(2,3,5,7) or s not in(0,1): return None
        g=shift1(f) if s else f
        return 1 if all(c%p==0 for c in g[:-1]) and g[0]%(p*p) else None
    rows=a[0];n=len(f)-1
    if n>6 or not rows: return None
    common=set(range(1,n))
    for p,fs in rows:
        if p not in(2,3,5,7) or not fs: return None
        fs=[tuple(g) for g in fs]
        if any(len(g)<2 or g[-1]!=1 or any(c>=p or c<0 for c in g) for g in fs) or sum(len(g)-1 for g in fs)!=n: return None
        q=(1,)
        for g in fs: q=mul(q,g,p)
        if q!=tuple(c%p for c in f) or not all(irr_mod(p,g) for g in fs): return None
        common&=degset([len(g)-1 for g in fs])
    return None if common else 2
def best(f):
    """all primes and both shifts: does any certificate of the program's kinds exist?"""
    f=tuple(f);r=[]
    for p in(2,3,5,7):
        for s in(0,1):
            if valid(f,'eis',p,s)==1: r.append(('eis',p,s))
    if len(f)<=7:
        rows=[(p,factor_mod(p,tuple(c%p for c in f))) for p in(2,3,5,7)]
        for m in range(1,16):
            R=[rows[i] for i in range(4) if m>>i&1]
            if valid(f,'mod',R)==2: r.append(('mod',R))
    return r

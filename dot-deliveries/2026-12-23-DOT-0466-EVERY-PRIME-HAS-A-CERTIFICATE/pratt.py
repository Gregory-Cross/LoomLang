"""Typed certificate semantics, deterministic complete producer, exact finite scorer."""
import math, random, hashlib, json
REASON = {0:"prime",1:"no_target",2:"no_prior",3:"no_factorization",
          4:"no_witness",5:"no_power",6:"no_order",7:"no_shape"}

def pow_tail(a,e,n,z=1):
    while e:
        if e&1: z=z*a%n
        a=a*a%n
        e>>=1
    return z

def verify(rows,target):
    """Return (reason,row n). The target is retained by caller."""
    prior=[2]
    for n,a,refs in rows:
        if n<=prior[-1]: return 2,n
        if not 1<a<n:return 4,n
        if pow_tail(a,n-1,n)!=1:return 5,n
        prod=1;last=-1
        for ref in refs:
            if ref<0 or ref>=len(prior) or ref<last:return 2,n
            q=prior[ref];prod*=q
            if prod>n-1:return 3,n
            if ref!=last:
                e,r=divmod(n-1,q)
                if r:return 3,n
                if pow_tail(a,e,n)==1:return 6,n
            last=ref
        if prod!=n-1:return 3,n
        prior.append(n)
    return (0,target) if prior[-1]==target else (1,prior[-1])

def factors(n):
    assert n>0
    r=[];d=2
    while d*d<=n:
        while n%d==0:r.append(d);n//=d
        d+=1 if d==2 else 2
    if n>1:r.append(n)
    return r

def witness(n,fs,limit=None):
    # gcd is not used in the predicate. A passed row is a proof given certified fs.
    for a in range(2,min(n,limit or n)):
        if pow(a,n-1,n)==1 and all(pow(a,(n-1)//q,n)!=1 for q in set(fs)):return a
    return None

def make(n,supplied=None):
    """Producer factors only small n or when known complete top factors supplied."""
    d={}
    def visit(p,fs=None):
        if p==2 or p in d:return
        fs=factors(p-1) if fs is None else list(fs)
        assert math.prod(fs)==p-1
        for q in set(fs):visit(q)
        a=witness(p,fs,10000 if supplied is not None and p==n else None)
        assert a is not None, p
        d[p]=(a,fs)
    visit(n,supplied)
    ids={p:i for i,p in enumerate([2]+sorted(d))}
    rows=[(p,d[p][0],tuple(sorted(ids[q] for q in d[p][1]))) for p in sorted(d)]
    assert verify(rows,n)==(0,n)
    return rows

def make_large(digits,maxtries=30000):
    # 10,000<= multiplier <20,000 initially; form n=t*2^e+1.
    lo=10**(digits-1);hi=10**digits
    e=(lo//10000).bit_length()-1
    two=1<<e
    t=(lo-1+two-1)//two
    t+=int(t%2==0)
    for j in range(maxtries):
        m=t+2*j;n=m*two+1
        if n>=hi:break
        # Cheap deterministic filter, not a primality oracle.
        if any(n%p==0 for p in (3,5,7,11,13,17,19,23,29,31)):continue
        if pow(2,n-1,n)!=1:continue
        fs=[2]*e+factors(m)
        a=witness(n,fs,10000)
        if a is not None:
            rows=make(n,fs)
            return n,rows,dict(digits=digits,e=e,m=m,attempts=j+1,factorization=fs,witness=a)
    raise RuntimeError('generation budget exhausted')

def sieve(N):
    v=bytearray([1])*N;v[:2]=b'\0\0'
    for p in range(2,math.isqrt(N-1)+1):
        if v[p]:v[p*p:N:p]=b'\0'*(((N-1-p*p)//p)+1)
    return v

def old_chain(n):
    """Independent old reachability criterion including witnesses."""
    if n==2:return []
    for q in sorted(set(factors(n-1)),reverse=True):
        if q*q<=n:continue
        xs=old_chain(q)
        if xs is None:continue
        k=(n-1)//q
        for a in range(2,n):
            if pow(a,n-1,n)==1 and math.gcd(pow(a,k,n)-1,n)==1:
                return xs+[(n,k,a)]
    return None

def render(target,result):
    code,row=result
    return f"prime.0({target})" if code==0 else f"{REASON[code]}.0(({target},{row}))"

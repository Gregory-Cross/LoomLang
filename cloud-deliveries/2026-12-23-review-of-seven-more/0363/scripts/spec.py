"""Own literal specification of an acceptable input (kinds, shapes, everything), and the truth of a claim."""
from lib import *
isn=lambda x:type(x)==int
ist=lambda x:type(x)==tuple
def bvec(x,n):return ist(x) and len(x)==n and all(isn(b) and b<2 for b in x)
def bmat(M,n):return ist(M) and all(bvec(r,n) for r in M)
def msk(r):return sum(b<<i for i,b in enumerate(r))
def pc(x):return bin(x).count('1')
def spec(o,w='p'):
    """tag number that must be accepted, or None"""
    if not(ist(o) and len(o)==6):return None
    n,G,d,mo,wi,ev=o
    if not(isn(n) and isn(d) and isn(mo) and bmat(G,n)):return None
    M=[msk(g) for g in G];sp=span(M);dm=min((pc(x) for x in sp if x),default=None)
    if w=='p' and mo==3:return 3 if d==0 and wi==()==ev and ist(wi) and ist(ev) and dm is None else None
    if not(ist(wi) and len(wi)==2 and bvec(wi[0],len(M)) and bvec(wi[1],n)):return None
    x=msk(wi[1]);c=msk(wi[0])
    if sp[c]!=x or not x:return None
    if w=='p' and mo==1:return 1 if ist(ev) and ev==() and pc(x)<d else None
    if pc(x)!=d:return None
    if w=='p':
        if mo==0:return 0 if ist(ev) and d==dm and ev==tuple(vec(y,n) for y in sp) else None
        if mo==2:return 2 if low(M,n,d,ev) else None
        return None
    if mo!=4 or not(ist(ev) and len(ev)==2 and bmat(ev[0],n+1)):return None
    if [msk(r) for r in ev[0]]!=extm(M,n):return None
    return 4 if low(extm(M,n),n+1,d+1,ev[1]) else None
def low(M,n,d,ev):
    if not(ist(ev) and len(ev)==5):return False
    H,q,t,S,R=ev
    if not(bmat(H,n) and isn(q) and q in(1,2,4) and isn(t) and t<=n and 2*t+q==d):return False
    h=[msk(r) for r in H]
    if any(pc(g&y)&1 for g in M for y in h) or any(pc(x)%q for x in span(M)):return False
    E=strong(h,n,q,t)
    return len({s[1] for s in E[3]})==len(E[3]) and (S,R)==(E[3],E[4]) and txt((S,R))==txt((E[3],E[4]))
def truth(o,tag):
    """is the claim made by this tag true? None = the input doesn't even describe a code"""
    try:n,G,d=o[:3]
    except Exception:return None
    if not(ist(o) and isn(n) and isn(d) and bmat(G,n)):return None
    dm=mind([msk(g) for g in G])
    return dm is None if tag==3 else dm is not None and (dm<d if tag==1 else dm==d)

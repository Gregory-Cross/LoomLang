"""Own certificates and own oracles (brute force) for the shelf's six mathematical claims. Nothing here comes from the author."""
from itertools import product
from math import gcd,isqrt
from fractions import Fraction
def isprime(n): return n>1 and all(n%k for k in range(2,isqrt(n)+1))
def fac(n):
    r={};p=2
    while n>1:
        while n%p==0: r[p]=r.get(p,0)+1;n//=p
        p+=1
    return r
def pratt(n):
    if n==2: return {'leaf':True}
    f=fac(n-1);g=next(g for g in range(1,n) if all(pow(g,(n-1)//q,n)!=1 for q in f) and pow(g,n-1,n)==1)
    return {'g':g,'factors':[{'q':q,'k':k,'t':(n-1)//q,'proof':pratt(q)} for q,k in f.items()]}
INF=float('inf')
def dist(n,s,t,E):
    """min walk cost s->t; None no walk, -inf unbounded"""
    d=[INF]*(n+1);d[s]=0
    for _ in range(n): 
        for u,v,w in E: d[v]=min(d[v],d[u]+w)
    bad=[False]*(n+1)
    for _ in range(n+1):
        for u,v,w in E:
            if d[u]<INF and (d[u]+w<d[v] or bad[u]): bad[v]=True;d[v]=min(d[v],d[u]+w)
    return None if d[t]==INF else -INF if bad[t] else d[t]
def walk_cert(n,s,t,E):
    fw={s};bw={t}
    for _ in range(n):
        for u,v,w in E:
            if u in fw: fw.add(v)
            if v in bw: bw.add(u)
    d=[INF]*(n+1);d[s]=0;par={}
    EE=[(i,e) for i,e in enumerate(E,1) if {e[0],e[1]}<=fw&bw]
    for _ in range(n):
        for i,(u,v,w) in EE:
            if d[u]+w<d[v]: d[v]=d[u]+w;par[v]=(i,u)
    path=[];x=t
    while x!=s and x in par and len(path)<=n: i,x=par[x];path.insert(0,i)
    return {'S':[int(v in fw) for v in range(1,n+1)],'T':[int(v in bw) for v in range(1,n+1)],'P':[0 if d[v]==INF else d[v] for v in range(1,n+1)],'path':path}
def pell_least(d,lim=10**5):
    for y in range(1,lim):
        x=isqrt(d*y*y+1)
        if x*x==d*y*y+1: return x,y
def pell_cf(d):
    a0=isqrt(d);m,q,a=0,1,a0;per=[];h0,h=1,a0;k0,k=0,1
    while True:
        m=a*q-m;q=(d-m*m)//q;a=(a0+m)//q;per.append([m,q,a])
        if q==1: break
    i=0;seq=[r[2] for r in per]
    while h*h-d*k*k!=1: a=seq[i%len(seq)];h0,h=h,a*h+h0;k0,k=k,a*k+k0;i+=1
    return a0,per,h,k
def faces_of(n,E,rot):
    at={};
    for v,r in enumerate(rot):
        for i,x in enumerate(r): at[x]=(v,i)
    seen=set();F=[]
    for s in range(2*len(E)):
        if s in seen: continue
        f=[];x=s
        while x not in seen:
            seen.add(x);f.append(x);v,i=at[x^1];x=rot[v][(i-1)%len(rot[v])]
        F.append(f)
    return at,F
def planar_cert(n,E,rot,step=1):
    """same layout as the page: darts rows [vertex, local place, face, place in face, reversed]; forest rows [root, depth, parent dart/edge]"""
    at,_=faces_of(n,E,rot)
    seen=set();F=[]
    for s in range(2*len(E)):
        if s in seen: continue
        f=[];x=s
        while x not in seen: seen.add(x);f.append(x);v,i=at[x^1];x=rot[v][(i+step)%len(rot[v])]
        F.append(f)
    where={x:(a,b) for a,f in enumerate(F) for b,x in enumerate(f)}
    darts=[[*at[x],*where[x],x^1] for x in range(2*len(E))]
    root=[None]*n;forest=[None]*n
    for r in range(n):
        if root[r] is None:
            root[r]=r;forest[r]=[r,0,2*len(E)//2];Q=[r]
            for u in Q:
                for x in rot[u]:
                    w=E[x//2][0]+E[x//2][1]-u
                    if root[w] is None: root[w]=r;forest[w]=[r,forest[u][1]+1,x//2];Q.append(w)
    return {'rotations':rot,'darts':darts,'faces':F,'forest':forest}
def planar_true(n,E):
    """n<=5: K5 is the only nonplanar simple graph on at most 5 vertices (K3,3 needs 6)."""
    return len({frozenset(e) for e in E if e[0]!=e[1]})<10 if n<=5 else None
def pmul(a,b,p=None):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]+=x*y
    return r if p is None else [c%p for c in r]
def irreducible(f):
    """monic integer f of degree 1..4 over Q: rational roots, then integer quadratic factors by bounded search (Gauss)."""
    n=len(f)-1
    if n==1: return True
    if f[0]==0: return False
    div=[d for k in range(1,abs(f[0])+1) if f[0]%k==0 for d in (k,-k)]
    if any(sum(c*r**i for i,c in enumerate(f))==0 for r in div): return False
    if n<=3: return True
    assert n==4
    B=2*(1+max(map(abs,f)))+1
    for c in div:
        for b in range(-B,B+1):
            if any(pmul([c,b,1],[f[0]//c,bb,1])==f for bb in (f[3]-b,)): return False
    return True
def mindist(G,n):
    w=[sum(x) for m in product((0,1),repeat=len(G)) for x in [[sum(a*r[j] for a,r in zip(m,G))%2 for j in range(n)]] if any(x)]
    return min(w) if w else None
def table(G,n): return [[sum(a*r[j] for a,r in zip(m[::-1],G))%2 for j in range(n)] for m in product((0,1),repeat=len(G))]

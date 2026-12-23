"""Independent mathematics, written without the author's code: planarity decisions, all rotation systems, count of
valid certificates, honest certificate makers."""
from itertools import permutations,combinations,combinations_with_replacement,product
from math import factorial,prod
from fractions import Fraction
from functools import lru_cache
P5=tuple(combinations(range(5),2)); P33=tuple(product(range(3),range(3,6)))
def comps(n,E):
    lab=list(range(n))
    ch=True
    while ch:
        ch=False
        for u,v in E:
            a=min(lab[u],lab[v])
            if lab[u]!=a or lab[v]!=a: lab[u]=lab[v]=a;ch=True
    return lab
def orbits(R,m):
    nx={}
    for r in R:
        for i,d in enumerate(r): nx[d]=r[(i+1)%len(r)]
    left=set(range(2*m));F=[]
    while left:
        d=s=min(left);f=[]
        while True:
            f.append(d);left.discard(d);d=nx[d^1]
            if d==s:break
        F.append(tuple(f))
    return F
def spherical(n,E,R):
    """every component has V-E+F=2 (isolated vertex: no edge, no orbit)"""
    m=len(E);lab=comps(n,E);tail=[x for e in E for x in e];x={}
    for v in range(n): x[lab[v]]=x.get(lab[v],0)+1
    has=set()
    for u,v in E: x[lab[u]]-=1;has.add(lab[u])
    for f in orbits(R,m): x[lab[tail[f[0]]]]+=1
    return all(x[c]==(2 if c in has else 1) for c in x)
def darts(n,E):
    o=[[] for _ in range(n)]
    for i,(u,v) in enumerate(E): o[u].append(2*i);o[v].append(2*i+1)
    return o
def cyclic(n,E):
    return product(*[[(r[0],)+p for p in permutations(r[1:])] if r else [()] for r in darts(n,E)])
def trees(n,E):
    lab=comps(n,E);t=1
    for c in set(lab):
        V=[v for v in range(n) if lab[v]==c];k=len(V)-1
        M=[[Fraction(0)]*(k+1) for _ in range(k+1)];ix={v:i for i,v in enumerate(V)}
        for u,v in E:
            if lab[u]==c and u!=v:
                a,b=ix[u],ix[v];M[a][a]+=1;M[b][b]+=1;M[a][b]-=1;M[b][a]-=1
        det=Fraction(1)
        for i in range(k):
            p=next((r for r in range(i,k) if M[r][i]!=0),None)
            if p is None:det=Fraction(0);break
            if p!=i:M[i],M[p]=M[p],M[i];det=-det
            det*=M[i][i]
            for r in range(i+1,k):
                f=M[r][i]/M[i][i]
                for q in range(i,k):M[r][q]-=f*M[i][q]
        t*=int(det)*(k+1)
    return t
def count_certs(n,E):
    s=0;starts=prod(max(1,len(r)) for r in darts(n,E))
    for R in cyclic(n,E):
        if spherical(n,E,R):
            F=orbits(R,len(E)); s+=starts*factorial(len(F))*prod(map(len,F))
    return s*trees(n,E)
# planarity without surfaces: Wagner minors on the simple graph
def simple(n,E): return frozenset(frozenset(e) for e in E if e[0]!=e[1])
@lru_cache(None)
def minorplanar(S):
    if len(S)<9:return True
    V=set().union(*S)
    if len(V)==5 and len(S)==10:return False
    if len(V)>=6 and len(S)>=9:
        for X in combinations(sorted(V),6):
            for A in combinations(X[1:],2):
                a={X[0],*A};b=set(X)-a
                if all(frozenset((x,y)) in S for x in a for y in b):return False
    if len(V)<=5:return True
    if len(S)>3*len(V)-6:return False
    for e in sorted(S,key=sorted):
        u,v=sorted(e);T=frozenset(f for f in (frozenset(u if x==v else x for x in f) for f in S) if len(f)==2)
        if not minorplanar(T):return False
    return True
# honest certificates
def forest(n,E,root=None):
    A=[None]*n;m=len(E)
    for r in ([root] if root is not None else [])+list(range(n)):
        if A[r]:continue
        A[r]=(r,0,m);q=[r]
        for u in q:
            for i,(a,b) in enumerate(E):
                w=b if a==u else a if b==u else None
                if w is not None and A[w] is None:A[w]=(r,A[u][1]+1,i);q.append(w)
    return tuple(A)
def cert(n,E,R,F=None,A=None):
    m=len(E);F=F if F is not None else orbits(R,m);D=[[0]*5 for _ in range(2*m)]
    for u,r in enumerate(R):
        for j,d in enumerate(r):D[d][0]=u;D[d][1]=j;D[d][4]=d^1
    for h,f in enumerate(F):
        for k,d in enumerate(f):D[d][2]=h;D[d][3]=k
    return (n,tuple(E),0,(tuple(map(tuple,R)),tuple(map(tuple,D)),tuple(map(tuple,F)),A or forest(n,E)))
def embed(n,E):
    """own search: insert edges one by one in all corner pairs; every prefix must stay spherical (deleting an edge keeps planarity)"""
    def rec(i,R):
        if i==len(E):return R
        u,v=E[i]
        for a in range(max(1,len(R[u]))):
            Q=[list(r) for r in R];Q[u].insert(a,2*i)
            for b in range(max(1,len(Q[v]))):
                T=[list(r) for r in Q];T[v].insert(b,2*i+1)
                if spherical(n,E[:i+1],T):
                    z=rec(i+1,T)
                    if z:return z
        return None
    return rec(0,[[] for _ in range(n)]) if E else [()]*n
def kcert(n,E,mode,B,P):
    O=[(0,0)]*n
    for i,b in enumerate(B):O[b]=(1,i)
    Q=[]
    for p,vs in enumerate(P):
        for j in range(1,len(vs)-1):O[vs[j]]=(p+2,j)
        Q.append((tuple(vs),tuple(next(i for i,e in enumerate(E) if set(e)=={x,y}) for x,y in zip(vs,vs[1:]))))
    return (n,tuple(E),mode,(tuple(B),tuple(Q),tuple(O)))
def ksearch(n,E):
    S=simple(n,E);adj={v:[w for w in range(n) if frozenset((v,w)) in S] for v in range(n)}
    for mode,k,pairs,dg in ((1,5,P5,4),(2,6,P33,3)):
        for B0 in combinations([v for v in range(n) if len(adj[v])>=dg],k):
            Bs=[B0] if mode==1 else [(B0[0],)+a+tuple(x for x in B0[1:] if x not in a) for a in combinations(B0[1:],2)]
            for B in Bs:
                free=set(range(n))-set(B)
                def path(a,b,free,p):
                    if b in adj[a]:yield p+[b]
                    for w in adj[a]:
                        if w in free:yield from path(w,b,free-{w},p+[w])
                def rec(i,free,P):
                    if i==len(pairs):return P
                    a,b=pairs[i]
                    for p in path(B[a],B[b],free,[B[a]]):
                        r=rec(i+1,free-set(p),P+[p])
                        if r:return r
                r=rec(0,free,[])
                if r:return kcert(n,E,mode,B,r)
def multigraphs(n,m):
    return combinations_with_replacement([(u,v) for u in range(n) for v in range(u,n)],m)

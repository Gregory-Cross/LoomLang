"""Reviewer's own homology, certificate builder and cheat builder for 0367. No author code.
Usage of the scripts: python3 X.py AUTHOR_FOLDER TOOLS_FOLDER   (LOOM_EVAL names the evaluator for native runs)."""
import json, os, sys, random
from itertools import combinations
sys.path.insert(0, sys.argv[2] if len(sys.argv) > 2 else os.environ['LOOM_TOOLS'])
import e3
from e3 import Case, NONE
FOLDER = sys.argv[1]
PROGRAM = json.load(open(os.path.join(FOLDER, 'restored', 'PROGRAM.json')))
POOL = {'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'empty':['tuple',[]]}
POOL.update({f'nat{i}':i for i in range(7,12)})
DECL = [['zrow',2],['homology',1]]
def z(a): return Case('zrow',0,a) if a>=0 else Case('zrow',1,-a-1)
def iz(c): return c.v if c.t==0 else -c.v-1
def zm(M): return tuple(tuple(map(z,r)) for r in M)
def unz(M): return [[iz(x) for x in r] for r in M]

class Cov(e3.Prog):
    """same program, also records which arm of which case_of / rule is taken"""
    def __init__(s,defs,entry):
        s.hit=set(); super().__init__(defs,entry)
        s.go.__globals__['HIT']=s.hit.add
    def tail(self,d,S,s,env,ind,ps):
        e=S[s]
        if e[0]!='case_of': return super().tail(d,S,s,env,ind,ps)
        v=self.ex(d,S,e[1],env,ind); self.emit(ind,f"if not is_({v},{e[2]!r}): HIT(({d!r},{s!r},'none')); return NONE")
        for i,(tag,body) in enumerate(e[3]):
            self.emit(ind,f"if {v}.t=={tag}:"); w=self.t(); self.emit(ind+1,f"HIT(({d!r},{s!r},{tag})); {w}={v}.v")
            self.tail(d,S,body,{**env,f"{d}.{s}.b{i}":w},ind+1,ps)
        assert e[4] is None; self.emit(ind,"raise AssertionError('uncovered')")
    def ex(self,d,S,s,env,ind):
        e=S[s]
        if e[0]!='case_of': return super().ex(d,S,s,env,ind)
        r=self.t(); v=self.ex(d,S,e[1],env,ind); self.emit(ind,f"if not is_({v},{e[2]!r}): HIT(({d!r},{s!r},'none')); {r}=NONE")
        for i,(tag,body) in enumerate(e[3]):
            self.emit(ind,f"elif {v}.t=={tag}:"); w=self.t(); self.emit(ind+1,f"HIT(({d!r},{s!r},{tag})); {w}={v}.v")
            x=self.ex(d,S,body,{**env,f"{d}.{s}.b{i}":w},ind+1); self.emit(ind+1,f"{r}={x}")
        assert e[4] is None; self.emit(ind,"else: raise AssertionError('uncovered')")
        return r
def prog(defs=None, cls=e3.Prog):
    P=cls(defs or PROGRAM['definitions'],PROGRAM['entry']); memo={}
    for k in POOL: P.L[k]=e3.decode(POOL,k,memo)
    return P
def accepted(r): return r[0]=='result' and type(r[1]) is Case and r[1].c=='homology'
def doc(v,W=10**7,C=10**7,program=None): return e3.start(program or PROGRAM,POOL,DECL,v,W,C)

# ---------- integer algebra
def eye(n): return [[int(i==j) for j in range(n)] for i in range(n)]
def matmul(A,B,m,k,n): return [[sum(A[i][h]*B[h][j] for h in range(k)) for j in range(n)] for i in range(m)]
def smith(A,m,n,rng=None):
    """returns D,U,Ui,V,Vi with U A V = D; every step is applied to a matrix and its inverse."""
    M=[r[:] for r in A]; U,Ui,V,Vi=eye(m),eye(m),eye(n),eye(n)
    def rsw(i,j):
        if i!=j:
            for X in (M,U): X[i],X[j]=X[j],X[i]
            for r in Ui: r[i],r[j]=r[j],r[i]
    def csw(i,j):
        if i!=j:
            for X in (M,V):
                for r in X: r[i],r[j]=r[j],r[i]
            Vi[i],Vi[j]=Vi[j],Vi[i]
    def radd(i,j,t):    # row i += t row j
        for X in (M,U): X[i]=[a+t*b for a,b in zip(X[i],X[j])]
        for r in Ui: r[j]-=t*r[i]
    def cadd(i,j,t):
        for X in (M,V):
            for r in X: r[i]+=t*r[j]
        Vi[j]=[a-t*b for a,b in zip(Vi[j],Vi[i])]
    def neg(i):
        for X in (M,U): X[i]=[-a for a in X[i]]
        for r in Ui: r[i]=-r[i]
    k=0
    while k<min(m,n):
        cand=[(abs(M[i][j]),i,j) for i in range(k,m) for j in range(k,n) if M[i][j]]
        if not cand: break
        _,i,j=min(cand); rsw(k,i); csw(k,j); p=M[k][k]
        for i in range(k+1,m): 
            if M[i][k]: radd(i,k,-(M[i][k]//p))
        for j in range(k+1,n):
            if M[k][j]: cadd(j,k,-(M[k][j]//p))
        if any(M[i][k] for i in range(k+1,m)) or any(M[k][j] for j in range(k+1,n)): continue
        bad=next((i for i in range(k+1,m) for j in range(k+1,n) if M[i][j]%p),None)
        if bad is not None: radd(k,bad,1); continue
        if p<0: neg(k)
        k+=1
    if rng and rng.random()<.5:  # a different but still correct certificate: free rows/columns below the rank
        for _ in range(3):
            if m-k>=2: i,j=rng.sample(range(k,m),2); radd(i,j,rng.randint(-3,3))
            if n-k>=2: i,j=rng.sample(range(k,n),2); cadd(i,j,rng.randint(-3,3))
    return M,U,Ui,V,Vi
def rank_mod(A,p):
    A=[[x%p for x in r] for r in A]; r=0; m=len(A); n=len(A[0]) if A else 0
    for j in range(n):
        i=next((i for i in range(r,m) if A[i][j]),None)
        if i is None: continue
        A[r],A[i]=A[i],A[r]; v=pow(A[r][j],-1,p); A[r]=[x*v%p for x in A[r]]
        for i in range(m):
            if i!=r and A[i][j]: f=A[i][j]; A[i]=[(x-f*y)%p for x,y in zip(A[i],A[r])]
        r+=1
    return r
def bdry(n,E,T):
    """full boundary matrices straight from the vertex lists (no face indices, no forest)"""
    J={e:i for i,e in enumerate(E)}
    d1=[[(v==b)-(v==a) for a,b in E] for v in range(n)]; d2=[[0]*len(T) for _ in E]
    for t,(a,b,c) in enumerate(T): d2[J[b,c]][t]+=1; d2[J[a,c]][t]-=1; d2[J[a,b]][t]+=1
    return d1,d2
BIG=(1<<61)-1
def homology(n,E,T):
    d1,d2=bdry(n,E,T); e,t=len(E),len(T)
    D=smith(d2,e,t)[0]; ds=[D[i][i] for i in range(min(e,t)) if D[i][i]]
    r1=rank_mod(d1,BIG); r2=len(ds)
    # second method: ranks over a large prime (standing for Q) and over 2,3,5,7 of the full matrices
    assert r2==rank_mod(d2,BIG)
    for p in (2,3,5,7): assert rank_mod(d2,p)==sum(1 for d in ds if d%p) and rank_mod(d1,p)==r1
    return (n-r1, e-r1-r2, t-r2, tuple(d for d in ds if d>1))
def cplx(n,tris=(),edges=()):
    T=tuple(sorted({tuple(sorted(t)) for t in tris}))
    E=tuple(sorted({tuple(sorted(x)) for x in edges}|{x for t in T for x in combinations(t,2)}))
    return n,E,T
def rows(E,T):
    J={e:i for i,e in enumerate(E)}
    return tuple((a,b,c,J[a,b],J[a,c],J[b,c]) for a,b,c in T)
def forest(n,E,rng=None):
    o=list(range(n)); el=list(range(len(E)))
    if rng: rng.shuffle(o); rng.shuffle(el)
    F=[None]*n
    for r in o:
        if F[r]: continue
        F[r]=(r,0,len(E)); q=[r]
        while rng:                                       # any spanning tree can occur: one random edge out of the tree at a time
            L=[(u,j) for u in range(n) if F[u] and F[u][0]==r for j in range(len(E)) if u in E[j] and F[sum(E[j])-u] is None]
            if not L: q=[]; break
            u,j=rng.choice(L); F[sum(E[j])-u]=(r,F[u][1]+1,j)
        while q:
            u=q.pop(rng.randrange(len(q)) if rng else 0)
            for j in el:
                if u in E[j]:
                    v=E[j][0]+E[j][1]-u
                    if F[v] is None: F[v]=(r,F[u][1]+1,j); q.append(v)
    return tuple(F)
def snfcert(M,m,n,rng=None):
    D,U,Ui,V,Vi=smith(M,m,n,rng); B=matmul(U,M,m,m,n); d=[D[i][i] for i in range(min(m,n))]
    q=[b//a if a else 0 for a,b in zip(d,d[1:])]
    return (m,n,zm(M),zm(D),zm(U),zm(Ui),zm(V),zm(Vi),zm(B),tuple(map(z,q))),d
def finish(nE,TR,F,nt,M,rng=None,unit=(1,-1),maxsteps=10**9):
    """steps, residual and the claim that this kernel matrix M (possibly a wrong one) gives"""
    r,c=len(M),nE; A=zm(M); S=[]; M=[x[:] for x in M]
    while r and c and len(S)<maxsteps:
        P=[(i,j) for i in range(r) for j in range(c) if M[i][j] in unit]
        if not P: break
        u,w=rng.choice(P) if rng else P[0]; p=M[u][w]
        M=[[M[i][j]-p*M[i][w]*M[u][j] for j in range(c) if j!=w] for i in range(r) if i!=u]; r-=1; c-=1
        S.append((u,w,zm(M)))
    R,d=snfcert(M,r,c,rng); s=sum(1 for x in d if x)
    return A,tuple(S),R,(sum(1 for f in F if f[1]==0),r-s,c-s,tuple(x for x in d if x>1))
def build(n,E,T,rng=None,maxsteps=10**9,F=None,nt=None,sign=(1,-1,1),TR=None):
    F=F or forest(n,E,rng); TR=rows(E,T) if TR is None else TR
    if nt is None:
        tree={f[2] for f in F if f[1]}; nt=tuple(i for i in range(len(E)) if i not in tree)
    M=[[sign[0]*(t[3]==i)+sign[1]*(t[4]==i)+sign[2]*(t[5]==i) for t in TR] for i in nt]
    A,S,R,cl=finish(len(TR),TR,F,nt,M,rng,maxsteps=maxsteps)
    return (n,E,TR,F,nt,A,S,R,cl)

# ---------- the independent verdict on an accepted input
def primary(t):
    out=[]
    for d in t:
        p=2
        while d>1:
            q=1
            while d%p==0: d//=p; q*=p
            if q>1: out.append(q)
            p+=1
    return sorted(out)
def verdict(x):
    """TRUE | NONNORMAL (same group, list not in normal form) | FALSE | MALFORMED (first members are no simplicial complex)"""
    try:
        n,E,T=x[0],x[1],x[2]; cl=x[8]
        E=[tuple(e[:2]) for e in E]; F=[tuple(t[:3]) for t in T]
        ok=type(n) is int and len(set(E))==len(E) and all(type(a) is int and type(b) is int and a<b<n for a,b in E)
        ok=ok and len(set(F))==len(F) and all(a<b<c<n and all(e in E for e in ((a,b),(a,c),(b,c))) for a,b,c in F)
        ok=ok and all(len(e)==2 for e in x[1]) and all(len(t)==6 for t in T)
        if not ok: return 'MALFORMED'
    except Exception: return 'MALFORMED'
    if n>200: return 'TRUE' if not E and tuple(cl)==(n,0,0,()) else 'FALSE'
    h=homology(n,E,F)
    if cl==h: return 'TRUE'
    try:
        if cl[:3]==h[:3] and len(cl)==4 and all(type(d) is int and d>0 for d in cl[3]) and primary(cl[3])==primary(h[3]): return 'NONNORMAL'
    except Exception: pass
    return 'FALSE'

# ---------- shapes
RP2=[tuple(int(x)-1 for x in t) for t in ('356','456','246','235','145','125','134','234','126','136')]
def klein():
    def V(i,j):
        if j==3: j=0; i=-i
        return j*3+i%3
    T=[]
    for j in range(3):
        for i in range(3):
            p,q,r,s=V(i,j),V(i+1,j),V(i,j+1),V(i+1,j+1); T+=[(p,q,s),(p,s,r)]
    return cplx(9,T)
def moore(k,off=0):
    """disc whose rim runs k times round the triangle 0,1,2: H1 = Z/k; 4+3k points"""
    m=3*k; inn=lambda i:off+3+i%m; T=[]
    for i in range(m): T+=[(off+i%3,off+(i+1)%3,inn(i)),(off+(i+1)%3,inn(i),inn(i+1)),(inn(i),inn(i+1),off+3+m)]
    return T,off+4+m
def union(*parts):
    T=[];o=0
    for t,n in parts: T+=[tuple(x+o for x in s) for s in t]; o+=n
    return cplx(o,T)
def named():
    cyc=[(0,1),(0,2),(1,2)]; tet=list(combinations(range(4),3))
    return {'empty':cplx(0),'point':cplx(1),'two-points':cplx(2),'segment':cplx(2,(),[(0,1)]),'ring':cplx(3,(),cyc),
     'filled-triangle':cplx(3,[(0,1,2)]),'sphere':cplx(4,tet),'ring-plus-point':cplx(4,(),cyc),'RP2':cplx(6,RP2),'Klein':klein()}
def all_complexes(n):
    P=list(combinations(range(n),2)); Q=list(combinations(range(n),3))
    for g in range(1<<len(P)):
        E=tuple(p for i,p in enumerate(P) if g>>i&1); s=set(E); ts=[t for t in Q if all(x in s for x in combinations(t,2))]
        for m in range(1<<len(ts)): yield n,E,tuple(t for i,t in enumerate(ts) if m>>i&1)

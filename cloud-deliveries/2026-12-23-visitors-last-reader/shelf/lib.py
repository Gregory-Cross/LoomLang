"""Second ways and certificate builders, written from the README pages' words only."""
import sys,json,itertools,random,importlib.util
from pathlib import Path
from math import factorial,prod
sys.dont_write_bytecode=True
NAMES={11:'11-planar-triangle',12:'12-irreducible-polynomial',13:'13-code-distance'}
KIND={11:'planarity',12:'polynomial',13:'code'}

class Shelf:
    def __init__(s,clone):
        s.clone=Path(clone).resolve()
        sp=importlib.util.spec_from_file_location('shelf',s.clone/'examples'/'run.py')
        s.r=importlib.util.module_from_spec(sp);sp.loader.exec_module(s.r)
        s.ev=s.clone.parent/'loom-linux'/'evaluator';s.sha=s.r.sha(s.ev.read_bytes())
        s.t={k:json.loads((s.clone/'examples'/v/'program.json').read_bytes()) for k,v in NAMES.items()}
    def run(s,no,data,lock,t=None):
        """-> dict(kind, end, paid, bytes, sec)"""
        x={'data':data,'grant':{'W':10_000_000,'C':10_000_000}}
        try:doc,b,claim=s.r.make_start(t or s.t[no],KIND[no],x)
        except (ValueError,KeyError,TypeError) as e:return dict(kind='REFUSED',end=str(e),paid=None,bytes=0,sec=0)
        out,err,rc,caps,sec=s.r.acquire(s.ev,s.sha,lock,doc,b)
        z=dict(paid=None,bytes=len(out),sec=round(sec,2))
        if rc or caps or err:return dict(z,kind='NO ANSWER',end=','.join(caps) or f'rc{rc} '+err[:80].decode('utf8','replace'))
        end,paid,_=s.r.observe(out,doc)
        m=s.r.meaning(end,claim)
        if m=='UNKNOWN' and 'stop' in end:m='STOPPED'
        return dict(z,kind=m,end=str(end.get('result',end)),paid=paid)

# ---------- 11 planar ----------
def darts_of(edges):return [v for e in edges for v in e]          # tail of dart d
def orbits(edges,rot):
    nxt={r[i]:r[(i+1)%len(r)] for r in rot for i in range(len(r))}
    seen=set();F=[]
    for d in range(2*len(edges)):
        if d in seen:continue
        f=[];x=d
        while x not in seen:seen.add(x);f.append(x);x=nxt[x^1]
        F.append(f)
    return F
def comps(n,edges):
    c=list(range(n))
    def f(x):
        while c[x]!=x:x=c[x]
        return x
    for a,b in edges:c[f(a)]=f(b)
    return [f(i) for i in range(n)]
def eulers(n,edges,rot):
    c=comps(n,edges);T=darts_of(edges);F=orbits(edges,rot)
    return {r:(sum(x==r for x in c)-sum(c[a]==r for a,_ in edges)+sum(c[T[f[0]]]==r for f in F)) for r in set(c) if any(c[a]==r for a,_ in edges)}
def rotations(n,edges):
    T=darts_of(edges);at=[[d for d in range(len(T)) if T[d]==v] for v in range(n)]
    return itertools.product(*[[tuple(a[:1])+p for p in itertools.permutations(a[1:])] for a in at])
def nrot(n,edges):
    T=darts_of(edges);return prod(factorial(max(0,T.count(v)-1)) for v in range(n))
def embed(n,edges,good=2):
    """a rotation whose parts all have number `good`, by trying them all; None = none exists"""
    for r in rotations(n,edges):
        if all(v>=good for v in eulers(n,edges,r).values()):return [list(a) for a in r]
def best(n,edges):
    return [list(a) for a in max(rotations(n,edges),key=lambda r:(min(eulers(n,edges,r).values(),default=2)))]
def plan_cert(n,edges,rot,faces=None):
    T=darts_of(edges);F=faces if faces is not None else orbits(edges,rot);D=[]
    for d in range(len(T)):
        fi=next(((i,f.index(d)) for i,f in enumerate(F) if d in f),(0,0))
        D.append([T[d],rot[T[d]].index(d),fi[0],fi[1],d^1])
    A=[None]*n
    for r in range(n):
        if A[r]:continue
        A[r]=[r,0,len(edges)];q=[r]
        for u in q:
            for e,(a,b) in enumerate(edges):
                for x,y in((a,b),(b,a)):
                    if x==u and A[y] is None:A[y]=[r,A[u][1]+1,e];q.append(y)
    return dict(rotations=[list(r) for r in rot],darts=D,faces=F,forest=A)
def plan_data(n,edges,c):return dict(question=dict(n=n,edges=[list(e) for e in edges],claim='planar'),evidence=c)
def plan_ok(data,good=2):
    """is the certificate one the page describes (isolated points: no face)? recomputed from scratch"""
    n=data['question']['n'];E=data['question']['edges'];c=data['evidence'];T=darts_of(E);m=len(E)
    try:
        R,D,F,A=c['rotations'],c['darts'],c['faces'],c['forest']
        if len(R)!=n or sorted(d for r in R for d in r)!=list(range(2*m)) or any(T[d]!=v for v,r in enumerate(R) for d in r):return False
        canon=lambda f:tuple(min(f[i:]+f[:i] for i in range(len(f))))
        if [] in F or sorted(map(canon,F))!=sorted(map(canon,orbits(E,R))):return False
        if len(D)!=2*m or len(A)!=n:return False
        for d,x in enumerate(D):
            if x!=[T[d],R[T[d]].index(d),next(i for i,f in enumerate(F) if d in f),next(f.index(d) for f in F if d in f),d^1]:return False
        if len(set(map(tuple,zip(comps(n,E),[a[0] for a in A]))))!=len(set(comps(n,E))):return False
        for u,(r,k,e) in enumerate(A):
            if k==0:
                if (r,e)!=(u,m):return False
            else:
                a,b=E[e]
                if u not in(a,b) or a==b:return False
                w=a+b-u
                if A[w][:2]!=[r,k-1]:return False
        return all(v==good for v in eulers(n,E,R).values())
    except (ValueError,IndexError,TypeError):return False
def by_drawing(pts,edges):
    """rotations read off a straight-line drawing"""
    from math import atan2
    T=darts_of(edges);R=[]
    for v,(x,y) in enumerate(pts):
        R.append(sorted([d for d in range(len(T)) if T[d]==v],key=lambda d:atan2(pts[T[d^1]][1]-y,pts[T[d^1]][0]-x)))
    return R

# ---------- 12 polynomials, constant first ----------
def pmul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):r[i+j]+=x*y
    return r
def pdivmod(a,b,p=None):       # b monic
    a=list(a);q=[0]*max(0,len(a)-len(b)+1)
    for i in range(len(q)-1,-1,-1):
        t=a[i+len(b)-1];t=t%p if p else t;q[i]=t
        for j,y in enumerate(b):a[i+j]-=t*y
    r=a[:len(b)-1];return q,[x%p for x in r] if p else r
def shift(f,s):
    r=[0]
    for c in reversed(f):r=pmul(r,[s,1]);r[0]+=c
    while len(r)>1 and r[-1]==0:r.pop()
    return r
def ev(f,x):
    r=0
    for c in reversed(f):r=r*x+c
    return r
def divisors(n):
    n=abs(n);d=[i for i in range(1,int(n**.5)+2) if n%i==0 and i*i<=n];d+=[n//i for i in d]
    return sorted({s*x for x in d for s in(1,-1)})
def zfactor(f):
    """a monic proper factor over Z (so over Q, Gauss), or None: Kronecker's method, exact"""
    n=len(f)-1
    for x in range(-6,7):
        if n>1 and ev(f,x)==0:return [-x,1]
    for k in range(2,n//2+1):
        pts=sorted(range(-6,7),key=lambda x:len(divisors(ev(f,x))))[:k]
        L=[]
        for i in pts:
            num=[1];den=1
            for j in pts:
                if j!=i:num=pmul(num,[-j,1]);den*=i-j
            L.append((num,den))
        M=prod(d for _,d in L)
        for vals in itertools.product(*[divisors(ev(f,x)) for x in pts]):
            g=[0]*k
            for (num,den),v,x in zip(L,vals,pts):
                w=(v-x**k)*(M//den)
                for i,c in enumerate(num):g[i]+=w*c
            if any(c%M for c in g):continue
            g=[c//M for c in g]+[1]
            if not any(pdivmod(f,g)[1]):return g
    return None
def irreducible_Q(f):
    if len(f)==2:return True
    r=max(abs(c) for c in f)+1          # integer roots beyond the 13 sample points
    if any(ev(f,x)==0 for x in divisors(f[0]) if f[0]) or f[0]==0:return False
    return zfactor(f) is None
def monics(p,k):
    for t in itertools.product(range(p),repeat=k):yield list(t)+[1]
def irr_mod(g,p):
    n=len(g)-1
    return n>=1 and all(any(pdivmod(g,h,p)[1]) for k in range(1,n//2+1) for h in monics(p,k))
def fmod(f,p):
    f=[c%p for c in f];out=[];k=1
    while len(f)>1:
        if 2*k>len(f)-1:out.append(f);break
        for h in monics(p,k):
            while len(f)>k and not any(pdivmod(f,h,p)[1]):
                out.append(h);f=[c%p for c in pdivmod(f,h,p)[0]]
        k+=1
    return out
def is_prime(p):return p>1 and all(p%i for i in range(2,int(p**.5)+1))
def eis_page(f,p,s,sq=True):
    """the test in the page's words"""
    g=shift(f,s);return is_prime(p) and all(c%p==0 for c in g[:-1]) and (not sq or g[0]%(p*p)!=0)
def sums(ds):
    r={0}
    for d in ds:r|={x+d for x in r}
    return r
def mod_page(f,rows):
    if not rows:return False
    ok=set(range(1,len(f)-1))
    for r in rows:
        p=r['prime'];g=[1]
        if not is_prime(p) or not r['factors']:return False
        for h in r['factors']:
            if len(h)<2 or h[-1]!=1 or any(not 0<=c<p for c in h) or not irr_mod(h,p):return False
            g=pmul(g,h)
        if [c%p for c in g]!=[c%p for c in f]:return False
        ok&=sums([len(h)-1 for h in r['factors']])
    return not ok
def eis_data(f,p,s):return dict(question=dict(coefficients=f,claim='eisenstein'),evidence=dict(prime=p,shift=s))
def mod_data(f,rows):
    rows=[r if isinstance(r,dict) else dict(prime=r,factors=fmod(f,r)) for r in rows]
    return dict(question=dict(coefficients=f,claim='mod'),evidence=dict(rows=rows))

# ---------- 13 codes ----------
def table(G,n):
    W=[]
    for c in range(1<<len(G)):
        w=[0]*n
        for j,g in enumerate(G):
            if c>>j&1:w=[a^b for a,b in zip(w,g)]
        W.append(w)
    return W
def dist(G,n):
    """from the definition: over pairs of different words"""
    W=list(map(tuple,set(map(tuple,table(G,n)))))
    return min((sum(a!=b for a,b in zip(u,v)) for u,v in itertools.combinations(W,2)),default=None)
def code_data(G,n,d=None,W=None,wit=None):
    T=table(G,n);t=dist(G,n);d=t if d is None else d
    if wit is None:
        c=next((i for i,w in enumerate(T) if sum(w)==d),next((i for i,w in enumerate(T) if sum(w)==t),0))
        wit=[[c>>j&1 for j in range(len(G))],T[c]]
    return dict(question=dict(n=n,G=G,d=d,claim='plain'),evidence=dict(witness=wit,lower=W or T))
def code_ok(x,mindist=dist):
    q,e=x['question'],x['evidence'];G,n,d=q['G'],q['n'],q['d'];T=table(G,n)
    try:
        c,w=e['witness'];return len(c)==len(G) and set(c)<={0,1} and w==T[sum(b<<j for j,b in enumerate(c))] and sum(w)==d and e['lower']==T and mindist(G,n)==d
    except (ValueError,TypeError):return False

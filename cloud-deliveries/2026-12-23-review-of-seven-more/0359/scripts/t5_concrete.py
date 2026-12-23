"""Concrete sweeps on the engine. a: truth oracle checks; b: completeness; c: nonplanar rotations with faked faces/forest/rows; d: mutations."""
from common import *;from indep import *;import random,time
from collections import Counter
def valid(v):
    """my own judgement of one evidence value (sets and orbits, no index walks)"""
    try:
        n,E,mode,c=v;m=len(E)
        if type(n) is not int or type(E) is not tuple or any(type(e) is not tuple or len(e)!=2 or any(type(x) is not int or x>=n for x in e) for e in E): return False
        if mode==0:
            R,Dd,F,A=c
            if sorted(d for r in R for d in r)!=list(range(2*m)) or len(R)!=n: return False
            if any(set(r)!=set(w) for r,w in zip(R,darts(n,E))) or not spherical(n,E,R): return False
            O=orbits(R,m); canon=lambda f: f[f.index(min(f)):]+f[:f.index(min(f))]
            if sorted(canon(tuple(f)) for f in F)!=sorted(canon(f) for f in O): return False
            if cert(n,E,R,F)[3][1]!=Dd or len(A)!=n: return False
            lab=comps(n,E);rt={}
            for u in range(n):
                r,d,p=A[u]
                if rt.setdefault(lab[u],r)!=r or lab[r]!=lab[u]: return False
                if (u==r)!=(d==0) or type(d) is not int: return False
                if d==0:
                    if p!=m:return False
                else:
                    a,b=E[p];w=b if a==u else a if b==u else None
                    if w is None or w==u or A[w][1]!=d-1:return False
            return True
        k,pairs=((5,P5),(6,P33))[mode-1];B,P,O=c
        if len(B)!=k or len(set(B))!=k or len(P)!=len(pairs):return False
        own=[(0,0)]*n
        for i,b in enumerate(B):own[b]=(1,i)
        inner=[]
        for p,((V,I),(a,b)) in enumerate(zip(P,pairs)):
            if not I or len(V)!=len(I)+1 or V[0]!=B[a] or V[-1]!=B[b]:return False
            for x,y,i in zip(V,V[1:],I):
                if x==y or set(E[i])!={x,y}:return False
            for j in range(1,len(V)-1):own[V[j]]=(p+2,j);inner.append(V[j])
        return len(set(inner)|set(B))==k+len(inner) and tuple(own)==O
    except (TypeError,ValueError,IndexError,KeyError): return False
T=lambda x:tuple(map(T,x)) if isinstance(x,(list,tuple)) and not isinstance(x,C) else x
def sweep(e,vs,cnt,lab,truth=None):
    for v,r in zip(vs,e.many(vs)):
        a=bool(ok(r)); w=valid(v)
        assert r['st']=='ok',(lab,v,r)
        cnt[lab,'accept' if a else 'refuse']+=1
        if a!=w or (truth is not None and a and not truth): cnt[lab,'WRONG']+=1; print('WRONG',lab,a,w,v) if cnt[lab,'WRONG']<4 else 0
def simple_graphs(n):
    P=list(combinations(range(n),2))
    for k in range(1<<len(P)): yield tuple(P[i] for i in range(len(P)) if k>>i&1)
def partA(c):
    want={0:1,1:1,2:2,3:8,4:64,5:1023,6:32071}   # labelled planar graphs, OEIS A066537
    for n,w in want.items(): c['oracle n=%d'%n,'planar=%d want %d'%(sum(minorplanar(simple(n,E)) for E in simple_graphs(n)),w)]+=1
    for n in range(5):   # second method: some rotation system is spherical
        for E in simple_graphs(n):
            c['oracle agree',minorplanar(simple(n,E))==any(spherical(n,list(E),R) for R in cyclic(n,E))]+=1
def honest(n,E): 
    E=list(E)
    if minorplanar(simple(n,E)): return cert(n,E,embed(n,E)),True
    return ksearch(n,E),False
def partB(e,c,maxn,rng):
    buf=[]
    def flush():
        for (v,p),r in zip(buf,e.many([b[0] for b in buf])):
            assert v is not None; good=ok(r)==('0' if p else str(v[2]))
            c[('complete',v[0],'planar' if p else 'K%d'%v[2]),good and valid(v)]+=1
        buf.clear()
    for n in range(maxn+1):
        for E in simple_graphs(n):
            E=[x if rng.random()<.5 else x[::-1] for x in E];rng.shuffle(E);buf.append(honest(n,E))
            if len(buf)>200:flush()
    flush()
    for n,m in [(n,m) for n in range(1,4) for m in range(5)]+[(4,1),(4,2),(4,3)]:
        for E in multigraphs(n,m):
            buf.append(honest(n,E))
            if len(buf)>200:flush()
    flush()
    for _ in range(3000): # K5/K33 with random junk multi-edges, loops, isolates, subdivisions
        base=rng.choice((P5,P33));E=[list(x) for x in base];n=max(map(max,E))+1
        for _ in range(rng.randrange(4)):
            i=rng.randrange(len(E));u,v=E[i];E[i]=[u,n];E.append([n,v]);n+=1
        n+=rng.randrange(3)
        for _ in range(rng.randrange(5)):E.append([rng.randrange(n),rng.randrange(n)])
        lab=list(range(n));rng.shuffle(lab);E=[(lab[a],lab[b]) for a,b in E];rng.shuffle(E)
        v=ksearch(n,E);assert v is not None;buf.append((v,False))
        if len(buf)>200:flush()
    flush()
def fakes(n,E,R,rng):
    """evidence for a false planar claim with every count adjusted so that Euler holds"""
    m=len(E);F=orbits(R,m);want=m-n+2*len(set(comps(n,E)))-sum(1 for r in darts(n,E) if not r)
    yield cert(n,E,R,F)
    G=list(F)                                   # split orbits, all indices made consistent
    while len(G)<want:
        i=rng.choice([i for i in range(len(G)) if len(G[i])>1]);f=G.pop(i);k=rng.randrange(1,len(f));G+=[f[:k],f[k:]]
    yield cert(n,E,R,G)
    k=want-len(F);h=cert(n,E,R,F)
    yield T(cert(n,E,R,F+[()]*k)); yield T(cert(n,E,R,F+[F[0]]*k)); yield T(cert(n,E,R,[F[0]]*k+F)) # empty faces, repeated orbits
    yield T(cert(n,E,R,F+[(rng.randrange(2*m),) for _ in range(k)]))
    p=list(range(2*m));rng.shuffle(p);cut=sorted(rng.sample(range(1,2*m),want-1));G=[tuple(p[a:b]) for a,b in zip([0]+cut,cut+[2*m])] # random partition of darts
    yield cert(n,E,R,G)
    # forests: every vertex its own root; two labels; wrong root; F/labels chosen so that sums would fit
    yield h[:3]+(h[3][:3]+(tuple((v,0,m) for v in range(n)),),)
    A=list(h[3][3]);u=rng.randrange(n);A[u]=(u,0,m);yield h[:3]+(h[3][:3]+(tuple(A),),)
    yield h[:3]+(h[3][:3]+(tuple((0,A_[1],A_[2]) for A_ in h[3][3][1:]+h[3][3][:1]),),)
    # rotation of an edge-deleted planar subgraph, the missing edge's darts squeezed in / pointing at others
    i=rng.randrange(m);R2=[tuple(d for d in r if d>>1!=i) for r in R];O2=[tuple(d for d in f) for f in orbits_partial(R2)]
    Dd=[list(x) for x in cert(n,E,R,F)[3][1]]
    for r,x in enumerate(R2):
        for j,d in enumerate(x):Dd[d][0]=r;Dd[d][1]=j
    for a,f in enumerate(O2):
        for b,d in enumerate(f):Dd[d][2]=a;Dd[d][3]=b
    yield (n,tuple(E),0,(T(R2),T(Dd),T(O2),h[3][3]))
    # false twins: faces are any partition into the wanted number, twin chosen so that every face step looks right
    for GG in (G,): 
        v=cert(n,E,R,GG);inv={r[(j+1)%len(r)]:r[j] for r in R for j in range(len(r))};Dd=[list(x) for x in v[3][1]]
        for f in GG:
            for a,d in enumerate(f):Dd[d][4]=inv[f[(a+1)%len(f)]]
        yield v[:3]+((v[3][0],T(Dd),v[3][2],v[3][3]),)
    nx={d:r[(j+1)%len(r)] for r in R for j,d in enumerate(r)}   # the same with false twins on even (odd) darts only
    for par in (0,1):
        phi={d:nx[d^1] for d in nx};mv=[d for d in phi if d%2==par]
        def cyc(p):
            left=set(p);o=[]
            while left:
                s=d=min(left);f=[]
                while True:
                    f.append(d);left.discard(d);d=p[d]
                    if d==s:break
                o.append(tuple(f))
            return o
        for _ in range(400):
            k=len(cyc(phi))
            if k==want:break
            a,b_=rng.sample(mv,2) if len(mv)>1 else (mv[0],mv[0]);phi[a],phi[b_]=phi[b_],phi[a]
            if len(cyc(phi))<k:phi[a],phi[b_]=phi[b_],phi[a]
        v=cert(n,E,R,cyc(phi));Dd=[list(x) for x in v[3][1]]
        for d in mv:Dd[d][4]=inv[phi[d]]
        yield v[:3]+((v[3][0],T(Dd),v[3][2],v[3][3]),)
    yield from masked(n,E,R)
def masked(n,E,R):
    """hide the missing Euler number of a non-spherical part behind extra spherical parts that carry the SAME root label"""
    m=len(E);F=orbits(R,m);x=2*len(set(comps(n,E)))-sum(1 for r in darts(n,E) if not r)-(n-m+len(F)) # deficit
    if x<=0: return
    e_=lambda k,extra:tuple(E)+tuple(extra)
    base=forest(n,E)
    # isolated vertices (Euler 1 each) labelled 0 : depth 0; or claiming edge 0 / a parent at vertex 0
    N=n+x;M=m;Rn=T(R)+((),)*x
    for row in ((0,0,M),(0,1,0),(0,1,min(M,1))): yield cert(N,E,Rn,F,tuple((a,b,(M if b==0 else c)) for a,b,c in base)+(row,)*x)
    # disjoint edges (Euler 2 each) whose two ends name each other as parent; or whose root row carries label 0
    if x%2==0:
        k=x//2;E2=e_(0,[(n+2*i,n+2*i+1) for i in range(k)]);R2=T(R)+tuple((2*(m+i)+s,) for i in range(k) for s in (0,1));F2=orbits(R2,m+k)
        fix=tuple((a,b,(m+k if b==0 else c)) for a,b,c in base)
        for r1,r2 in (((0,1),(0,1)),((0,0),(0,1)),((0,1),(0,2))):
            yield cert(n+2*k,E2,R2,F2,fix+tuple((a,b,(m+k if b==0 else m+i)) for i in range(k) for a,b in (r1,r2)))
        # loops: a vertex with a loop that is its own parent
        E3=e_(0,[(n+i,n+i) for i in range(k)]);R3=T(R)+tuple((2*(m+i),2*(m+i)+1) for i in range(k));F3=orbits(R3,m+k)
        yield cert(n+k,E3,R3,F3,fix+tuple((0,1,m+i) for i in range(k)))
def orbits_partial(R):
    nx={d:r[(i+1)%len(r)] for r in R for i,d in enumerate(r)};left=set(nx);F=[]
    while left:
        d=s=min(left);f=[]
        while True:
            f.append(d);left.discard(d);d=nx[d^1]
            if d==s:break
        F.append(tuple(f))
    return F
def partC(e,c,rng):
    H=dict(K5=(5,list(P5)),K33=(6,list(P33)),K5loop=(5,[(1,1)]+list(P5)))
    for k in ('K5','K33'):
        n,E=H[k];buf=[]
        for R in cyclic(n,E):
            assert not spherical(n,E,R); buf+=list(fakes(n,E,R,rng))
            if len(buf)>400: sweep(e,buf,c,'fake '+k,False);buf=[]
        sweep(e,buf,c,'fake '+k,False)
    buf=[]
    for _ in range(6000):  # random nonplanar: K5/K33 with junk and a disjoint planar partner to hide the deficit in the sum of Eulers
        base=rng.choice((P5,P33));E=[tuple(x) for x in base];n=max(map(max,E))+1
        for _ in range(rng.randrange(4)): E+=[(n,n+1)]*rng.randrange(1,4)+[(n,n)]*rng.randrange(2);n+=2
        n+=rng.randrange(2);R=[rng.sample(r,len(r)) for r in darts(n,E)]; buf+=list(fakes(n,E,R,rng))
        if len(buf)>400: sweep(e,buf,c,'fake mixed',False);buf=[]
    sweep(e,buf,c,'fake mixed',False)
def places(v,p=()):
    yield p,v
    if type(v) is tuple:
        for i,a in enumerate(v): yield from places(a,p+(i,))
def put(v,p,x): return x if not p else v[:p[0]]+(put(v[p[0]],p[1:],x),)+v[p[0]+1:]
def edits(v,rng):
    for p,x in places(v):
        if type(x) is int:
            for y in range(max(v[0],2*len(v[1]))+3):
                if y!=x: yield p,y
            yield p,();yield p,C(('truth',1,()))
        else:
            yield p,0;yield p,C(('option',0,()));yield p,x+(0,);yield p,x+((),)
            if x: yield p,x[:-1];yield p,x[1:];yield p,x+x[:1];yield p,x[1:]+x[:1];yield p,x[::-1]
            for i in range(len(x)-1): yield p,x[:i]+(x[i+1],x[i])+x[i+2:]
def partD(e,c,rng,nd):
    base=[]
    for n,m in ((0,0),(1,0),(3,0),(1,1),(2,1),(1,2),(2,2),(3,2),(2,3),(3,3)):
        base+=[honest(n,E)[0] for E in multigraphs(n,m)]
    base+=[kcert(5,list(P5),1,range(5),P5),kcert(6,list(P33),2,range(6),P33),ksearch(7,[(0,5),(5,1),(5,6)]+list(P5)[1:]+[(0,0)]),ksearch(8,[(0,6),(6,3),(3,7)]+list(P33)[1:])]
    c['mutation bases',len(base)]+=1
    for v in base: sweep(e,[put(v,p,x) for p,x in edits(v,rng)],c,'single edit')
    for _ in range(nd//400):
        buf=[]
        for _ in range(400):
            v=rng.choice(base)
            for _ in range(rng.choice((2,2,3))):
                L=[q for q in places(v) if type(v) is tuple and len(v)==4]
                if not L:break
                p,x=rng.choice(L)
                try: ed=[z for z in [(p,x+1),(p,max(0,x-1)),(p,rng.randrange(8))]] if type(x) is int else [(p,x[::-1]),(p,x[1:]+x[:1]),(p,x+x[-1:]),(p,x[:-1])]
                except TypeError: break
                if p: v=put(v,*rng.choice(ed))
            buf.append(v)
        sweep(e,buf,c,'double/triple edit')
if __name__=='__main__':
    rng=random.Random(359);e=Eng();c=Counter();t=time.time()
    for k in sys.argv[1]:
        if k=='a':partA(c)
        if k=='b':partB(e,c,6,rng)
        if k=='c':partC(e,c,rng)
        if k=='d':partD(e,c,rng,200000)
        print(k,round(time.time()-t),'s',flush=True)
    for k,v in sorted(c.items(),key=str):print(k,v)

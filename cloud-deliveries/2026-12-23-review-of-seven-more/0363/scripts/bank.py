"""Adversary bank: honest and best-effort dishonest certificates for all small codes, forged so that ONE guard is what refuses them,
plus every single replacement/deletion/insertion on small certificates. Deterministic. bank(w) -> list of objects, small first."""
import itertools,random
from lib import *
from spec import *
ATOM=[0,1,2,3,4,5,7,(),(0,),(1,),(0,0),(0,1),NONE,Case(('truth',1,())),Case(('truth',0,())),Case(('code',2,())),Case(('option',1,1)),((),())]
def put(x,p,y):return y if not p else x[:p[0]]+(put(x[p[0]],p[1:],y),)+x[p[0]+1:]
def paths(x,p=()):
    yield p,x
    if type(x)==tuple:
        for i,y in enumerate(x):yield from paths(y,p+(i,))
def singles(o,seq=True):
    for p,x in paths(o):
        for a in ATOM:
            if txt(a)!=txt(x):yield put(o,p,a)
        if type(x)==tuple and seq:
            for i in range(len(x)):
                yield put(o,p,x[:i]+x[i+1:]);yield put(o,p,x[:i]+(x[i],)+x[i:])
                if i:yield put(o,p,x[:i-1]+(x[i],x[i-1])+x[i+1:])
            for a in (0,1,(),NONE):yield put(o,p,x+(a,))
def forge(H,n,q,t):
    """tables for H that may hold non-binary entries or collide: right one, one with collisions dropped, relabelled, with set repeated"""
    Q=[I for l in range(t+1) for I in itertools.combinations(range(n),l)]
    def par(r,I):
        p=0
        for i in I:p=0 if p==r[i] else 1       # what the program's xor does also on entries >1
        return p
    def sy(I):
        a=0
        for r in H:a=2*a+par(r,I)
        return a
    def pack(Q,s):
        R=sorted(range(len(Q)),key=lambda i:s[i]);pos=[0]*len(Q)
        for a,i in enumerate(R):pos[i]=a
        return (H,q,t,tuple((I,s[i],pos[i]) for i,I in enumerate(Q)),tuple(R))
    s=[sy(I) for I in Q];yield pack(Q,s)
    if len(set(s))<len(s):
        K=[];z=set()
        for I,a in zip(Q,s):
            if a not in z:z.add(a);K.append(I)
        yield pack(K,[sy(I) for I in K])                      # colliding subsets left out
        yield pack(Q,list(range(len(Q))))                     # syndromes invented
        E=pack(Q,s);yield E[:3]+(tuple((I,a,0) for I,a,_ in E[3]),(0,)*len(E[4]))
        m=[s.index(a) for a in s];A=pack(K,[sy(I) for I in K])
        kp={I:r for I,r in zip(K,A[3])}                       # sorted list only over the distinct ones, positions of the twin
        ix=[Q.index(K[j]) for j in A[4]]
        yield H,q,t,tuple((I,s[i],ix.index(m[i])) for i,I in enumerate(Q)),tuple(ix)
        yield H,q,t,tuple((I,s[i],ix.index(m[i])) for i,I in enumerate(Q)),tuple(ix+[ix[-1]]*(len(Q)-len(ix)))
        yield H,q,t,tuple((I,s[i],ix.index(m[i])) for i,I in enumerate(Q)),tuple(ix+[len(Q)]*(len(Q)-len(ix)))
    if len(Q)>1:yield pack(Q[:-1],s[:-1]);yield pack(Q[:1],s[:1])
    yield H,q,t,(),()
def lows(M,n,d,big):
    D=dual(M,n);rows=[tuple(vec(h,n) for h in D),(),tuple(vec(1<<i,n) for i in range(n)),tuple(vec(h,n) for h in D[:-1])]
    base=len(rows)
    if n<=3 and big:rows+=[tuple(x) for r in (1,2) for x in itertools.product(itertools.product(range(3),repeat=n),repeat=r)]
    for H,small in dict(reversed([(H,i<base) for i,H in enumerate(rows)])).items():
        for q in range(0,d+2):
            for t in range(0,min(n+2,4)):
                if (2*t+q==d and q in(1,2,4)) if not small else 2*t+q in(d,d+1,d-1) or t>n:yield from forge(H,n,q,t)
def bank(w='p'):
    out={}
    def add(o):out.setdefault(txt(o),o)
    codes=[(m,n,M) for m in range(3) for n in range(5) for M in itertools.combinations_with_replacement(range(1<<n),m)]
    codes+=[(3,3,M) for M in itertools.combinations_with_replacement(range(8),3)]
    for m,n,M in codes:
        G=tuple(vec(g,n) for g in M);sp=span(M);W=tuple(vec(x,n) for x in sp);dm=mind(M) or 0
        for c,x in enumerate(sp):
            d=pc(x);wi=(vec(c,m),vec(x,n))
            if w=='p':
                for dd in {d,d+1,0,n+1}:
                    add((n,G,dd,1,wi,()));add((n,G,dd,0,wi,W));add((n,G,dd,3,wi,()))
                    lowz=tuple(v if sum(v)>=dd else (0,)*n for v in W);add((n,G,dd,0,wi,lowz))
                    for k in range(len(W)+1):add((n,G,dd,0,wi,W[:k]))
                    add((n,G,dd,0,wi,W+W[:1]));add((n,G,dd,0,wi,()))
                    for v in range(1<<n):add((n,G,dd,0,wi,tuple(vec(y^v,n) for y in sp)))
                if n:
                    add((n,G,1,0,(vec(c,m),(1,)+(0,)*(n-1)),W));add((n,G,n,0,(vec(c,m),(1,)*n),W))
                if n<=3 or m==1:
                    for e in lows(M,n,d,m==2):add((n,G,d,2,wi,e))
            else:
                X=extm(M,n)
                for Y in {tuple(X),tuple(M),tuple(x|1<<n for x in M),tuple(x^1<<n for x in X),(0,)*m,tuple([(1<<(n+1))-1]*m)}:
                    if n<=3:
                        for e in lows(list(Y),n+1,d+1,False):add((n,G,d,4,wi,(tuple(vec(y,n+1) for y in Y),e)))
        if w=='p':
            add((n,G,0,3,(),()));add((n,G,1,3,(),()))
    # non-binary / wrong-shape generator rows and witnesses, consistent otherwise
    if w=='p':
        for n in range(3):
            for m in range(3):
                for G in itertools.product(itertools.product(range(3),repeat=n),repeat=m):
                    for co in itertools.product(range(3),repeat=m):
                        for wd in itertools.product(range(3),repeat=n):
                            add((n,G,sum(wd),1,(co,wd),()));add((n,G,sum(wd)+1,1,(co,wd),()));add((n,G,sum(wd),2,(co,wd),((),max(sum(wd),1),0,(((),0,0),),(0,))))
                            if m==1:
                                for a in ((0,)*n,G[0]):add((n,G,sum(wd),0,(co,wd),((0,)*n,a)))
    # all single field changes
    seeds=[]
    for M,n in (((),2),((0,),1),((1,),1),((3,),2),((1,1),1),((3,3),2),((7,),3),((3,5),3)):
        d=mind(M) or 0;G=tuple(vec(g,n) for g in M)
        if w=='p':
            if not d:seeds.append((n,G,0,3,(),()));continue
            seeds+=[plain(M,n,d),(n,G,d+1,1,wit(M,n,d),())]
            for q in(1,2,4):
                if d>=q and (d-q)%2==0:
                    H=dual(M,n);o=(n,G,d,2,wit(M,n,d),strong(H,n,q,(d-q)//2))
                    if spec(o)==2:seeds.append(o)
        elif d:
            X=extm(M,n)
            for q in(1,2,4):
                if d+1>=q and (d+1-q)%2==0:
                    o=(n,G,d,4,wit(M,n,d),(tuple(vec(x,n+1) for x in X),strong(dual(X,n+1),n+1,q,(d+1-q)//2)))
                    if spec(o,'x')==4:seeds.append(o)
    for o in seeds:
        add(o)
        for y in singles(o):add(y)
    # pairs of changes, drawn with seed
    r=random.Random(363)
    for o in seeds:
        P=[p for p,_ in paths(o)]
        for _ in range(4000):
            y=put(o,r.choice(P),r.choice(ATOM));Q=[p for p,_ in paths(y)];add(put(y,r.choice(Q),r.choice(ATOM)))
    return [out[k] for k in sorted(out,key=lambda k:(len(k),k))]
if __name__=='__main__':
    import collections
    for w in 'px':
        b=bank(w);r=fast(b,w,None,0,3000000);c=collections.Counter()
        for o,a in zip(b,r):
            s=spec(o,w);g=int(a[0][4:]) if a[0].startswith('code') else None
            k='accepted' if g is not None else a[0] if a[0].startswith('stop') else a[4]
            c[k,'as specified' if g==s else 'AGAINST SPEC']+=1
            if g is not None and truth(o,g) is not True:c['FALSE CLAIM ACCEPTED']+=1;print('FALSE',txt(o),a)
            if g!=s and c[k,'AGAINST SPEC']<4:print('AGAINST',txt(o),a,s)
        print(w,len(b),dict(c),flush=True)
        with open(B+'/bank_'+w+'.txt','w') as f:
            for o in b:
                s=spec(o,w);f.write('%s %s %s\n'%('-' if s is None else s,''.join('T' if truth(o,j) else 'n' if truth(o,j) is None else 'F' for j in range(5)),txt(o)))
        del b,r

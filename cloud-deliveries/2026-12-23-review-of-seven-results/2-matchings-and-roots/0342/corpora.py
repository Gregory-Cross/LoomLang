"""The four families of inputs. Each yields offers; `rows` needs the program itself to see which first rows pass."""
from common import *
ENDS=[MINF,fin(-1),fin(Q(-1,2)),fin(0),fin(1),fin(Q(3,2)),PINF]
def counts(deg=3,h=2,ends=ENDS,ks=5):
    """right chains, every count 0..ks-1, every pair of ends, also equal, reversed and half lines"""
    for p in itertools.product(range(-h,h+1),repeat=deg+1):
        p=trim(p)
        if p:
            c=chain(p)
            for x in ends:
                for y in ends:
                    for k in range(ks): yield offer(p,x,y,c,k)
LISTS=lambda h:[()]+[poly(l) for n in(1,2) for l in itertools.product(range(-h,h+1),repeat=n)]   # last entry may be 0: a fault
def rows(run,ps,h=2,ab=3,depth=3,stat=None):
    """depth first over all rows a,b < ab, q and r lists of length <= 2 with entries -h..h; a row is kept when s_verify goes past it"""
    ns=run.ns;orig=ns['f_s_verify'];seen=[]
    box=[(a,b,q,r) for a in range(ab) for b in range(ab) for q in LISTS(h) for r in LISTS(h)]
    def spy(a,b,s): seen.append((a,b));return 0
    def passes(a,b,t):                               # does the row lead to a further call, or end the chain well?
        ns['f_s_verify']=spy;seen.clear()
        try: v=orig(a,b,(t,()))
        finally: ns['f_s_verify']=orig
        return bool(seen) or v==1
    def go(a,b,pre,left):
        yield pre
        if left and type(b) is tuple and b!=():
            for t in box:
                if stat is not None: stat['rows tried']+=1
                if passes(a,b,t):
                    if stat is not None: stat['rows that pass']+=1
                    yield from go(b,t[3],pre+[t],left-1)
    for p in ps:
        pp=poly(p)
        for ch in go(pp,poly(dif(p)),[],depth):
            for x,y in ((MINF,PINF),(fin(-1),fin(1)),(fin(0),fin(1)),(fin(Q(-1,2)),fin(2))):
                for k in range(4): yield (pp,x,y,lst(ch),k)
ODD=[0,1,2,(),(0,),(0,0),(1,()),(z(0),()),(z(-1),()),(z(1),(z(0),())),z(0),z(1),z(-1),z(2),K('zrow',0,()),K('zrow',1,z(0)),NONE,K('truth',1,()),K('sturm',0,0),(0,z(1),0),(0,z(0),1),(2,z(0),1),(3,z(0),1),(1,1,poly([1]),()),(((1,1,poly([1]),())),())]
def places(x):
    yield from ODD
    if type(x) is K:
        for y in places(x.v): yield K(x.ch,x.t,y)
        yield K('truth',1,x.v)
    elif type(x) is tuple:
        yield x+(0,)
        for i,a in enumerate(x):
            for y in places(a): yield x[:i]+(y,)+x[i+1:]
def odd(ps=([],[1],[0,1],[1,1],[1,0,1],[0,0,1],[-1,0,1],[1,-2,1],[0,-1,0,1])):
    """right offers with k and k+1; at every place of the value, one odd value"""
    for p in ps:
        for x,y in ((MINF,PINF),(fin(0),fin(1)),(fin(1),fin(2))):
            for k in range(3): yield from places(offer(p,x,y,chain(p) if p else [],k))
    # polynomials with a last coefficient 0, or with 0 as a coefficient list, with rows from the same division
    for p in itertools.product(range(-1,2),repeat=3):
        for x,y in ((MINF,PINF),(fin(-1),fin(1))):
            for rs in ([],chain(trim(p)) if trim(p) else []):
                for k in range(3): yield offer(p,x,y,rs,k)
def big(n,seed=342):
    """larger ones: degree up to 7, coefficients up to 40 bits, random right scalings, then 0-3 changes"""
    rng=random.Random(seed)
    def mul(a,b):
        c=[0]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b): c[i+j]+=x*y
        return c
    for _ in range(n):
        if rng.random()<.5: p=trim([rng.randrange(-9,10) for _ in range(rng.randrange(1,6))])
        else:
            p=[rng.choice((-1,1,2))];w=rng.choice((3,3,2**12))
            for _ in range(rng.randrange(1,6)): p=mul(p,[rng.randrange(-w,w+1),rng.choice((1,2,-1))])
            if rng.random()<.3: p=mul(p,[1,0,1])
        if not p: continue
        c=[list(r) for r in chain(p,rng)]
        pts=[Q(rng.randrange(-12,13),rng.randrange(1,4)) for _ in range(2)]
        X,Y=sorted(pts);x,y=(fin(X),fin(Y))
        if rng.random()<.4: x,y,X,Y=MINF,PINF,None,None
        k=roots(tuple(p),X,Y)
        yield 'good' if X is None or X<Y else 'empty interval',offer(p,x,y,c,k)
        for _ in range(12):
            d=[[a,b,list(q),list(r)] for a,b,q,r in c];kk=k
            for _ in range(rng.randrange(1,4)):
                w=rng.randrange(8)
                if w==0: kk=max(0,kk+rng.choice((-2,-1,1,2)))
                elif not d: d.append([1,1,[1],[]])
                else:
                    i=rng.randrange(len(d));t=d[i]
                    if w==1: t[0]=max(0,t[0]+rng.choice((-1,1)))
                    elif w==2: t[1]=max(0,t[1]+rng.choice((-1,1)))
                    elif w==3 and t[2]: j=rng.randrange(len(t[2]));t[2][j]+=rng.choice((-1,1))
                    elif w==4 and t[3]: j=rng.randrange(len(t[3]));t[3][j]+=rng.choice((-1,1))
                    elif w==5: t[3]=[-v for v in t[3]]          # wrong sign of the remainder: identity needs -b
                    elif w==6: d.pop(i)
                    else: d=d[:i+1]
            yield 'changed',offer(p,x,y,d,kk)

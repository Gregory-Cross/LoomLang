"""Search for accepted wrong certificates. usage: search.py box|three|random  [plant]
box:   m,n<=2, all graphs, both forms, both kinds, all certificates with mate 0..n+1 (0..m+1), mark 0..2
three: m,n<=3 with m=3 or n=3: every certificate with mate 0..n, mark 0..1 goes through the two side walks (the graph is no argument of them);
       every one that passes is run on every graph, both forms
random: graphs up to 7x7, right certificates and changed ones
plant: remove site s092 of `certificate` (sizes |M| = |C|), the search must then report"""
from common import *
import time
from collections import Counter
mode=sys.argv[1];P=PROG
if len(sys.argv)>2: P=splice(PROG,'certificate','s092',[b for t,b in PROG['definitions']['certificate']['sites']['s092'][3] if t==1][0])
run=Fast(P,CONST,memo=('side',));cnt=Counter();bad=[];best={}
def one(x,wantcomplete=None):
    v=run.main(x);cnt['runs']+=1
    k=1 if v==LARGEST else 2 if v==NOCOMP else 0
    t=meaning(x)
    if k:
        cnt['accepted '+str(v.ch)]+=1
        if k!=x[3].t+1 or t is None or not t[0]:
            cnt['FALSE ACCEPT']+=1
            if len(bad)<3: bad.append(show(x))
    else:
        cnt['refused, '+('input not well formed' if t is None else 'claim false' if not t[0] else 'claim true, certificate no proof' if not t[1] else 'GOOD CERTIFICATE')]+=1
    if t and bool(k)!=bool(t[1]): cnt['DIFFERS FROM THE SET DEFINITION']+=1
    return k
t0=time.time()
if mode=='box':
    for m,n in itertools.product(range(3),repeat=2):
        sa=list(itertools.product(range(n+2),range(3)));sb=list(itertools.product(range(m+2),range(3)))
        for E in graphs_of(m,n):
            got=set()
            for A in itertools.product(sa,repeat=m):
                for B in itertools.product(sb,repeat=n):
                    for kind in(0,1):
                        for sp in (0,1):
                            if one(obj(m,n,E,sp,kind,A,B)): got.add((kind,sp))
            size=nu(tuple(tuple(sorted(j for a,j in E if a==i)) for i in range(1,m+1)))
            want={(0,0),(0,1)}|({(1,0),(1,1)} if size<m else set())
            cnt['graphs']+=1;cnt['graphs with exactly the right accepted claims']+=got==want
if mode=='three':
    side=run.ns['f_side']
    for m,n in itertools.product(range(4),repeat=2):
        if max(m,n)<3: continue
        sa=list(itertools.product(range(n+1),range(2)));sb=list(itertools.product(range(m+1),range(2)));keep=[]
        for kind in(0,1):
            for A in itertools.product(sa,repeat=m):
                for B in itertools.product(sb,repeat=n):
                    cnt['certificates']+=1
                    if type(run.ns['f_side'].__wrapped__(A,B,m,n,0,kind,0,0)) is tuple and type(run.ns['f_side'].__wrapped__(B,A,n,m,0,kind,0,0)) is tuple: keep.append((kind,A,B))
        cnt['certificates past both side walks']+=len(keep)
        for E in graphs_of(m,n):
            got=set()
            for kind,A,B in keep:
                for sp in(0,1):
                    if one(obj(m,n,E,sp,kind,A,B)): got.add((kind,sp))
            size=nu(tuple(tuple(sorted(j for a,j in E if a==i)) for i in range(1,m+1)))
            cnt['graphs']+=1;cnt['graphs with exactly the right accepted claims']+=got=={(0,0),(0,1)}|({(1,0),(1,1)} if size<m else set())
if mode=='random':
    rng=random.Random(330)
    def best_cert(m,n,E):              # by trying all covers: smallest cover, then a matching of that size
        V=[('L',i) for i in range(1,m+1)]+[('R',j) for j in range(1,n+1)]
        for k in range(len(V)+1):
            for C in itertools.combinations(V,k):
                if all(('L',i) in C or ('R',j) in C for i,j in E):
                    def go(i,used):
                        if len(used)==k: return used
                        if i>m: return None
                        for j in range(1,n+1):
                            if (i,j) in E and j not in used.values():
                                r=go(i+1,{**used,i:j})
                                if r is not None: return r
                        return go(i+1,used)
                    M=go(1,{});inv={j:i for i,j in M.items()}
                    return [(M.get(i,0),int(('L',i) in C)) for i in range(1,m+1)],[(inv.get(j,0),int(('R',j) in C)) for j in range(1,n+1)]
    for _ in range(1500):
        m,n=rng.randrange(7),rng.randrange(7);p=rng.random()
        E=frozenset((i,j) for i in range(1,m+1) for j in range(1,n+1) if rng.random()<p)
        A,B=best_cert(m,n,E);size=sum(a>0 for a,_ in A)
        # Hall set: vertices from which ... found by trying all S
        H=None
        for S in itertools.chain.from_iterable(itertools.combinations(range(1,m+1),k) for k in range(m+1)):
            T={j for i,j in E if i in S}
            if len(T)<len(S): H=([(0,int(i in S)) for i in range(1,m+1)],[(0,int(j in T)) for j in range(1,n+1)]);break
        assert (H is not None)==(size<m)
        for kind,c in ((0,(A,B)),(1,H)):
            if c is None: continue
            for sp in(0,1):
                cnt['good certificates']+=1;cnt['good certificates accepted']+=one(obj(m,n,E,sp,kind,*c))==kind+1
            for _ in range(60):
                a,b=list(c[0]),list(c[1]);G=set(E)
                for _ in range(rng.choice((1,1,2,3,4))):
                    w=rng.randrange(5);L=rng.choice((a,b))
                    if w<2 and L: i=rng.randrange(len(L));L[i]=(L[i][0],1-L[i][1])
                    elif w==2 and L: i=rng.randrange(len(L));L[i]=(rng.randrange(max(m,n)+1),L[i][1])
                    elif w==3 and a and b:      # a new pair, set on both sides
                        i,j=rng.randrange(m),rng.randrange(n);a[i]=(j+1,a[i][1]);b[j]=(i+1,b[j][1])
                    elif w==4 and m and n: G^={(rng.randrange(1,m+1),rng.randrange(1,n+1))}
                one(obj(m,n,frozenset(G),rng.randrange(2),kind,a,b))
print(mode,'planted' if len(sys.argv)>2 else 'as delivered');[print(f'  {k}: {v}') for k,v in sorted(cnt.items())]
print('  false accepts:',bad or 'none');print('seconds',round(time.time()-t0),file=sys.stderr)

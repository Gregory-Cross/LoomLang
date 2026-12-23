"""Bound of PRICE.md rebuilt from the program; checked on accepted inputs; path frontier; Nim; native sample. usage: price.py SRC"""
from common import *
from small import rows,game,mutate
import itertools,random
D=PROGRAM['definitions']; b=lambda n:n.bit_length() or 1
calls={d:[s[1] for s in x['sites'].values() if s[0]=='call'] for d,x in D.items()}
loops={d for d in D if d in calls[d]}
def reach(d,seen=()):   # is there any other recursion?
    assert d not in seen; [reach(c,seen+(d,)) for c in calls[d] if c not in loops]
[reach(d) for d in D if d not in loops]
K={}
def block(d): return len(D[d]['sites'])+sum(block(c) for c in calls[d] if c not in loops)
K={d:block(d) for d in sorted(loops|{'check'})}
assert K==json.load(open(os.path.join(SRC,'BLOCKS.json'))); print('blocks',K,'loops',sorted(loops))
prims={(s[1]) for x in D.values() for s in x['sites'].values() if s[0]=='prim'}; print('primitive operations',prims,'tuple sites',sum(s[0]=='tuple' for x in D.values() for s in x['sites'].values()))
def bound(x):
    R,C,s,w=x; n=len(R); m=sum(len(r[2]) for r in R); B=b(n+1)+2
    E=1+K['check']+(n+1)*(K['graphScan']+K['certScan']+K['proofScan'])+(m+n)*(K['movesValid']+K['allWin']+K['allDraw'])
    return E*(5*B+4+4*b(4*B+4)),E*(B+1),E
# every event price allowed on fields <= n+1 is under U(B), worked out for all widths
def pr(op,x,y):
    k=max(x,y); p=4*b(2*(x+y+2)); return {'add':x+y+3*(k+1)+p,'sub':2*x+y+2*(k+1)+p,'compare':x+y+4+p+(2*k if x==y else 0)}[op]
for B in range(3,400):
    U=5*B+4+4*b(4*B+4); assert all(pr(o,x,y)<=U for o in prims for x in range(1,B+1) for y in (range(1,B+1) if B<40 else (1,x,B)))
P=prog(); worst=[0,0,0]; cnt=0
def chk(x):
    global cnt
    r=P.run(x); 
    if not verdict(r): return r
    q=bound(x); cnt+=1; assert r[2]<=q[0] and r[3]<=q[1] and r[4]<=q[2],x
    for i in range(3): worst[i]=max(worst[i],r[2+i]/q[i])
    return r
for n in (1,2):
    for R in itertools.product(rows(n),repeat=n):
        for s in range(n): chk((R,cert(R),s,values(R)[s]))
rnd=random.Random(9)
for q in range(12000):
    n=rnd.choice((3,5,8,20,60)); R=game(rnd,n); chk((R,cert(R),0,values(R)[0]))
for n in (4,16,40): R=tuple((1+i%2,0,tuple(range(n))) for i in range(n)); chk((R,cert(R),0,values(R)[0]))    # all moves
print('accepted inputs under the bound',cnt,'largest part of the bound used W,C,E',[round(w,3) for w in worst])
def path(n): return (((1,1,()),)+tuple((1,0,(i-1,)) for i in range(1,n)),((1,0,n),)+tuple((1,i,0) for i in range(1,n)),n-1,1)
last=0
for n in list(range(1,1200))+list(range(4095,8193,211))+[6670,6671,6672,8191,8192,11088]:
    r=P.run(path(n)); assert verdict(r)==1
    if n in(1,6671,6672,8192,11088): print('path',n,'W',r[2])
W=[P.run(path(n))[2] for n in range(1,1200)]; print('path W does not rise from n to n+1 at',[(n,W[n-1],W[n]) for n in range(1,1199) if W[n]<=W[n-1]])
W=[P.run(path(n))[2] for n in range(6640,6700)]; print('rising from 6640 to 6699',all(x<y for x,y in zip(W,W[1:])))
def visits(d):
    from functools import lru_cache
    @lru_cache(None)
    def c(k):
        x=d['pool'][k]; return 1 if type(x) is int else 1+sum(map(c,x[1])) if x[0]=='tuple' else 1+c(x[4])
    return c(d['admissions']['input'])+sum(c(s[1]) for q in D.values() for s in q['sites'].values() if s[0]=='literal')
print('admission walk of path',[(n,visits(doc(path(n)))) for n in (1,11088,11089,11112)])
for n in (11088,11089): q=e3.native(doc(path(n),W=1000)); print('native path',n,'allowance 1000:',q[0],str(q[1])[:160])
def nim(h):
    X=[(tuple(h),1)]; ids={X[0]:0}; K_=[]
    for a,u in X:
        k=[(a[:i]+(j,)+a[i+1:],3-u) for i in range(3) for j in range(a[i])]; K_.append(k)
        for y in k:
            if y not in ids: ids[y]=len(X); X.append(y)
    return X,tuple((u,0,tuple(sorted(ids[y] for y in k))) for (a,u),k in zip(X,K_))
X,R=nim((1,2,3)); V=values(R); assert all(v==(u if a[0]^a[1]^a[2] else 3-u) for (a,u),v in zip(X,V)); r=P.run((R,cert(R),0,V[0])); print('nim',len(R),sum(len(x[2]) for x in R),V[0],r[2:],'native',e3.native(doc((R,cert(R),0,V[0]))))
c={}
for q in range(120):
    n=rnd.randrange(3,7); R=game(rnd,n); V=values(R); s=rnd.randrange(n); x=(R,cert(R),s,V[s])
    if q%2: x=mutate(x,rnd)
    a=P.run(x); z=e3.native(doc(x)); assert z[:1]+z[2:]==a[:1]+a[2:] and z[1]==e3.show(a[1]),(x,a,z); c[z[1]]=c.get(z[1],0)+1
print('native and evaluator agree on value, prices, events',c)

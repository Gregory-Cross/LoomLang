"""Exhaustive small systems and random malformed ones. usage: search.py DELIVERY PART"""
import sys,json,itertools,random,collections,time
from pathlib import Path
from loomlite import *; from oracle import *
D=Path(sys.argv[1]); part=sys.argv[2]; t0=time.time()
M={k:Machine(json.load(open(D/f"PROGRAM-{k.upper()}.json")),CONST.get) for k in("full","scalar")}
T=collections.Counter(); bad=[]
def check(k,v):
    r=verdict(M[k].run(v)[0]); o=(judge_full if k=="full" else judge_scalar)(v); T[k,o,r]+=1
    if r!=o and len(bad)<10: bad.append((k,o,r,show(v)))
S=lambda ks:[NEGZERO if k is None else sg(k) for k in ks]
def allsys(m,n,ent,ds,wit):
    for A in itertools.product(itertools.product(S(ent),repeat=n),repeat=m):
        for b in itertools.product(S(ent),repeat=m):
            for d in ds:
                for x in itertools.product(S(wit),repeat=n): check("full",(m,n,A,b,Case("certificate",0,(d,x))))
            for y in itertools.product(S(wit),repeat=m): check("full",(m,n,A,b,Case("certificate",1,y)))
if part=="small":
    N=None; w=[0,1,2,-1,-2,N]
    for m,n in [(0,0),(0,1),(0,2),(0,3),(1,0),(2,0),(3,0),(1,1),(2,1),(1,2)]: allsys(m,n,w if m*n<2 else [0,1,2,-1,N],[0,1,2,3] if m*n<2 else [0,1,2],w if m*n<2 else [0,1,-1,2])
elif part=="two": allsys(2,2,[0,1,-1],[1,2],[0,1,-1])
elif part=="random":
    R=random.Random(317)
    for _ in range(60000): check("full",rnd_case(R))
elif part=="scalar":
    w=list(range(5))+JUNK
    for a in w:
        for b in w:
            for c in [Case(n,t,p) for n,t in(("certificate",0),("certificate",1),("truth",0),("truth",1),("signed",0)) for p in w]+w:
                check("scalar",(a,b,c)); 
    for v in [(),(1,),(1,1),(0,1,Case("certificate",1,1),0),1,Case("certificate",0,1)]: check("scalar",v)
    R=random.Random(5)
    for _ in range(20000):
        a,x=R.choice([0,1]),R.getrandbits(R.choice([1,8,64,300])); check("scalar",(a,R.choice([a*x,x,x+1]),Case("certificate",R.choice([0,0,1]),R.choice([x,1]))))
for k,c in sorted(T.items()): print(part,k,c)
print(part,"total",sum(T.values()),"MISMATCHES",sum(c for k,c in T.items() if k[1]!=k[2]),bad,f"{time.time()-t0:.0f}s")

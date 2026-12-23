"""Seeded attack on larger codes: false (and true) distance claims with best-effort evidence in every arm, then 1-3 random field changes.  attack.py seed codes"""
import sys,random,collections
from lib import *
from spec import *
from bank import lows,put,paths,ATOM
r=random.Random(int(sys.argv[1]));N=int(sys.argv[2]);tot=collections.Counter()
for w in 'px':
    ob=[]
    for _ in range(N):
        n=r.randint(4,9);m=r.randint(1,min(5,n));M=[r.randrange(1<<n) for _ in range(m)]
        if r.random()<.3:M=[g if pc(g)%2==0 else g^1 for g in M]
        if r.random()<.2:M[0]=M[-1]
        sp=span(M);dm=mind(M)
        if dm is None:continue
        G=tuple(vec(g,n) for g in M);c=r.randrange(1,len(sp));d=pc(sp[c]);wi=(vec(c,m),vec(sp[c],n))
        Y=extm(M,n) if w=='x' else M;nn=n+(w=='x');dd=d+(w=='x')
        L=[e for e in lows(Y,nn,dd,False)] if nn<=7 or dd<=6 else []
        L=r.sample(L,min(len(L),12))
        for q in(1,2,4):
            if dd>=q and (dd-q)%2==0 and (dd-q)//2<=3:L.append(strong(dual(Y,nn),nn,q,(dd-q)//2))
        if w=='p':base=[(n,G,d,2,wi,e) for e in L]+[(n,G,d,0,wi,tuple(vec(x,n) for x in sp)),(n,G,d,0,wi,tuple(vec(x,n) if pc(x)>=d else (0,)*n for x in sp)),(n,G,d+r.randint(0,2),1,wi,())]
        else:base=[(n,G,d,4,wi,(tuple(vec(y,nn) for y in Y),e)) for e in L]
        ob+=base
        for o in base:
            for _ in range(4):
                y=o
                for _ in range(r.randint(1,3)):
                    p,x=r.choice(list(paths(y)));y=put(y,p,r.choice(ATOM) if type(x)!=int or r.random()<.3 else r.choice([x+1,max(0,x-1),1-x if x<2 else 0,r.randrange(9)]))
                ob.append(y)
    for o,a in zip(ob,fast(ob,w,None,0,20000000)):
        s=spec(o,w);g=int(a[0][4:]) if a[0].startswith('code') else None
        tot[w,'stop' if a[0][:4]=='stop' else 'accepted code.%d'%g if g is not None else 'refused']+=1
        if g!=s:tot[w,'AGAINST SPEC']+=1;print('AGAINST',s,g,txt(o)[:400])
        if g is not None and truth(o,g) is not True:tot[w,'FALSE CLAIM']+=1;print('FALSE',txt(o)[:400])
        if s is None and g is None and truth(o,o[3] if type(o)==tuple and len(o)>3 and type(o[3])==int else 0) is False:tot[w,'refused with false claim']+=1
print(sys.argv,dict(tot))

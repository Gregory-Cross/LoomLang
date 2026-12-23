"""Tic-tac-toe, own generator. usage: ttt.py SRC [native]"""
from common import *
import time,itertools
from collections import Counter
L=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def end(b):
    for l in L:
        s={b[i] for i in l}
        if len(s)==1 and b[l[0]]: return b[l[0]]
    return 0 if 0 in b else 3
def owner(b): return 1 if b.count(1)==b.count(2) else 2
def kids(b,sym=False):
    if end(b): return []
    u=owner(b); k=[b[:i]+(u,)+b[i+1:] for i in range(9) if not b[i]]
    return sorted({canon(x) for x in k}) if sym else k
G=[]
for f in (0,1):
    for r in range(4):
        def m(i,f=f,r=r):
            x,y=i%3,i//3
            if f: x=2-x
            for _ in range(r): x,y=2-y,x
            return 3*y+x
        G.append(tuple(m(i) for i in range(9)))
assert len(set(G))==8
def canon(b): return min(tuple(b[g[i]] for i in range(9)) for g in G)
def graph(b0,order='bfs',sym=False):
    seen={b0}; X=[b0]
    for x in X:
        for y in kids(x,sym):
            if y not in seen: seen.add(y); X.append(y)
    if order=='late-first': X=sorted(X,key=lambda b:-sum(map(bool,b)))   # small numbers for the many late boards
    ids={x:i for i,x in enumerate(X)}
    return X,tuple((owner(x),end(x),tuple(sorted(ids[y] for y in kids(x,sym)))) for x in X),ids[b0]
from functools import lru_cache
@lru_cache(None)
def mm(b):      # minimax on boards, no graph
    e=end(b)
    if e: return {1:1,2:-1,3:0}[e]
    return (max if owner(b)==1 else min)(mm(y) for y in kids(b))
def ways(b):    # plays, not positions
    return 1 if end(b) else sum(map(ways,kids(b)))
if __name__=='__main__':
    P=prog(); jobs=[('empty',(0,)*9,'bfs',0),('empty',(0,)*9,'late-first',0),('empty, up to symmetry',(0,)*9,'bfs',1)]
    jobs+=[('first %d'%i,tuple(int(j==i) for j in range(9)),'bfs',0) for i in range(9)]
    print('plays from the empty board',ways((0,)*9),flush=True)
    sizes={}
    for name,b,o,s in jobs:
        X,R,st=graph(b,o,bool(s)); V=values(R)
        assert all({1:1,-1:2,0:3}[mm(x)]==v for x,v in zip(X,V)); C=cert(R,V); v=(R,C,st,V[st]); t=time.time()
        r=P.run(v); print(name,o,'positions',len(R),'moves',sum(len(x[2]) for x in R),'value',V[st],'verdict',verdict(r),'W',r[2],'C',r[3],'E',r[4],'labels',dict(Counter(V)),'max rank',max(c[1] for c in C),'%.1fs'%(time.time()-t),flush=True)
        for w in {1,2,3}-{V[st]}: assert verdict(P.run((R,C,st,w)))==0
        if name=='empty' or s:
            assert P.run(v,r[2],r[3])[0]=='result' and P.run(v,r[2]-1,r[3])[0]=='stop-work'
    sz=[len(graph(x)[0]) for x in graph((0,)*9)[0][1:]]
    print('largest over all',len(sz),'proper starts',max(sz),'reached by',sz.count(max(sz)))
    if 'native' in sys.argv:
        for name,b,o,s in jobs[:3]+[jobs[4]]:
            X,R,st=graph(b,o,bool(s)); V=values(R); v=(R,cert(R,V),st,V[st]); d=doc(v); t=time.time()
            r=P.run(v); q=e3.native(d,timeout=900); print('NATIVE',name,o,q,'evaluator agrees',q[2:]==r[2:],'start bytes',len(json.dumps(d)),'%.1fs'%(time.time()-t),flush=True)

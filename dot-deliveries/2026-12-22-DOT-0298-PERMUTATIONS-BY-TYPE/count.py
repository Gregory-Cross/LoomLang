"""Bounded educational comparison, exact pure stdlib."""
from collections import Counter
from itertools import permutations
from functools import lru_cache
import json
LIMIT=2_000_000
def direct(n):
    hits=Counter(); visits=0; groups={}; sep=None; invsep=None
    for p in permutations(range(n)):
        visits+=1
        if visits>LIMIT: raise RuntimeError("CAP direct")
        i=sum(p[a]>p[b] for a in range(n) for b in range(a+1,n))
        desc=tuple(k for k in range(1,n) if p[k-1]>p[k])
        m=sum(desc)
        # Graph component sizes from an independent undirected union-find.
        u=list(range(n))
        def find(a):
            while u[a]!=a:a=u[a]
            return a
        for a,b in enumerate(p):u[find(a)]=find(b)
        t=tuple(sorted(Counter(find(a) for a in range(n)).values()))
        if (t,desc) in groups and groups[t,desc][0]!=i and sep is None:
            sep=(groups[t,desc],(i,p),t,desc)
        groups.setdefault((t,desc),(i,p))
        if i!=m: continue
        hits[t]+=1
        inv=[0]*n
        for a,b in enumerate(p):inv[b]=a
        if i!=sum(k for k in range(1,n) if inv[k-1]>inv[k]) and invsep is None:
            invsep=(p,tuple(inv),i,m)
    return hits, visits, sep, invsep
def trace(p):
    unused=set(range(len(p))); lens=[]
    while unused:
        a=min(unused); b=a; l=0
        while b in unused:
            unused.remove(b); l+=1; b=p[b]
        assert b==a
        lens.append(l)
    return tuple(sorted(lens))
def prefix(n,exact=False):
    hits=Counter(); visits=0; drops=0
    @lru_cache(None)
    def future(m,r):
        # m labels sorted; exactly r are smaller than previous label.
        # Selecting label of rank j introduces j inversions; descent iff j<r.
        if m==0:return frozenset({0})
        k=n-m
        return frozenset(j-(k if j<r else 0)+d
            for j in range(m) for d in future(m-1,j))
    def dfs(p,U,D,h,r):
        nonlocal visits,drops
        visits+=1
        if visits>LIMIT:raise RuntimeError("CAP prefix")
        m=len(U); k=len(p)
        if exact:
            possible=(-D in future(m,r))
        else:
            possible=(-m*(m-1)//2 <= D <= h)
        if not possible: drops+=1; return
        if not m:
            assert not D
            hits[trace(p)]+=1; return
        for j,x in enumerate(U):
            dfs(p+(x,),U[:j]+U[j+1:],D+j-(k if j<r else 0),h-k,j)
    dfs((),tuple(range(n)),0,n*(n-1)//2,0)
    return hits,visits,drops,future.cache_info().currsize
def parts(n,lo=1):
    if not n:yield ()
    for x in range(lo,n+1):
        for p in parts(n-x,x):yield (x,)+p
def main():
    rows=[]
    for n in range(1,10):
        b,nv,s,isep=direct(n)
        a,v,d,_=prefix(n)
        c,w,z,f=prefix(n,True)
        assert a==b==c
        if n<=8: assert sum(b.values())==[1,2,4,10,28,116,576,3634][n-1]
        if n==8: assert len(b)==22
        absent=sorted(set(parts(n))-set(b))
        row=dict(n=n,total=sum(b.values()),types=len(b),direct_visits=nv,interval_nodes=v,interval_drops=d,exact_nodes=w,exact_drops=z,suffix_states=f,absent=absent,cycle_desc_separator=s,inverse_separator=isep,counts=[[list(k),v] for k,v in sorted(b.items())])
        rows.append(row)
        print({k:v for k,v in row.items() if k!='counts'},flush=True)
    with open('COUNTS.json','w') as f: json.dump(rows,f,indent=2);f.write('\n')
if __name__=='__main__':main()

"""Part A. Formula of 0324/LITERATURE.md against brute force; each later step; my direct construction."""
import sys
from fractions import Fraction as F
from collections import Counter
from itertools import permutations
from perm import *
sys.setrecursionlimit(10000)
def mu(n):
    r=1;p=2
    while n>1:
        if n%p==0:
            n//=p
            if n%p==0: return 0
            r=-r
        p+=1
    return r
def c(k,odd=True):
    q=F(sum(mu(d)*2**(k//d) for d in range(1,k+1) if k%d==0 and (d%2 or not odd)),2*k); assert q.denominator==1; return int(q)
def unimodal(n):
    """increasing then decreasing: choose the set on the left of the maximum; 2^(n-1) words"""
    for m in range(1<<(n-1)):
        yield [v for v in range(n-1) if m>>v&1]+[n-1]+[v for v in range(n-2,-1,-1) if not m>>v&1]
def series(k_count,deg):
    s=[1]+[0]*deg
    for _ in range(k_count):          # times (1+p)/(1-p)
        q=[2*sum(s[:i])+s[i] for i in range(deg+1)]; s=q
    return s
def coeff(part,cs,cache={}):
    r=1
    for k,m in Counter(part).items(): r*=series(cs[k],m)[m]
    return r
N=14
count={n:Counter(ctype(u) for u in unimodal(n)) for n in range(1,N+1)}
for n in range(1,9): # enumeration itself checked against the definition on all n! words
    d=Counter(ctype(w) for w in permutations(range(n)) if any(all(w[i]<w[i+1] for i in range(t)) and all(w[i]>w[i+1] for i in range(t,n-1)) for t in range(n)))
    assert d==count[n]
cs={k:c(k) for k in range(1,N+1)}
def test(cs,factor=2): return sum(factor*count[n][a]!=coeff(a,cs) for n in range(1,N+1) for a in partitions(n))
tot=sum(1 for n in range(1,N+1) for a in partitions(n))
print("c_k",list(cs.values()),"; transitive unimodal counted",[count[n][(n,)] for n in range(1,N+1)])
assert all(cs[n]==count[n][(n,)] for n in cs)
print("formula: partitions n=1..%d"%N,tot,"mismatches",test(cs),"; minimum count",min(count[n][a] for n in range(1,N+1) for a in partitions(n)))
assert test(cs)==0
bad=dict(cs);bad[4]=1
print("FAULTS mismatches: c_4=1:",test(bad)," no factor 2:",test(cs,1)); assert test(bad) and test(cs,1)
try: e={k:c(k,False) for k in range(1,9)}; print(" all divisors instead of odd:",e)
except AssertionError: print(" all divisors instead of odd: not even an integer")
# reversal + inverse + intervals + inv=maj
def inverse(w):
    r=[0]*len(w)
    for i,x in enumerate(w): r[x]=i
    return r
def intervals(w): return all(max(w[:j])-min(w[:j])==j-1 for j in range(1,len(w)+1))
nI=0
for n in range(1,13):
    S=set()
    for u in unimodal(n):
        v=[n-1-u[n-1-i] for i in range(n)]; w=inverse(v)
        assert ctype(u)==ctype(v)==ctype(w) and intervals(w) and inv(w)==maj(w); S.add(tuple(w)); nI+=1
    if n<=8: assert S=={w for w in permutations(range(n)) if intervals(w)}
print("reversal, inverse, intervals, inv=maj: words",nI,"; the image is ALL interval words for n<=8")
# fault: skip the reversal -> not interval words
print("FAULT no reversal, n=6: words with inv!=maj:",sum(inv(inverse(u))!=maj(inverse(u)) for u in unimodal(6)),"of 32")
# --- direct construction: thickened orbits of the tent map T(x)=1-|1-2x|, numerators over 2^k-1
def construct(part,rev=True,two=True):
    m=Counter(part); pts=[]   # (x, copy) ; map x->Tx, copy j -> j or M-1-j when x>1/2
    def orbit(x,M):
        o=[];y=x
        while True:
            assert y!=F(1,2); o.append(y); y=1-abs(1-2*y)
            if y==x: break
        for y in o:
            for j in range(M):
                pts.append(((y,j),(1-abs(1-2*y),(M-1-j) if (y>F(1,2) and rev) else j)))
        return o
    for k,M in m.items():
        if k==1: o=orbit(F(0),M)
        elif k==2: o=orbit(F(2,3),2*M) if two else orbit(F(2,5),M)
        else: o=orbit(F(2,2**k-1),M); assert len(o)==k and sum(y>F(1,2) for y in o)==2
    pts.sort(); rank={p:i for i,(p,_) in enumerate(pts)}; assert len(rank)==len(pts)
    return [rank[q] for _,q in pts]
def good(part,**kw):
    u=construct(part,**kw); n=len(u); p=u.index(n-1)
    uni=all(u[i]<u[i+1] for i in range(p)) and all(u[i]>u[i+1] for i in range(p,n-1))
    w=inverse([n-1-u[n-1-i] for i in range(n)])
    return uni and ctype(w)==part and intervals(w) and inv(w)==maj(w)
t=0
for n in range(1,23):
    for a in partitions(n): assert good(a),a; t+=1
for a in [(1,)*30,(2,)*25,(3,)*11+(40,),(1,1,2,2,2,5,5,5,17,17,30),(60,)]: assert good(a); t+=1
print("direct construction: partitions n=1..22 and 5 large ones",t,"all good")
P=[a for n in range(1,11) for a in partitions(n)]
print("FAULTS of the construction, n<=10, bad partitions of",len(P),": no reversed copies",sum(not good(a,rev=False) for a in P)," k=2 from the orbit 2/5,4/5",sum(not good(a,two=False) for a in P))

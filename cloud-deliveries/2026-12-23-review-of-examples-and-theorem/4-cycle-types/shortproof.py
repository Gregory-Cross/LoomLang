"""Lines of ../short-proof/SHORT-PROOF.md, literally, with exact fractions; written without opening its script."""
from fractions import Fraction as F
from collections import Counter
from perm import *
import thibon_construct as mine
g=lambda x:abs(2*x-1); H=F(1,2)
def O(k):
    if k==1: return [F(1)]
    if k==2: return [F(1,3)]
    N=2**k-1; return [1-F(2**i,N) for i in range(1,k)]+[F(1,N)]
allp={}
for k in range(1,65):
    o=O(k); assert len(set(o))==len(o)==(k if k!=2 else 1) and H not in o and all(0<=x<=1 for x in o)
    x=o[0]; c=[x]
    while g(c[-1])!=x: c.append(g(c[-1])); assert len(c)<=k
    assert set(c)==set(o)
    if k>=3:
        N=2**k-1; assert [x for x in sorted(o) if x<H]==[F(1,N),F(2**(k-1)-1,N)]
        assert all(1-F(2**i,N)>H and g(1-F(2**i,N))==1-F(2**(i+1),N) for i in range(1,k-1))
    for x in o: assert x not in allp; allp[x]=k
print("orbits k<=64: distinct, disjoint, no 1/2, exactly two left points for k>=3")
def v_of(part,rev=True,two=2):
    m=Counter(part); size={x:(two*m[2] if k==2 else m[k]) for k in m for x in O(k)}
    start={};s=0
    for x in sorted(size): start[x]=s; s+=size[x]
    v=[None]*s
    for x in size:
        for j in range(size[x]): v[start[x]+j]=start[g(x)]+(size[x]-1-j if x<H and rev else j)
    return v,sum(size[x] for x in size if x<H)
def bad(part,**kw):
    v,c=v_of(part,**kw); n=len(v)
    if n!=sum(part): return "size"
    if ctype(v)!=part: return "type"
    if not(all(v[i]>v[i+1] for i in range(c-1)) and all(v[i]<v[i+1] for i in range(c,n-1))): return "valley"
    w=[0]*n
    for i,x in enumerate(v): w[x]=i
    for j in range(1,n+1):
        s=sorted(i for i in range(n) if v[i]<j)
        if s!=list(range(s[0],s[0]+j)) or s!=sorted(w[:j]): return "interval"
    if inv(w)!=maj(w): return "stat"
    return None if (c,n-c,v) and v==mine.valley(part) else "differs from mine"
P=[a for n in range(1,23) for a in partitions(n)]
r=[bad(a) for a in P]; cs=[v_of(a)[1] for a in P]
print("partitions n<=22:",len(P),"faults",sum(x is not None for x in r),"; left side empty:",cs.count(0),"right side empty:",sum(c==sum(a) for c,a in zip(cs,P)))
v,_=v_of((1,2,3)); print("example v",[x+1 for x in v]); assert [x+1 for x in v]==[5,3,2,1,4,6]
Q=[a for a in P if sum(a)<=10]
print("PLANTS (n<=10,",len(Q),"): no reversal",Counter(bad(a,rev=False) for a in Q),"; 1/3 given m_2 places",Counter(bad(a,two=1) for a in Q))

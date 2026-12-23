"""Construct.lean's definitions, transcribed by hand, against ordinary ones written separately.
A. all permutations n<=7. B. the witness for all partitions n<=14 (and all orderings of parts, n<=9).
C. the witness against the one of the short proof, n<=12. Each with planted faults."""
import itertools,sys
from functools import cmp_to_key
from collections import Counter
# --- transcription (0-based index i-1; cut-off subtraction)
def value(p,i):
    j=max(i-1,0); return p[j] if j<len(p) else 0
def it(p,k,i):
    for _ in range(k): i=value(p,i)
    return i
def isrep(p,i,cut=0): return all(i<=it(p,k,i) for k in range(len(p)-cut))
def cyclen(p,i,cut=0): return next((k for k in range(1,len(p)+1-cut) if it(p,k,i)==i),0)
def ctype(p,c1=0,c2=0): return [cyclen(p,i,c2) for i in range(1,len(p)+1) if isrep(p,i,c1)]
def invn(w,eq=0): return 0 if not w else sum(x<w[0]+eq for x in w[1:])+invn(w[1:],eq)
def majx(w,start=0):
    s,prev,i=0,None,start
    for x in w:
        if prev is not None and prev>x: s+=i
        prev=x;i+=1
    return s
def interval(bs):
    w=[]
    for b in reversed(bs): w=[x+1 for x in w]+[1] if b else w+[len(w)+1]
    return w
def partpoints(m,d):
    return [("F",d) if m==1 else ("T",d,i!=0) if m==2 else ("A",m,d) if i==0 else ("B",m,d) if i==1 else ("Z",m,d,i-1) for i in range(m)]
def key(q,bad=False):
    t=q[0]
    if t=="F": return (0,0,0,q[1])
    if t=="Z": return (1,-q[3],q[1] if bad else -q[1],q[2])
    if t=="A": return (2,-q[1],0,q[2])
    if t=="T": return (3,q[1],int(q[2]),0)
    return (4,q[1],0,-q[2])
def neg(q): return q[0] in "TB" or (q[0]=="Z" and q[3]==q[1]-2)
def witness(parts,bad=False):
    pts=[q for d,m in enumerate(parts) for q in partpoints(m,d)]
    return interval([neg(q) for q in sorted(pts,key=lambda q:key(q,bad))])
# --- ordinary definitions, written apart
def o_type(p):
    n=len(p);seen=[False]*n;out=[]
    for s in range(n):
        if not seen[s]:
            c=0;x=s
            while not seen[x]: seen[x]=True;x=p[x]-1;c+=1
            out.append(c)
    return Counter(out)
def o_inv(p): return sum(p[i]>p[j] for i,j in itertools.combinations(range(len(p)),2))
def o_maj(p): return sum(d for d in range(1,len(p)) if p[d-1]>p[d])
def partitions(n,mx=None):
    if n==0: yield [];return
    for m in range(min(n,mx or n),0,-1):
        for r in partitions(n-m,m): yield [m]+r
def good(w,parts): 
    return sorted(w)==list(range(1,sum(parts)+1)) and o_type(w)==Counter(parts) and o_inv(w)==o_maj(w)
# --- the short proof's word: points of |2x-1|, all denominators brought to integers by Fractions
from fractions import Fraction as Q
def short(parts):
    m=Counter(parts);blocks=[]
    for k,c in m.items():
        if k==1: blocks.append((Q(1),c))
        elif k==2: blocks.append((Q(1,3),2*c))
        else:
            N=2**k-1
            blocks+=[(1-Q(2**i,N),c) for i in range(1,k)]+[(Q(1,N),c)]
    blocks.sort();pos={};s=0
    for x,c in blocks: pos[x]=(s,c);s+=c
    v=[0]*s
    for x,(a,c) in pos.items():
        b,c2=pos[abs(2*x-1)];assert c==c2
        for j in range(c): v[a+j]=b+(c-1-j if x<Q(1,2) else j)+1
    w=[0]*s
    for i,y in enumerate(v): w[y-1]=i+1
    return w
if __name__=="__main__":
    n_perm=0;faults=Counter();bad=0;eq=0
    for n in range(8):
        for p in itertools.permutations(range(1,n+1)):
            p=list(p);n_perm+=1
            t,i,m=o_type(p),o_inv(p),o_maj(p);eq+=i==m
            bad+=(Counter(ctype(p)),invn(p),majx(p))!=(t,i,m)
            faults["maj counted one lower"]+=majx(p,-1)!=m
            faults["inversions with <= (and a doubled entry)"]+=invn(p+p[:1],1)!=o_inv(p+p[:1])
            faults["inversions with y<x+2"]+=invn(p,2)!=i
            faults["representatives, one step less"]+=Counter(ctype(p,1))!=t
            faults["first return, one step less"]+=Counter(ctype(p,0,1))!=t
    print("A permutations n<=7:",n_perm,"differ:",bad,"with inv=maj:",eq)
    for k,v in faults.items(): print("   fault,",k,": seen on",v)
    c=Counter();lens=Counter()
    for n in range(0,15):
        for a in partitions(n):
            lens[n]+=1;c["ok" if good(witness(a),a) else "BAD"]+=1;c["fault key sign seen"]+=not good(witness(a,True),a)
    print("B partitions n<=14:",dict(c),"n>=1:",sum(v for k,v in lens.items() if k),[lens[k] for k in range(1,15)])
    c=Counter()
    for n in range(0,10):
        for a in partitions(n):
            for q in set(itertools.permutations(a)): c["ok" if good(witness(list(q)),a) else "BAD"]+=1; c["same word as sorted order"]+=witness(list(q))==witness(a)
    print("B orderings of parts, n<=9:",dict(c))
    c=Counter();ex=[]
    for n in range(0,13):
        for a in partitions(n):
            s=short(a);assert good(s,a)
            same=s==witness(a);c["same" if same else "different"]+=1
            c["fault (reversed list of parts replaced by inverse word) seen"]+=[x[1]+1 for x in sorted((y,i) for i,y in enumerate(s))]!=witness(a)
            if not same and len(ex)<6: ex.append((a,s,witness(a)))
    print("C short proof's word, n<=12:",dict(c));print("   first differences:",ex)
    print("example",witness([2,3]),o_inv(witness([2,3])),o_maj(witness([2,3])))

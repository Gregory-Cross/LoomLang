"""The accepted certificates as mathematics (from EXPECTED.md), with Python integers; and the oracle, trial division."""
from interp import K
nat=lambda x:type(x) is int
def is_prime(n): return n>1 and all(n%d for d in range(2,int(n**.5)+1))
def ok(n,c):
    if not(nat(n) and n>=2 and type(c) is K and c.ch=='pcert'): return False
    if c.t==0: return n==2 and c.v==()
    if n==2 or type(c.v) is not tuple or len(c.v)!=2: return False
    g,fs=c.v
    if not(nat(g) and 1<g<n and type(fs) is tuple and fs): return False
    last=acc=1
    for r in fs:
        if type(r) is not tuple or len(r)!=4: return False
        q,e,t,ch=r
        if not(nat(q) and nat(e) and nat(t) and last<q<n and 0<e<n and q*t==n-1 and pow(g,t,n)!=1 and ok(q,ch)): return False
        acc*=q**e;last=q
    return acc==n-1 and pow(g,n-1,n)==1
def answer(x):
    if type(x) is not tuple or len(x)!=2 or not nat(x[0]) or type(x[1]) is not K or x[1].ch!='claim': return 'no'
    n,c=x[0],x[1]
    if c.t==0: return 'prime' if ok(n,c.v) else 'no'
    if c.t==1: return 'composite' if type(c.v) is tuple and len(c.v)==2 and all(nat(d) and 1<d<n for d in c.v) and c.v[0]*c.v[1]==n else 'no'
    return 'unknown' if c.v==() else 'no'
def factor(m):
    out=[];d=2
    while m>1:
        e=0
        while m%d==0: m//=d;e+=1
        if e: out.append((d,e))
        d+=1 if d*d<=m or m==1 else m-d
    return out
def cert(n):
    if n==2: return K('pcert',0,())
    fs=factor(n-1)
    g=next(g for g in range(2,n) if all(pow(g,(n-1)//q,n)!=1 for q,_ in fs))
    return K('pcert',1,(g,tuple((q,e,(n-1)//q,cert(q)) for q,e in fs)))

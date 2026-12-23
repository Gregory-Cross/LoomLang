"""Exact judge written from the mathematical statement, not from the program; and case makers."""
import random, itertools
from loomlite import Case, EMPTY, TRUE, FALSE, NONE
def val(s):
    """integer of a signed value; None if it is not one (negative zero is not one)"""
    if type(s) is not Case or s.name!="signed" or type(s.payload) is not int: return None
    if s.tag==0: return s.payload
    return -s.payload if s.tag==1 and s.payload>0 else None
def vec(t,n):
    if type(t) is not tuple or len(t)!=n: return None
    r=[val(x) for x in t]; return None if None in r else r
def judge_full(v):
    if type(v) is not tuple or len(v)!=5: return "refused"
    m,n,A,b,cert=v
    if type(m) is not int or type(n) is not int or type(A) is not tuple or len(A)!=m: return "refused"
    A=[vec(r,n) for r in A]; b=vec(b,m)
    if None in A or b is None or type(cert) is not Case or cert.name!="certificate": return "refused"
    p=cert.payload
    if cert.tag==0:
        if type(p) is not tuple or len(p)!=2 or type(p[0]) is not int or p[0]<=0: return "refused"
        x=vec(p[1],n)
        return "solution" if x is not None and all(sum(a*u for a,u in zip(r,x))==c*p[0] for r,c in zip(A,b)) else "refused"
    y=vec(p,m)
    if y is None: return "refused"
    return "contradiction" if all(sum(y[i]*A[i][j] for i in range(m))==0 for j in range(n)) and sum(u*c for u,c in zip(y,b)) else "refused"
def judge_scalar(v):
    if type(v) is not tuple or len(v)!=3: return "refused"
    a,b,c=v
    if type(a) is not int or a>1 or type(b) is not int or type(c) is not Case or c.name!="certificate" or type(c.payload) is not int: return "refused"
    if c.tag==0: return "solution" if a*c.payload==b else "refused"
    return "contradiction" if c.payload==1 and a==0 and b!=0 else "refused"
def verdict(r):
    if isinstance(r,str): return r
    if r==Case("solution",0,EMPTY): return "solution"
    if r==Case("contradiction",0,EMPTY): return "contradiction"
    return "refused" if r in (FALSE,NONE) else "OTHER"
def sg(k): return Case("signed",0,k) if k>=0 else Case("signed",1,-k)
NEGZERO=Case("signed",1,0)
def full(A,b,cert,m=None,n=None): return (len(b) if m is None else m, n, tuple(tuple(map(sg,r)) for r in A), tuple(map(sg,b)), cert)
def sol(d,x): return Case("certificate",0,(d,tuple(map(sg,x))))
def con(y): return Case("certificate",1,tuple(map(sg,y)))
def solve(A,b,n):
    """own row reduction over Q; returns a right certificate"""
    from fractions import Fraction as F; from math import lcm
    m=len(b); M=[[F(a) for a in r]+[F(c)]+[F(i==k) for k in range(m)] for i,(r,c) in enumerate(zip(A,b))]; piv=[]; r=0
    for j in range(n):
        k=next((i for i in range(r,m) if M[i][j]),None)
        if k is None: continue
        M[r],M[k]=M[k],M[r]; q=M[r][j]; M[r]=[u/q for u in M[r]]
        for i in range(m):
            if i!=r and M[i][j]: f=M[i][j]; M[i]=[u-f*w for u,w in zip(M[i],M[r])]
        piv.append(j); r+=1
    for i in range(r,m):
        if M[i][n]: y=M[i][n+1:]; L=lcm(*[u.denominator for u in y]); return con([int(u*L) for u in y])
    x=[F(0)]*n
    for i,j in enumerate(piv): x[j]=M[i][n]
    L=lcm(*[u.denominator for u in x]) if x else 1
    return sol(L,[int(u*L) for u in x])
def rnd_valid(R,k=3,s=4):
    m,n=R.randint(0,k),R.randint(0,k)
    A=[[R.randint(-s,s) for _ in range(n)] for _ in range(m)]
    if m>1 and R.random()<.4: A[-1]=[2*u for u in A[0]]            # dependent last row
    b=[R.randint(-s,s) for _ in range(m)]
    if R.random()<.4: x=[R.randint(-2,2) for _ in range(n)]; b=[sum(p*q for p,q in zip(r,x)) for r in A]
    c=solve(A,b,n)
    if R.random()<.3:                                              # multiple, so not reduced
        t=R.choice([2,3]); p=c.payload
        c=sol(t*p[0],[t*val(u) for u in p[1]]) if c.tag==0 else con([-t*val(u) for u in p])
    return full(A,b,c,n=n)
JUNK=[0,1,2,3,EMPTY,(0,),(EMPTY,),NONE,TRUE,FALSE,NEGZERO,sg(0),sg(1),sg(-1),sg(2),Case("certificate",0,EMPTY),Case("certificate",1,EMPTY),
 Case("solution",0,EMPTY),Case("contradiction",0,EMPTY),Case("order",1,EMPTY),Case("signed",0,EMPTY),Case("signed",0,sg(1)),Case("signed",1,TRUE)]
def paths(v,p=()):
    yield p
    if type(v) is tuple:
        for i,x in enumerate(v): yield from paths(x,p+(i,))
    elif type(v) is Case: yield from paths(v.payload,p+(0,))
def put(v,p,f):
    if not p: return f(v)
    if type(v) is Case: return v._replace(payload=put(v.payload,p[1:],f))
    return v[:p[0]]+(put(v[p[0]],p[1:],f),)+v[p[0]+1:]
def mutate(R,v):
    def f(x):
        c=R.random()
        if type(x) is int and c<.7: return max(0,x+R.choice([-1,1,1,2]))
        if type(x) is Case and c<.45: return x._replace(tag=1-x.tag) if x.name in("signed","certificate") else x
        if type(x) is Case and c<.55 and x.name=="signed": return x.payload
        if type(x) is tuple and c<.8:
            k=R.randint(0,len(x)); 
            return R.choice([x[:-1],x+(R.choice(JUNK),),x+x[-1:],x[:k]+x[k+1:],x[::-1]])
        return R.choice(JUNK)
    p=list(paths(v)); return put(v,R.choice(p[-40:] if R.random()<.3 else p),f)
def rnd_case(R,k=3,s=4):
    v=rnd_valid(R,k,s)
    for _ in range(R.choice([0,1,1,1,2,3])): v=mutate(R,v)
    return v

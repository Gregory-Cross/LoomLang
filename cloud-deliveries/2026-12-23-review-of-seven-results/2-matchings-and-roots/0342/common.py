"""Input maker, own chain maker and own root counter for 0342. RESULT = folder of the delivered result (environment variable)."""
import os,sys,json,itertools,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from graphs import *
from fractions import Fraction as Q
from math import gcd,comb
R=os.environ['RESULT'];DOC=json.load(open(R+'/PROGRAM.json'));PROG=DOC['program'];CONST=pool_value(DOC['pool']);DECL=DOC['declarations']
z=lambda n:K('zrow',0,n) if n>=0 else K('zrow',1,-n-1)
def lst(xs):
    v=()
    for x in reversed(list(xs)): v=(x,v)
    return v
poly=lambda xs:lst(map(z,xs))
fin=lambda q:(0,z(Q(q).numerator),Q(q).denominator);MINF=(1,z(0),1);PINF=(2,z(0),1)
row=lambda r:(r[0],r[1],poly(r[2]),poly(r[3]))
def offer(p,x,y,rows,k): return (poly(p),x,y,lst(map(row,rows)),k)
def trim(a):
    a=list(a)
    while a and a[-1]==0: a.pop()
    return a
def dif(a): return [i*c for i,c in enumerate(a)][1:]
def chain(p,rng=None):
    """rows (a,b,q,r) by integer long division; rng: further positive factors, each remainder scaled at random"""
    a,b=list(p),trim(dif(p));out=[]
    while b:
        t,q,s=list(a),[0]*max(0,len(a)-len(b)+1),1
        while len(t)>=len(b):                      # s*a = q*b + t ; multiply by |lead of b|, take off a multiple of b
            l=abs(b[-1]);g=1 if b[-1]>0 else -1;d=len(t)-len(b);c=t[-1]*g
            t=[l*v for v in t];q=[l*v for v in q];s*=l;q[d]+=c
            for i,v in enumerate(b): t[d+i]-=c*v
            assert t[-1]==0;t=trim(t)
        r=[-v for v in t];g=0
        for v in r: g=gcd(g,v)
        B=1
        if r and (rng is None or rng.random()<.5): B=g;r=[v//g for v in r]
        if rng and rng.random()<.5: f=rng.randrange(1,5);s*=f;q=[f*v for v in q];B*=f
        if rng and r and rng.random()<.3: f=rng.randrange(1,4);r=[f*v for v in r];s*=f;q=[f*v for v in q]   # s a = q b - B r, r larger
        out.append((s,B,trim(q),r));a,b=b,r
    return out
# own counter: distinct roots in (x,y] by Descartes' rule and halving on the square free part; no Sturm chain
def divq(a,b):
    a=list(map(Q,a));q=[Q(0)]*max(0,len(a)-len(b)+1)
    while len(a)>=len(b):
        c=a[-1]/b[-1];d=len(a)-len(b);q[d]=c
        for i,v in enumerate(b): a[d+i]-=c*v
        a=trim(a)
    return q,a
def ev(p,t):
    v=Q(0)
    for c in reversed(p): v=v*t+c
    return v
def squarefree(p):
    a,b=trim(p),trim(dif(p))
    while b: a,b=b,divq(a,b)[1]
    return divq(p,a)[0]
def inside(p,x,y):                                 # roots in the open interval (x,y), p square free, p(x),p(y) not 0
    n=len(p)-1;w=y-x                                # (1+t)^n p((x+y t)/(1+t)), signs of its coefficients
    c=[Q(0)]*(n+1)
    for i,a in enumerate(p):                       # (x+yt)^i (1+t)^(n-i)
        f=[Q(1)]
        for u,v in [(x,y)]*i+[(Q(1),Q(1))]*(n-i): f=[(f[j]*u if j<len(f) else 0)+(f[j-1]*v if j else 0) for j in range(len(f)+1)]
        c=[s+a*t for s,t in zip(c,f)]
    s=[v>0 for v in c if v];k=sum(a!=b for a,b in zip(s,s[1:]))
    if k<2: return k
    m=(x+y)/2
    if ev(p,m)==0: p=divq(p,[-m,1])[0];return 1+inside(p,x,m)+inside(p,m,y)
    return inside(p,x,m)+inside(p,m,y)
@functools.lru_cache(200000)
def roots(p,x,y):
    """p tuple of integers, not zero; x,y Fraction or None for -infinity / +infinity"""
    p=squarefree(trim(p));B=1+max(abs(c/p[-1]) for c in p)
    x=-B-1 if x is None else x;y=B+1 if y is None else y
    if x>=y: return 0
    k=0
    if ev(p,x)==0: p=divq(p,[-x,1])[0]
    if ev(p,y)==0: p=divq(p,[-y,1])[0];k=1
    return k+(inside(p,x,y) if len(p)>1 else 0)
# meaning of an input value, read apart from the program
def unz(v):
    assert type(v) is K and v.ch=='zrow' and type(v.v) is int
    return v.v if v.t==0 else -v.v-1
def unlist(v):
    out=[]
    while v!=(): h,v=v;out.append(h)
    return out
def truth(x):
    """'T' claim true, 'F' false, 'M' polynomial, end or count not in the agreed form (then: is the claim true if read loosely)"""
    try:
        p=[unz(c) for c in unlist(x[0])];form=bool(p) and p[-1]!=0
        def end(e):
            assert len(e)==3 and type(e[0]) is int and e[0]<3
            if e[0]==0: assert type(e[2]) is int and e[2]>0;return Q(unz(e[1]),e[2])
            return e[0]
        X,Y=end(x[1]),end(x[2]);k=x[4]
        if not trim(p): return 'F'
        assert type(k) is int
        if type(X) is int and X==2 or type(Y) is int and Y==1: return 'M'
        n=roots(tuple(p),None if type(X) is int else X,None if type(Y) is int else Y)
        return ('T' if form else 'M') if n==k else 'F'
    except (AssertionError,ValueError,TypeError,IndexError): return 'M'
def compiled(P=PROG): return Fast(P,CONST,memo=('nmul','s_valid','s_scale','s_mul','s_deriv','s_esign','s_interval','s_len'))
def accepted(run,x):
    v=run.main(x);return type(v) is K and v.ch=='sturm' and v.t==0

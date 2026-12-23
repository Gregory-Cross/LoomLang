"""Expected answers from PAGE.md's words with Python integers and fractions (reviewer's own)."""
from fractions import Fraction as F
from math import gcd
from interp import K,NONE
Z=lambda n:K('zrow',0,n) if n>=0 else K('zrow',1,-n-1)
isn=lambda v:type(v) is int
isz=lambda v:type(v) is K and v.c=='zrow' and isn(v.v)
zi=lambda v:v.v if v.j==0 else -v.v-1
E=lambda j:K('qout',j,())
ok=lambda v:K('qout',0,v)
fr=lambda q:(Z(q.numerator),q.denominator)
order=lambda a,b:K('order',0 if a<b else 1 if a==b else 2,())
def st(v,raw):   # 0 fine, 1 zero denominator, 2 refused
    if not(type(v) is tuple and len(v)==2 and isz(v[0]) and isn(v[1])): return 2
    if v[1]==0: return 1
    return 0 if raw or gcd(zi(v[0]),v[1])==1 else 2
val=lambda v:F(zi(v[0]),v[1])
def euclid(a,b):
    if b==0: return 0,a
    r=a%abs(b);return (a-r)//b,r
ARITY=dict(fromnat=1,neg=1,size=1,add=2,sub=2,cmp=2,mul=2,div=2,check=4,frac_fromint=1,frac_read=1,frac_neg=1,frac_add=2,frac_sub=2,frac_mul=2,frac_cmp=2,frac_inv=1,frac_div=2,frac_gcdpublic=2,frac_harmeach=1,frac_harmfinal=1,frac_checkadd=5,frac_checkmul=5,frac_solve=6)
def expect(op,x):
    if op=='fromnat': return Z(x[0]) if isn(x[0]) else NONE
    if op=='check': 
        if not all(map(isz,x)): return 0
        a,b,q,r=map(zi,x);return int((q,r)==euclid(a,b))
    if not op.startswith('frac_'):
        if not all(map(isz,x)): return NONE
        v=[zi(y) for y in x]
        if op=='neg': return Z(-v[0])
        if op=='size': return abs(v[0])
        a,b=v
        if op=='add': return Z(a+b)
        if op=='sub': return Z(a-b)
        if op=='mul': return Z(a*b)
        if op=='cmp': return order(a,b)
        q,r=euclid(a,b);return (Z(q),Z(r))
    o=op[5:]
    if o=='fromint': return ok((x[0],1)) if isz(x[0]) else E(2)
    if o=='read': s=st(x[0],True);return E(s) if s else ok(fr(val(x[0])))
    if o=='gcdpublic': return gcd(*x) if all(map(isn,x)) else E(2)
    if o[:4]=='harm':
        if not isn(x[0]): return E(2)
        t=F(0)
        for k in range(1,x[0]+1): t+=F(1,k)
        return ok(fr(t))
    if o[:5]=='check':
        a,b,c,u,v=x
        if st(a,0) or st(b,0) or st(c,1) or not isz(u) or not isz(v): return 0
        t=val(a)+val(b) if o=='checkadd' else val(a)*val(b)
        return int(t==val(c) and zi(u)*zi(c[0])+zi(v)*c[1]==1)
    for y in x:
        s=st(y,0)
        if s: return E(s)
    v=[val(y) for y in x]
    if o=='neg': return ok(fr(-v[0]))
    if o=='inv': return ok(fr(1/v[0])) if v[0] else E(1)
    if o=='solve':
        a,b,c,d,e,f=v;D=a*d-b*c
        return ok((fr((e*d-b*f)/D),fr((a*f-e*c)/D),1)) if D else E(3)
    a,b=v
    if o=='cmp': return ok(order(a,b))
    if o=='div': return ok(fr(a/b)) if b else E(1)
    return ok(fr({'add':a+b,'sub':a-b,'mul':a*b}[o]))
def bez(a,b):
    r0,r1,s0,s1,t0,t1=a,b,1,0,0,1
    while r1: q=r0//r1;r0,r1,s0,s1,t0,t1=r1,r0-q*r1,s1,s0-q*s1,t1,t0-q*t1
    return (s0,t0) if r0>0 else (-s0,-t0)
def refused(op,v):
    if op in('check','frac_checkadd','frac_checkmul'): return v==0
    return type(v) is K and (v.c=='option' or v.c=='qout' and v.j>0)

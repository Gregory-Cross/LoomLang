"""Inputs with labels from the mathematical definition (spec.py), aimed at damaged programs.
near(n): the nearest thing to a certificate of n: true factors of n-1, true quotients, right children, any g."""
import json,itertools,random
from interp import *;import spec
CL=lambda t,v:K('claim',t,v);NODE=lambda g,r:K('pcert',1,(g,tuple(r)));LEAF=K('pcert',0,())
memo={}
def cert(n):
    if n not in memo: memo[n]=spec.cert(n) if spec.is_prime(n) else LEAF if n<4 else NODE(n-1,[(q,e,(n-1)//q,cert(q)) for q,e in spec.factor(n-1)])
    return memo[n]
def rows(n): return [(q,e,(n-1)//q,cert(q)) for q,e in spec.factor(n-1)]
JUNK=lambda n:[0,1,2,3,4,n-1,n,n+1,(),(0,),(2,2),(0,0,0),K('pcert',0,()),K('claim',0,()),NONE,T,F]
def one(v,n):
    yield from JUNK(n)
    if type(v) is int:
        yield v+1;yield v+2;yield v*2
        if v: yield v-1
    elif type(v) is tuple:
        for i,a in enumerate(v):
            for b in one(a,n): yield v[:i]+(b,)+v[i+1:]
            yield v[:i]+v[i+1:];yield v[:i]+(a,)+v[i:]
            for j in range(i): w=list(v);w[i],w[j]=w[j],w[i];yield tuple(w)
        yield v+(0,);yield v+(2,)
    else:
        for b in one(v.v,n): yield K(v.ch,v.t,b)
        yield K(v.ch,1-v.t if v.t<2 else 0,v.v)
        if v.ch=='claim': yield K(v.ch,2,v.v)
def inputs():
    # 1 all factor claims
    for n in range(0,17):
        for a in range(0,n+3):
            for b in range(0,n+3): yield n,CL(1,(a,b))
        yield n,CL(2,())
        for c in(LEAF,cert(2),cert(3),cert(5),cert(7)): yield n,CL(0,c)
    for a in range(2,24):
        for b in range(2,24):
            for n in(a*b-1,a*b,a*b+1): yield n,CL(1,(a,b))
    for a,b in((2,3),(3,2),(2,2),(3,5),(5,3)):
        yield from one((a*b,CL(1,(a,b))),a*b)
    yield from one((5,CL(2,())),5);yield from one((1,CL(2,())),1);yield from one((0,CL(2,())),0)
    # 2 near certificates, every g; one factor listed otherwise
    for n in list(range(3,42))+[45,49,51,65,81,85,91,121,125,561,1105,1729]:
        for g in range(0,min(n+3,46)):
            r=rows(n);yield n,CL(0,NODE(g,r))
    # 3 one row: all small q, e, t
    for n in range(2,15):
        for g in {0,1,2,3,n-1,n,n+1,2*n-1,2*n+1}:
            yield n,CL(0,NODE(g,[]))
            for q in range(0,n+2):
                for e in range(0,5):
                    for t in {0,1,2,(n-1)//(q or 1),n-1,n}: yield n,CL(0,NODE(g,[(q,e,t,cert(q) if q>1 else LEAF)]))
    # 4 any factorization of n-1 as an ordered pair of powers, factors not nec. prime
    for n in range(4,60):
        for a in range(2,n):
            for ea in(1,2,3):
                if a**ea>n-1 or (n-1)%a: continue
                m=(n-1)//a**ea if (n-1)%a**ea==0 else 0
                rs=[(a,ea,(n-1)//a,cert(a))]
                for g in(2,3,5,n-1): yield n,CL(0,NODE(g,rs))
                if m>1:
                    for g in(2,3,n-1): yield n,CL(0,NODE(g,rs+[(m,1,(n-1)//m,cert(m))]))
    # 5 one-place changes
    for n in(2,3,4,5,7,9,13):
        x=(n,CL(0,cert(n)));yield x;yield from one(x,n)
    # 6 larger primes
    for n in(31,43,71,211,421,1009,2311): yield n,CL(0,cert(n))
def expected(x):
    a=spec.answer(x);return 'refused' if a=='no' else a
def corpus():
    out={}
    for x in inputs():
        if x not in out and '-' not in json.dumps(js(x)): out[x]=expected(x)
    return list(out.items())
def js(x): return x if type(x) is int else [x.ch,x.t,js(x.v)] if type(x) is K else [js(y) for y in x]
def truth(x,ans):
    """is the statement made by a positive answer false?"""
    n=x[0] if type(x) is tuple and x else None
    if ans=='prime': return type(n) is int and spec.is_prime(n)
    if ans=='composite': return type(n) is int and n>3 and not spec.is_prime(n)
    return True
if __name__=='__main__':
    import sys,collections,time;from quick import *
    t=time.time();C=corpus();q=Quick(json.load(open(sys.argv[1]+'/PROGRAM-E3.json')));print(len(C),collections.Counter(e for _,e in C),time.time()-t)
    t=time.time();r=[(x,e,q.run(x)[0]) for x,e in C];print('differences from the definition:',sum(label(v)!=e for _,e,v in r),'| s',round(time.time()-t,1))
    # planted faults of the comparison
    bad=json.load(open(sys.argv[1]+'/PROGRAM-E3.json'));bad['definitions']['prime']['sites']['s0'][3][1][1]=bad['definitions']['prime']['sites']['s0'][3][0][1];q=Quick(bad)
    print('planted (prime always false):',sum(label(q.run(x)[0])!=e for x,e in C))

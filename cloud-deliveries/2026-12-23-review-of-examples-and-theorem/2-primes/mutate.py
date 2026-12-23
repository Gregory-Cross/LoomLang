"""usage: mutate.py PROGRAM.json LABEL [NMAX]
Every one-place change of right inputs (prime certificates up to NMAX, all factor claims d,e <= n+2 for n <= 20), at every depth;
the program's answer is compared with my spec and with trial division."""
import json,sys,collections,time
from interp import *; import spec
CL=lambda t,v:K('claim',t,v)
def junk(n): return [0,1,2,3,n-1,n,n+1,2*n,(),(0,),(2,2),K('pcert',0,()),K('pcert',1,()),K('claim',0,()),NONE,T,F,K('prime',0,())]
def one(v,n):
    """all values that differ from v in one place"""
    for j in junk(max(n,1)): yield j
    if type(v) is int:
        yield v+1
        if v: yield v-1
        yield v*2;yield v*v
    elif type(v) is tuple:
        for i,a in enumerate(v):
            for b in one(a,n): yield v[:i]+(b,)+v[i+1:]
            yield v[:i]+v[i+1:]; yield v[:i]+(a,)+v[i:]
            for j in range(i): w=list(v);w[i],w[j]=w[j],w[i];yield tuple(w)
        yield v+(0,); yield v+(2,)
    else:
        for b in one(v.v,n): yield K(v.ch,v.t,b)
        yield K(v.ch,1-v.t if v.t<2 else 0,v.v)
def inputs(nmax):
    for n in range(2,nmax+1):
        if spec.is_prime(n):
            x=(n,CL(0,spec.cert(n)));yield x;yield from one(x,n)
            for m in range(0,2*n+2): yield (m,x[1])
    for n in range(0,21):
        for a in range(0,n+3):
            for b in range(0,n+3): yield (n,CL(1,(a,b)))
        yield (n,CL(2,()));yield from one((n,CL(2,())),n)
    for a,b in((2,2),(3,5),(4,4)): yield from one((a*b,CL(1,(a,b))),a*b)
def test(full,nmax,limit=None):
    c=collections.Counter();ex={}
    for x in dict.fromkeys(inputs(nmax)):
        try: v=full(x)
        except RecursionError: v=None;c['no end']+=1
        a=v.ch if type(v) is K and v.ch in('prime','composite','unknown') else 'no'
        s=spec.answer(x);n=x[0] if type(x) is tuple and x else None
        c['tried']+=1;c['answer '+a]+=1
        if type(n) is int and (a=='prime' and not spec.is_prime(n) or a=='composite' and (n<2 or spec.is_prime(n))): c['WRONG '+a]+=1;ex.setdefault('WRONG '+a,x)
        if a!=s: c[f'{a}, spec says {s}']+=1;ex.setdefault(f'{a}, spec says {s}',x)
    return c,ex
if __name__=='__main__':
    t=time.time();c,ex=test(Fast(json.load(open(sys.argv[1]))),int(sys.argv[3]) if len(sys.argv)>3 else 60)
    print(sys.argv[2],dict(c),ex,'s',round(time.time()-t,1))

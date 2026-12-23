"""Bounded author desk model; no C, Lean or installed evaluator executed.

The primary model follows 0248 C lines 16–169. The independent oracle uses
Python's unbounded integers and conversion via repeated divmod. Set oracle
uses Python sets, not bitwise operands. All inputs deterministic.
"""
from hashlib import sha256
from itertools import product
from random import Random
from pathlib import Path
import json

B = 1 << 32
MASK = B - 1
def value(xs):
    return sum(x * B**i for i, x in enumerate(xs))

def oracle_words(x):
    if x == 0:
        return [0]
    out = []
    while x:
        x, r = divmod(x, B)
        out.append(r)
    return out

def beta(x):
    return max(1, x.bit_length())

def limb(xs, i):
    return xs[i] if i < len(xs) else 0

def bit(xs, i):
    return (xs[i//32] >> (i%32)) & 1

def cap(c):
    assert c >= 1
    return (c-1)//32+1

def decode(ds, b, m):
    fit, v, visits = True, 0, 0
    for i in range(b-1, -1, -1):
        k = bit(ds, i)
        visits += 1
        if fit:
            if v > (m-k)//2:
                fit = False
            else:
                v = 2*v+k
    return fit, v if fit else None, visits

def leftsize(x, a, ds, b, m):
    fit, d, visits = decode(ds, b, m)
    if a == 1 and x[0] == 0:
        return (1, 0, True), visits
    if not fit or d > m-a:
        return None, visits
    return (a+d, d, False), visits

def rightsize(a, ds, b, m):
    if b > beta(a):
        return (1, 0, True), 0
    fit, d, visits = decode(ds, b, m)
    assert fit
    if d >= a:
        return (1, 0, True), visits
    return (a-d, d, False), visits

def left_emit(xs, plan):
    c, d, fill = plan
    if fill:
        assert c == 1
        return [0]
    q, r = divmod(d, 32)
    out = []
    for j in range(cap(c)):
        v = 0
        if j >= q:
            k = j-q
            v = limb(xs, k) << r
            if r and k:
                h = limb(xs, k-1) >> (32-r)
                assert v & h == 0
                v |= h
        assert 0 <= v < 1 << 64
        out.append(v & MASK)
    return out

def right_emit(xs, plan):
    c, d, fill = plan
    if fill:
        assert c == 1
        return [0]
    q, r = divmod(d, 32)
    out = []
    for j in range(cap(c)):
        k = q+j
        assert k < len(xs)
        v = xs[k] >> r
        if r and k+1 < len(xs):
            h = xs[k+1] << (32-r)
            assert v & h == 0
            v |= h
        assert 0 <= v < 1 << 64
        out.append(v & MASK)
    return out

def op(name, x, y):
    if name == "and":
        return x & y
    if name == "or":
        return x | y
    if name == "xor":
        return x ^ y
    assert False

def binsize(name, xs, a, ys, b):
    r = min(a,b) if name == "and" else max(a,b)
    for i in range(r-1, -1, -1):
        x = bit(xs, i) if i < a else 0
        y = bit(ys, i) if i < b else 0
        if op(name,x,y):
            return i+1
    return 1

def bin_emit(name,xs,ys,c):
    return [op(name,limb(xs,j),limb(ys,j)) for j in range(cap(c))]

def left_rec(xs, d):
    q, r = divmod(d,32)
    f, h = 1<<r, 1<<(32-r)
    out, carry = [0]*q, 0
    for x in xs:
        out.append(x%h*f+carry)
        carry = x//h
    return out+[carry]

def right_rec(xs,d):
    q,r=divmod(d,32)
    f,h=1<<r,1<<(32-r)
    a=xs[q:]
    return [x//f+(limb(a,i+1)%f)*h for i,x in enumerate(a)]

def trim(xs):
    while xs and xs[-1]==0:
        xs=xs[:-1]
    return xs or [0]

def main():
    rng=Random(263)
    fixed=[0,1,2,3,B-2,B-1,B,B+1,2*B,2*B+3,B*B-1,B*B,
           B*B+1,B**3-1,B**3+17,B**4-1]
    vals=fixed+[rng.getrandbits(rng.randint(0,160)) for _ in range(144)]
    shifts=[0,1,2,30,31,32,33,34,62,63,64,65,95,96,97,127,128,129,159,160,161,191]
    nshift=0
    nbin=0
    nwidth=0
    ndual=0
    for x,d in product(vals,shifts):
        xs,ds=oracle_words(x),oracle_words(d)
        a,b=beta(x),beta(d)
        lp,lvisits=leftsize(xs,a,ds,b,(1<<32)-1)
        rp,rvisits=rightsize(a,ds,b,(1<<32)-1)
        le,re=left_emit(xs,lp),right_emit(xs,rp)
        ol,orr=oracle_words(x*2**d),oracle_words(x//2**d)
        assert le==ol and re==orr
        assert lp[0]==beta(x<<d) and rp[0]==beta(x>>d)
        assert len(le)==cap(lp[0]) and len(re)==cap(rp[0])
        assert lvisits==b and rvisits==(b if b<=beta(a) else 0)
        lr,rr=left_rec(xs,d),right_rec(xs,d)
        assert trim(lr)==ol and trim(rr)==orr
        assert all(0<=z<B for z in lr+rr)
        assert value(lr)==x<<d and value(rr)==x>>d
        nshift+=2
        ndual+=2
    for x,y in product(vals,vals):
        xs,ys=oracle_words(x),oracle_words(y)
        a,b=beta(x),beta(y)
        for name in ("and","or","xor"):
            c=binsize(name,xs,a,ys,b)
            z=bin_emit(name,xs,ys,c)
            v=op(name,x,y)
            assert z==oracle_words(v) and c==beta(v)
            assert len(z)==cap(c)
            assert z[-1]>0 or z==[0]
            assert all(0<=t<B for t in z)
            nbin+=1
            nwidth+=1
    # Inputs with redundant high words deliberately test only mathematical
    # selectors/padding, not the canonical C adapter preconditions.
    npad=0
    for x in vals:
        xs=oracle_words(x)
        for n in (0,1,2,4):
            pad=xs+[0]*n
            assert value(pad)==x and trim(pad)==xs
            for i in range(len(pad)+2):
                assert limb(pad,i)==limb(xs,i)
                npad+=1
    nset=0
    for n in range(0,7):
        for x,y in product(range(1<<n),repeat=2):
            sx={i for i in range(n) if (x>>i)&1}
            sy={i for i in range(n) if (y>>i)&1}
            pack=lambda s: sum(2**i for i in s)
            assert pack(sx)==x
            assert pack(sx&sy)==x&y
            assert pack(sx|sy)==x|y
            assert pack(sx^sy)==x^y
            assert pack(sx-sy)==x^(x&y)
            nset+=1
    nguard=0
    for m in (255,(1<<32)-1,(1<<64)-1):
        for v in sorted({0,1,m//2,m//2+1,m-1,m,m+1}):
            for k in (0,1):
                assert (v<=(m-k)//2)==(2*v+k<=m)
                if v>m:
                    assert 2*v+k>m
                nguard+=1
        for d in (0,1,31,32,255,m-1,m,m+1,2*m+1,2*m+2):
            ds=oracle_words(d)
            fits,v,visits=decode(ds,beta(d),m)
            assert fits==(d<=m) and v==(d if fits else None)
            assert visits==beta(d)
            for x in (0,1,B+1):
                a=beta(x)
                p,_=leftsize(oracle_words(x),a,ds,beta(d),m)
                assert (p is not None)==(x==0 or a+d<=m)
                if p is not None:
                    assert p[0]==(1 if x==0 else a+d)
                # Right plan header model only; cannot materialize a left
                # value with an astronomical shift.
                p,visits=rightsize(a,ds,beta(d),m)
                assert p[0]==max(1,a-d)
                assert p[2]==(d>=a)
                assert visits==0 if beta(d)>beta(a) else visits==beta(d)
                nguard+=2
    examples=[
        trim(left_rec([1],32))==[0,1],
        trim(left_rec([MASK],1))==[B-2,1],
        trim(right_rec([0,1],32))==[1],
        trim(right_rec([1],33))==[0],
        trim([0&1,1&0])==[0],
        trim([0|1,1|0])==[1,1],
        trim([MASK^MASK])==[0],
        (13^(13&6))==9,
    ]
    assert all(examples)
    print("PASS: author Python model, not Lean or C")
    print("values",len(vals),"shifts",len(shifts))
    print("shift case-operation rows",nshift)
    print("shift recurrence comparisons",ndual)
    print("bitwise ordered case-operation rows",nbin)
    print("bitwise exact-width comparisons",nwidth)
    print("zero-pad selector checks",npad)
    print("set ordered pairs, n=0..6",nset)
    print("host-bound checks",nguard)
    print("closed examples", sum(examples),"/",len(examples))
    print("None of these finite controls establish a universal theorem or a host build.")
if __name__=="__main__":
    main()

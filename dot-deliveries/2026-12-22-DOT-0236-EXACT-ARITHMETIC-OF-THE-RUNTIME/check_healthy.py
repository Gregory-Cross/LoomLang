"""Ordinary arithmetic desk model, not execution of project code."""
from collections import Counter
from hashlib import sha256
from itertools import product
from random import Random
import json
import pathlib
import sys

B = 1 << 32
MASK = B - 1
MAX_SIZE = (1 << 64) - 1
SEED = 23620261222

def encode(n):
    assert n >= 0
    a = []
    while n:
        n, d = divmod(n, B)
        a.append(d)
    return tuple(a or [0])

def decode(a, base=B):
    return sum(d * base ** i for i, d in enumerate(a))

def canonical(a):
    return bool(a) and all(isinstance(d, int) and 0 <= d < B for d in a) and (len(a) == 1 or a[-1] != 0)

def trim(a):
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return tuple(a)

def width(n):
    return max(1, n.bit_length())

def word(a, i):
    return a[i] if i < len(a) else 0

def digit(a, i):
    return (a[i // 32] >> (i % 32)) & 1

def measured(add, x, y, a, b, trace=None):
    m = max(a,b)
    w, c = 1, 0
    # Counts are by position, not by identity; ordered read transcript digested.
    reads = [0,0]
    for i in range(m):
        l = digit(x,i) if i<a else 0
        r = digit(y,i) if i<b else 0
        if trace is not None:
            if i<a: trace.append((1,i,l))
            if i<b: trace.append((2,i,r))
        reads[0] += i < a
        reads[1] += i < b
        if (l ^ r ^ c) & 1:
            w = i+1
        c = (l+r+c) >> 1 if add else int(l < r+c)
        assert c in (0,1)
    return (m+c if add else (1 if c else w)), reads

def cmp_words(x,y):
    if len(x) != len(y):
        return 1 if len(x)>len(y) else -1
    for i in reversed(range(len(x))):
        if x[i] != y[i]:
            return 1 if x[i]>y[i] else -1
    return 0

def cmp_bits(x,y,a,b,trace=None):
    if a != b:
        return (1 if a>b else -1), None, 0
    for i in reversed(range(a)):
        l = digit(x,i)
        r = digit(y,i)
        if trace is not None: trace.extend(((1,i,l),(2,i,r)))
        if l != r:
            return (1 if l>r else -1), i, 2*(a-i)
    return 0, None, 2*a

def add_words(x,y,count):
    assert count >= max(len(x),len(y)) and count>0
    out = [0]*count
    c = high = 0
    for i in range(count):
        v = word(x,i)+word(y,i)+c
        assert 0 <= v <= 2*B-1
        high=max(high,v)
        out[i]=v & MASK
        c=v >> 32
        assert c in (0,1)
    assert c==0
    return trim(out),high

def sub_words(x,y,count):
    assert count>0
    out = [0]*count
    if cmp_words(x,y)<=0:
        return (0,),0
    c=high=0
    for i in range(len(x)):
        a=word(x,i); b=word(y,i)+c
        assert 0<=a<B and 0<=b<=B
        high=max(high,b)
        # Exact remainder represents the ordinary 32-bit digit.
        d=(a-b) % B
        if i<count:
            out[i]=d
        else:
            assert d==0
        c=int(a<b)
        assert c in (0,1)
    assert c==0
    return trim(out),high

def quote(add,a,b):
    m=max(a,b)
    assert a and b and m <= (MAX_SIZE-4*64-8)//6
    p=0; t=2*(a+b+2)
    while t:
        p+=1; t >>=1
    r=m+1 if add else a
    w=a+b+r+2*(m+1)+4*p
    lo=hi=1
    interval=False
    if add:
        lo=m+1 if a==b and a>1 else m
        hi=m+1
    elif a>b and a-b>1:
        lo,hi=a-1,a
    else:
        interval=True
        if a==b and a>1: hi=a-1
        if a>b: hi=a
    return (w,lo,hi,interval)

def domain(add,a,b):
    # Independent header-domain rule stated in ADD.md/Sub.md.
    if add:
        return {a+1} if a==b and a>=2 else {max(a,b),max(a,b)+1}
    if a<b:
        return {1}
    if a==b:
        return set(range(1,max(1,a-1)+1))
    if a==b+1:
        return set(range(1,a+1))
    return {a-1,a}

def dec_digits(n):
    ds=[]
    while True:
        n,r=divmod(n,10)
        ds.append(chr(ord('0')+r))
        if not n: return ''.join(reversed(ds))

def bin_digits(z,w):
    return ''.join(str(digit(z,i)) for i in reversed(range(w)))

def test_grid(alphabet,base,positive=False):
    for k in (1,2,3):
        for a in product(alphabet,repeat=k):
            if k>1 and a[-1]==0: continue
            n=decode(a,base)
            if positive and n==0: continue
            yield encode(n)

def arbitrary(r,L):
    d=[r.getrandbits(32) for _ in range(L)]
    d[-1]=r.randrange(1,B)
    return tuple(d)

stats={}
digest=sha256()
def test_pair(panel,x,y):
    assert canonical(x) and canonical(y)
    X,Y=decode(x),decode(y)
    a,b=width(X),width(Y)
    s=stats.setdefault(panel,Counter())
    s['pairs']+=1
    s['max_operand_words']=max(s['max_operand_words'],len(x),len(y))
    s['max_operand_width']=max(s['max_operand_width'],a,b)
    s['zero_operands']+=(X==0)+(Y==0)
    s['equal_pairs']+=X==Y
    want_cmp=(X>Y)-(X<Y)
    assert cmp_words(x,y)==want_cmp
    trace=[] if panel=="small_integer_grid" else None
    br,idx,nreads=cmp_bits(x,y,a,b,trace)
    assert br==want_cmp
    independent_index=None if a!=b or X==Y else (X^Y).bit_length()-1
    assert idx==independent_index
    assert nreads==(0 if a!=b else (2*a if X==Y else 2*(a-independent_index)))
    cwp=a+b+3+4*(2*(a+b+2)).bit_length()+(1 if a!=b else 1+2*max(a,b))
    assert cwp == a+b+4+4*(2*(a+b+2)).bit_length()+(2*a if a==b else 0)
    if trace is not None:
        expected_trace=[] if a!=b else [(pos,i,int(format(value,"b")[len(format(value,"b"))-1-i])) for i in range(a-1,a-1-nreads//2,-1) for pos,value in ((1,X),(2,Y))]
        assert trace==expected_trace
        s["order_trace_checks"]+=1
    s['compare_checks']+=1
    s['order_digit_reads']+=nreads
    for add in (True,False):
        Z=X+Y if add else max(X-Y,0)
        wz=width(Z)
        trace=[] if panel=="small_integer_grid" else None
        w,counts=measured(add,x,y,a,b,trace)
        if trace is not None:
            expected_trace=[(pos,i,int(str_value[-1-i])) for i in range(max(a,b)) for pos,str_value in ((1,format(X,"b")),(2,format(Y,"b"))) if i<len(str_value)]
            assert trace==expected_trace
            s["size_trace_checks"]+=1
        assert w==wz and counts==[a,b]
        count=(w-1)//32+1
        assert (count-1)*32 < w <= count*32
        z,high=(add_words if add else sub_words)(x,y,count)
        assert canonical(z) and decode(z)==Z and len(z)==len(encode(Z)) and z==encode(Z)
        s['max_add_intermediate' if add else 'max_sub_intermediate']=max(s['max_add_intermediate' if add else 'max_sub_intermediate'],high)
        assert bin_digits(z,w)==format(Z,'b') and len(bin_digits(z,w))==w
        assert dec_digits(Z)==str(Z) and int(dec_digits(Z))==Z
        # The modeled quote computes p by shifts; the independent rule uses bit length.
        W,lo,hi,inter=quote(add,a,b)
        expected=a+b+(max(a,b)+1 if add else a)+2*(max(a,b)+1)+4*(2*(a+b+2)).bit_length()
        got_set=set(range(lo,hi+1)) if inter else {lo,hi}
        assert W==expected and got_set==domain(add,a,b) and w in got_set
        assert W <= 5*max(a,b)+3+4*64
        # Benign grant checks use exact mathematical comparison, not machine fault states.
        for grant_w,grant_c,want in [(W-1,w,'work'),(W,w-1,'construction'),(W,w,'return'),(W+1,w+1,'return')]:
            actual='work' if grant_w<W else 'construction' if grant_c<w else 'return'
            assert actual==want
            s['grant_cases']+=1
        s['add_checks' if add else 'sub_checks']+=1
        s['size_scan_operand_reads']+=sum(counts)
        s['max_result_width']=max(s['max_result_width'],w)
        digest.update(json.dumps([panel,X,Y,add,Z,w,W,lo,hi,inter,want_cmp,idx,nreads],separators=(',',':')).encode()+b'\n')

def main():
    assert canonical((0,))
    a=list(test_grid((0,1,B//2,B-2,B-1),B))
    b=list(test_grid((0,1,1<<63,(1<<64)-2,(1<<64)-1),1<<64,positive=True))
    for panel,A in [('canonical_word_grid',a),('canonical_block_grid',b)]:
        for x,y in product(A,repeat=2):
            test_pair(panel,x,y)
    r=Random(SEED)
    for i in range(12000):
        L=r.randrange(1,41)
        M=r.randrange(1,41) if i%3==0 else L
        x=arbitrary(r,L)
        y=x if i%3==2 else arbitrary(r,M)
        if i%97==0: x=(0,)
        if i%113==0: y=(0,)
        test_pair('seeded_random',x,y)
    for x,y in product(range(32),repeat=2):
        test_pair('small_integer_grid',encode(x),encode(y))
    result={'seed':SEED,'panels':{p:dict(s) for p,s in stats.items()},
            'total_pairs':sum(s['pairs'] for s in stats.values()),
            'semantic_results_sha256':digest.hexdigest(),
            'python':sys.version.split()[0],
            'scope':'Desk-only healthy canonical arithmetic; no project code or machine execution.'}
    print(json.dumps(result,sort_keys=True,indent=2))
    pathlib.Path('COUNTS.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    main()

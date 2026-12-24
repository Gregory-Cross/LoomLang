"""One local digit-action at a time, independent of record-model price. Exact ints only."""
import random,json
def bits(x): return max(1,x.bit_length())
def digit(x,i): return x>>i&1
def val(xs): return sum(v<<i for i,v in enumerate(xs))
def price(a,b,route):
    p=bits(2*(a+b+2))
    if route=='mul': R=a+b; T=R+8*p; g=a*b+2*R
    elif route=='long':
        K=a-b+1; B=b+1; R=a+4; T=B+K+8*p; g=B+K*(B+1)+b+R
    elif route=='short': R=a+4; T=8*p; g=R
    else: return (a+b+4,3,0,1)
    return (a+b+R+T+g,R,T,g)
def product(x,y):
    a,b=bits(x),bits(y); R=a+b; p=bits(2*(a+b+2))
    store=[0]*R; carry=acts=0; width=1; peak=0; readsx=readsy=0
    for k in range(R):
        acc=carry
        for i in range(max(0,k-b+1),min(a-1,k)+1):
            # one product of two operand digits; no other read
            acc+=digit(x,i)*digit(y,k-i); acts+=1; readsx+=1; readsy+=1
            peak=max(peak,acc)
            assert 0<=acc<2**p
        # close one column and write one store digit
        store[k]=acc&1; carry=acc>>1; acts+=1
        if store[k]:width=k+1
    assert carry==0 and readsx==readsy==a*b
    out=[None]*width; formed=0
    for k in range(R-1,-1,-1):
        acts+=1
        if k<width: out[k]=store[k]; formed+=1
    z=val(out)
    w,Rp,T,g=price(a,b,'mul'); assert z==x*y and width==bits(z) and formed==width and acts==g and len(store)==R==Rp and T==len(store)+8*p
    return acts,formed,T,peak
def division(n,d):
    a,b=bits(n),bits(d);p=bits(2*(a+b+2))
    if d==0:
        # Loom's zero-divisor tuple of admitted zero and obtained n, not Euclidean division.
        return 'zero',1,3,0,0
    if a<b:
        # Short schedule: emit a digits of n, one zero, pair.
        acts=formed=0;out=[0]*a
        for i in range(a-1,-1,-1): out[i]=digit(n,i);acts+=1;formed+=1
        acts+=1;formed+=1
        for _ in range(3):acts+=1;formed+=1
        w,R,T,g=price(a,b,'short')
        assert val(out)==n and n<d and acts==g and formed==R
        return 'short',acts,formed,T,0
    B=b+1;K=a-b+1;buf=[0]*B;store=[0]*K;acts=nr=dr=0
    for i in range(B-1,-1,-1):
        if i<b-1: buf[i]=digit(n,i+K);nr+=1
        else:buf[i]=0
        acts+=1
    s=val(buf);assert 0<=s<d
    maxsmall=0;qwidth=None
    for k in range(K-1,-1,-1):
        neg=buf[-1];carry=1-neg
        prev=digit(n,k);nr+=1
        for i in range(B):
            z=prev+((digit(d,i) if i<b else 0)^(1-neg))+carry
            if i<b:dr+=1
            old=buf[i];small=(neg*4+z)*2+old;maxsmall=max(maxsmall,small)
            assert 0<=small<16<=2**p
            buf[i]=z&1;prev=old;carry=z>>1;acts+=1
        sval=val(buf)-(2**B if buf[-1] else 0)
        assert -d<=sval<d
        z=1-buf[-1];store[k]=z;acts+=1
        if qwidth is None and (z or k==0):qwidth=k+1
    neg=buf[-1];carry=0;rwidth=1
    for i in range(b):
        z=buf[i]+(digit(d,i)+carry if neg else 0)
        if neg:dr+=1
        buf[i]=z&1;carry=z>>1;acts+=1
        if i==0 or buf[i]:rwidth=i+1
    assert nr==a and dr==(K+neg)*b
    q=[None]*qwidth;r=[None]*rwidth;formed=0
    for k in range(K-1,-1,-1):
        acts+=1
        if k<qwidth:q[k]=store[k];formed+=1
    for i in range(b-1,-1,-1):
        acts+=1
        if i<rwidth:r[i]=buf[i];formed+=1
    for _ in range(3):acts+=1;formed+=1
    Q,V=val(q),val(r);w,R,T,g=price(a,b,'long')
    assert (Q,V)==divmod(n,d) and qwidth==bits(Q) and rwidth==bits(V) and acts==g and formed==3+qwidth+rwidth<=R
    assert T==len(buf)+len(store)+8*p
    return 'long',acts,formed,T,maxsmall
def main():
    tally={r:0 for r in ['mul','long','short','zero']};actions=0;peakprod=0;maxsmall=0
    def test(a,b):
        nonlocal actions,peakprod,maxsmall
        x=product(a,b); tally['mul']+=1;actions+=x[0];peakprod=max(peakprod,x[3])
        route,g,c,T,s=division(a,b);tally[route]+=1;actions+=g;maxsmall=max(maxsmall,s)
    for n in range(128):
        for d in range(128):test(n,d)
    rng=random.Random(535)
    for _ in range(500):
        a=rng.randrange(1,301);b=rng.randrange(1,a+1)
        test((1<<(a-1))|rng.getrandbits(a-1),(1<<(b-1))|rng.getrandbits(b-1))
    print(json.dumps({'tally':tally,'scheduled_visits_including_zero_route_gamma':actions,'peak_product_accumulator':peakprod,'max_div_small_code':maxsmall,'drawn_long':500,'exhaustive_pairs':128**2,'status':'PASS'}))
if __name__=='__main__':main()

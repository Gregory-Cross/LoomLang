"""Bounded mathematical transcription; no C/Lean execution."""
import hashlib,json,pathlib,random,sys
P=pathlib.Path(__file__).resolve().parent
root=P.parent
bind=json.loads((root/'public-inputs.json').read_bytes())
for f in bind['files']:
    assert hashlib.sha256((root/'inputs'/f['path']).read_bytes()).hexdigest()==f['sha256']
B=1<<32
half=B//2
def val(xs):return sum(x*B**i for i,x in enumerate(xs))
def fixed(n,x):
    out=[]
    for _ in range(n):
        x,d=divmod(x,B);out.append(d)
    return out
def canon(xs):
    xs=list(xs)
    while len(xs)>1 and xs[-1]==0:xs.pop()
    return xs or [0]
def sd(old,sub):
    b=int(old<sub);out=old+B*b-sub
    assert 0<=out<B and old+B*b==out+sub
    return out,b
def subrow(a,ds,us):
    c=b=0;out=[]
    for d,u in zip(ds,us):
        p=a*d+c;c,lo=divmod(p,B)
        assert p<1<<64
        o,b=sd(u,lo+b);out.append(o)
    o,b=sd(us[-1],c+b);out.append(o)
    assert val(us)+b*B**len(us)==val(out)+a*val(ds)
    return out,b
def addrow(ds,us):
    c=0;out=[]
    for d,u in zip(ds+[0],us):
        c,o=divmod(u+d+c,B);out.append(o)
    assert val(out)+c*B**len(us)==val(us)+val(ds)
    return out,c
counts={'tests':0,'short':0,'oneword':0,'normal':0,'window_steps':0,'decrements':[0,0,0],'addbacks':0}
def normalized_step(D,n,W):
    k=B**n;d=D//(B*k);H=W//(B*k);T=D//k;A=W//k
    q,r=divmod(W,D);a=min(B-1,H//d);start=a;rem=H-a*d
    assert q<=a<=q+2 and 0<=rem<2*B
    for _ in range(2):
        assert (A<a*T)==(rem<B and a*(T%B)>rem*B+A%B)
        if A<a*T:a-=1;rem+=d
    assert A>=a*T and q<=a<=q+1
    counts['decrements'][start-a]+=1
    ds=fixed(n+2,D);us=fixed(n+3,W)
    us,b=subrow(a,ds,us)
    assert b==int(W<a*D)
    if b:
        a-=1;us,c=addrow(ds,us);assert c==1
        counts['addbacks']+=1
    assert (a,val(us))==(q,r)
    counts['window_steps']+=1
    return a,r
def scan(f,words,r):
    out=[]
    for x in words[::-1]:
        q,r=f(r*B+x);out.insert(0,q)
    return out,r
def model(xs,ds):
    X,V=val(xs),val(ds);m=len(xs);N=len(ds)
    if m<N:counts['short']+=1;return [0],xs
    if N==1:
        counts['oneword']+=1;q,r=scan(lambda W:divmod(W,V),xs,0);return canon(q),[r]
    counts['normal']+=1
    top=ds[-1];s=0
    while top<half:s+=1;top*=2
    t=2**s;D=V*t;U=X*t;Q=m-N+1;n=N-2
    assert half*B**(N-1)<=D<B**N and U<D*B**Q and s<=31
    q,r=scan(lambda W:normalized_step(D,n,W),fixed(Q,U%B**Q),U//B**Q)
    assert r%t==0
    return canon(q),canon(fixed(N,r//t))
def check(x,d):
    before=counts['addbacks']; got=model(x,d);want=tuple(canon(fixed(l+1,v)) for l,v in zip([len(x),len(d)],divmod(val(x),val(d))))
    assert got==want and val(got[0])*val(d)+val(got[1])==val(x) and val(got[1])<val(d)
    counts['tests']+=1
    return {'x':x,'d':d,'q':got[0],'r':got[1],'addbacks':counts['addbacks']-before}
examples=[([0],[1]),([9],[2]),([0,1],[3]),([3],[4,1]),([0,3],[0,1]),([B-1,B-1],[B-1,1]),([B-2,B-1,half],[B-1,B-1,half]),([B-3,B-1,1,1],[B-1,B-1,half])]
example_results=[check(x,d) for x,d in examples]
assert example_results[-2]['addbacks']>=1 and example_results[-1]['addbacks']>=1
rng=random.Random(257)
for _ in range(3000):
    m=rng.randint(1,8);n=rng.randint(1,8)
    xs=[rng.randrange(B) for _ in range(m-1)]+[rng.randrange(1,B)]
    ds=[rng.randrange(B) for _ in range(n-1)]+[rng.randrange(1,B)]
    check(xs,ds)
print(sys.version)
print(json.dumps({'source_hashes':len(bind['files']),'counts':counts,'examples':example_results,'scope':'ordinary mathematical desk model, no Lean/native or installed qualification'},indent=2))

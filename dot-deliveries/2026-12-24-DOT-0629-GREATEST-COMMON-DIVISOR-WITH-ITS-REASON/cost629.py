"""Independent execution of E4 value and quote equations for the generated fragment."""


def bits(x):
    return max(1, x.bit_length())


def price(op, x, y):
    a, b = bits(x), bits(y)
    p, m = bits(2*(a+b+2)), max(a,b)
    if op == "compare":
        return (0 if x < y else 2 if x > y else 1), (a+b+4+4*p+(2*m if a==b else 0),2)
    if op == "add":
        return x+y,(a+b+3*(m+1)+4*p,bits(x+y))
    if op == "mul":
        R=a+b
        return x*y,(a+b+4*R+8*p+a*b,bits(x*y))
    if op == "divmod":
        R=a+4
        if y == 0:
            return (0,x),(a+b+4,3)
        q,r=divmod(x,y)
        if a < b:
            return (q,r),(a+b+2*R+8*p,R)
        B,K=b+1,a-b+1
        return (q,r),(a+b+2*R+2*B+2*K+8*p+K*B+b,3+bits(q)+bits(r))
    raise ValueError(op)


def calculate(doc):
    book = []
    refs = {}
    for k,v in doc["pool"].items():
        refs[k] = v if type(v) is int else tuple(refs[n] for n in v[1])
    defs = doc["program"]["definitions"]
    def ev(d,site,env):
        op,*a = defs[d]["sites"][site]
        pay=(1,0)
        if op=="local":
            value=env[a[0]]
        elif op=="literal":
            value=refs[a[0]]
        elif op=="let":
            return ev(d,a[1],{**env,d+"."+site:ev(d,a[0],env)})
        elif op=="case_of":
            return ev(d,dict(a[2])[ev(d,a[0],env)],env)
        elif op=="get":
            xs,i=map(lambda s:ev(d,s,env),a)
            value=xs[i]
            pay=(2+bits(i),0)
        elif op=="prim":
            x,y=map(lambda s:ev(d,s,env),a[1])
            value,pay=price(a[0],x,y)
        elif op=="call":
            to,args=a
            vs=[ev(d,s,env) for s in args]
            book.append((d+"."+site,op,pay))
            local={to+"."+p:v for p,v in zip(defs[to]["parameters"],vs,strict=True)}
            return ev(to,defs[to]["root"],local)
        else:
            raise ValueError(op)
        book.append((d+"."+site,a[0] if op=="prim" else op,pay))
        return value
    book.append(("main.entry","entry",(1,0)))
    root=refs[doc["admissions"][doc["offered"][0]]]
    answer=ev("main",defs["main"]["root"],{"main.input":root})
    return answer,book


def paid(book):
    return tuple(map(sum,zip(*(p for _,_,p in book))))


def bound(doc,D):
    """Static path bound for acyclic checker graphs with natural inputs of width at most D."""
    assert D>=1
    defs=doc["program"]["definitions"]
    def n(d,site):
        op,*a=defs[d]["sites"][site]
        if op in ("local","literal"):return 1
        if op=="let":return n(d,a[0])+n(d,a[1])
        if op=="case_of":return n(d,a[0])+max(n(d,b) for _,b in a[2])
        if op=="get":return 1+sum(n(d,s) for s in a)
        if op=="prim":return 1+sum(n(d,s) for s in a[1])
        if op=="call":return 1+sum(n(d,s) for s in a[1])+n(a[0],defs[a[0]]["root"])
        raise ValueError(op)
    events=1+n("main",defs["main"]["root"])
    t=2*D+2
    return events, (events*(10*(t+8)**2), events*(2*t+4))

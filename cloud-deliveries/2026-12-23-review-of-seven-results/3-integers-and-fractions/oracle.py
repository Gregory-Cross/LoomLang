"""Right answers by Python int and Fraction, written from EXPECTED.md; and the list of public functions."""
from fractions import Fraction as Q
from math import gcd
from loom import *
SIGN="signed row"; NAT="natural"; FR="reduced fraction"; RAW="raw fraction"
INT=[("fromnat",[NAT]),("neg",[SIGN]),("add",[SIGN]*2),("sub",[SIGN]*2),("cmp",[SIGN]*2),("mul",[SIGN]*2),("div",[SIGN]*2),("size",[SIGN]),("check",[SIGN]*4)]
FRA=[("q_fromint",[SIGN]),("q_read",[RAW]),("q_neg",[FR]),("q_add",[FR]*2),("q_sub",[FR]*2),("q_mul",[FR]*2),("q_cmp",[FR]*2),("q_inv",[FR]),("q_div",[FR]*2),
 ("q_gcdpublic",[NAT]*2),("q_harmeach",[NAT]),("q_harmfinal",[NAT]),("q_checkadd",[FR,FR,RAW,SIGN,SIGN]),("q_checkmul",[FR,FR,RAW,SIGN,SIGN]),("q_solve",[FR]*6)]
BAD=Case("qout",2,()); ZERO=Case("qout",1,()); SING=Case("qout",3,()); ok=lambda v:Case("qout",0,v)
order=lambda a,b:Case("order",0 if a<b else 1 if a==b else 2,())
issign=lambda v:type(v) is Case and v.name=="zrow" and v.tag in(0,1) and nat(v.payload)
def state(v,raw):
    """0 good, 1 zero denominator, 2 wrong"""
    if not(tup(v) and len(v)==2 and issign(v[0]) and nat(v[1])): return 2
    if v[1]==0: return 1
    return 0 if raw or gcd(unz(v[0]),v[1])==1 else 2
def state_of(kind,v): return 2*(not issign(v)) if kind==SIGN else 2*(not nat(v)) if kind==NAT else state(v,kind==RAW)
fr=lambda q:(z(q.numerator),q.denominator); val=lambda v:Q(unz(v[0]),v[1])
def euclid(a,b):
    if b==0: return 0,a
    r=a%abs(b); return (a-r)//b,r
def right(op,xs):
    isq=op.startswith("q_"); kinds=dict(INT+FRA)[op]; st=[state_of(k,x) for k,x in zip(kinds,xs)]
    if any(st):
        if "check" in op: return 0
        return NONE if not isq else [ZERO,BAD][next(s for s in st if s)-1]
    if not isq:
        if op=="fromnat": return z(xs[0])
        a=unz(xs[0]); b=unz(xs[1]) if len(xs)>1 else None
        if op=="check": return int(euclid(a,b)==(unz(xs[2]),unz(xs[3])))
        if op=="div": return tuple(map(z,euclid(a,b)))
        return {"neg":lambda:z(-a),"size":lambda:abs(a),"add":lambda:z(a+b),"sub":lambda:z(a-b),"mul":lambda:z(a*b),"cmp":lambda:order(a,b)}[op]()
    if op=="q_fromint": return ok((xs[0],1))
    if op=="q_gcdpublic": return gcd(*xs)
    if "harm" in op: return ok(fr(sum((Q(1,k) for k in range(1,xs[0]+1)),Q(0))))
    if "check" in op:
        a,b,c=map(val,xs[:3]); t=a+b if op=="q_checkadd" else a*b
        return int(t==c and unz(xs[3])*unz(xs[2][0])+unz(xs[4])*xs[2][1]==1)
    X=[val(x) for x in xs]; a=X[0]; b=X[1] if len(X)>1 else None
    if op=="q_solve":
        a,b,c,d,e,f=X; t=a*d-b*c
        return ok((fr((e*d-b*f)/t),fr((a*f-e*c)/t),1)) if t else SING
    if op=="q_inv": return ok(fr(1/a)) if a else ZERO
    if op=="q_div": return ok(fr(a/b)) if b else ZERO
    if op=="q_cmp": return ok(order(a,b))
    return ok(fr({"q_read":lambda:a,"q_neg":lambda:-a,"q_add":lambda:a+b,"q_sub":lambda:a-b,"q_mul":lambda:a*b}[op]()))
def cmd(op,xs):
    L,c=(FRA,"qcmd") if op.startswith("q_") else (INT,"zcmd")
    return Case(c,[o for o,_ in L].index(op),xs[0] if len(xs)==1 else tuple(xs))
def bez(n,d):
    """u,v with u n + v d = gcd"""
    if d==0: return (1 if n>=0 else -1),0
    u,v=bez(d,n%d); return v,u-n//d*v
def host(doc,op,k):
    """A foreign program: its entry takes a tuple of k arguments and calls op directly, not through main."""
    d=json.loads(json.dumps(doc)); D=d["program"]["definitions"]; S={"r":["call",op,["c%d"%i for i in range(k)]]}
    names={v:n for n,v in d["pool"].items() if type(v) is int}
    for i in range(k): S.update({"c%d"%i:["get","t%d"%i,"i%d"%i],"t%d"%i:["local","host.x"],"i%d"%i:["literal",names[i]]})
    if k==1: S={"r":["call",op,["c"]],"c":["local","host.x"]}
    D["host"]={"parameters":["x"],"root":"r","sites":S}; d["program"]["entry"]="host"; return d

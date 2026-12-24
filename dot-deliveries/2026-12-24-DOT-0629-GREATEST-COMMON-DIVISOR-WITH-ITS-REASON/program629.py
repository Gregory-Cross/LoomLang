"""Write the resolved Loom program and starts; no private inputs or third-party modules."""
import argparse
import hashlib
import json
from pathlib import Path


def emit(name, parameters, body):
    sites = {}
    def go(tree, bindings):
        site = f"s{len(sites)}"
        sites[site] = None
        op, *a = tree
        if op == "var":
            sites[site] = ["local", bindings[a[0]]]
        elif op == "n":
            sites[site] = ["literal", f"n{a[0]}"]
        elif op == "let":
            init = go(a[1], bindings)
            body = go(a[2], {**bindings, a[0]: name+"."+site})
            sites[site] = [op, init, body]
        elif op == "test":
            subject = go(a[0], bindings)
            yes = go(a[2], bindings)
            no = go(a[3], bindings)
            sites[site] = ["case_of", subject, "order", [[i,yes if i == a[1] else no] for i in range(3)], None]
            # A tree site must have only one parent, including between branches.
            for i in range(3):
                if i != a[1] and any(j < i and j != a[1] for j in range(3)):
                    sites[site][3][i][1] = go(a[3], bindings)
        elif op == "get":
            sites[site] = [op, *(go(x, bindings) for x in a)]
        else:
            sites[site] = [op, a[0], [go(x, bindings) for x in a[1:]]]
        return site
    root = go(body, {p: name+"."+p for p in parameters})
    return dict(parameters=parameters,root=root,sites=sites)


def V(name): return "var",name
def N(n): return "n",n
def P(op,x,y): return "prim",op,x,y
def L(name,x,y): return "let",name,x,y
def T(order,a,b,yes,no): return "test",P("compare",a,b),order,yes,no
def C(name,*a): return "call",name,*a
def get(x,i): return "get",x,N(i)
def rem(x,d): return get(P("divmod",x,d),1)
Z,O = N(0),N(1)
a,b,g,s,u,v,p,t = map(V, "abgsuvpt")
m,x,q = map(V, "mxq")


def handles_divisibility(inner):
    return T(1,g,Z,T(1,a,Z,T(1,b,Z,O,Z),Z),
                T(1,rem(a,g),Z,T(1,rem(b,g),Z,inner,Z),Z))


def gcd():
    e = T(1,s,Z,T(1,p,P("add",t,g),O,Z),
                T(1,s,O,T(1,t,P("add",p,g),O,Z),Z))
    return handles_divisibility(L("p",P("mul",a,u),L("t",P("mul",b,v),e)))


def pairs():
    p1=P("add",P("mul",a,V("up")),P("mul",b,V("vp")))
    p2=P("add",P("mul",a,V("un")),P("mul",b,V("vn")))
    return handles_divisibility(T(1,p1,P("add",p2,g),O,Z))


def program(kind):
    if kind == "gcd":
        fn, pp = gcd(), list("abgsuv")
    elif kind == "pairs":
        fn, pp = pairs(), ["a","b","g","up","un","vp","vn"]
    elif kind == "fraction":
        fn, pp = T(2,b,Z,C("gcd",a,b,O,s,u,v),Z), list("absuv")
    elif kind == "inverse":
        fn, pp = T(2,m,O,T(0,x,m,C("gcd",a,m,O,Z,x,q),Z),Z), list("amxq")
    elif kind == "euclid":
        fn, pp = T(1,b,Z,T(1,a,g,O,Z),C("euclid",b,rem(a,b),g)), list("abg")
    else:
        raise ValueError("unknown program")
    defs={"main":emit("main",["input"],C(kind,*(get(V("input"),i) for i in range(len(pp))))),
          kind:emit(kind,pp,fn)}
    if kind in ("fraction","inverse"):
        defs["gcd"]=emit("gcd",list("abgsuv"),gcd())
    return {"entry":"main","definitions":defs}


def raw(x):
    return json.dumps(x,separators=(",",":"),ensure_ascii=True).encode()+b"\n"


def startup(kind, values, w, c, name):
    pool = {f"n{x}":x for x in sorted(set(values) | set(range(7)))}
    pool["given"]=["tuple",[f"n{x}" for x in values]]
    identity=hashlib.sha256(raw([kind,values,w,c,name])).hexdigest()
    return dict(batch="dot629",start=identity,context={
        "admission":"dot629","admission_map":"dot629-map","build":"dot629-linux",
        "descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},
        "export":"b","program":identity,"schedule":"no-external-interruption","scope":"serial-root"},
        pool=pool, admissions={"input":"given"}, offered=["input"], builtin_pool=[],
        grant={"W":w,"C":c}, declarations=[], program=program(kind),
        selection=["main","entry",1])


def panel():
    base = 2**63
    a,b = base+2,base+1
    return [
        ("gcd", "wide", [a,b,1,0,b+1,a+1], 1),
        ("euclid", "wide-euclid", [a,b,1], 1),
        ("pairs", "wide-pairs", [a,b,1,b+1,0,0,a+1], 1),
        ("gcd", "gcd-24-9", [24,9,3,1,1,3], 1),
        ("gcd", "wrong-value", [24,9,1,1,1,3], 0),
        ("gcd", "not-divisor", [24,9,15,0,1,1], 0),
        ("gcd", "wrong-coefficient", [24,9,3,1,1,2], 0),
        ("gcd", "invalid-sign", [24,9,3,2,1,3], 0),
        ("gcd", "second-not-divisor", [24,9,6,0,1,2], 0),
        ("gcd", "zero-first", [0,9,9,1,0,1], 1),
        ("gcd", "zero-second", [24,0,24,0,1,0], 1),
        ("gcd", "zero-both", [0,0,0,99,8,9], 1),
        ("gcd", "wrong-zero", [24,0,0,0,1,0], 0),
        ("gcd", "wrong-zero-right", [0,9,0,1,0,1], 0),
        ("gcd", "positive-both-zero", [0,0,1,0,0,0], 0),
        ("fraction", "lowest", [14,25,0,9,5], 1),
        ("fraction", "reducible", [6,9,0,2,1], 0),
        ("fraction", "invalid-denominator", [1,0,0,1,0], 0),
        ("fraction", "zero-lowest", [0,1,1,0,1], 1),
        ("inverse", "valid-inverse", [35,12,11,32], 1),
        ("inverse", "bad-quotient", [35,12,11,31], 0),
        ("inverse", "other-representative", [35,12,23,67], 0),
        ("inverse", "modulus-one", [35,1,0,0], 0),
        ("inverse", "modulus-zero", [35,0,0,0], 0),
        ("inverse", "not-coprime", [6,9,7,4], 0),
    ]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory",type=Path)
    opt=ap.parse_args()
    opt.directory.mkdir(exist_ok=True)
    for k in ("gcd","fraction","inverse","euclid","pairs"):
        (opt.directory/(k+"-program.json")).write_bytes(raw(program(k)))
    for kind,name,values,want in panel():
        (opt.directory/(name+".json")).write_bytes(raw(startup(kind,values,100000,10000,name)))


if __name__ == "__main__":
    main()

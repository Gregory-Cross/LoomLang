"""Frozen toy resolved-program panel. Model input only, not a qualified E3 offer."""
import random

N=lambda v: ("lit",v)
L=lambda x: ("local",x)
T=lambda *xs: ("tuple",xs)
K=lambda n,j,p: ("case",n,j,p)
A=lambda s,n,arms,other=None: ("analysis",s,n,arms,other)
B=lambda name,i,b: ("let",name,i,b)
F=lambda f,*args: ("call",f,args)
V=lambda x: ("var",x)
P=lambda n,j,*ps: ("con",n,j,ps)
C=lambda n,j,v: ("case",n,2,j,v)
U=lambda *vs: ("tuple",vs)
NONE=C("option",0,U())

def plain(params,expr):return {"params":params,"root":expr}
def ruled(params,heads):return {"params":params,"rules":heads}

def template_specs(v=7,w=9):
    # Each form belongs to a3b-pair guard-free; all analysis choices have full coverage or else.
    # Branch tuple (number, binder, body), in written order; names lexical aliases here.
    choice=lambda s: A(s,"a",((1,"one",N(w)),(0,"zero",L("zero"))))
    simple=lambda inp,expression: (inp,{"main":plain(("p",),expression)})
    yield "A-map",*simple(C("a",0,v),choice(L("p")))
    yield "A-other-map",*simple(C("a",1,v),choice(L("p")))
    yield "A-else",*simple(C("a",1,v),A(L("p"),"a",((0,"x",L("x")),),N(w)))
    yield "A-outside-nat",*simple(v,A(L("p"),"a",((0,"x",L("x")),),N(w)))
    yield "A-outside-tuple",*simple(U(v),A(L("p"),"a",((0,"x",L("x")),),N(w)))
    yield "A-outside-choice",*simple(C("b",0,v),A(L("p"),"a",((0,"x",L("x")),),N(w)))
    inner=A(L("outer"),"b",((0,"inner",T(L("outer"),L("inner"))),(1,"x",N(w))))
    yield "A-nested",*simple(C("a",0,C("b",0,v)),A(L("p"),"a",((0,"outer",inner),(1,"x",N(w)))))
    yield "A-subject-built",*simple(v,A(K("a",0,L("p")),"a",((0,"x",L("x")),(1,"y",N(w)))))
    yield "A-body-built",*simple(C("a",0,v),A(L("p"),"a",((0,"x",K("b",0,L("x"))),(1,"y",N(w)))))
    yield "A-same-value",*simple(C("a",0,v),A(L("p"),"a",((1,"x",N(v)),(0,"y",B("z",N(v),L("z"))))))
    yield "A-none-arg",C("b",0,v),{"main":plain(("p",),F("id",A(L("p"),"a",((0,"a0",L("a0")),(1,"a1",L("a1")))))),"id":plain(("p",),L("p"))}
    # First match over full head, variable positions, nested constructors and empty-payload test.
    yield "R-first",C("a",0,v),{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((V("x"),),N(v)),((P("a",0,V("y")),),N(w))))}
    yield "R-partial",C("a",1,v),{"main":plain(("p",),F("f",N(w),L("p"))),"f":ruled(("u","v"),(((V("x"),P("a",0,V("z"))),L("x")),((V("x"),P("a",1,V("z"))),L("z"))))}
    yield "R-nested",C("a",0,C("b",1,v)),{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((P("a",0,P("b",0,V("z"))),),N(w)),((P("a",0,P("b",1,V("z"))),),L("z"))))}
    yield "R-empty",C("a",0,U()),{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((P("a",0),),N(v)),((V("x"),),N(w))))}
    yield "R-nonempty",C("a",0,v),{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((P("a",0),),N(v)),((V("x"),),N(w))))}
    yield "R-failure",C("b",0,v),{"main":plain(("p",),T(F("f",L("p"),N(w)),N(v))),"f":ruled(("u","v"),(((P("a",0,V("x")),V("y")),L("x")),))}
    yield "R-repeat",v,{"main":plain(("p",),F("f",L("p"),L("p"))),"f":ruled(("u","v"),(((V("x"),V("y")),T(L("x"),L("y"))),))}
    yield "R-subject-failure",C("b",0,v),{"main":plain(("p",),A(F("f",L("p")),"a",((0,"x",L("x")),(1,"y",N(w))))),"f":ruled(("p",),(((P("a",0,V("z")),),L("z")),))}
    yield "R-arg-failure",C("b",1,v),{"main":plain(("p",),F("g",F("f",L("p")),N(w))),"f":ruled(("p",),(((P("a",0,V("z")),),L("z")),)),"g":plain(("u","v"),L("v"))}
    yield "R-kind",v,{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((P("a",0,V("z")),),L("z")),((V("q"),),N(w))))}
    # Finite nested case chains use no loop, guard or arithmetic; each self argument removes a wrapper.
    def chain(d):
        x=C("a",1,v)
        for _ in range(d):x=C("a",0,x)
        return x
    for d in (0,1,2,3):
        yield f"T-select-{d}",chain(d),{"main":plain(("p",),F("f",L("p"))),"f":plain(("p",),A(L("p"),"a",((0,"step",F("f",L("step"))),(1,"base",L("base")))))}
        yield f"T-rule-{d}",chain(d),{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((P("a",0,V("x")),),B("new",L("x"),F("f",L("new")))),((P("a",1,V("z")),),L("z"))))}
    yield "T-nontail",chain(2),{"main":plain(("p",),F("f",L("p"))),"f":plain(("p",),A(L("p"),"a",((0,"step",T(F("f",L("step")))),(1,"base",L("base")))))}
    yield "T-fail",C("a",0,C("b",0,v)),{"main":plain(("p",),F("f",L("p"))),"f":ruled(("p",),(((P("a",0,V("x")),),F("f",L("x"))),((P("a",1,V("z")),),L("z"))))}
    yield "T-creator",chain(1),{"main":plain(("p",),F("g",F("f",L("p")))),"g":plain(("p",),L("p")),"f":plain(("p",),A(L("p"),"a",((0,"step",B("y",L("step"),F("f",L("y")))),(1,"base",L("base")))))}
    yield "T-two-args",chain(2),{"main":plain(("p",),F("f",L("p"),N(w))),"f":ruled(("p","q"),(((P("a",0,V("x")),V("y")),F("f",L("x"),L("y"))),((P("a",1,V("x")),V("y")),T(L("x"),L("y")))))}

def listify(x): return [listify(t) for t in x] if isinstance(x,tuple) else x

def resolve(inp,defs):
    pool={}; labels={}
    def intern(v):
        if v in labels:return labels[v]
        if isinstance(v,int): entry=v
        elif v[0]=="tuple":entry=["tuple",[intern(x) for x in v[1]]]
        else:entry=["case",v[1],v[2],v[3],intern(v[4])]
        label=f"v{len(pool)}"; labels[v]=label;pool[label]=entry;return label
    input_label=intern(inp)
    builtin=[intern(U()),intern(NONE)]
    resolved={}
    for d,definition in defs.items():
        sites={}
        def walk(expr,env):
            i=f"s{len(sites)}";sites[i]=None
            op,*xs=expr
            if op=="lit": item=["literal",intern(xs[0])]
            elif op=="local":item=["local",env[xs[0]]]
            elif op=="tuple":item=["tuple",[walk(x,env) for x in xs[0]]]
            elif op=="case":item=["case",xs[0],xs[1],walk(xs[2],env)]
            elif op=="call":item=["call",xs[0],[walk(x,env) for x in xs[1]]]
            elif op=="let":
                n,init,body=xs;item=["let",walk(init,env),walk(body,{**env,n:f"{d}.{i}"})]
            elif op=="analysis":
                s,n,arms,other=xs
                item=["case_of",walk(s,env),n,[[j,walk(b,{**env,bind:f"{d}.{i}.b{k}"})] for k,(j,bind,b) in enumerate(arms)],None if other is None else walk(other,env)]
            else:raise AssertionError(op)
            sites[i]=item;return i
        params=list(definition["params"])
        out={"parameters":params,"sites":sites}
        if "root" in definition:out["root"]=walk(definition["root"],{p:f"{d}.{p}" for p in params})
        else:
            def vars_of(p):
                if p[0]=="var": return (p[1],)
                return tuple(v for sub in p[3] for v in vars_of(sub))
            out["rules"]=[]
            for k,(ps,b) in enumerate(definition["rules"]):
                names=[v for p in ps for v in vars_of(p)]
                assert len(set(names))==len(names)
                out["rules"].append({"patterns":[listify(p) for p in ps],"body":walk(b,{n:f"{d}.r{k}.{n}" for n in names})})
        resolved[d]=out
    return {"pool":pool,"input":input_label,"builtin_pool":builtin,"declarations":{"a":2,"b":2},"program":{"entry":"main","definitions":resolved}}

def panel():
    for name,inp,defs in template_specs():yield name,resolve(inp,defs)
    # Seed frozen; reuses structural templates, varies values only, reports no novel syntax count.
    rng=random.Random(23720261222)
    templates=list(template_specs())
    for k in range(32):
        v=rng.randint(1,15);w=rng.randint(16,31)
        chosen=k%len(templates)
        name,inp,defs=list(template_specs(v,w))[chosen]
        yield f"sample-{k:02d}-{name}",resolve(inp,defs)

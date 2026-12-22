"""Frozen syntax/data only; no evaluator code shared."""
from itertools import product
import json
EMPTY=("tuple",())
NONE=("case","option",0,EMPTY)
def tag(c,j,p): return ("case",c,j,p)
def L(v): return ("lit",v)
def R(x): return ("local",x)
def T(*xs): return ("tuple",xs)
def C(c,j,x): return ("case",c,j,x)
def F(f,*args,guards=()): return ("call",f,args,guards)
def LET(k,a,b): return ("let",k,a,b)
def A(s,c,arms,els): return ("analysis",s,c,arms,els)
def pat(*tags,var=None): return (tags,var)
def select(i,p):
    return (tag("a",1,p),tag("a",0,p),tag("a",2,p),tag("b",1,p),p,EMPTY,tag("a",1,tag("a",0,EMPTY)),tag("a",0,tag("a",1,p)))[i]
def configs():
    for i,j,k,p in product(range(8),range(8),range(8),range(10)):
        g=() if p<7 else (("membership(1)","yes",(0,)),("condition(1)","no" if p==8 else "yes",(1,)),("condition(2)","yes",(0,1)))
        # f's first head binds first position, then checks nested tags and empty tail.
        defs={"f":(("a1","a2"),None,(
            ((pat(var="h0"),pat(("a",1),("a",0))),T(R("h0"),R("h0"))),
            ((pat(("a",0),var="h1"),pat(var="h2")),R("h2")),
            ((pat(var="h3"),pat(var="h4")),R("h3")))),
            "z":(("z1","z2"),None,(((pat(var="z0"),pat(("a",2))),R("z0")),)),
            "yes":(("test",),L(tag("truth",1,EMPTY)),()),
            "no":(("test",),L(tag("truth",0,EMPTY)),())}
        # binary condition requires matching arity; distinct implicit test definition.
        defs["yes2"]=(("test","test2"),L(tag("truth",1,EMPTY)),())
        if g: g=(*g[:2],("condition(2)","yes2",(0,1)))
        def inner(out):
            def body(x):
                return (R(x),T(R(x),R(x)),F("f",R(out),R(x),guards=g),LET("copy",R(x),R("copy")),
                    C("a",1,R(x)),F("f",L(tag("a",0,p)),R(x),guards=g),F("z",R(out),R(x)),
                    A(F("z",R(out),R(x)),"a",((1,"third",R("third")),),L(p)))[k]
            return A(L(select(j,select(i,p))),"a",((1,"inner1",body("inner1")),(0,"inner0",body("inner0"))),body(out))
        root=LET("marker",L(((i*8+j)*8+k)*10+p),A(L(select(i,p)),"a",((1,"outer1",inner("outer1")),(0,"outer0",inner("outer0"))),inner("entryarg")))
        defs["root"]=(("entryarg",),root,())
        yield (i,j,k,p),defs,p
def tails():
    for n in range(9):
        v=tag("a",0,EMPTY)
        for _ in range(n): v=tag("a",1,v)
        desc=A(R("x"),"a",((0,"b0",R("b0")),(1,"b1",LET("save",R("b1"),F("t",R("save"))))),L(8))
        defs={"root":(("e",),F("t",R("e")),()),"t":(("x",),desc,())}
        yield ("tail",n),defs,v
def annotate(defs):
    # Site is the written path in the definition, not the value, syntax text, or visit.
    def node(e,site):
        t,*s=e
        at=lambda x,l:node(x,site+"."+str(l))
        if t in ("lit","local"): return (site,t,*s)
        if t=="tuple": return (site,t,tuple(at(x,k) for k,x in enumerate(s[0])))
        if t=="case": return (site,t,s[0],s[1],at(s[2],0))
        if t=="let": return (site,t,s[0],at(s[1],0),at(s[2],1))
        if t=="call": return (site,t,s[0],tuple(at(x,k) for k,x in enumerate(s[1])),s[2])
        if t=="analysis": return (site,t,at(s[0],0),s[1],tuple((j,b,at(x,k+1)) for k,(j,b,x) in enumerate(s[2])),at(s[3],"else"))
        raise ValueError(t)
    return {f:(params,node(e,f+".r") if e else None,tuple((head,node(body,f+".h"+str(i))) for i,(head,body) in enumerate(rules))) for f,(params,e,rules) in defs.items()}

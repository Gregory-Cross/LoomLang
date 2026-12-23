"""Card 0317: generated full and restricted scalar E3 checker, adapted from hash-bound 0270. Paper model prices author predictions; Linux runs separately."""
from dataclasses import dataclass
from copy import deepcopy
from fractions import Fraction
from functools import reduce
from math import gcd, factorial
from pathlib import Path
import hashlib
import json
import random
import time

HERE = Path(__file__).resolve().parent
SEED = 27020261222
DESC = "e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e"

@dataclass(frozen=True)
class Case:
    name: str
    tag: int
    payload: object

NONE = Case("option", 0, ())
FALSE = Case("truth", 0, ())
TRUE = Case("truth", 1, ())
def signed(k):
    return Case("signed", int(k < 0), abs(k))

def nat(v): return type(v) is int and v >= 0
def bits(v): return max(1, v.bit_length())
def h(v): return bits(v) if nat(v) else 1

# A compact notation for constructing only E3 admitted written forms.
def loc(x): return ("local", x)
def lit(x): return ("literal", x)
def call(name, *args): return ("call", name, args)
def prim(op,a,b): return ("prim", op,a,b)
def add(a,b): return prim("add",a,b)
def sub(a,b): return prim("sub",a,b)
def cmp(a,b): return prim("compare",a,b)
def tup(*xs): return ("tuple", xs)
def get(x,i): return ("get",x,i)
def length(x): return ("length",x)
def case(name,tag,x): return ("case",name,tag,x)
def let(name,v,body): return ("let",name,v,body)
def choose(subj, name, *arms): return ("case_of",subj,name,arms)
def iff(test,yes,no=None):
    if no is None: no = lit("false")
    return choose(test,"truth",("_no",no),("_yes",yes))
def order(test,lo,eq,hi):
    return choose(test,"order",("_lo",lo),("_eq",eq),("_hi",hi))
z = lit("zero")
one = lit("one")
two = lit("two")
five = lit("five")
T = lit("true")
F = lit("false")
v = loc
D = {}
def fn(name,params,body):
    D[name] = (params.split(),body)

fn("natok","x",order(cmp(v("x"),z),F,T,T))
fn("positive","x",order(cmp(v("x"),z),F,F,T))
fn("eqn","x y",order(cmp(v("x"),v("y")),F,T,F))
fn("neqn","x y",order(cmp(v("x"),v("y")),T,F,T))
fn("signedok","x",choose(v("x"),"signed",
   ("a",call("natok",v("a"))),("b",call("positive",v("b")))))
fn("vecok","xs n",iff(call("eqn",length(v("xs")),v("n")),
   call("vecScan",v("xs"),v("n"),z)))
fn("vecScan","xs n i",order(cmp(v("i"),v("n")),
   iff(call("signedok",get(v("xs"),v("i"))),
       call("vecScan",v("xs"),v("n"),add(v("i"),one))),T,F))
fn("rows","A m n i",order(cmp(v("i"),v("m")),
   iff(call("vecok",get(v("A"),v("i")),v("n")),
       call("rows",v("A"),v("m"),v("n"),add(v("i"),one))),T,F))

# Ordinary multiplication by repeated addition of the larger factor.
# The recursion count is the smaller natural; no divmod/bit access.
fn("mul","a b",order(cmp(v("a"),v("b")),
   call("mulLoop",v("b"),v("a"),z),
   call("mulLoop",v("a"),v("b"),z),
   call("mulLoop",v("a"),v("b"),z)))
fn("mulLoop","a n s",order(cmp(v("n"),z),F,v("s"),
   call("mulLoop",v("a"),sub(v("n"),one),add(v("s"),v("a")))))

# Product result is a nonnegative pair (P,N) representing P - N.
def prod_bundle(a,b,negative):
    p=call("mul",v(a),v(b))
    return tup(z,p) if negative else tup(p,z)
fn("prod","x y",choose(v("x"),"signed",
   ("xp",choose(v("y"),"signed",("yp",prod_bundle("xp","yp",False)),
                                    ("yn",prod_bundle("xp","yn",True)))),
   ("xn",choose(v("y"),"signed",("yp",prod_bundle("xn","yp",True)),
                                    ("yn",prod_bundle("xn","yn",False))))))
fn("dot","a b n i p q",order(cmp(v("i"),v("n")),
   let("r",call("prod",get(v("a"),v("i")),get(v("b"),v("i"))),
       call("dot",v("a"),v("b"),v("n"),add(v("i"),one),
            add(v("p"),get(v("r"),z)),add(v("q"),get(v("r"),one)))),
   tup(v("p"),v("q")),F))
fn("dotcol","A y m j i p q",order(cmp(v("i"),v("m")),
   let("r",call("prod",get(get(v("A"),v("i")),v("j")),get(v("y"),v("i"))),
       call("dotcol",v("A"),v("y"),v("m"),v("j"),add(v("i"),one),
            add(v("p"),get(v("r"),z)),add(v("q"),get(v("r"),one)))),
   tup(v("p"),v("q")),F))
fn("sameDiff","r s",call("eqn",add(get(v("r"),z),get(v("s"),one)),
                               add(get(v("r"),one),get(v("s"),z))))
fn("solveRows","A b x d m n i",order(cmp(v("i"),v("m")),
   iff(call("sameDiff",call("dot",get(v("A"),v("i")),v("x"),v("n"),z,z,z),
                        call("prod",get(v("b"),v("i")),v("d"))),
       call("solveRows",v("A"),v("b"),v("x"),v("d"),v("m"),v("n"),add(v("i"),one))),T,F))
fn("zeros","A y m n j",order(cmp(v("j"),v("n")),
   let("r",call("dotcol",v("A"),v("y"),v("m"),v("j"),z,z,z),
       iff(call("eqn",get(v("r"),z),get(v("r"),one)),
           call("zeros",v("A"),v("y"),v("m"),v("n"),add(v("j"),one)))),T,F))
fn("witness","A b m n cert",choose(v("cert"),"certificate",
   ("sol",iff(call("eqn",length(v("sol")),two),
      let("d",get(v("sol"),z),let("x",get(v("sol"),one),
         iff(call("positive",v("d")),
             iff(call("vecok",v("x"),v("n")),
                 call("solveRows",v("A"),v("b"),v("x"),case("signed",0,v("d")),
                      v("m"),v("n"),z))))))),
   ("row",iff(call("vecok",v("row"),v("m")),
       iff(call("zeros",v("A"),v("row"),v("m"),v("n"),z),
           let("r",call("dot",v("row"),v("b"),v("m"),z,z,z),
               call("neqn",get(v("r"),z),get(v("r"),one))))))))
fn("check","input",iff(call("eqn",length(v("input")),five),
   let("m",get(v("input"),z),
   let("n",get(v("input"),one),
   let("A",get(v("input"),two),
   let("b",get(v("input"),lit("three")),
   let("cert",get(v("input"),lit("four")),
   iff(call("natok",v("m")),
   iff(call("natok",v("n")),
   iff(call("eqn",length(v("A")),v("m")),
   iff(call("rows",v("A"),v("m"),v("n"),z),
   iff(call("vecok",v("b"),v("m")),
       call("witness",v("A"),v("b"),v("m"),v("n"),v("cert"))))))))))))))


# Only the two final mathematically sufficient tests may emit conclusion tags.
def conclusion_gate(e, counts):
    if type(e) is tuple and e and e[0]=="call" and e[1] in ("solveRows","neqn"):
        which="solution" if e[1]=="solveRows" else "contradiction"
        counts[which]+=1
        return iff(e,lit(which))
    if type(e) is tuple:return tuple(conclusion_gate(x,counts) for x in e)
    return e
params,body=D["witness"]
counts={"solution":0,"contradiction":0}
D["witness"]=(params,conclusion_gate(body,counts))
assert counts=={"solution":1,"contradiction":1}
FULL_D=deepcopy(D)
# Resolve declaration-local binder names into the written positions required by E3-a.
def compile_program():
    defs={}
    for name,(params,body) in D.items():
        sites={}
        def emit(expr, env):
            sid=f"s{len(sites):03d}"
            sites[sid]=None
            kind,*a=expr
            if kind=="local": node=[kind,env[a[0]]]
            elif kind=="literal": node=[kind,a[0]]
            elif kind=="call": node=[kind,a[0],[emit(k,env) for k in a[1]]]
            elif kind=="prim": node=[kind,a[0],[emit(a[1],env),emit(a[2],env)]]
            elif kind=="tuple": node=[kind,[emit(k,env) for k in a[0]]]
            elif kind=="get": node=[kind,emit(a[0],env),emit(a[1],env)]
            elif kind=="length": node=[kind,emit(a[0],env)]
            elif kind=="case": node=[kind,a[0],a[1],emit(a[2],env)]
            elif kind=="let":
                node=[kind,emit(a[1],env),emit(a[2],env|{a[0]:f"{name}.{sid}"})]
            elif kind=="case_of":
                subject=emit(a[0],env)
                node=[kind,subject,a[1],[[i,emit(child,env|{binder:f"{name}.{sid}.b{i}"})]
                           for i,(binder,child) in enumerate(a[2])],None]
            else: raise ValueError(kind)
            sites[sid]=node
            return sid
        root=emit(body,{p:f"{name}.{p}" for p in params})
        defs[name]={"parameters":params,"sites":sites,"root":root}
    return {"entry":"check","definitions":defs}


PROGRAM=compile_program()
# A separate, genuinely restricted one-equation checker; no sign or multiplication machinery.
D={k:deepcopy(FULL_D[k]) for k in ("natok","positive","eqn")}
fn("check","input",
    iff(call("eqn",length(v("input")),lit("three")),
        let("a",get(v("input"),z),
        let("b",get(v("input"),one),
        let("cert",get(v("input"),two),
        iff(order(cmp(v("a"),one),T,T,F),
        iff(call("natok",v("b")),
        choose(v("cert"),"certificate",
          ("x",iff(call("natok",v("x")),
                   iff(call("eqn",v("a"),z),
                       iff(call("eqn",v("b"),z),lit("solution")),
                       iff(call("eqn",v("x"),v("b")),lit("solution"))))),
          ("y",iff(call("eqn",v("y"),one),
                   iff(call("eqn",v("a"),z),
                       iff(call("positive",v("b")),lit("contradiction")))))))))))))
SCALAR_D=deepcopy(D)
SCALAR=compile_program()
D=FULL_D
SOLUTION=Case("solution",0,())
CONTRADICTION=Case("contradiction",0,())
def value_json(x):
    if isinstance(x,Case): return [x.name,x.tag,value_json(x.payload)]
    if isinstance(x,tuple): return [value_json(a) for a in x]
    return x

CONSTANTS = {"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,
             "empty":(),"none":NONE,"false":FALSE,"true":TRUE,"solution":SOLUTION,"contradiction":CONTRADICTION}

def document(obj,start,grant,scalar=False):
    values={}; pool={}
    def admit(x,label=None):
        if x in values: return values[x]
        if nat(x): row=x
        elif isinstance(x,tuple): row=["tuple",[admit(a) for a in x]]
        elif isinstance(x,Case):
            row=["case",x.name,{"signed":2,"certificate":2,"option":2,"truth":2,"order":3,"solution":1,"contradiction":1}[x.name],
                 x.tag, admit(x.payload)]
        else: raise ValueError(x)
        name=label or f"v{len(pool):04d}"
        assert name not in pool
        pool[name]=row; values[x]=name
        return name
    for name,val in CONSTANTS.items(): admit(val,name)
    objref=admit(obj)
    doc={
        "batch":"DOT-0317", "start":start,
        "context":{"admission":"candidate-admission","admission_map":"candidate-map",
                   "build":"linux-author-trial","descriptors":{"canonical":"E3-old-wire-trial",
                     "hash":DESC,"profile":"a3b-pair"},"export":"b","program":"scalar-certificate" if scalar else "linear-certificate",
                   "schedule":"no-external-interruption","scope":"serial-root"},
        "pool":pool,"admissions":{"H0":objref},"offered":["H0"],"grant":grant,
        "declarations":[["signed",2],["certificate",2],["solution",1],["contradiction",1]],"program":SCALAR if scalar else PROGRAM,
        "selection":["check","entry",1],"builtin_pool":["empty","none"]}
    return doc

class PaperModel:
    """Interpret actual generated E3 candidate AST; full-funded mathematical model only."""
    def __init__(self, doc, trace=False):
        self.doc=doc; self.program=doc["program"]; self.trace=[] if trace else None
        self.w=0; self.c=0; self.count=0; self.visits={}
        self.activations=0; self.call_counts={}
        self.pool={}; self.startw=doc["grant"]["W"]; self.startc=doc["grant"]["C"]
        def decode_label(k):
            if k in self.pool: return self.pool[k]
            a=doc["pool"][k]
            if nat(a): x=a
            elif a[0]=="tuple": x=tuple(decode_label(n) for n in a[1])
            elif a[0]=="case": x=Case(a[1],a[3],decode_label(a[4]))
            else: raise AssertionError(a)
            self.pool[k]=x; return x
        for k in doc["pool"]: decode_label(k)
    def charge(self,d,s,a,row,w,c,result):
        # We do not implement cuts or real holds/records. Full-funded proof only.
        if self.w+w > self.startw or self.c+c > self.startc:
            raise AssertionError(("unfunded-model-outside-scope",d,s,a,row,w,c,self.w,self.c))
        self.w+=w; self.c+=c; self.count+=1
        if self.trace is not None:
            key=(d,s); self.visits[key]=self.visits.get(key,0)+1
            self.trace.append({"ordinal":self.count,"definition":d,"site":s,"activation":a,
                  "visit":self.visits[key],"row":row,"debit":[w,c],
                  "available":[self.startw-self.w,self.startc-self.c],"result_model":value_json(result)})
        return result
    def invoke(self,d,args):
        self.activations+=1; act=self.activations
        self.call_counts[d]=self.call_counts.get(d,0)+1
        definition=self.program["definitions"][d]
        env={f"{d}.{p}":x for p,x in zip(definition["parameters"],args)}
        assert len(env)==len(args)==len(definition["parameters"])
        return self.evaluate(d,definition["root"],env,act)
    def evaluate(self,d,s,env,act):
        op,*a=self.program["definitions"][d]["sites"][s]
        def val(site): return self.evaluate(d,site,env,act)
        def pay(row,w,c,r): return self.charge(d,s,act,row,w,c,r)
        if op=="local": return pay("local.read",1,0,env[a[0]])
        if op=="literal": return pay("literal.read",1,0,self.pool[a[0]])
        if op=="let":
            x=val(a[0]); return self.evaluate(d,a[1],env|{f"{d}.{s}":x},act)
        if op=="call":
            args=[val(k) for k in a[1]]
            pay("call.ordinary",1,0,()); return self.invoke(a[0],args)
        if op=="tuple":
            args=tuple(val(k) for k in a[0]); j=len(args)
            return pay("tuple.form",sum(h(x) for x in args)+j+1,j+1,args)
        if op=="case":
            x=val(a[2]); return pay("case.form",h(x)+2,2,Case(a[0],a[1],x))
        if op=="case_of":
            x=val(a[0])
            if not isinstance(x,Case) or x.name!=a[1]: return NONE
            for i,(tag,site) in enumerate(a[2]):
                if x.tag==tag: return self.evaluate(d,site,env|{f"{d}.{s}.b{i}":x.payload},act)
            if a[3] is None: raise AssertionError("uncovered")
            return val(a[3])
        if op=="length":
            x=val(a[0])
            if not isinstance(x,tuple): return pay("length.wrong-kind",h(x)+1,0,NONE)
            j=len(x); return pay("length.tuple",1+bits(j),bits(j),j)
        if op=="get":
            x,y=val(a[0]),val(a[1])
            if not isinstance(x,tuple) or not nat(y): return pay("get.wrong-kind",h(x)+h(y)+1,0,NONE)
            if y>=len(x): return pay("get.outside",h(x)+h(y)+1,0,NONE)
            return pay("get.inside",2+bits(y),0,x[y])
        if op=="prim":
            name=a[0]; x,y=[val(k) for k in a[1]]
            if not nat(x) or not nat(y): return pay(name+".wrong-kind",h(x)+h(y)+1,0,NONE)
            u,t=bits(x),bits(y); m=max(u,t); p=bits(2*(u+t+2))
            if name=="add":
                return pay("add.natural",u+t+3*(m+1)+4*p,bits(x+y),x+y)
            if name=="sub":
                result=max(0,x-y)
                return pay("sub.natural",u+t+u+4*p+2*(m+1),bits(result),result)
            if name=="mul":
                # MUL.md proposed row, not admitted by E3.
                R=u+t; T0=8*p
                return pay("future.mul.natural",u+t+R+T0+2*(u*t+R),bits(x*y),x*y)
            if name=="compare":
                tag=0 if x<y else 1 if x==y else 2
                return pay("compare.same-width" if u==t else "compare.different-width",
                           u+t+4+4*p+(2*m if u==t else 0),2,Case("order",tag,()))
        raise AssertionError((op,a))
    def run(self):
        x=self.pool[self.doc["admissions"][self.doc["offered"][0]]]
        entry=self.program["entry"]
        self.charge(entry,"entry",1,"top.entry",1,0,x)
        result=self.invoke(entry,[x])
        return result

def encode(A,b,n,certificate):
    if certificate[0]=="solution":
        _,d,x,_=certificate
        c=Case("certificate",0,(d,tuple(signed(t) for t in x)))
    else:
        _,y,_=certificate
        c=Case("certificate",1,tuple(signed(t) for t in y))
    return (len(A),n,tuple(tuple(signed(t) for t in row) for row in A),
            tuple(signed(t) for t in b),c)

def direct_oracle(obj):
    def decode(z):
        if not isinstance(z,Case) or z.name!="signed" or z.tag not in (0,1): raise ValueError()
        if not nat(z.payload) or (z.tag==1 and not z.payload): raise ValueError()
        return -z.payload if z.tag else z.payload
    def vector(x,n):
        if not isinstance(x,tuple) or len(x)!=n: raise ValueError()
        return tuple(decode(t) for t in x)
    try:
        m,n,A,b,c=obj
        if not isinstance(obj,tuple) or not nat(m) or not nat(n): return False
        if not isinstance(A,tuple) or len(A)!=m: return False
        A=tuple(vector(row,n) for row in A); b=vector(b,m)
        if not isinstance(c,Case) or c.name!="certificate": return False
        if c.tag==0:
            if not isinstance(c.payload,tuple) or len(c.payload)!=2: return False
            d,x=c.payload
            if not nat(d) or d==0: return False
            x=vector(x,n)
            return all(sum(a*t for a,t in zip(row,x))==d*b0 for row,b0 in zip(A,b))
        if c.tag==1:
            y=vector(c.payload,m)
            return (all(sum(y[i]*A[i][j] for i in range(m))==0 for j in range(n))
                    and sum(a*t for a,t in zip(y,b))!=0)
        return False
    except (TypeError, ValueError): return False


def scalar_oracle(obj):
    if type(obj) is not tuple or len(obj)!=3:return False
    a,b,c=obj
    if not nat(a) or a not in (0,1) or not nat(b) or not isinstance(c,Case) or c.name!="certificate":return False
    if c.tag==0:return nat(c.payload) and a*c.payload==b
    if c.tag==1:return nat(c.payload) and c.payload==1 and a==0 and b!=0
    return False

def read_conclusion(v):
    return "solution" if v==SOLUTION else "contradiction" if v==CONTRADICTION else "refused"

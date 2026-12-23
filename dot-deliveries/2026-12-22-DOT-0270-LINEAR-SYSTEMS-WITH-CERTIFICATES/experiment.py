"""Card 0270: independent small certificate producer and generated E3-paper checker.

No Loom compiler, descriptor/image, real admission, native execution, or wire
emission is used. Run with Python stdlib in capped scratch. Numeric work below is
the model logical price, not host performance.
"""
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
FUTURE_PROGRAM=deepcopy(PROGRAM)
# A proposed future language addition only: keep wrapper/call prices and replace
# multiplication's definition with one natural Mul primitive. Remove dead loop.
FUTURE_PROGRAM["definitions"]["mul"]={
    "parameters":["a","b"],"root":"s000",
    "sites":{"s000":["prim","mul",["s001","s002"]],
             "s001":["local","mul.a"],"s002":["local","mul.b"]}}
del FUTURE_PROGRAM["definitions"]["mulLoop"]

def value_json(x):
    if isinstance(x,Case): return [x.name,x.tag,value_json(x.payload)]
    if isinstance(x,tuple): return [value_json(a) for a in x]
    return x

CONSTANTS = {"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,
             "empty":(),"none":NONE,"false":FALSE,"true":TRUE}

def document(obj,start,grant,future=False):
    values={}; pool={}
    def admit(x,label=None):
        if x in values: return values[x]
        if nat(x): row=x
        elif isinstance(x,tuple): row=["tuple",[admit(a) for a in x]]
        elif isinstance(x,Case):
            row=["case",x.name,{"signed":2,"certificate":2,"option":2,"truth":2,"order":3}[x.name],
                 x.tag, admit(x.payload)]
        else: raise ValueError(x)
        name=label or f"v{len(pool):04d}"
        assert name not in pool
        pool[name]=row; values[x]=name
        return name
    for name,val in CONSTANTS.items(): admit(val,name)
    objref=admit(obj)
    doc={
        "batch":"DOT-0270-paper", "start":start,
        "context":{"admission":"candidate-admission","admission_map":"candidate-map",
                   "build":"paper-not-installed","descriptors":{"canonical":"E3-paper",
                     "hash":DESC,"profile":"a3b-pair"},"export":"b","program":"linear-certificate",
                   "schedule":"no-external-interruption","scope":"serial-root"},
        "pool":pool,"admissions":{"H0":objref},"offered":["H0"],"grant":grant,
        "declarations":[["signed",2],["certificate",2]],"program":FUTURE_PROGRAM if future else PROGRAM,
        "selection":["check","entry",1],"builtin_pool":["empty","none"]}
    if future:
        # The hypothetical descriptor is deliberately not presented as E3.
        doc["context"]["descriptors"]={"canonical":"proposed-e3-plus-mul-paper",
                                         "hash":"UNBOUND","profile":"not-an-E3-profile"}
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

# Independently written ordinary exact producer. Track one small row-operation
# combination per row; this is for educational certificates only.
def lcm(a,b):
    return a*b//gcd(a,b)
def certify(A,b,n):
    m=len(A)
    R=[[Fraction(a) for a in row]+[Fraction(rhs)]+
       [Fraction(int(i==j)) for j in range(m)] for i,(row,rhs) in enumerate(zip(A,b))]
    i=0; pivots=[]
    for j in range(n):
        k=next((k for k in range(i,m) if R[k][j]),None)
        if k is None: continue
        R[i],R[k]=R[k],R[i]
        p=R[i][j]; R[i]=[x/p for x in R[i]]
        for t in range(m):
            if t==i: continue
            c=R[t][j]
            if c: R[t]=[a-c*q for a,q in zip(R[t],R[i])]
        pivots.append(j); i+=1
    for row in R:
        if all(x==0 for x in row[:n]) and row[n]!=0:
            y=row[n+1:]
            d=reduce(lcm,(x.denominator for x in y),1)
            return ("row",tuple(int(d*x) for x in y),len(pivots))
    x=[Fraction(0)]*n
    for k,j in enumerate(pivots): x[j]=R[k][n]
    d=reduce(lcm,(x.denominator for x in x),1)
    return ("solution",d,tuple(int(d*v) for v in x),len(pivots))

def encode(A,b,n,certificate):
    if certificate[0]=="solution":
        _,d,x,_=certificate
        c=Case("certificate",0,(d,tuple(signed(t) for t in x)))
    else:
        _,y,_=certificate
        c=Case("certificate",1,tuple(signed(t) for t in y))
    return (len(A),n,tuple(tuple(signed(t) for t in row) for row in A),
            tuple(signed(t) for t in b),c)

# Independent acceptance oracle, no row reduction, no AST evaluation, no model prices.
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

def local_event_cap(defn):
    # Max paid sites in one activation excluding bodies reached by written calls.
    def visit(site):
        op,*a=defn["sites"][site]
        if op in ("local","literal"): return 1
        if op=="let": return visit(a[0])+visit(a[1])
        if op=="case_of":
            alternatives=[visit(pair[1]) for pair in a[2]]
            if a[3] is not None: alternatives.append(visit(a[3]))
            return visit(a[0])+max(alternatives+[0])
        if op in ("call","prim"): children=a[1]
        elif op=="tuple": children=a[0]
        elif op=="get": children=a
        elif op=="length": children=a
        elif op=="case": children=[a[2]]
        else: raise AssertionError(op)
        return 1+sum(visit(child) for child in children)
    return visit(defn["root"])

def cap_theorem(m,n,a,k,future=False):
    # a: coefficient max bit width; k: certificate number max bit width.
    t=max(m,n)
    B=a+k+bits(t+1)+2
    P=max(5*B+3+4*bits(4*B+4),4*B+4+4*bits(4*B+4),2*B+3)
    L=2**min(a,k)-1
    T=m*n+m+t
    Q=m*(n+1)
    caps={"check":1,"witness":1,"natok":T+3,"positive":T+3,
          "eqn":m+5+t,"neqn":1,"signedok":T,"vecok":m+2,
          "vecScan":T+m+2,"rows":m+1,"prod":Q,
          "solveRows":m+1,"sameDiff":m,"zeros":n+1,
          "dot":(n+1)*(m+1),"dotcol":n*(m+1),"mul":Q}
    if not future: caps["mulLoop"]=Q*(L+1)
    prog=FUTURE_PROGRAM if future else PROGRAM
    assert set(caps)==set(prog["definitions"])
    sites={name:local_event_cap(d) for name,d in prog["definitions"].items()}
    N=1+sum(caps[name]*v for name,v in sites.items() if not (future and name=="mul"))
    WM=4*(a+k)+8*bits(2*(a+k+2))+2*a*k
    # The future wrapper consists of two W=1 reads and precisely one Mul.
    W=N*P+(Q*(2+WM) if future else 0)
    C=N*max(B,3)+(Q*(a+k) if future else 0)
    return {"B":B,"P":P,"L":L,"N":N,"W":W,"C":C,
            "activation_caps":caps,"local_event_caps":sites,
            "future_Mul_work_cap":WM if future else None}

def run_model(obj,start,trace=False,grant=None,future=False):
    doc=document(obj,start,grant or {"W":10**9,"C":10**9},future)
    model=PaperModel(doc,trace)
    ans=model.run()
    return doc,model,ans

def symbolic_table():
    rows=[]
    for a in (2,4,8,16):
        for k_policy in ("fixed-16","exists-small-certificate"):
            for future in (False,True):
                def at(s):
                    k=16 if k_policy=="fixed-16" else bits(factorial(s)*((1<<a)-1)**s)
                    ub=cap_theorem(s,s,a,k,future)
                    return k,ub
                n=0
                # Pure integer sizing; no large instance or evaluation.
                while at(n+1)[1]["W"]<=10**9: n+=1
                k,ub=at(n); k1,ub1=at(n+1)
                rows.append({"a":a,"certificate_policy":k_policy,"arm":"future" if future else "E3",
                              "certified_square_s":n,"k_at_s":k,"W_at_s":ub["W"],
                              "W_at_s_plus_one":ub1["W"],"k_at_s_plus_one":k1})
    return rows

def save_json(name,obj):
    p=HERE/name; p.write_text(json.dumps(obj,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
def save_jsonl(name,rows):
    (HERE/name).write_text("".join(json.dumps(row,ensure_ascii=True,separators=(",",":"))+"\n"
                         for row in rows),encoding="utf-8")

def main():
    start=time.monotonic()
    rng=random.Random(SEED)
    records=[]; systems=[]
    # 300 random consistent systems, integer planted solution; 300 inconsistent
    # systems, either planted zero row with b=nonzero, or duplicate-row conflict.
    # Extra rational and dimension-zero cases ensure nonintegral and empty arms.
    for kind in ("consistent","inconsistent"):
        for i in range(300):
            m=rng.randrange(1,7); n=rng.randrange(1,7)
            A=[[rng.randrange(-3,4) for _ in range(n)] for _ in range(m)]
            if kind=="consistent":
                x=[rng.randrange(-3,4) for _ in range(n)]
                b=[sum(a*t for a,t in zip(row,x)) for row in A]
                if i%2: A=[[2*a for a in row] for row in A]  # planted x/2
            else:
                b=[rng.randrange(-3,4) for _ in range(m)]
                if m>=2 and i%2:
                    A[-1]=A[0][:]; b[-1]=b[0]+1
                else:
                    A[-1]=[0]*n; b[-1]=rng.choice([-3,-2,-1,1,2,3])
            systems.append((kind,A,b,n))
    systems.extend([("consistent",[[2]],[1],1),("inconsistent",[[1],[1]],[1,0],1),
                    ("consistent",[],[],4),("consistent",[],[],0),
                    ("consistent",[[],[]],[0,0],0),("inconsistent",[[],[]],[0,1],0)])
    for idx,(kind,A,b,n) in enumerate(systems):
        c=certify(A,b,n); obj=encode(A,b,n,c)
        assert (c[0]=="solution")== (kind=="consistent"), (idx,kind,c)
        assert direct_oracle(obj)
        _,model,value=run_model(obj,f"system-{idx:04d}")
        assert value==TRUE,(idx,value)
        m=len(A); a=bits(max([1]+[abs(t) for row in A for t in row]+[abs(x) for x in b]))
        nums=([c[1]]+list(c[2])) if c[0]=="solution" else list(c[1])
        k=bits(max([1]+[abs(t) for t in nums]))
        ub=cap_theorem(m,n,a,k)
        assert model.w<=ub["W"] and model.c<=ub["C"]
        assert all(v<=ub["activation_caps"][d] for d,v in model.call_counts.items())
        _,fm,fval=run_model(obj,f"future-{idx:04d}",future=True)
        assert fval==TRUE
        fub=cap_theorem(m,n,a,k,True)
        assert fm.w<=fub["W"] and fm.c<=fub["C"]
        assert all(v<=fub["activation_caps"][d] for d,v in fm.call_counts.items())
        records.append({"id":idx,"kind":kind,"A":A,"b":b,"n":n,
                        "certificate":c,"price":[model.w,model.c],"paid_events":model.count,
                        "activations":model.activations,"coefficient_bits":a,"certificate_bits":k,
                         "bound":[ub["W"],ub["C"]],"oracle":True,"model":True,
                         "future_price":[fm.w,fm.c],"future_events":fm.count,
                         "future_bound":[fub["W"],fub["C"]],"future_model":True})
    # Fifty deliberately false ordinary inputs, ten each of five discriminants.
    # Every false case checked independently before comparing candidate model.
    controls=[]
    for i in range(1,11):
        base=[[i+1]]; b=[1]
        cases=[
          ("wrong numerator",encode(base,b,1,("solution",i+1,(2,),1))),
          ("wrong denominator",encode(base,b,1,("solution",i+2,(1,),1))),
          ("false left annihilation",encode(base,b,1,("row",(1,),1))),
          ("annihilator has zero rhs",encode([[0]],[0],1,("row",(i,),0))),
          ("wrong signed numerator",encode(base,b,1,("solution",i+1,(-1,),1))),
        ]
        for typ,obj in cases:
            assert not direct_oracle(obj),(typ,obj)
            _,model,val=run_model(obj,f"false-{len(controls):02d}")
            assert val != TRUE,(typ,obj,val)
            _,fm,fval=run_model(obj,f"future-false-{len(controls):02d}",future=True)
            assert fval!=TRUE
            controls.append({"kind":typ,"input":value_json(obj),"model_return":value_json(val),
                             "oracle":False,"price":[model.w,model.c],"paid_events":model.count,
                             "future_return":value_json(fval),"future_price":[fm.w,fm.c]})
    # Additional shape controls are distinct from the requested 50.
    canonical=encode([[2]],[1],1,("solution",2,(1,),1))
    bads=[(1,1,canonical[2],canonical[3],Case("certificate",0,(0,(signed(0),)))),
          (1,1,canonical[2],(Case("signed",1,0),),canonical[-1]),
          (), (1,1,(),(signed(1),),canonical[-1]),
          (1,2,canonical[2],canonical[3],canonical[-1]),
          (1,1,canonical[2],(),canonical[-1]),
          (1,1,canonical[2],canonical[3],Case("certificate",0,(2,()))),
          (1,1,canonical[2],canonical[3],Case("certificate",1,())),
          (canonical[0],canonical[1],canonical[2],canonical[3],signed(3)),
          (signed(1),1,canonical[2],canonical[3],canonical[-1]),
          (1,1,((1,),),canonical[3],canonical[-1]),
          (1,1,canonical[2],canonical[3],Case("certificate",0,((),(signed(1),)))),
          (1,1,canonical[2],(Case("signed",0,()),),canonical[-1]),
          (1,1,canonical[2],canonical[3],Case("certificate",0,()))]
    shapes=[]
    for i,obj in enumerate(bads):
        assert not direct_oracle(obj)
        _,model,val=run_model(obj,f"shape-{i:02d}")
        assert val!=TRUE
        _,fm,fval=run_model(obj,f"future-shape-{i:02d}",future=True)
        assert fval!=TRUE
        shapes.append({"input":value_json(obj),"model_return":value_json(val),
                       "oracle":False,"price":[model.w,model.c],
                       "future_return":value_json(fval),"future_price":[fm.w,fm.c]})
    # Re-evaluate exact fully funded grant, record immutable educational trace.
    doc,wide,ans=run_model(canonical,"solution-half")
    exact={"W":wide.w,"C":wide.c}
    doc,model,ans=run_model(canonical,"solution-half",True,exact)
    assert ans==TRUE and (model.w,model.c)==(exact["W"],exact["C"])
    # Tiny contradiction with y=(1,-1) on rows both x=0, x=1.
    second=encode([[1],[1]],[0,1],1,("row",(1,-1),1))
    assert direct_oracle(second)
    _,other,val=run_model(second,"row-contradiction")
    assert val==TRUE
    doc2,other2,val=run_model(second,"row-contradiction",True,{"W":other.w,"C":other.c})
    assert val==TRUE
    save_json("FUTURE-PROGRAM.json",{"standing":"PROPOSED outside edition 3",
                                      "new_row":"MUL.md b1-pair proposed price",
                                      "program":FUTURE_PROGRAM})
    save_json("START-SOLUTION.json",doc)
    save_json("START-CONTRADICTION.json",doc2)
    save_jsonl("TRACE-SOLUTION.jsonl",model.trace)
    save_jsonl("TRACE-CONTRADICTION.jsonl",other2.trace)
    for i in range(0,len(records),100):
        save_jsonl(f"SYSTEMS-{i//100:02d}.jsonl",records[i:i+100])
    save_jsonl("FALSE.jsonl",controls)
    save_jsonl("SHAPES.jsonl",shapes)
    S=max(len(d["sites"]) for d in PROGRAM["definitions"].values())
    info={"seed":SEED,"systems":len(records),"consistent":sum(r["kind"]=="consistent" for r in records),
          "inconsistent":sum(r["kind"]=="inconsistent" for r in records),
          "false_controls":len(controls),"shape_controls":len(shapes),
          "system_events":sum(r["paid_events"] for r in records),
          "system_work":sum(r["price"][0] for r in records),
          "system_construction":sum(r["price"][1] for r in records),
          "max_work":max(r["price"][0] for r in records),
          "max_construction":max(r["price"][1] for r in records),
          "future_system_events":sum(r["future_events"] for r in records),
          "future_system_work":sum(r["future_price"][0] for r in records),
          "future_system_construction":sum(r["future_price"][1] for r in records),
          "future_max_work":max(r["future_price"][0] for r in records),
          "future_max_construction":max(r["future_price"][1] for r in records),
          "pairwise_future_less_work":sum(r["future_price"][0]<r["price"][0] for r in records),
          "pairwise_future_equal_work":sum(r["future_price"][0]==r["price"][0] for r in records),
          "max_widths":[max(r["coefficient_bits"] for r in records),max(r["certificate_bits"] for r in records)],
          "defs":len(PROGRAM["definitions"]),"sites":sum(len(d["sites"]) for d in PROGRAM["definitions"].values()),
          "max_sites":S,"tiny_solution":{"price":[model.w,model.c],"events":model.count,
                  "activations":model.activations,"calls":model.call_counts,"selected_debit":[1,0],
                  "selected_available":[model.startw-1,model.startc]},
          "tiny_contradiction":{"price":[other2.w,other2.c],"events":other2.count,
                  "activations":other2.activations,"calls":other2.call_counts},
           "local_event_caps":{name:local_event_cap(d) for name,d in PROGRAM["definitions"].items()},
          "symbolic_examples":[{"dimensions":[m,n],"widths":[a,k],"arm":"future" if future else "E3",
                                **{f:x for f,x in cap_theorem(m,n,a,k,future).items()
                                   if f not in ("activation_caps","local_event_caps")}}
                       for m,n,a,k in [(1,1,2,2),(3,3,2,8),(6,6,3,20)] for future in (False,True)],
          "wall_seconds_model_only":round(time.monotonic()-start,3)}
    save_json("SYMBOLIC-CAPACITY.json",symbolic_table())
    save_json("COUNTS.json",info)
    print(json.dumps(info,indent=2))

if __name__=="__main__": main()

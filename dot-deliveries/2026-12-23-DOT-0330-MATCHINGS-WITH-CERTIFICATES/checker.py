"""Card 0330 E3 checker. Resolve data constructors into the written E3 tree.
The compiler notation and fully funded desk interpreter follow bound 0317.
No proposer calls; all positive conclusions come from checking the supplied input.
"""
from dataclasses import dataclass
import hashlib,json,sys
from pathlib import Path
from collections import Counter
@dataclass(frozen=True)
class Case:
    name:str
    tag:int
    payload:object
NONE=Case("option",0,())
FALSE=Case("truth",0,())
TRUE=Case("truth",1,())
MAX=Case("largest-matching",0,())
HALL=Case("no-complete-matching",0,())
def nat(v):return type(v) is int and v>=0
def bits(v):return max(1,v.bit_length())
def h(v):return bits(v) if nat(v) else 1
def loc(x):return ("local",x)
def lit(x):return ("literal",x)
def call(name,*args):return ("call",name,args)
def prim(op,a,b):return ("prim",op,a,b)
def add(a,b):return prim("add",a,b)
def sub(a,b):return prim("sub",a,b)
def cmp(a,b):return prim("compare",a,b)
def tup(*xs):return ("tuple",xs)
def get(x,i):return ("get",x,i)
def length(x):return ("length",x)
def let(name,x,body):return ("let",name,x,body)
def choose(x,name,*arms):return ("case_of",x,name,arms)
v=loc;z=lit("zero");one=lit("one");two=lit("two");three=lit("three");four=lit("four");T=lit("true");F=lit("false")
def iff(x,yes,no=F):return choose(x,"truth",("_no",no),("_yes",yes))
def order(x,lo,eq,hi):return choose(x,"order",("_lo",lo),("_eq",eq),("_hi",hi))
def gates(tests,body=T):
 for test in reversed(tests):body=iff(test,body)
 return body
def lets(pairs,body):
 for name,value in reversed(pairs):body=let(name,value,body)
 return body
def f(name,*args):return call(name,*args)
D={}
def fn(name,params,body):D[name]=(params.split(),body)
def eq(x,y):return f("eq",x,y)
def le(x,y):return f("le",x,y)
def lt(x,y):return f("lt",x,y)
def natok(x):return f("natok",x)
def inc(x):return add(x,one)
def at(x,i):return get(v(x),i)
fn("eq","a b",order(cmp(v("a"),v("b")),F,T,F))
fn("le","a b",order(cmp(v("a"),v("b")),T,T,F))
fn("lt","a b",order(cmp(v("a"),v("b")),T,F,F))
fn("natok","a",le(z,v("a")))
# validate each side and return (#nonzero mates, #marks); counterpart already
# observed only after own mate is natural and bounded; malformed counterpart
# refuses via Get/Compare even before that side is scanned completely.
fn("side","A B n m i mode mates marks",order(cmp(v("i"),v("n")),
  lets([("p",at("A",v("i")))],
    gates([eq(length(v("p")),two)],lets([("a",at("p",z)),("c",at("p",one))],
      gates([le(v("a"),v("m")),le(v("c"),one)],
        iff(eq(v("a"),z),
          f("side",v("A"),v("B"),v("n"),v("m"),inc(v("i")),v("mode"),v("mates"),add(v("marks"),v("c"))),
          gates([eq(v("mode"),z),
            eq(get(get(v("B"),sub(v("a"),one)),z),inc(v("i")))],
            f("side",v("A"),v("B"),v("n"),v("m"),inc(v("i")),v("mode"),inc(v("mates")),add(v("marks"),v("c"))))))))),
  tup(v("mates"),v("marks")),F))
# Edge condition on a present edge; Hall requires markL<=markR;
# max requires markL+markR>=1 (avoid arithmetic).
fn("edge","B j p mode",let("q",get(at("B",sub(v("j"),one)),one),
 iff(eq(v("mode"),z),
     iff(eq(v("p"),one),T,eq(v("q"),one)),le(v("p"),v("q")))))
# end of row: a mate is either absent or has been seen as actual edge.
fn("rowend","mate found",iff(eq(v("mate"),z),T,eq(v("found"),one)))
# dense row: j is zero based; found is a natural 0/1.
def dense_next(found):return f("dense",v("r"),v("B"),v("n"),inc(v("j")),v("mate"),v("p"),v("mode"),found)
fn("dense","r B n j mate p mode found",order(cmp(v("j"),v("n")),
 let("e",at("r",v("j")),order(cmp(v("e"),one),dense_next(v("found")),
   gates([f("edge",v("B"),inc(v("j")),v("p"),v("mode"))],
      dense_next(iff(eq(v("mate"),inc(v("j"))),one,v("found")))),F)),
 f("rowend",v("mate"),v("found")),F))
# sparse row: values are one based, strictly increasing, all in [1,n].
fn("sparse","r B n k j prev mate p mode found",order(cmp(v("j"),v("k")),
 let("e",at("r",v("j")),gates([lt(v("prev"),v("e")),le(v("e"),v("n")),
    f("edge",v("B"),v("e"),v("p"),v("mode"))],
    f("sparse",v("r"),v("B"),v("n"),v("k"),inc(v("j")),v("e"),v("mate"),v("p"),v("mode"),
                iff(eq(v("mate"),v("e")),one,v("found"))))),
 f("rowend",v("mate"),v("found")),F))
fn("denseRow","r B n mate p mode",gates([eq(length(v("r")),v("n"))],
 f("dense",v("r"),v("B"),v("n"),z,v("mate"),v("p"),v("mode"),z)))
fn("sparseRow","r B n mate p mode",let("k",length(v("r")),gates([natok(v("k"))],
 f("sparse",v("r"),v("B"),v("n"),v("k"),z,z,v("mate"),v("p"),v("mode"),z))))
def row_good():
 return iff(eq(v("rep"),z),
      f("denseRow",v("r"),v("B"),v("n"),v("mate"),v("mark"),v("mode")),
      f("sparseRow",v("r"),v("B"),v("n"),v("mate"),v("mark"),v("mode")))
row_step=f("rows",v("G"),v("A"),v("B"),v("m"),v("n"),inc(v("i")),v("mode"),v("rep"))
row_body=lets([("r",at("G",v("i"))),("p",at("A",v("i"))),("mate",at("p",z)),("mark",at("p",one))],iff(row_good(),row_step))
fn("rows","G A B m n i mode rep",order(cmp(v("i"),v("m")),row_body,T,F))
fn("certificate","G m n c mode rep",gates([eq(length(v("c")),two)],
 lets([("A",at("c",z)),("B",at("c",one))],
 gates([eq(length(v("A")),v("m")),eq(length(v("B")),v("n"))],
 lets([("x",f("side",v("A"),v("B"),v("m"),v("n"),z,v("mode"),z,z)),
       ("y",f("side",v("B"),v("A"),v("n"),v("m"),z,v("mode"),z,z))],
 gates([eq(length(v("x")),two),eq(length(v("y")),two),
         f("rows",v("G"),v("A"),v("B"),v("m"),v("n"),z,v("mode"),v("rep"))],
 iff(eq(v("mode"),z),
     gates([eq(at("x",z),at("y",z)),eq(at("x",z),add(at("x",one),at("y",one)))],lit("largest")),
     gates([lt(at("y",one),at("x",one))],lit("no-complete")))))))))
fn("graph","G m n c rep",gates([eq(length(v("G")),v("m"))],
 choose(v("c"),"certificate",("mc",f("certificate",v("G"),v("m"),v("n"),v("mc"),z,v("rep"))),
                          ("hc",f("certificate",v("G"),v("m"),v("n"),v("hc"),one,v("rep"))))))
fn("check","input",gates([eq(length(v("input")),four)],
 lets([("m",at("input",z)),("n",at("input",one)),("g",at("input",two)),("c",at("input",three))],
 gates([natok(v("m")),natok(v("n"))],
 choose(v("g"),"representation",("dense",f("graph",v("dense"),v("m"),v("n"),v("c"),z)),
                                ("sparse",f("graph",v("sparse"),v("m"),v("n"),v("c"),one)))))))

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
def value_json(x):
    if isinstance(x,Case): return [x.name,x.tag,value_json(x.payload)]
    if isinstance(x,tuple): return [value_json(a) for a in x]
    return x


CONSTANTS={"zero":0,"one":1,"two":2,"three":3,"four":4,"empty":(),"none":NONE,"false":FALSE,"true":TRUE,"largest":MAX,"no-complete":HALL}
DECL={"certificate":2,"representation":2,"largest-matching":1,"no-complete-matching":1,"option":2,"truth":2,"order":3}
DESC="e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e"
def document(obj,start,grant):
    values={};pool={}
    def admit(x,label=None):
        if x in values:return values[x]
        if nat(x):row=x
        elif isinstance(x,tuple):row=["tuple",[admit(a) for a in x]]
        elif isinstance(x,Case):row=["case",x.name,DECL[x.name],x.tag,admit(x.payload)]
        else:raise ValueError(x)
        name=label or f"v{len(pool):05d}"
        assert name not in pool
        pool[name]=row;values[x]=name
        return name
    for name,val in CONSTANTS.items():admit(val,name)
    ref=admit(obj)
    return {"batch":"DOT-0330","start":start,
            "context":{"admission":"candidate-admission","admission_map":"candidate-map","build":"linux-author-trial","descriptors":{"canonical":"E3-old-wire-trial","hash":DESC,"profile":"a3b-pair"},"export":"b","program":"matching-certificate","schedule":"no-external-interruption","scope":"serial-root"},
            "pool":pool,"admissions":{"H0":ref},"offered":["H0"],"grant":grant,
            "declarations":[[x,n] for x,n in DECL.items() if x not in ("option","truth","order")],
            "program":PROGRAM,"selection":["check","entry",1],"builtin_pool":["empty","none"]}
def conclusion(v):
    return "largest matching" if v==MAX else "no complete matching" if v==HALL else "refused"
class Tail:
    def __init__(self,d,args):self.d=d;self.args=args
class PaperModel:
    """Interpret actual generated E3 candidate AST; full-funded mathematical model only."""
    def __init__(self, doc, trace=False):
        self.doc=doc; self.program=doc["program"]; self.trace=[] if trace else None
        self.w=0; self.c=0; self.count=0; self.visits={}; self.rows=Counter()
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
        self.w+=w; self.c+=c; self.count+=1; self.rows[row]+=1
        if self.trace is not None:
            key=(d,s); self.visits[key]=self.visits.get(key,0)+1
            self.trace.append({"ordinal":self.count,"definition":d,"site":s,"activation":a,
                  "visit":self.visits[key],"row":row,"debit":[w,c],
                  "available":[self.startw-self.w,self.startc-self.c],"result_model":value_json(result)})
        return result
    def invoke(self,d,args):
        while True:
            self.activations+=1; act=self.activations
            self.call_counts[d]=self.call_counts.get(d,0)+1
            definition=self.program["definitions"][d]
            env={f"{d}.{p}":x for p,x in zip(definition["parameters"],args)}
            assert len(env)==len(args)==len(definition["parameters"])
            result=self.evaluate(d,definition["root"],env,act,True)
            if isinstance(result,Tail):d,args=result.d,result.args
            else:return result
    def evaluate(self,d,s,env,act,tail=False):
        op,*a=self.program["definitions"][d]["sites"][s]
        def val(site): return self.evaluate(d,site,env,act)
        def pay(row,w,c,r): return self.charge(d,s,act,row,w,c,r)
        if op=="local": return pay("local.read",1,0,env[a[0]])
        if op=="literal": return pay("literal.read",1,0,self.pool[a[0]])
        if op=="let":
            x=val(a[0]); return self.evaluate(d,a[1],env|{f"{d}.{s}":x},act,tail)
        if op=="call":
            args=[val(k) for k in a[1]]
            pay("call.ordinary",1,0,()); return Tail(a[0],args) if tail else self.invoke(a[0],args)
        if op=="tuple":
            args=tuple(val(k) for k in a[0]); j=len(args)
            return pay("tuple.form",sum(h(x) for x in args)+j+1,j+1,args)
        if op=="case":
            x=val(a[2]); return pay("case.form",h(x)+2,2,Case(a[0],a[1],x))
        if op=="case_of":
            x=val(a[0])
            if not isinstance(x,Case) or x.name!=a[1]: return NONE
            for i,(tag,site) in enumerate(a[2]):
                if x.tag==tag: return self.evaluate(d,site,env|{f"{d}.{s}.b{i}":x.payload},act,tail)
            if a[3] is None: raise AssertionError("uncovered")
            return self.evaluate(d,a[3],env,act,tail)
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


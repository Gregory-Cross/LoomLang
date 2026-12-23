"""Card 0348 shortest-path certificate checker. E3 AST/compiler/tariff utilities adapted from the bound 0330 checker; graph/certificate logic is newly authored. No proposer calls.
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
NO_PATH=Case("no-path",0,())
UNBOUNDED=Case("unbounded",0,())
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
v=loc;z=lit("zero");one=lit("one");two=lit("two");three=lit("three");four=lit("four");five=lit("five");T=lit("true");F=lit("false")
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
# Format: (n,s,t,G,c); edges distinct ordered triples (u,v,signed-pair).
def vertex(x,n):return f('vertex',x,n)
def sg(x):return f('signed',x)
def av(A,x):return get(v(A),sub(x,one))
def getv(A,i):return get(v(A),i)
def pack(name,tag,payload):return ('case',name,tag,payload)
fn('vertex','x n',gates([le(one,v('x')),le(v('x'),v('n'))]))
fn('signed','x',gates([eq(length(v('x')),two)],lets([('a',at('x',z)),('b',at('x',one))],
    gates([natok(v('a')),natok(v('b'))],iff(eq(v('a'),z),T,eq(v('b'),z))))))
# Full graph validation, including unused edges and parallel IDs.
fn('edgeValid','e n',gates([eq(length(v('e')),three)],gates([
    vertex(at('e',z),v('n')),vertex(at('e',one),v('n')),sg(at('e',two))])))
fn('edgesValid','G n m i',order(cmp(v('i'),v('m')),
    gates([f('edgeValid',at('G',v('i')),v('n'))],f('edgesValid',v('G'),v('n'),v('m'),inc(v('i')))),T,F))
# Masks and potentials: all entries, not just used entries.
fn('maskLoop','A n i',order(cmp(v('i'),v('n')),gates([le(at('A',v('i')),one)],f('maskLoop',v('A'),v('n'),inc(v('i')))),T,F))
fn('mask','A n',gates([eq(length(v('A')),v('n'))],f('maskLoop',v('A'),v('n'),z)))
fn('potLoop','A n i',order(cmp(v('i'),v('n')),gates([sg(at('A',v('i')))],f('potLoop',v('A'),v('n'),inc(v('i')))),T,F))
fn('pot','A n',gates([eq(length(v('A')),v('n'))],f('potLoop',v('A'),v('n'),z)))
# Forward and backward closure guards.  All edge endpoints already checked.
fn('forward','S u v',iff(eq(av('S',v('u')),one),eq(av('S',v('v')),one),T))
fn('backward','T u v',iff(eq(av('T',v('v')),one),eq(av('T',v('u')),one),T))
# P[v] <= P[u]+w via b.pos+a.neg+w.neg <= a.pos+w.pos+b.neg.
fn('ineq','a b w',le(add(add(at('b',z),at('a',one)),at('w',one)),add(add(at('a',z),at('w',z)),at('b',one))))
# Check every edge's closure; if both endpoints in S∩T, also check potential.
relevant=iff(eq(av('S',v('u')),one),iff(eq(av('T',v('u')),one),iff(eq(av('S',v('v')),one),iff(eq(av('T',v('v')),one),
    f('ineq',av('P',v('u')),av('P',v('v')),at('e',two)),T),T),T),T)
fn('finiteEdge','e S T P',lets([('u',at('e',z)),('v',at('e',one))],gates([
    f('forward',v('S'),v('u'),v('v')),f('backward',v('T'),v('u'),v('v'))],relevant)))
fn('edgesFinite','G m i S T P',order(cmp(v('i'),v('m')),
    gates([f('finiteEdge',at('G',v('i')),v('S'),v('T'),v('P'))],f('edgesFinite',v('G'),v('m'),inc(v('i')),v('S'),v('T'),v('P'))),T,F))
fn('edgesForward','G m i S',order(cmp(v('i'),v('m')),let('e',at('G',v('i')),
    gates([f('forward',v('S'),at('e',z),at('e',one))],f('edgesForward',v('G'),v('m'),inc(v('i')),v('S')))),T,F))
# Walk over edge IDs, accumulate positive and negative components separately.
# Return (end, sum-positive, sum-negative); non-tuple refusal cannot pass the final shape gate.
walk_next=f('walk',v('G'),v('m'),v('ids'),v('len'),inc(v('i')),at('e',one),add(v('a'),at('w',z)),add(v('b'),at('w',one)))
walk_weight=let('w',at('e',two),walk_next)
walk_edge=let('e',get(v('G'),sub(v('id'),one)),gates([eq(at('e',z),v('cur'))],walk_weight))
walk_step=let('id',at('ids',v('i')),gates([vertex(v('id'),v('m'))],walk_edge))
fn('walk','G m ids len i cur a b',order(cmp(v('i'),v('len')),walk_step,tup(v('cur'),v('a'),v('b')),F))
fn('boundedWalk','G m ids limit start',let('len',length(v('ids')),gates([le(v('len'),v('limit'))],f('walk',v('G'),v('m'),v('ids'),v('len'),z,v('start'),z,z))))
def reach_result(x,u):return gates([eq(length(v(x)),three),eq(at(x,z),v(u))])
# Finite path: all masks and potentials checked, s and t in both, P[s]=0, every edge condition,
# and exact witness path weight equals P[t].  Only the positive tag shows the signed distance.
finite_result=let('p',av('P',v('t')),let('r',f('boundedWalk',v('G'),v('m'),at('c',four),sub(v('n'),one),v('s')),
    gates([reach_result('r','t'),eq(add(at('r',one),at('p',one)),add(at('r',two),at('p',z)))],pack('shortest',0,v('p')))))
finite_middle=gates([f('mask',v('S'),v('n')),f('mask',v('T'),v('n')),f('pot',v('P'),v('n')),
    eq(av('S',v('s')),one),eq(av('S',v('t')),one),eq(av('T',v('s')),one),eq(av('T',v('t')),one),
    eq(get(av('P',v('s')),z),z),eq(get(av('P',v('s')),one),z),
    f('edgesFinite',v('G'),v('m'),z,v('S'),v('T'),v('P'))],finite_result)
fn('finite','G n m s t c',gates([eq(length(v('c')),five)],lets([('S',at('c',one)),('T',at('c',two)),('P',at('c',three))],finite_middle)))
# No-path forward cut.
fn('noPath','G n m s t c',gates([eq(length(v('c')),two)],let('S',at('c',one),gates([
    f('mask',v('S'),v('n')),eq(av('S',v('s')),one),eq(av('S',v('t')),z),f('edgesForward',v('G'),v('m'),z,v('S'))],lit('no-path')))))
# Relevant strictly negative closed walk with explicit s->c and c->t connectors.
# For any repetition count, certificate yields a real s-t walk getting strictly shorter.
neg_suffix=let('q',f('boundedWalk',v('G'),v('m'),at('c',four),sub(v('n'),one),v('center')),gates([reach_result('q','t')],lit('unbounded')))
neg_cycle=let('b',f('boundedWalk',v('G'),v('m'),at('c',three),v('n'),v('center')),
    gates([reach_result('b','center'),lt(at('b',one),at('b',two))],neg_suffix))
neg_prefix=let('a',f('boundedWalk',v('G'),v('m'),at('c',two),sub(v('n'),one),v('s')),
    gates([reach_result('a','center')],neg_cycle))
fn('negative','G n m s t c',gates([eq(length(v('c')),five)],let('center',at('c',one),gates([
    vertex(v('center'),v('n')),lt(z,length(at('c',three)))],neg_prefix))))
# Dispatch only these exact certificate kinds after whole graph validation.
params=[v(x) for x in ('G','n','m','s','t','c')]
fn('dispatch','G n m s t c',let('tag',at('c',z),gates([le(v('tag'),two)],iff(eq(v('tag'),z),f('finite',*params),
    iff(eq(v('tag'),one),f('noPath',*params),f('negative',*params))))))
fn('check','input',gates([eq(length(v('input')),five)],lets([
    ('n',at('input',z)),('s',at('input',one)),('t',at('input',two)),('G',at('input',three)),('c',at('input',four)),('m',length(v('G')))],
    gates([le(one,v('n')),vertex(v('s'),v('n')),vertex(v('t'),v('n')),natok(v('m')),f('edgesValid',v('G'),v('n'),v('m'),z)],f('dispatch',*params)))))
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



CONSTANTS={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"empty":(),"none":NONE,"false":FALSE,"true":TRUE,"no-path":NO_PATH,"unbounded":UNBOUNDED}
DECL={"shortest":1,"no-path":1,"unbounded":1,"option":2,"truth":2,"order":3}
DESC="e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e"
def strict_value(x,active=None):
    # Exact finite host data only, validate before hashing/interning (bound 0330 lesson).
    active=set() if active is None else active
    if type(x) is int:
        if x<0:raise ValueError("not natural")
        return
    if type(x) not in (tuple,Case):raise TypeError("not exact E3 value")
    i=id(x)
    if i in active:raise ValueError("cycle")
    active.add(i)
    if type(x) is tuple:
        for t in x:strict_value(t,active)
    else:
        if type(x.name) is not str or x.name not in DECL or type(x.tag) is not int or not 0<=x.tag<DECL[x.name]:raise ValueError("invalid case")
        strict_value(x.payload,active)
    active.remove(i)
def document(obj,start,grant):
    strict_value(obj);values={};pool={}
    def admit(x,label=None):
        if x in values:return values[x]
        if nat(x):row=x
        elif type(x) is tuple:row=["tuple",[admit(a) for a in x]]
        elif type(x) is Case:row=["case",x.name,DECL[x.name],x.tag,admit(x.payload)]
        else:raise ValueError(x)
        name=label or f"v{len(pool):05d}";assert name not in pool
        pool[name]=row;values[x]=name;return name
    for name,val in CONSTANTS.items():admit(val,name)
    ref=admit(obj)
    return {"batch":"DOT-0348","start":start,"context":{"admission":"candidate-admission","admission_map":"candidate-map","build":"linux-author-trial","descriptors":{"canonical":"E3-old-wire-trial","hash":DESC,"profile":"a3b-pair"},"export":"b","program":"shortest-path-certificate","schedule":"no-external-interruption","scope":"serial-root"},"pool":pool,"admissions":{"H0":ref},"offered":["H0"],"grant":grant,"declarations":[[x,n] for x,n in DECL.items() if x not in ("option","truth","order")],"program":PROGRAM,"selection":["check","entry",1],"builtin_pool":["empty","none"]}
def conclusion(x):
    if type(x) is Case and x.tag==0:
        if x.name=="shortest":return ("finite",x.payload[0]-x.payload[1])
        if x.name=="no-path":return ("no-path",None)
        if x.name=="unbounded":return ("unbounded",None)
    return ("refused",None)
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


if __name__=="__main__":print(json.dumps(PROGRAM,sort_keys=True,separators=(",",":"),ensure_ascii=False))

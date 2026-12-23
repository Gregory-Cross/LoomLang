"""Card 0359 planarity certificate checker. AST/compiler/tariff utilities from bound 0348; graph/certificate logic newly authored. No proposer calls.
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
six=lit('six');nine=lit('nine');ten=lit('ten')
def pk(i):return ('case','planar',i,lit('empty'))
def shape(x,k):return eq(length(x),k)
def row(x,k,names,body):return gates([shape(x,k)],lets([(name,get(x,idx)) for name,idx in names],body))
def zeroOr(flag,a,b):return iff(flag,a,b)
def neq(a,b):return iff(eq(a,b),F,T)
def idx(x,n):return lt(x,n)
def nexti(i,n):return f('nextIndex',i,n)
fn('nextIndex','i n',iff(eq(inc(v('i')),v('n')),z,inc(v('i'))))
def root(A,x):return get(get(A,x),z)
# All graph edge rows checked before witness mode.
fn('edgeValid','e n',gates([shape(v('e'),two),idx(at('e',z),v('n')),idx(at('e',one),v('n'))]))
fn('edgesValid','G n m i',order(cmp(v('i'),v('m')),
 gates([f('edgeValid',at('G',v('i')),v('n'))],f('edgesValid',v('G'),v('n'),v('m'),inc(v('i')))),T,F))
# Component forest row shape and bounds, then strictly decreasing parent chain.
fn('forestRow','r n m',gates([shape(v('r'),three),idx(at('r',z),v('n')),idx(at('r',one),v('n')),le(at('r',two),v('m'))]))
fn('forestRows','A n m i',order(cmp(v('i'),v('n')),
 gates([f('forestRow',at('A',v('i')),v('n'),v('m'))],f('forestRows',v('A'),v('n'),v('m'),inc(v('i')))),T,F))
fn('parent','A u r dep w',gates([neq(v('u'),v('w')),eq(root(v('A'),v('w')),v('r')),eq(inc(get(get(v('A'),v('w')),one)),v('dep'))]))
fn('forestLink','A G m u',let('r',at('A',v('u')),lets([('rt',at('r',z)),('dep',at('r',one)),('p',at('r',two))],
 iff(eq(v('dep'),z),gates([eq(v('rt'),v('u')),eq(v('p'),v('m'))]),gates([idx(v('p'),v('m'))],
 let('e',at('G',v('p')),iff(eq(at('e',z),v('u')),f('parent',v('A'),v('u'),v('rt'),v('dep'),at('e',one)),
   gates([eq(at('e',one),v('u'))],f('parent',v('A'),v('u'),v('rt'),v('dep'),at('e',z))))))))))
fn('forestLinks','A G n m i',order(cmp(v('i'),v('n')),
 gates([f('forestLink',v('A'),v('G'),v('m'),v('i'))],f('forestLinks',v('A'),v('G'),v('n'),v('m'),inc(v('i')))),T,F))
# Meta row d=(tail,rotation position,face ID,face position,twin)
fn('dartMeta','D R H d u t',let('r',at('D',v('d')),gates([shape(v('r'),five),eq(at('r',z),v('u')),eq(at('r',four),v('t'))],
 lets([('j',at('r',one)),('h',at('r',two)),('k',at('r',three)),('rot',at('R',v('u')))],
 gates([idx(v('j'),length(v('rot'))),eq(get(v('rot'),v('j')),v('d')),idx(v('h'),length(v('H')))],
 let('face',at('H',v('h')),gates([idx(v('k'),length(v('face'))),eq(get(v('face'),v('k')),v('d'))])))))))
fn('edgeDarts','G A D R H m i',order(cmp(v('i'),v('m')),
 let('e',at('G',v('i')),lets([('u',at('e',z)),('w',at('e',one)),('d',add(v('i'),v('i')))],
 gates([eq(root(v('A'),v('u')),root(v('A'),v('w'))),
 f('dartMeta',v('D'),v('R'),v('H'),v('d'),v('u'),inc(v('d'))),
 f('dartMeta',v('D'),v('R'),v('H'),inc(v('d')),v('w'),v('d'))],
 f('edgeDarts',v('G'),v('A'),v('D'),v('R'),v('H'),v('m'),inc(v('i')))))),T,F))
# Reverse directions: no extra or duplicate positions, rotation can be empty for isolates.
fn('rotationPositions','R D nd u i len',order(cmp(v('i'),v('len')),
 let('d',at('R',v('i')),gates([idx(v('d'),v('nd'))],let('r',at('D',v('d')),
 gates([eq(at('r',z),v('u')),eq(at('r',one),v('i'))],f('rotationPositions',v('R'),v('D'),v('nd'),v('u'),inc(v('i')),v('len')))))),T,F))
fn('rotations','R D nd n u',order(cmp(v('u'),v('n')),
 let('rot',at('R',v('u')),let('len',length(v('rot')),gates([natok(v('len')),f('rotationPositions',v('rot'),v('D'),v('nd'),v('u'),z,v('len'))],
 f('rotations',v('R'),v('D'),v('nd'),v('n'),inc(v('u')))))),T,F))
# After metadata validation, each dart twin, tail, rot index known exactly.
fn('faceNext','R D d',let('t',get(at('D',v('d')),four),let('r',at('D',v('t')),let('rot',get(v('R'),at('r',z)),
 get(v('rot'),nexti(at('r',one),length(v('rot'))))))))
fn('facePositions','H R D nd h i len',order(cmp(v('i'),v('len')),
 let('d',at('H',v('i')),gates([idx(v('d'),v('nd'))],let('r',at('D',v('d')),
 gates([eq(at('r',two),v('h')),eq(at('r',three),v('i')),eq(f('faceNext',v('R'),v('D'),v('d')),get(v('H'),nexti(v('i'),v('len'))))],
 f('facePositions',v('H'),v('R'),v('D'),v('nd'),v('h'),inc(v('i')),v('len')))))),T,F))
fn('faces','H R D nd nh h',order(cmp(v('h'),v('nh')),
 let('face',at('H',v('h')),let('len',length(v('face')),gates([lt(z,v('len')),f('facePositions',v('face'),v('R'),v('D'),v('nd'),v('h'),z,v('len'))],
 f('faces',v('H'),v('R'),v('D'),v('nd'),v('nh'),inc(v('h')))))),T,F))
# Counts are recomputed from all actual rows (per component root).
fn('countV','A n rt i c',order(cmp(v('i'),v('n')),
 f('countV',v('A'),v('n'),v('rt'),inc(v('i')),iff(eq(root(v('A'),v('i')),v('rt')),inc(v('c')),v('c'))),v('c'),F))
fn('countE','A G m rt i c',order(cmp(v('i'),v('m')),
 f('countE',v('A'),v('G'),v('m'),v('rt'),inc(v('i')),iff(eq(root(v('A'),get(at('G',v('i')),z)),v('rt')),inc(v('c')),v('c'))),v('c'),F))
fn('countF','A H D nh rt i c',order(cmp(v('i'),v('nh')),
 f('countF',v('A'),v('H'),v('D'),v('nh'),v('rt'),inc(v('i')),
 iff(eq(root(v('A'),get(get(v('D'),get(at('H',v('i')),z)),z)),v('rt')),inc(v('c')),v('c'))),v('c'),F))
fn('eulerRoot','A G H D n m nh rt',
 lets([('vc',f('countV',v('A'),v('n'),v('rt'),z,z)),('ec',f('countE',v('A'),v('G'),v('m'),v('rt'),z,z)),('fc',f('countF',v('A'),v('H'),v('D'),v('nh'),v('rt'),z,z))],
 iff(eq(v('ec'),z),gates([eq(v('vc'),one),eq(v('fc'),z)]),eq(add(v('vc'),v('fc')),add(v('ec'),two)))))
fn('euler','A G H D n m nh i',order(cmp(v('i'),v('n')),
 gates([iff(eq(root(v('A'),v('i')),v('i')),f('eulerRoot',v('A'),v('G'),v('H'),v('D'),v('n'),v('m'),v('nh'),v('i')),T)],
 f('euler',v('A'),v('G'),v('H'),v('D'),v('n'),v('m'),v('nh'),inc(v('i')))),T,F))
fn('plan','G n m c',gates([shape(v('c'),four)],lets([('R',at('c',z)),('D',at('c',one)),('H',at('c',two)),('A',at('c',three)),('nd',add(v('m'),v('m'))),('nh',length(v('H')))],
 gates([shape(v('R'),v('n')),shape(v('D'),v('nd')),shape(v('A'),v('n')),natok(v('nh')),le(v('nh'),v('nd')),
 f('forestRows',v('A'),v('n'),v('m'),z),f('forestLinks',v('A'),v('G'),v('n'),v('m'),z),
 f('edgeDarts',v('G'),v('A'),v('D'),v('R'),v('H'),v('m'),z),
 f('rotations',v('R'),v('D'),v('nd'),v('n'),z),f('faces',v('H'),v('R'),v('D'),v('nd'),v('nh'),z),
 f('euler',v('A'),v('G'),v('H'),v('D'),v('n'),v('m'),v('nh'),z)],pk(0)))))
# Kuratowski: all owner row shapes and roles first; inverse branch/path positions.
fn('ownerRow','r n p',gates([shape(v('r'),two),le(at('r',z),inc(v('p'))),idx(at('r',one),inc(v('n')))]))
fn('ownerRows','O n p i',order(cmp(v('i'),v('n')),
 gates([f('ownerRow',at('O',v('i')),v('n'),v('p'))],f('ownerRows',v('O'),v('n'),v('p'),inc(v('i')))),T,F))
fn('branchLoop','B O n bn i',order(cmp(v('i'),v('bn')),
 let('b',at('B',v('i')),gates([idx(v('b'),v('n'))],let('r',at('O',v('b')),gates([eq(at('r',z),one),eq(at('r',one),v('i'))],
 f('branchLoop',v('B'),v('O'),v('n'),v('bn'),inc(v('i'))))))),T,F))
fn('incident','e u w',iff(eq(at('e',z),v('u')),eq(at('e',one),v('w')),gates([eq(at('e',one),v('u')),eq(at('e',z),v('w'))])))
fn('pathSteps','G n m O V E p len i',order(cmp(v('i'),v('len')),
 lets([('u',at('V',v('i'))),('w',get(v('V'),inc(v('i')))),('eid',at('E',v('i')))],
 gates([idx(v('u'),v('n')),idx(v('w'),v('n')),idx(v('eid'),v('m')),neq(v('u'),v('w')),f('incident',at('G',v('eid')),v('u'),v('w')),
 iff(eq(v('i'),z),T,let('owner',at('O',v('u')),gates([eq(at('owner',z),add(v('p'),two)),eq(at('owner',one),v('i'))])))],
 f('pathSteps',v('G'),v('n'),v('m'),v('O'),v('V'),v('E'),v('p'),v('len'),inc(v('i'))))),T,F))
fn('pathCheck','G n m O B pair P p',gates([shape(v('P'),two)],lets([('V',at('P',z)),('E',at('P',one)),('len',length(v('E'))),('vl',length(v('V')))],
 gates([lt(z,v('len')),eq(v('vl'),inc(v('len'))),le(v('vl'),v('n')),
 eq(at('V',z),get(v('B'),at('pair',z))),eq(at('V',v('len')),get(v('B'),at('pair',one)))],
 f('pathSteps',v('G'),v('n'),v('m'),v('O'),v('V'),v('E'),v('p'),v('len'),z)))))
fn('paths','G n m O B P pairs pn i',order(cmp(v('i'),v('pn')),
 gates([f('pathCheck',v('G'),v('n'),v('m'),v('O'),v('B'),at('pairs',v('i')),at('P',v('i')),v('i'))],
 f('paths',v('G'),v('n'),v('m'),v('O'),v('B'),v('P'),v('pairs'),v('pn'),inc(v('i')))),T,F))
fn('ownerInverse','O B P bn pn u',let('r',at('O',v('u')),lets([('k',at('r',z)),('pos',at('r',one))],
 iff(eq(v('k'),z),eq(v('pos'),z),
 iff(eq(v('k'),one),gates([idx(v('pos'),v('bn')),eq(at('B',v('pos')),v('u'))]),
 let('p',sub(v('k'),two),gates([idx(v('p'),v('pn'))],let('vs',get(at('P',v('p')),z),
 gates([lt(z,v('pos')),lt(inc(v('pos')),length(v('vs'))),eq(at('vs',v('pos')),v('u'))])))))))))
fn('ownerInverses','O B P n bn pn i',order(cmp(v('i'),v('n')),
 gates([f('ownerInverse',v('O'),v('B'),v('P'),v('bn'),v('pn'),v('i'))],f('ownerInverses',v('O'),v('B'),v('P'),v('n'),v('bn'),v('pn'),inc(v('i')))),T,F))
fn('nonplan','G n m c mode',gates([shape(v('c'),three)],lets([('B',at('c',z)),('P',at('c',one)),('O',at('c',two)),('pairs',iff(eq(v('mode'),one),lit('pairs5'),lit('pairs33'))),('bn',iff(eq(v('mode'),one),five,six)),('pn',length(v('pairs')))],
 gates([shape(v('B'),v('bn')),shape(v('P'),v('pn')),shape(v('O'),v('n')),f('ownerRows',v('O'),v('n'),v('pn'),z),
 f('branchLoop',v('B'),v('O'),v('n'),v('bn'),z),
 f('paths',v('G'),v('n'),v('m'),v('O'),v('B'),v('P'),v('pairs'),v('pn'),z),
 f('ownerInverses',v('O'),v('B'),v('P'),v('n'),v('bn'),v('pn'),z)],iff(eq(v('mode'),one),pk(1),pk(2))))))
fn('check','input',gates([shape(v('input'),four)],lets([('n',at('input',z)),('G',at('input',one)),('mode',at('input',two)),('c',at('input',three)),('m',length(v('G')))],
 gates([natok(v('n')),natok(v('m')),le(v('mode'),two),f('edgesValid',v('G'),v('n'),v('m'),z)],
 iff(eq(v('mode'),z),f('plan',v('G'),v('n'),v('m'),v('c')),f('nonplan',v('G'),v('n'),v('m'),v('c'),v('mode')))))))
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



CONSTANTS={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"nine":9,"ten":10,"empty":(),"none":NONE,"false":FALSE,"true":TRUE,"pairs5":tuple((i,j) for i in range(5) for j in range(i+1,5)),"pairs33":tuple((i,j) for i in range(3) for j in range(3,6))}
DECL={"planar":3,"option":2,"truth":2,"order":3}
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
    return {"batch":"DOT-0359","start":start,"context":{"admission":"candidate-admission","admission_map":"candidate-map","build":"linux-author-trial","descriptors":{"canonical":"E3-old-wire-trial","hash":DESC,"profile":"a3b-pair"},"export":"b","program":"planarity-certificate","schedule":"no-external-interruption","scope":"serial-root"},"pool":pool,"admissions":{"H0":ref},"offered":["H0"],"grant":grant,"declarations":[[x,n] for x,n in DECL.items() if x not in ("option","truth","order")],"program":PROGRAM,"selection":["check","entry",1],"builtin_pool":["empty","none"]}
def conclusion(x):
    if type(x) is Case and x.name=="planar" and x.tag in (0,1,2) and x.payload==():
        return ("planar","K5","K33")[x.tag]
    return "refused"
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

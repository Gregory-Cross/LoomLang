"""Generate explicit candidate E3 site trees and desk evaluator; stdlib only."""
import json
from pathlib import Path
from functools import lru_cache

OUT=Path(__file__).resolve().parent
E=()
def C(tag,j,p=E): return ("case",tag,j,p)
EMPTY=C("tree",0)
NONE=C("option",0)
END=C("levels",0)
NIL=C("walk",0)
def node(l,r): return EMPTY if l==r==EMPTY else C("tree",2,(l,r))
def levels(w):
    z=END
    for i in range(w):
        z=C("levels",1,(1<<i,z))
    return z
# Builders return AST where each syntax occurrence is expanded afresh.
def V(x): return ("v",x)
def L(x): return ("lit",x)
def F(n,*a): return ("call",n,a)
def T(*a): return ("tuple",a)
def K(n,j,a): return ("case",n,j,a)
def A(a,b): return ("prim","add",a,b)
def S(a,b): return ("prim","sub",a,b)
def Q(a,b): return ("prim","compare",a,b)
def G(a,i): return ("get",a,L(i))
def B(n,a,b): return ("let",n,a,b)
def M(a,n,arms,other=None): return ("match",a,n,arms,other)
def Z(a,b,c): return M(Q(a,b),"order",[(0,"ignore",c[0]),(1,"ignore",c[1]),(2,"ignore",c[2])])
def split(p): return G(V(p),0)
def rest(p): return G(V(p),1)
D={}
def d(name,params,body): D[name]=(params.split(),body)
# leaf/child getters on invariant: empty or leaf at level0, branch or empty otherwise.
d("left","t",M(V("t"),"tree",[(0,"p",L(EMPTY)),(2,"p",G(V("p"),0))],L(EMPTY)))
d("right","t",M(V("t"),"tree",[(0,"p",L(EMPTY)),(2,"p",G(V("p"),1))],L(EMPTY)))
d("join","l r",M(V("l"),"tree",[(0,"p",M(V("r"),"tree",[(0,"p",L(EMPTY))],K("tree",2,T(V("l"),V("r")))))],K("tree",2,T(V("l"),V("r")))))
ll=F("lookup",G(V("p"),0),rest("qv"),V("k"))
lr=F("lookup",G(V("p"),1),rest("qv"),S(V("k"),V("h")))
lbranch=M(V("q"),"levels",[(1,"qv",B("h",split("qv"),Z(V("k"),V("h"),(ll,lr,lr))))],L(NONE))
d("lookup","t q k",M(V("t"),"tree",[(0,"p",L(NONE)),(1,"p",K("option",1,V("p"))),(2,"p",lbranch)],L(NONE)))
sl=F("join",F("set",F("left",V("t")),rest("p"),V("k"),V("v")),F("right",V("t")))
sr=F("join",F("left",V("t")),F("set",F("right",V("t")),rest("p"),S(V("k"),V("h")),V("v")))
sleaf=M(V("v"),"option",[(0,"p",L(EMPTY)),(1,"p",K("tree",1,V("p")))],L(EMPTY))
sbranch=B("h",split("p"),Z(V("k"),V("h"),(sl,sr,sr)))
d("set","t q k v",M(V("q"),"levels",[(0,"p",sleaf),(1,"p",sbranch)],L(EMPTY)))
d("insert","t q k x",M(F("lookup",V("t"),V("q"),V("k")),"option",[(0,"p",F("set",V("t"),V("q"),V("k"),K("option",1,V("x"))))],V("t")))
d("change","t q k x",M(F("lookup",V("t"),V("q"),V("k")),"option",[(1,"p",F("set",V("t"),V("q"),V("k"),K("option",1,V("x"))))],V("t")))
d("remove","t q k",F("set",V("t"),V("q"),V("k"),L(NONE)))
# Walk into accumulator in right-then-left order, producing ascending list.
d("walkAcc","t q base acc",M(V("t"),"tree",[(0,"p",V("acc")),(1,"p",K("walk",1,T(V("base"),V("p"),V("acc")))),
(2,"p",M(V("q"),"levels",[(1,"z",B("r",F("walkAcc",G(V("p"),1),rest("z"),A(V("base"),split("z")),V("acc")),F("walkAcc",G(V("p"),0),rest("z"),V("base"),V("r"))))],V("acc")))],V("acc")))
d("walk","t q",F("walkAcc",V("t"),V("q"),L(0),L(NIL)))
# Tail-recursive folds over the walk (count only values; sum for demonstration).
d("countFold","list acc",M(V("list"),"walk",[(0,"p",V("acc")),(1,"p",F("countFold",G(V("p"),2),A(V("acc"),L(1))))],V("acc")))
d("sumFold","list acc",M(V("list"),"walk",[(0,"p",V("acc")),(1,"p",F("sumFold",G(V("p"),2),A(V("acc"),G(V("p"),1))))],V("acc")))
d("count","t q",F("countFold",F("walk",V("t"),V("q")),L(0)))
d("sum","t q",F("sumFold",F("walk",V("t"),V("q")),L(0)))
# Start: input is width6 descriptor, build values equal keys 0..63; alter every eighth key to 100; remove 3,13.
d("build","t q k",Z(V("k"),L(64),(
F("build",F("insert",V("t"),V("q"),V("k"),V("k")),V("q"),A(V("k"),L(1))),V("t"),V("t"))))
d("alter","t q k",Z(V("k"),L(64),(
F("alter",F("change",V("t"),V("q"),V("k"),L(100)),V("q"),A(V("k"),L(8))),V("t"),V("t"))))
d("main","q",B("built",F("build",L(EMPTY),V("q"),L(0)),
B("changed",F("alter",V("built"),V("q"),L(0)),
B("final",F("remove",F("remove",V("changed"),V("q"),L(3)),V("q"),L(13)),F("sum",V("final"),V("q"))))))
class Generator:
    def __init__(self): self.vals={}; self.pool={}
    def poolref(self,v):
        if v in self.vals: return self.vals[v]
        if isinstance(v,int): rep=v
        elif len(v)==4 and v[0]=="case": rep=["case",v[1],{"tree":3,"levels":2,"option":2,"order":3,"walk":2}[v[1]],v[2],self.poolref(v[3])]
        else: rep=["tuple",[self.poolref(x) for x in v]]
        n=f"v{len(self.vals)}"; self.vals[v]=n; self.pool[n]=rep; return n
    def definition(self,d,params,body):
        sites={}
        def emit(x,env):
            s=f"s{len(sites)}"; sites[s]=None; op=x[0]
            sub=lambda y:emit(y,env)
            if op=="v": r=["local",env[x[1]]]
            elif op=="lit":r=["literal",self.poolref(x[1])]
            elif op in ("call","tuple"): r=[op,x[1],[sub(z) for z in x[2]]] if op=="call" else [op,[sub(z) for z in x[1]]]
            elif op=="case":r=[op,x[1],x[2],sub(x[3])]
            elif op=="prim":r=[op,x[1],[sub(x[2]),sub(x[3])]]
            elif op=="get":r=[op,sub(x[1]),sub(x[2])]
            elif op=="let":r=[op,sub(x[2]),emit(x[3],dict(env,**{x[1]:d+"."+s}))]
            elif op=="match":r=["case_of",sub(x[1]),x[2],[[j,emit(e,dict(env,**{v:f"{d}.{s}.b{i}"}))] for i,(j,v,e) in enumerate(x[3])],None if x[4] is None else sub(x[4])]
            else: raise ValueError(x)
            sites[s]=r; return s
        root=emit(body,{p:d+"."+p for p in params})
        return {"parameters":params,"sites":sites,"root":root}

def document():
    g=Generator(); definitions={n:g.definition(n,*a) for n,a in D.items()}; inputref=g.poolref(levels(6))
    empty=g.poolref(E); none=g.poolref(NONE)
    return {"batch":"DOT0266","start":"trie64","context":{"admission":"candidate-only","admission_map":"candidate-only","build":"desk-model-only","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"trie64","schedule":"no-external-interruption","scope":"serial-root"},"pool":g.pool,"admissions":{"input":inputref},"offered":["input"],"grant":{"W":10000000,"C":1000000},"declarations":[["tree",3],["levels",2],["walk",2]],"program":{"entry":"main","definitions":definitions},"selection":["main","entry",1],"builtin_pool":[empty,none]}

def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if isinstance(x,int) else 1
@lru_cache(maxsize=None)
def arith(op,x,y):
    a,b=bits(x),bits(y); m=max(a,b);p=bits(2*(a+b+2))
    if op=="compare": return C("order",(x>y)-(x<y)+1),a+b+4+4*p+(2*m if a==b else 0),2
    z=x+y if op=="add" else max(x-y,0)
    return z,a+b+(m+1 if op=="add" else a)+4*p+2*(m+1),bits(z)

class Eval:
    def __init__(self,doc):
        self.doc=doc; self.defs=doc["program"]["definitions"];self.w=self.c=0;self.pool={}
        def load(label):
            if label in self.pool:return self.pool[label]
            r=doc["pool"][label]
            v=r if isinstance(r,int) else tuple(load(i) for i in r[1]) if r[0]=="tuple" else C(r[1],r[3],load(r[4]))
            self.pool[label]=v;return v
        for k in doc["pool"]: load(k)
        assert len(set(self.pool.values()))==len(self.pool)
    def pay(self,w,c=0):self.w+=w;self.c+=c
    def invoke(self,d,args):
        self.pay(1)
        f=self.defs[d];env={d+"."+p:x for p,x in zip(f["parameters"],args,strict=True)}
        sites=f["sites"]
        def ev(s,e):
            a=sites[s];op=a[0];sub=lambda i:ev(i,e)
            if op=="local":self.pay(1);return e[a[1]]
            if op=="literal":self.pay(1);return self.pool[a[1]]
            if op=="call":return self.invoke(a[1],[sub(i) for i in a[2]])
            if op=="let":return ev(a[2],dict(e,**{d+"."+s:sub(a[1])}))
            if op=="tuple":
                v=tuple(sub(i) for i in a[1]);self.pay(sum(map(h,v))+len(v)+1,len(v)+1);return v
            if op=="case":
                v=sub(a[3]);self.pay(h(v)+2,2);return C(a[1],a[2],v)
            if op=="case_of":
                v=sub(a[1]);assert v[0]=="case" and v[1]==a[2],(d,s,v)
                for i,(j,t) in enumerate(a[3]):
                    if j==v[2]:return ev(t,dict(e,**{f"{d}.{s}.b{i}":v[3]}))
                assert a[4] is not None;return sub(a[4])
            if op=="get":
                v,i=sub(a[1]),sub(a[2]);assert 0<=i<len(v);self.pay(2+bits(i));return v[i]
            if op=="prim":
                x,y=map(sub,a[2]);v,w,c=arith(a[1],x,y);self.pay(w,c);return v
            raise ValueError(a)
        return ev(f["root"],env)

if __name__=="__main__":
    doc=document()
    (OUT/"START-64.json").write_text(json.dumps(doc,sort_keys=True,separators=(",",":"))+"\n")
    import sys
    sys.setrecursionlimit(10000)
    e=Eval(doc)
    result=e.invoke("main",[levels(6)])
    assert result==2016+8*100-sum(range(0,64,8))-3-13,result
    print("start64",result,e.w,e.c,len(doc["program"]["definitions"]),sum(len(x["sites"]) for x in e.defs.values()))

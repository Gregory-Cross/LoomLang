"""Complete resolved E3 candidate generated from a compact, explicit expression grammar."""
from dataclasses import dataclass
import json
from pathlib import Path

@dataclass(frozen=True)
class Case:
    name:str
    tag:int
    payload:object

N=Case("option",0,())
F=Case("truth",0,())
Y=Case("truth",1,())
Z=0
ONE=1
def v(x):return ("local",x)
def k(x):return ("literal",x)
def c(f,*a):return ("call",f,a)
def prim(op,a,b):return ("prim",op,a,b)
def eq(a,b):return c("equal_order",prim("compare",a,b))
def lt(a,b):return c("less_order",prim("compare",a,b))
def succ(a):return prim("add",a,k(1))
def pred(a):return prim("sub",a,k(1))
def get(a,b):return ("get",a,b)
def ln(a):return ("length",a)
def tup(*a):return ("tuple",a)
def tag(n,j,x):return ("case",n,j,x)
def ans(j,*a):return tag("answer",j,tup(*a))
def cons(x,xs):return tag("list",1,tup(x,xs))
def bind(name,init,body):return ("let",name,init,body)
def iff(t,y,n):return ("if",t,y,n)
def op(t,a,b):return get(get(t,a),b)
EMPTY=k(Case("list",0,()))
YES=k(Y);NO=k(F)
D={}
def d(name,params,body):
    D[name]=(params.split(),body)

X=v("x"); T=v("T"); G=v("G"); P=v("P"); n=v("n"); g=v("g"); i=v("i"); j=v("j"); h=v("h"); e=v("e"); y=v("y"); b=v("b"); a=v("a"); row=v("row"); z=v("z"); w=v("w"); ix=v("ix"); p=v("p"); cur=v("cur"); target=v("target"); mode=v("mode"); m=v("m"); count=v("count"); L=v("L"); R=v("R"); q=v("q")
# Shape reasons: answer.1(code,index,detail...) see REPORT.
d("entry","x",iff(eq(ln(X),k(3)),c("begin",get(X,k(0)),get(X,k(1)),get(X,k(2))),ans(1,k(0),ln(X))))
d("begin","T G P",bind("n",ln(T),iff(lt(k(0),n),c("rows",T,G,P,n,k(0)),ans(1,k(1),n))))
d("rows","T G P n i",iff(eq(i,n),c("unit",T,G,P,n,k(0),k(0),EMPTY),
    bind("row",get(T,i),iff(eq(ln(row),n),c("cells",T,G,P,n,i,row,k(0)),ans(1,k(2),i,ln(row))))))
d("cells","T G P n i row j",iff(eq(j,n),c("rows",T,G,P,n,succ(i)),
    bind("x",get(row,j),iff(lt(X,n),c("cells",T,G,P,n,i,row,succ(j)),ans(1,k(3),i,j,X)))))
# no unit => one failure per e, accumulated in descending order;
# first component of bad triple: candidate; second: witness x; third side 0 left,1 right.
d("unit","T G P n e x b",iff(eq(e,n),ans(2,b),
    iff(eq(X,n),c("inverse",T,G,P,n,e,k(0),k(0),EMPTY),
        iff(eq(op(T,e,X),X),
            iff(eq(op(T,X,e),X),c("unit",T,G,P,n,e,succ(X),b),
                c("unit",T,G,P,n,succ(e),k(0),cons(tup(e,X,k(1)),b))),
            c("unit",T,G,P,n,succ(e),k(0),cons(tup(e,X,k(0)),b))))))
# inverse list descending by element; no y means concrete failing x
d("inverse","T G P n e x y a",iff(eq(X,n),c("choose",T,G,P,n,e,a),
    iff(eq(y,n),ans(3,X),
        iff(eq(op(T,X,y),e),
            iff(eq(op(T,y,X),e),c("inverse",T,G,P,n,e,succ(X),k(0),cons(y,a)),
                c("inverse",T,G,P,n,e,X,succ(y),a)),
            c("inverse",T,G,P,n,e,X,succ(y),a)))))
d("choose","T G P n e a",iff(c("hint",T,G,P,n,e),
    c("assoc",T,G,n,e,a,k(1),ln(G),k(0),k(0),k(0)),
    c("assoc",T,G,n,e,a,k(0),n,k(0),k(0),k(0))))
# optional hint validation: no non-group verdict is produced here.
d("hint","T G P n e",bind("g",ln(G),
    iff(eq(g,g),iff(lt(n,g),NO,iff(eq(ln(P),n),
      iff(c("gens",G,n,g,k(0)),c("paths",T,G,P,n,g,e,k(0)),NO),NO)),NO)))
d("gens","G n g i",iff(eq(i,g),YES,iff(lt(get(G,i),n),c("gens",G,n,g,succ(i)),NO)))
d("paths","T G P n g e i",iff(eq(i,n),YES,
    bind("w",get(P,i),bind("z",ln(w),
      iff(lt(z,n),iff(c("word",T,G,g,w,z,k(0),e,i),c("paths",T,G,P,n,g,e,succ(i)),NO),NO)))))
d("word","T G g w z p cur target",iff(eq(p,z),eq(cur,target),
   bind("ix",get(w,p),iff(lt(ix,g),c("word",T,G,g,w,z,succ(p),op(T,cur,get(G,ix)),target),NO))))
# Assoc scan order: middle position j, left i, right h.
# assoc uses a selected natural m through a paid function call, not direct analysis operand.
d("middle","G mode j",iff(eq(mode,k(1)),get(G,j),j))
d("assoc","T G n e a mode count j i h",iff(eq(j,count),ans(0,e,a),
    iff(eq(i,n),c("assoc",T,G,n,e,a,mode,count,succ(j),k(0),k(0)),
        iff(eq(h,n),c("assoc",T,G,n,e,a,mode,count,j,succ(i),k(0)),
           bind("m",c("middle",G,mode,j),
              bind("L",op(T,op(T,i,m),h),
                 bind("R",op(T,i,op(T,m,h)),
                     iff(eq(L,R),c("assoc",T,G,n,e,a,mode,count,j,i,succ(h)),ans(4,i,m,h,L,R)))))))))

# E3 site expansion: every written expression is its own site.
class Catalogue:
    def __init__(self):self.d={};self.by={}
    def put(self,x):
        if x in self.by:return self.by[x]
        if type(x)is int:r=x
        elif isinstance(x,tuple):r=["tuple",[self.put(a) for a in x]]
        else:
            counts={"option":2,"order":3,"truth":2,"answer":5,"list":2}
            r=["case",x.name,counts[x.name],x.tag,self.put(x.payload)]
        s="p"+str(len(self.d))
        self.d[s]=r;self.by[x]=s;return s

def document(input_value, label):
    pool=Catalogue()
    empt=pool.put(());none=pool.put(N)
    offered=pool.put(input_value)
    defs={}
    for name,(params,expr) in D.items():
        sites={}
        def lower(e,env):
            s="s"+str(len(sites))
            sites[s]=None
            t=e[0]
            if t=="local":node=[t,env[e[1]]]
            elif t=="literal":node=[t,pool.put(e[1])]
            elif t=="call":node=[t,e[1],[lower(a,env) for a in e[2]]]
            elif t=="prim":node=[t,e[1],lower(e[2],env),lower(e[3],env)];node=[node[0],node[1],node[2:]]
            elif t=="get":node=[t,lower(e[1],env),lower(e[2],env)]
            elif t=="length":node=[t,lower(e[1],env)]
            elif t=="tuple":node=[t,[lower(a,env) for a in e[1]]]
            elif t=="case":node=[t,e[1],e[2],lower(e[3],env)]
            elif t=="let":
                ini=lower(e[2],env)
                node=[t,ini,lower(e[3],dict(env,**{e[1]:name+"."+s}))]
            elif t=="if":node=["case_of",lower(e[1],env),"truth",[[0,lower(e[3],env)],[1,lower(e[2],env)]],None]
            else:raise ValueError(t)
            sites[s]=node;return s
        root=lower(expr,{x:name+"."+x for x in params})
        defs[name]={"parameters":params,"sites":sites,"root":root}
    for name,tagno in (("equal_order",1),("less_order",0)):
        defs[name]={"parameters":["ord"],"sites":{"s0":["literal",pool.put(Y)],"s1":["literal",pool.put(F)]},
                   "rules":[{"patterns":[["con","order",tagno,[]]],"body":"s0"},{"patterns":[["var","z"]],"body":"s1"}]}
    doc={"batch":"Dot0274","start":label,
         "context":{"admission":"candidate-a","admission_map":"candidate-map","build":"candidate-H0","descriptors":{"canonical":"E3","hash":"e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e","profile":"a3b-pair"},"export":"b","program":"candidate-K0","schedule":"no-external-interruption","scope":"serial-root"},
         "pool":pool.d,"admissions":{"h":offered},"offered":["h"],"grant":{"W":10000000,"C":10000000},"declarations":{"answer":5,"list":2},"program":{"entry":"entry","definitions":defs},"selection":["entry","entry",1],"builtin_pool":[empt,none]}
    return doc

def save_doc(path,value,label,grant=None):
    doc=document(value,label)
    if grant:doc["grant"]={"W":grant[0],"C":grant[1]}
    Path(path).write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf8")
    return doc

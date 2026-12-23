"""Resolved candidate start writer and separate syntax-tree metered interpreter.
Only supplied E3 proposed forms, no native/installed execution.
"""
import json, sys, hashlib
from pathlib import Path
from collections import Counter
from itertools import product
import cost_model as mc
P=Path(__file__).resolve().parent
# DSL expressions; each generated position is distinct even when expression objects repeat.
def V(x):return ("local",x)
def L(n):return ("literal",n)
def G(x,i):return ("get",V(x),L(i))
def F(name,*args):return ("call",name,args)
def T(*args):return ("tuple",args)
def Cons(x,l):return ("case","L",1,T(x,l))
N=L(("L",0,()))
def Let(name,x,b):return ("let",name,x,b)
def C(s,name,*arms):return ("case_of",s,name,arms)
def Match(s,nil,cons,p="p"):return C(V(s),"L",(0,"z",nil),(1,p,cons))
def BindPairs(p,x,t,b):return Let(x,G(p,0),Let(t,G(p,1),b))
def Key(x,pairs):return G(x,0) if pairs else V(x)
def Order(x,y,lo,eq,hi,pairs):return C(("prim","compare",Key(x,pairs),Key(y,pairs)),"order",(0,"z",lo),(1,"z",eq),(2,"z",hi))
def defs(pairs,arm):
    D={}
    def put(name,ps,b):D[name]=(ps.split(),b)
    put("rev","s a",Match("s",V("a"),BindPairs("p","x","t",F("rev",V("t"),Cons(V("x"),V("a"))))))
    stop=Cons(V("x"),V("s"));scan=Cons(V("y"),F("insR",V("x"),V("t")))
    put("insR","x s",Match("s",stop,BindPairs("p","y","t",Order("x","y",stop,stop,scan,pairs))))
    put("sortR","s",Match("s",V("s"),BindPairs("p","x","t",Let("r",F("sortR",V("t")),F("insR",V("x"),V("r"))))))
    stop=Let("r",Cons(V("x"),V("s")),F("rev",V("pfx"),V("r")))
    scan=F("insT",V("x"),V("t"),Cons(V("y"),V("pfx")))
    put("insT","x s pfx",Match("s",stop,BindPairs("p","y","t",Order("x","y",stop,scan,scan,pairs))))
    put("sortT","s a",Match("s",V("a"),BindPairs("p","x","t",Let("r",F("insT",V("x"),V("a"),N),F("sortT",V("t"),V("r"))))))
    end=T(F("rev",V("pfx"),N),V("slow"))
    # Slow-nil branch is mathematically unreachable in valid nonterminal split; total syntax nevertheless.
    step=Match("slow",T(N,N),BindPairs("sp","x","t",F("split",V("t"),V("f2"),Cons(V("x"),V("pfx")))),"sp")
    put("split","slow fast pfx",Match("fast",end,Let("f1",G("fp",1),Match("f1",end,Let("f2",G("fq",1),step),"fq")),"fp"))
    for a in ("R","T"):
        t=a=="T";name="merge"+a
        left=F("rev",V("acc"),V("y")) if t else V("y")
        right=F("rev",V("acc"),V("x")) if t else V("x")
        Lb=F(name,V("xt"),V("y"),Cons(V("xh"),V("acc"))) if t else Cons(V("xh"),F(name,V("xt"),V("y")))
        Rb=F(name,V("x"),V("yt"),Cons(V("yh"),V("acc"))) if t else Cons(V("yh"),F(name,V("x"),V("yt")))
        expr=BindPairs("xp","xh","xt",BindPairs("yp","yh","yt",Order("xh","yh",Lb,Lb,Rb,pairs)))
        put(name,"x y acc" if t else "x y",Match("x",left,Match("y",right,expr,"yp"),"xp"))
        name="sortM"+a
        merge=F("merge"+a,V("l"),V("r"),N) if t else F("merge"+a,V("l"),V("r"))
        step=Let("half",F("split",V("s"),V("s"),N),Let("a",G("half",0),Let("b",G("half",1),Let("l",F(name,V("a")),Let("r",F(name,V("b")),merge)))))
        put(name,"s",Match("s",V("s"),Let("t",G("p",1),Match("t",V("s"),step,"q"))))
    # Adjacent duplicate keys: keep earliest item, inputs sorted first.
    put("uniqSorted","s",Match("s",V("s"),BindPairs("p","x","t",Cons(V("x"),F("skip",V("x"),V("t"))))))
    eq=F("skip",V("x"),V("t"));diff=F("uniqSorted",V("s"))
    put("skip","x s",Match("s",V("s"),BindPairs("p","y","t",Order("x","y",diff,eq,diff,pairs))))
    put("nub","s",Let("r",F("sortMR",V("s")),F("uniqSorted",V("r"))))
    eq=F("sameSorted",V("xt"),V("yt"))
    both=BindPairs("xp","xh","xt",BindPairs("yp","yh","yt",Order("xh","yh",L(0),eq,L(0),pairs)))
    put("sameSorted","x y",Match("x",Match("y",L(1),L(0),"qp"),Match("y",L(0),both,"yp"),"xp"))
    put("same","x y",Let("a",F("sortMR",V("x")),Let("b",F("sortMR",V("y")),F("sameSorted",V("a"),V("b")))))
    main={"IR":F("sortR",V("s")),"IT":F("sortT",V("s"),N),"MR":F("sortMR",V("s")),"MT":F("sortMT",V("s"))}[arm]
    put("main","s",main)
    return D
def seq(x):
    a=("L",0,())
    for y in reversed(x):a=("L",1,(y,a))
    return a
def unseq(x):
    a=[]
    while x[1]==1:a.append(x[2][0]);x=x[2][1]
    assert x==("L",0,());return a
def is_case(v):return isinstance(v,tuple) and len(v)==3 and isinstance(v[0],str)
def contrib(v):return mc.width(v) if type(v)==int else 1
class Tree:
    """Independent interpreter of DSL, not specialized path formulas.
    D counts retained pending calls; same-fn whole-result replacement only.
    """
    def __init__(self,d):
        self.d=d;self.W=self.C=self.E=self.compare=0;self.depth=1
    def pay(self,w=1,c=0):
        self.W+=w;self.C+=c;self.E+=1
    def eval(self,e,en,f,d,tail):
        op,*p=e;self.depth=max(self.depth,d)
        if op=="local":self.pay();return en[p[0]]
        if op=="literal":self.pay();return p[0]
        if op=="get":
            x=self.eval(p[0],en,f,d,False);i=self.eval(p[1],en,f,d,False)
            self.pay(2+mc.width(i));return x[i]
        if op=="tuple":
            vs=tuple(self.eval(a,en,f,d,False) for a in p[0]);self.pay(sum(map(contrib,vs))+len(vs)+1,len(vs)+1);return vs
        if op=="case":
            name,j,x=p;x=self.eval(x,en,f,d,False);self.pay(contrib(x)+2,2);return name,j,x
        if op=="prim":
            op,x,y=p;x=self.eval(x,en,f,d,False);y=self.eval(y,en,f,d,False);assert op=="compare"
            self.pay(mc.cmpw(x,y),2);self.compare+=1;return "order",(0 if x<y else 1 if x==y else 2),()
        if op=="let":
            name,x,b=p;v=self.eval(x,en,f,d,False);return self.eval(b,{**en,name:v},f,d,tail)
        if op=="case_of":
            s,name,arms=p;v=self.eval(s,en,f,d,False);assert v[0]==name
            for j,z,b in arms:
                if j==v[1]:return self.eval(b,{**en,z:v[2]},f,d,tail)
            raise AssertionError("complete coverage")
        if op=="call":
            name,args=p;vals=[self.eval(a,en,f,d,False) for a in args];self.pay()
            ps,b=self.d[name];return self.eval(b,dict(zip(ps,vals)),name,d if tail and name==f else d+1,True)
        raise AssertionError(op)
    def run(self,x):
        self.pay();r=self.eval(self.d["main"][1],{"s":seq(x)},"main",1,True)
        return unseq(r),(self.W,self.C,self.E,self.compare,self.depth)
class Writer:
    def __init__(self):
        self.pool={};self.byv={}
    def put(self,v):
        if v in self.byv:return self.byv[v]
        if type(v)==int:raw=v
        elif is_case(v):raw=["case",v[0],2,v[1],self.put(v[2])]
        else:raw=["tuple",[self.put(w) for w in v]]
        id="v"+str(len(self.pool));self.pool[id]=raw;self.byv[v]=id;return id
    def lower(self,d):
        result={}
        for f,(ps,body) in d.items():
            sites={}
            def ewalk(e,en):
                op,*p=e;site="s"+str(len(sites));sites[site]=None
                if op=="local":raw=[op,en[p[0]]]
                elif op=="literal":raw=[op,self.put(p[0])]
                elif op=="get":raw=[op,ewalk(p[0],en),ewalk(p[1],en)]
                elif op=="tuple":raw=[op,[ewalk(x,en) for x in p[0]]]
                elif op=="case":raw=[op,p[0],p[1],ewalk(p[2],en)]
                elif op=="prim":raw=[op,p[0],[ewalk(x,en) for x in p[1:]]]
                elif op=="let":raw=[op,ewalk(p[1],en),ewalk(p[2],{**en,p[0]:f+"."+site})]
                elif op=="case_of":
                    arms=[];sub=ewalk(p[0],en)
                    for i,(j,z,b) in enumerate(p[2]):arms.append([j,ewalk(b,{**en,z:f+"."+site+".b"+str(i)})])
                    raw=[op,sub,p[1],arms,None]
                elif op=="call":raw=[op,p[0],[ewalk(x,en) for x in p[1]]]
                else:raise AssertionError(op)
                sites[site]=raw;return site
            r=ewalk(body,{x:f+"."+x for x in ps})
            result[f]={"parameters":ps,"sites":sites,"root":r}
        return result
def pretty(e):
    op,*p=e
    if op=="local":return p[0]
    if op=="literal":return "nil" if p[0]==("L",0,()) else str(p[0])
    if op=="let":return "let "+p[0]+"="+pretty(p[1])+" in "+pretty(p[2])
    if op=="case_of":return "case_of "+pretty(p[0])+" as "+p[1]+" { "+ " | ".join(str(j)+"("+z+") => "+pretty(b) for j,z,b in p[2])+" }"
    if op=="get":return "get("+pretty(p[0])+","+pretty(p[1])+")"
    if op=="prim":return p[0]+"("+pretty(p[1])+","+pretty(p[2])+")"
    if op=="tuple":return "tuple("+",".join(map(pretty,p[0]))+")"
    if op=="case":return p[0]+"."+str(p[1])+"("+pretty(p[2])+")"
    if op=="call":return p[0]+"("+",".join(map(pretty,p[1]))+")"
def doc(x,pairs,arm):
    d=defs(pairs,arm);w=Writer();inp=w.put(seq(x));empty=w.put(());none=w.put(("option",0,()))
    dd=w.lower(d)
    found,c=Tree(d).run(x);expected,q=mc.calc(x,arm,pairs);assert found==expected and c==q,(pairs,arm,c,q)
    title=("pairs" if pairs else "numbers")+"-"+arm
    document={"batch":"dot0277","start":title,"context":{"admission":"A0","admission_map":"M0","build":"H0","descriptors":{"canonical":"K0","hash":"e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e","profile":"a3b-pair"},"export":"b","program":"P0","scope":"serial-root","schedule":"no-external-interruption"},"pool":w.pool,"admissions":{"input":inp},"offered":["input"],"grant":{"W":c[0],"C":c[1]},"declarations":[["L",2]],"program":{"entry":"main","definitions":dd},"selection":["main","entry",1],"builtin_pool":[empty,none]}
    (P/(title+".json")).write_text(json.dumps(document,separators=(",",":"),ensure_ascii=False)+"\n")
    return {"start":title,"input":x,"result":found,"W":c[0],"C":c[1],"paid":c[2],"comparisons":c[3],"depth":c[4],"available":[0,0],"entry_debit":[1,0],"after_entry":[c[0]-1,c[1]]}
def main():
    sys.setrecursionlimit(2000)
    x=[8,4,0,4,6,1,8,3,1,5,2,4];keys=[3,1,3,0,1,3,0,1];y=list(zip(keys,range(len(keys))))
    rows=[doc(z,p,a) for p,z in ((False,x),(True,y)) for a in mc.ARMS]
    (P/"START-EXPECTED.json").write_text(json.dumps(rows,indent=2)+"\n")
    for p in (False,True):
        library=[]
        for name,(params,body) in defs(p,"MR").items():
            if name=="main":continue
            library.append(name+"("+",".join(params)+") = "+pretty(body))
        (P/("LIBRARY-pairs.txt" if p else "LIBRARY-naturals.txt")).write_text("\n\n".join(library)+"\n")
    k=0
    for n in range(5):
        for a in product(range(3),repeat=n):
            for p in (False,True):
                z=list(zip(a,range(n))) if p else list(a)
                for arm in mc.ARMS:
                    r,c=Tree(defs(p,arm)).run(z);rr,cc=mc.calc(z,arm,p)
                    assert (r,c)==(rr,cc),(z,p,arm,c,cc);k+=1
    # Ordinary library uses: key-aware uniqueness and key-bag equality from two sorted lists.
    use=0
    for p in (False,True):
        D=defs(p,"MR")
        for z0 in ([],[2,1,2,1,3],[0,0,0],[1,2,3]):
            z=list(zip(z0,range(len(z0)))) if p else z0
            tree=Tree(D);n=unseq(tree.eval(D["nub"][1],{"s":seq(z)},"nub",1,True))
            ref=[];seen=set()
            for v in sorted(z,key=mc.key):
                if mc.key(v) not in seen:ref.append(v);seen.add(mc.key(v))
            assert n==ref;use+=1
            for v0 in (list(reversed(z0)),z0+[1]):
                v=list(zip(v0,range(len(v0)))) if p else v0
                tree=Tree(D);r=tree.eval(D["same"][1],{"x":seq(z),"y":seq(v)},"same",1,True)
                assert r==int(Counter(map(mc.key,z))==Counter(map(mc.key,v)));use+=1
    print("independent syntax-tree comparisons",k,"eight full candidate starts",len(rows),"use controls",use)
if __name__=="__main__":main()

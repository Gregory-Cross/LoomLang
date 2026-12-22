"""Independent hand recipes only. No verifier import, no document evaluation."""
import json
from pathlib import Path

def P(label): return ["pool",label]
def F(i): return ["formed",i]
Z=["canonical","natural-zero"]
E=P("e")
N=P("none")

class Desk:
    def __init__(self, start, observer="linked-exact"):
        self.start=start; self.obs=observer
        self.k=[start["grant"]["W"],start["grant"]["C"]]
        self.rows=[]; self.p=0; self.sample=None; self.stop=None
    def event(self, kind, site, source, request, args=(), name=None, hit=None,
              d="d", a=1, v=1, phase="Commit", interval=None, low=None, high=None):
        pre=self.k[:]; w,c=request
        deficits=[max(0,w-pre[0]),max(0,c-pre[1])] if c is not None else [max(0,w-pre[0]),low]
        if phase=="Commit":
            assert deficits==[0,0]
            debit=list(request); self.p+=1; self.k=[pre[0]-w,pre[1]-c]
            if self.start["selection"]==[d,site,v]: self.sample=(debit,self.k[:])
        else:
            debit=[0,0]; name=hit=None
            assert deficits[0] or deficits[1]
            self.stop=dict(definition=d,site=site,visit=v,axis="work" if deficits[0] else "construction")
        self.rows.append(dict(kind=kind,definition=d,site=site,visit=v,activation=a,
                              operands=[dict(name=n,origin=o) for n,o in args],
                              source=source,pre=pre,request=list(request),phase=phase,
                              deficits=deficits,width_interval=interval,debit=debit,post=self.k[:],
                              prefix=self.p,name=name,interned=hit,deficit_max=high))
    def entry(self, name, phase="Commit"):
        self.event("entry","entry",{"binder":"d.p","input":name},(1,0),phase=phase)
    def read(self, site, name, source=None, **kw):
        self.event("literal" if source is None else "local",site,
                   name[1] if source is None else source,(1,0),name=name,**kw)
    def let(self,site,name,origin):
        self.rows.append(dict(kind="let-extension",definition="d",site=site,activation=1,
                              binder="d."+site,name=name,origin=origin,prefix=self.p))
    def finish(self,name=None,content=None):
        debit,available=self.sample or ([0,0],self.k)
        self.rows.append(dict(kind="projection",observer=self.obs,
              result=None if self.stop else dict(name=name,content=content),stop=self.stop,
              public_actions=[],later_readable_state={},prefix=self.p,
              selected_debit=debit if self.obs=="linked-exact" else None,
              available=available if self.obs=="linked-exact" else None))
        return self.rows

def frozen_recipe(label, start, observer):
    d=Desk(start,observer)
    if label=="Entry":
        d.entry(Z,"WorkCheck"); return d.finish()
    if label in ("Literal","Local"):
        d.entry(Z); d.event("literal" if label=="Literal" else "local","n0",
                             "v0" if label=="Literal" else "d.p",(1,0),phase="WorkCheck")
        return d.finish()
    if label.startswith("G28"):
        d.entry(P("v0")); d.read("n2",P("v0"),"d.p")
        d.event("case","n1",["a",1],(4,2),[(P("v0"),2)],F(1),False)
        d.event("case","n0",["a",0],(3,2),[(F(1),3)],F(2),False,
                phase="Commit" if label=="G28" else "PairCheck")
        return d.finish(F(2),["case","a",0,["case","a",1,2]])
    if label=="MixA":
        d.entry(P("x")); d.read("n2",P("v1")); d.read("n3",P("v1"))
        d.event("add","n1",None,(24,2),[(P("v1"),2),(P("v1"),3)],F(1),False)
        d.read("n4",P("v3"))
        d.event("compare","n0",None,(28,2),[(F(1),4),(P("v3"),5)],F(2),False)
        return d.finish(F(2),["case","order",0,["tuple",[]]])
    if label in ("ZeroNew","ZeroSeed"):
        seed=(label=="ZeroSeed"); zero=Z if seed else F(1)
        cmp=F(1 if seed else 2); plus=F(2 if seed else 3); out=F(3 if seed else 4)
        d.entry(P("v1")); d.read("n2",P("v1")); d.read("n3",P("v1"))
        d.event("sub","n1",None,(23,1),[(P("v1"),2),(P("v1"),3)],zero,seed)
        d.let("n0",zero,4); d.read("n6",zero,"d.n0")
        d.read("n8",P("v1")); d.read("n9",P("v1"))
        d.event("sub","n7",None,(23,1),[(P("v1"),6),(P("v1"),7)],zero,True)
        d.event("compare","n5",None,(24,2),[(zero,5),(zero,8)],cmp,False)
        d.read("n11",P("v1")); d.read("n12",P("v1"))
        d.event("add","n10",None,(24,2),[(P("v1"),10),(P("v1"),11)],plus,False)
        d.event("tuple","n4",None,(6,3),[(cmp,9),(plus,12)],out,False)
        return d.finish(out,["tuple",[["case","order",1,["tuple",[]]],2]])
    return None

def starter(sites, root="r", w=100, c=20, extra=None, sel=None, offered="n"):
    definitions={"d":{"parameters":["p"],"root":root,"sites":sites}}
    if extra: definitions.update(extra)
    return {"context":{"descriptors":{"profile":"a3a-pair"},"scope":"serial-root","export":"b",
                 "schedule":"no-external-interruption"},"grant":{"W":w,"C":c},
            "offered":["h"],"admissions":{"h":offered},
            "pool":{"n":1,"m":2,"e":["tuple",[]],"none":["case","option",2,0,"e"],
                    "t":["tuple",["n","m"]]},"builtin_pool":["e","none"],"declarations":[],
            "selection":sel or ["d",root,1],"program":{"entry":"d","definitions":definitions}}

def own():
    n,m=P("n"),P("m")
    # Explicit independent recipes. No AST walk or dynamic price formula.
    s=starter({"r":["literal","m"]}); a=Desk(s);a.entry(n);a.read("r",m)
    yield "literal-paid",s,a.finish(m,2)
    s=starter({"r":["local","d.p"]},w=2,c=0);a=Desk(s);a.entry(n);a.read("r",n,"d.p")
    yield "local-paid",s,a.finish(n,1)
    s=starter({"r":["tuple",["u","v"]],"u":["local","d.p"],"v":["literal","n"]})
    a=Desk(s);a.entry(n);a.read("u",n,"d.p");a.read("v",n)
    a.event("tuple","r",None,(5,3),[(n,2),(n,3)],F(1),False)
    yield "tuple-two",s,a.finish(F(1),["tuple",[1,1]])
    s=starter({"r":["get","u","v"],"u":["local","d.p"],"v":["literal","n"]},offered="t")
    a=Desk(s);a.entry(P("t"));a.read("u",P("t"),"d.p");a.read("v",n)
    a.event("get","r",None,(3,0),[(P("t"),2),(n,3)],m)
    yield "get-inside",s,a.finish(m,2)
    s=starter({"r":["length","u"],"u":["literal","e"]})
    a=Desk(s);a.entry(n);a.read("u",E);a.event("length","r",None,(2,1),[(E,2)],F(1),False)
    yield "length-zero",s,a.finish(F(1),0)
    s=starter({"r":["prim","add",["u","u"]],"u":["literal","n"]})
    a=Desk(s);a.entry(n);a.read("u",n);a.read("u",n,v=2)
    a.event("add","r",None,(24,2),[(n,2),(n,3)],m,True)
    yield "add-repeat-hit",s,a.finish(m,2)
    s=starter({"r":["prim","sub",["u","v"]],"u":["literal","n"],"v":["literal","m"]})
    a=Desk(s);a.entry(n);a.read("u",n);a.read("v",m)
    # a=1,b=2,m=2,p=bits(10)=4: 1+2+1+16+6=26
    a.event("sub","r",None,(26,1),[(n,2),(m,3)],F(1),False)
    yield "sub-trunc",s,a.finish(F(1),0)
    s=starter({"r":["prim","compare",["u","v"]],"u":["literal","n"],"v":["literal","m"]})
    a=Desk(s);a.entry(n);a.read("u",n);a.read("v",m)
    a.event("compare","r",None,(23,2),[(n,2),(m,3)],F(1),False)
    yield "compare-diff-width",s,a.finish(F(1),["case","order",0,["tuple",[]]])
    s=starter({"r":["prim","add",["u","v"]],"u":["literal","e"],"v":["literal","m"]})
    a=Desk(s);a.entry(n);a.read("u",E);a.read("v",m)
    a.event("add","r",None,(4,0),[(E,2),(m,3)],N)
    yield "wrong-kind",s,a.finish(N,["case","option",0,["tuple",[]]])
    s=starter({"r":["let","u","v"],"u":["literal","m"],"v":["call","f",["w"]],
               "w":["local","d.r"]},extra={"f":{"parameters":["p"],"root":"x","sites":{"x":["local","f.p"]}}},
               sel=["d","v",1])
    a=Desk(s);a.entry(n);a.read("u",m);a.let("r",m,2);a.read("w",m,"d.r")
    a.event("call","v",{"target":"f","binders":["f.p"]},(1,0),[(m,3)])
    a.read("x",m,"f.p",d="f",a=2)
    yield "let-call",s,a.finish(m,2)
    s=starter({"r":["prim","add",["u","v"]],"u":["literal","n"],"v":["literal","n"]},w=26,c=1)
    a=Desk(s);a.entry(n);a.read("u",n);a.read("v",n)
    a.event("add","r",None,(24,None),[(n,2),(n,3)],phase="WorkCheck",interval=[1,2],low=0,high=1)
    yield "add-unknown-work-cut",s,a.finish()
    s=starter({"r":["prim","add",["u","v"]],"u":["literal","n"],"v":["literal","n"]},w=27,c=1)
    a=Desk(s);a.entry(n);a.read("u",n);a.read("v",n)
    a.event("add","r",None,(24,2),[(n,2),(n,3)],phase="ConstructionCheck")
    yield "add-construction-cut",s,a.finish()
    # Include case explicitly to cover an extra E3 price row.
    s=starter({"r":["case","option",1,"u"],"u":["literal","m"]},w=6,c=2)
    a=Desk(s);a.entry(n);a.read("u",m);a.event("case","r",["option",1],(4,2),[(m,2)],F(1),False)
    yield "case-paid",s,a.finish(F(1),["case","option",1,2])
    s=starter({"r":["get","u","v"],"u":["literal","e"],"v":["literal","n"]})
    a=Desk(s);a.entry(n);a.read("u",E);a.read("v",n)
    a.event("get","r",None,(3,0),[(E,2),(n,3)],N)
    yield "get-outside",s,a.finish(N,["case","option",0,["tuple",[]]])
    s=starter({"r":["prim","compare",["u","v"]],"u":["literal","n"],"v":["literal","n"]})
    a=Desk(s);a.entry(n);a.read("u",n);a.read("v",n)
    a.event("compare","r",None,(24,2),[(n,2),(n,3)],F(1),False)
    yield "compare-same",s,a.finish(F(1),["case","order",1,["tuple",[]]])

if __name__=="__main__":
    here=Path(__file__).parent
    result={"frozen":{},"own":{}}
    for p in sorted((here.parent/"inputs/compiler/m2/editions/E3/mixed").glob("*.json")):
        start=json.loads(p.read_bytes()); label=p.stem
        result["frozen"][label]={obs:frozen_recipe(label,start,obs)
                                for obs in ("ordinary","linked-exact")}
    for name,s,rows in own(): result["own"][name]={"start":s,"rows":rows}
    (here/"DESK-RECORDS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")

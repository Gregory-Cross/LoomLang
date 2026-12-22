"""Expand hand-written event schedules, not an evaluator or a Lean test.
Only for examples in Core.lean. No project imports or inputs beyond this packet.
"""
import json
import sys
from pathlib import Path

ZERO=[0,0]
ONE=["pool","one"]
THREE=["pool","three"]
ZED=["canonical-zero"]
EMPTY=["builtin-empty"]
NONE=["builtin-none"]
P11=["pool","pair11"]
P13=["pool","pair13"]
F1=["formed",1]

def ref(d,s): return [d,s]
def obtained(name,ordinal): return {"name":name,"origin":ordinal}
def select(name): return ["select",name]
def bind(*pairs): return ["bind",list(pairs)]
def form(k): return ["form",k]
def nk(n): return ["natural",n]
def tk(*xs): return ["tuple",list(xs)]
def pk(d,s,a,pos=None,done=(),call=None,callee=None):
    return {"ref":ref(d,s),"activation":a,"position":pos,
            "completed":list(done),"callOrigin":call,"calleeAct":callee}

def plus(a,b): return [x+y for x,y in zip(a,b)]
def minus(a,b): return [max(0,x-y) for x,y in zip(a,b)]
def bits(n): return max(1,n.bit_length())

class Ledger:
    def __init__(self,label,grant,offered=ONE):
        self.label=label
        self.grant=list(grant)
        self.k=list(grant)
        self.paid=0
        self.log=[]
        self.sample=None
        self.terminal=None
        self.event("entry", "entry",[1,0], effect=bind(["d.p",offered]),
                   operands=[obtained(offered,None)])
    def event(self,site,kind,request,*,d="d",a=1,v=1,source=None,
              pending=(),operands=(),effect=None,result=None,hit=None,
              pair=False,sized=False,access=(),stop=None,selected=False,assigned=()):
        assert self.terminal is None
        pre=self.k[:]
        w,c=request
        deficits=minus(request,pre)
        fragments=["Quote","PairCheck" if pair else "WorkCheck"]
        holds=[]
        releases=[]
        measured=None
        outcome=None
        if sized:
            assert deficits[0]==0
            fragments+=["WorkHold","Size","ConstructionCheck"]
            holds.append([w,0])
            measured=c
        if stop in ("work","construction"):
            assert deficits[0]>0 if stop=="work" else deficits[0]==0 and deficits[1]>0
            if sized:
                assert stop=="construction"
                fragments+=["Release"]; releases=[[w,0]]
            ord_=None; debit=ZERO
            outcome={"locus":[ref(d,site),v,a],"reason":stop,
                     "prefix":self.paid,"committed":minus(self.grant,self.k),
                     "outstanding":ZERO}
            self.terminal=["cut",outcome]
        else:
            assert deficits==ZERO
            fragments+=["FullHold","Stage","Commit"]
            holds.append(request)
            debit=request
            self.k=minus(self.k,request)
            self.paid+=1
            ord_=self.paid
            if selected:self.sample={"debit":debit,"available":self.k[:]}
            if stop=="host-commit":
                outcome={"locus":[ref(d,site),v,a],"reason":["host","commit","ordinary-stop"],
                         "prefix":self.paid,"committed":minus(self.grant,self.k),"outstanding":ZERO}
                self.terminal=["cut",outcome]
        self.log.append({"event":{"locus":[ref(d,site),v,a],"operation":kind,
            "operands":list(operands),"source":source,"pre":pre,"post":self.k[:],
            "requested":request,"deficits":deficits,"fragments":fragments,
            "holds":holds,"releases":releases,"debit":debit,"cumulative":minus(self.grant,self.k),
            "pending":list(pending),"access":list(access),"assignments":list(assigned),
            "widthEvidence":None,"measuredWidth":measured,"interned":hit,
            "resultName":result,"effect":effect,"ordinal":ord_,"stop":outcome}})
    def read(self,s,name,src,kind="literal",**kw):
        self.event(s,kind,[1,0],source=src,effect=select(name),result=name,**kw)
    def let(self,s,b,name,orig):
        self.log.append({"letExtend":{"ref":ref("d",s),"activation":1,"binder":b,
                                      "obtained":obtained(name,orig),"available":self.k[:]}})
    def result(self,name,origin,value):
        assert self.terminal is None
        self.terminal=["returned",obtained(name,origin)]
        self.ordinary=["result",value]
    def finish(self):
        assert self.terminal
        if self.terminal[0]=="cut":
            r=self.terminal[1]["reason"]
            self.ordinary=["hostStop",r[2]] if isinstance(r,list) else [r+"Stop"]
        assert self.paid==sum("event" in r and r["event"]["ordinal"] is not None for r in self.log)
        debits=[r["event"]["debit"] for r in self.log if "event" in r]
        paid=[sum(x[i] for x in debits) for i in (0,1)]
        assert plus(paid,self.k)==self.grant
        return {"label":self.label,"grant":self.grant,"log":self.log,"end":self.terminal,
                "spent":paid,"remaining":self.k[:],"projection":{"ordinary":self.ordinary,
                "linked":self.sample or {"debit":ZERO,"available":self.k[:]},
                "publicActions":[],"laterReadable":[]}}

def ledger():
    cases=[]
    x=Ledger("E1",(1,0))
    x.event("x","local",[1,0],source="d.p",stop="work",selected=True)
    cases.append(x.finish())

    x=Ledger("E2",(2,0))
    x.read("j",THREE,"three",selected=True)
    x.result(THREE,2,nk(3))
    cases.append(x.finish())

    x=Ledger("E3",(5,0))
    p0=pk("d","l",1,"initializer")
    x.read("i",ONE,"d.p","local",pending=[p0])
    x.let("l","d.l",ONE,2)
    pb=pk("d","l",1,"body",[obtained(ONE,2)])
    x.read("a",ONE,"d.l","local",pending=[pb,pk("d","c",1,["arg",0])])
    x.event("c","call",[1,0],source="f",pending=[pb],operands=[obtained(ONE,3)],
            effect=bind(["f.q",ONE]),assigned=[3],selected=True)
    x.read("r",ONE,"f.q","local",d="f",a=2,pending=[pb,pk("d","c",1,call=4,callee=2)])
    x.result(ONE,4,nk(1))
    cases.append(x.finish())

    x=Ledger("E4",(8,3),P11)
    x.read("a",ONE,"one",pending=[pk("d","t",1,["arg",0])])
    x.read("b",ONE,"one",pending=[pk("d","t",1,["arg",1],[obtained(ONE,2)])])
    x.event("t","tuple",[5,3],operands=[obtained(ONE,2),obtained(ONE,3)],
            effect=form(tk(ONE,ONE)),result=P11,hit=True,pair=True,selected=True)
    x.result(P11,4,["tuple",[nk(1),nk(1)]])
    cases.append(x.finish())

    x=Ledger("E5",(6,0),P13)
    x.read("a",P13,"d.p","local",pending=[pk("d","g",1,["arg",0])])
    x.read("i",ZED,"zero",pending=[pk("d","g",1,["arg",1],[obtained(P13,2)])])
    x.event("g","get",[3,0],operands=[obtained(P13,2),obtained(ZED,3)],
            effect=select(ONE),result=ONE,access=["headers","index-check","slot"],selected=True)
    x.result(ONE,4,nk(1))
    cases.append(x.finish())

    x=Ledger("E6",(5,0),P13)
    x.read("a",P13,"d.p","local",pending=[pk("d","l",1,["arg",0])])
    x.event("l","length",[3,2],operands=[obtained(P13,2)],pair=True,stop="construction",selected=True)
    cases.append(x.finish())

    for label,kind,w,c,n in [("E7","add",24,2,2),("E8","sub",23,1,0)]:
        x=Ledger(label,(3+w,c))
        x.read("a",ONE,"one",pending=[pk("d","z",1,["arg",0])])
        x.read("a",ONE,"one",v=2,pending=[pk("d","z",1,["arg",1],[obtained(ONE,2)])])
        x.event("z",kind,[w,c],sized=True,operands=[obtained(ONE,2),obtained(ONE,3)],
                access=["ordered operand headers","ordered read-only size","ordered emission"],
                result=F1,hit=False,effect=form(nk(n)),selected=True)
        x.result(F1,4,nk(n))
        cases.append(x.finish())

    x=Ledger("E9",(6,0),P13)
    x.read("a",P13,"d.p","local",pending=[pk("d","w",1,["arg",0])])
    x.read("b",ONE,"one",pending=[pk("d","w",1,["arg",1],[obtained(P13,2)])])
    x.event("w","add.wrong-kind",[3,0],operands=[obtained(P13,2),obtained(ONE,3)],
            effect=select(NONE),result=NONE,selected=True)
    x.result(NONE,4,["choice","option",0,["tuple",[]]])
    cases.append(x.finish())

    x=Ledger("E10",(2,1))
    x.event("t","tuple",[1,1],pair=True,effect=form(tk()),result=EMPTY,hit=True,
            selected=True,stop="host-commit")
    cases.append(x.finish())
    return cases

def main():
    cases=ledger()
    assert len(cases)==10
    # Direct numerical controls of the stipulated tariffs, independently of
    # the manually supplied event fees above.
    a=b=bits(1); m=max(a,b); p=bits(2*(a+b+2))
    assert a+b+3*(m+1)+4*p==24 and bits(1+1)==2
    assert a+b+a+4*p+2*(m+1)==23 and bits(max(1-1,0))==1
    assert 1+1+2+1==5 and bits(2)+1==3
    assert [r["spent"] for r in cases]==[[1,0],[2,0],[5,0],[8,3],[6,0],[2,0],[27,2],[26,1],[6,0],[2,1]]
    assert cases[2]["end"][1]["origin"]==4
    assert cases[4]["log"][-1]["event"]["access"]==["headers","index-check","slot"]
    assert cases[0]["projection"]["linked"]=={"debit":[0,0],"available":[0,0]}
    assert cases[5]["remaining"]==[3,0]
    assert cases[9]["end"][1]["prefix"]==2
    dest=Path(sys.argv[1] if len(sys.argv)>1 else "PREDICTED-RECORDS.json")
    dest.write_text(json.dumps(cases,ensure_ascii=False,indent=2)+"\n")
    print("DESK only. Ten hand schedules:",sum(len(r["log"]) for r in cases),"logical lines.")
    print("Ten conservation checks and nine independent assertions passed.")
    print("NOT RUN Lean. No executable evaluator outcome inferred.")
if __name__=="__main__":
    main()

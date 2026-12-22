"""Finite, hand-designed separator family from the named B14 rule pages."""
from copy import deepcopy
import json
from pathlib import Path
import sys

def L(x): return ["local",x]
def V(x): return ["literal",x]
def K(d,*s): return ["call",d,list(s)]
def B(init,body): return ["let",init,body]
def T(*s): return ["tuple",list(s)]
def F(ch,j,s): return ["case",ch,j,s]
def x(n="x"): return ["var",n]
def q(c="q",n=0,p=None): return ["con",c,n,[] if p is None else [p]]
def C(ch,count,tag,body): return ["case",ch,count,tag,body]

def plain(sites,root="n0"):
    return {"parameters":["p"],"root":root,"sites":sites}
def ruled(par,heads,bodies):
    return {"parameters":par,"rules":[{"patterns":h,"body":f"r{i}"} for i,h in enumerate(heads)],
            "sites":{f"r{i}":body for i,body in enumerate(bodies)}}
def doc(id, pool, offered, d0, other=None, *, W=4,Cc=0, select=("d0","n0",1), ch=(), grant=None):
    return {"batch":"B14-PROPOSED","start":id,"context":{"admission":"A0","admission_map":"A-proposed","build":"paper",
          "descriptors":{"canonical":"paper","hash":"source-basis","profile":"b4-pair"},"export":"b","program":id,
          "schedule":"no-external-interruption","scope":"serial-root"},"admission_mode":"program-choice-roots",
          "rule_mode":"guard-free-first-match","pool":pool,"admissions":{"h0":offered},"offered":["h0"],
          "grant":{"W":W,"C":Cc} if grant is None else grant,"declarations":list(ch),
          "program":{"entry":"d0","definitions":{"d0":d0,**(other or {})}},"selection":list(select)}
def call1(f="f"):
    return plain({"n0":K(f,"n1"),"n1":L("d0.p")})
def call2(b="b",f="f"):
    return plain({"n0":K(f,"n1","n2"),"n1":L("d0.p"),"n2":V(b)})
def simple(body=None):
    return ruled(["p"],[[x()]],[L("f.r0.x") if body is None else body])

def family():
    pack={}
    def add(k,d,aim,rule,order="stable"):
        assert k==d["start"] and k not in pack
        pack[k]={"document":d,"aim":aim,"source":rule,"category":order}
    # Wanted value first, independent exact position witness per written read.
    d=doc("Q01",{"a":0},"a",plain({"n0":K("f","n1","n2"),"n1":L("d0.p"),"n2":L("d0.p")}),
          {"f":ruled(["p","r"],[[x("x"),x("y")]],[L("f.r0.y")])},W=5)
    add("Q01",d,"same held reference, distinct argument Commits and stage slots","CALL:25–33; MATCH:13,36")
    # Old r0.x gets first natural 0; new r1.x gets the second natural 1.
    f=ruled(["p","r"],[[x("x"),q()], [x("y"),x("x")]],[L("f.r0.x"),L("f.r1.x")])
    add("Q02",doc("Q02",{"a":0,"b":1},"a",call2(),{"f":f},W=5,ch=[["q",1]]),
        "late failed head cannot leak display-name x","MATCH:11,13,36")
    # A fixed two-rule subtype does not let an unconditional or shared-prefix arm win early.
    f=ruled(["p","r"],[[q("q",0,x("x")),q("r",0,x("y"))],[q("q",0,x("x")),q("r",1,x("y"))]],[V("zero"),V("one")])
    pool={"zero":0,"one":1,"a":C("q",1,0,"zero"),"b0":C("r",2,0,"zero"),"b1":C("r",2,1,"zero")}
    for i in range(2):
        k=f"Q0{3+i}"
        add(k,doc(k,pool,"a",call2("b"+str(i)),{"f":f},W=5,ch=[["q",1],["r",2]]),
            "same first test, disjoint later alternatives; preserve private written inspection","MATCH:3,11–13,36")
    # Governed empty-payload case has no pattern variable.
    f=ruled(["p"],[[q()]], [V("a")])
    add("Q05",doc("Q05",{"a":0,"v":C("q",1,0,"a")},"v",call1(),{"f":f},W=4,ch=[["q",1]]),
        "tag matches but the empty-payload precondition fails","MATCH:11; PROGRAM-INPUT:46,147")
    add("Q06",doc("Q06",{"a":0,"t":["tuple",[]],"v":C("q",1,0,"t")},"v",call1(),{"f":f},W=4,ch=[["q",1]]),
        "paired true nullary-constructor control","MATCH:11; PROGRAM-INPUT:46")
    # Correct logical fresh activations despite possible physical self-tail reuse.
    p={"a":0,"b":C("q",2,0,"a"),"c":C("q",2,1,"b"),"e":C("q",2,1,"c")}
    f=ruled(["p"],[[q("q",0,x())],[q("q",1,x())]],[L("f.r0.x"),K("f","a")])
    f["sites"]["a"]=L("f.r1.x")
    add("Q07",doc("Q07",p,"e",call1(),{"f":f},W=8,select=("f","r1",2),ch=[["q",2]]),
        "direct self-tail call in written rule 2, twice; buy visit 2","MATCH:19,34; CALL:13,25–29; LINKED-EXACT:5")
    add("Q08",doc("Q08",p,"e",call1(),{"f":f},W=6,select=("f","r1",2),ch=[["q",2]]),
        "a second recursive call gets arguments but its quote refuses; no match or activation","MATCH:17–19,36")
    add("Q09",doc("Q09",{"a":0},"a",call1(),{"f":simple()},W=4,select=("d0","n0",1)),
        "buy committed call before callee read, not final available","LINKED-EXACT:5")
    f=ruled(["p"],[[q()]], [V("a")])
    add("Q10",doc("Q10",{"a":0},"a",call1(),{"f":f},W=3,select=("d0","n1",1),ch=[["q",1]]),
        "preserve earlier selected read through paid unmatched failure","LINKED-EXACT:5; UNMATCHED:7–13")
    f=ruled(["p"],[[q()]], [L("d0.p")])
    # Body of a rule cannot see d0.p; use admissible explicit literal.
    f["sites"]["r0"]=V("a")
    add("Q11",doc("Q11",{"a":0},"a",call1(),{"f":f},W=2,select=("d0","n0",1),ch=[["q",1]]),
        "unaffordable ready call cannot test heads or manufacture a failure","MATCH:17,32,36")
    # Earlier selected lexical read, and local evidence 1 is different from initializer.
    d=doc("Q12",{"a":0,"b":1},"a",plain({"n0":K("f","a"),"a":B("v","read"),"v":V("b"),"read":L("d0.a")}),
          {"f":simple()},W=5)
    add("Q12",d,"try a returned let as argument: body read Commit is its witness","CALL:25–29; LET:5–15")
    f=simple();g=ruled(["p"],[[x()]],[L("g.r0.x")])
    d=doc("Q13",{"a":0},"a",plain({"n0":K("f","a"),"a":K("g","read"),"read":L("d0.p")}),
          {"f":f,"g":g},W=6,select=("d0","a",1))
    add("Q13",d,"ruled call inside ruled-call argument and sample survives enclosing use","CALL:25–29; MATCH:17; LINKED-EXACT:5")
    d=doc("Q14",{"a":0},"a",call1(),{"f":plain({"n0":L("f.p")})},W=4)
    add("Q14",d,"control for plain versus ruled callee and installed entry only at top","PROGRAM-INPUT:30,58,82; CALL:13")
    # Compounds here deliberately have known contributions at their formation positions:
    # no rule-body value or ordinary case is used as a B4 formation operand.
    add("Q15",doc("Q15",{"a":2},"a",plain({"n0":F("q",0,"n1"),"n1":L("d0.p")}),{},
          W=6,Cc=2,ch=[["q",1]]),"formed case header/held slot and full paired quote","CASE:11,25,27; PROGRAM-INPUT:80–82")
    add("Q16",doc("Q16",{"a":2},"a",plain({"n0":T("n1"),"n1":L("d0.p")}),{},W=6,Cc=2),
          "formed tuple header/position and full paired quote","TUPLE:11,21; PROGRAM-INPUT:79–82")
    add("Q17",doc("Q17",{"a":2,"b":5},"a",plain({"n0":T("n1","n2"),"n1":L("d0.p"),"n2":V("b")}),W=11,Cc=3),
          "two stable distinct-slot fields; ordinary catches stored-order swap at same debit","TUPLE:11,51")
    add("Q18",doc("Q18",{"a":0},"a",plain({"n0":T()}),W=2,Cc=1),
          "formed empty tuple hits built-in but pays full (1,1)","TUPLE:11,21; PROGRAM-INPUT:131")
    add("Q19",doc("Q19",{"a":2},"a",plain({"n0":T("n1"),"n1":L("d0.p")}),W=5,Cc=1),
          "both axes short at fixed known quote; work primary and no hold","TUPLE:11,47; PROGRAM-INPUT:82")
    add("Q20",doc("Q20",{"a":2},"a",plain({"n0":T("n1"),"n1":L("d0.p")}),W=6,Cc=1),
          "only construction short, settled prefix not lost","TUPLE:11,47; PROGRAM-INPUT:82")
    # Formation price inside a call argument is valid; the tuple already formed
    # and committed before match inspection and its ref legitimately binds.
    add("Q21",doc("Q21",{"a":0},"a",plain({"n0":K("f","shape"),"shape":F("q",0,"n1"),"n1":L("d0.p")}),
          {"f":ruled(["p"],[[q("q",0,x())]],[L("f.r0.x")])},W=7,Cc=2,ch=[["q",1]]),
          "known priced case creation then unpriced match, choice inside argument distinct from analysis","MATCH:11,17; CASE:25; CALL:25–29")
    act=doc("Q22",{"a":0},"a",plain({"n0":L("d0.p")}),W=2,select=("d0","wrong",1))
    add("Q22",act,"unknown linked selected site refuses configuration; ordinary still runs","PROGRAM-INPUT:57")
    act=doc("Q23",{"a":0},"a",plain({"n0":L("d0.p")}),W=2,select=("d0","n0",0))
    add("Q23",act,"zero selected visit refuses only linked-exact","PROGRAM-INPUT:57; LINKED-EXACT:3")
    act=doc("Q24",{"a":0},"a",plain({"n0":B("n1","n2"),"n1":L("d0.p"),"n2":L("d0.n0")}),W=3,select=("d0","n0",1))
    add("Q24",act,"structural let is not an event purchase; ordinary still runs","PROGRAM-INPUT:58; LINKED-EXACT:3")
    def local(id, **kw):
        return doc(id,{"a":0},"a",plain({"n0":L("d0.p")}),W=2,**kw)
    a=local("Q25");a["context"]["descriptors"]["profile"]="unsupported"
    add("Q25",a,"unknown paired profile","PROGRAM-INPUT:57")
    a=local("Q26",grant={"C":0})
    add("Q26",a,"missing W is not present zero","PROGRAM-INPUT:57; CHOICE:38")
    a=local("Q27",ch=[["q",1],["q",2]])
    add("Q27",a,"ambiguous declaration even if never selected","PROGRAM-INPUT:59; CHOICE:9–11,25")
    a=local("Q28",ch=[["option",2]])
    add("Q28",a,"collision with declared built-in","PROGRAM-INPUT:59; CHOICE:25–26")
    a=doc("Q29",{"a":0,"v":C("q",2,0,"a")},"v",plain({"n0":L("d0.p")}),W=2,ch=[["q",1]])
    add("Q29",a,"same-name different-count descriptor must be refused at admission","PROGRAM-INPUT:59; CHOICE:42–46")
    a=doc("Q30",{"a":0,"v":C("q",1,1,"a")},"v",plain({"n0":L("d0.p")}),W=2,ch=[["q",1]])
    add("Q30",a,"input ordinal below its own count, distinct from name/count","PROGRAM-INPUT:59; CHOICE:12,19")
    a=doc("Q31",{"a":0,"v":C("q",2,0,"a"),"r":C("r",1,0,"v")},"r",plain({"n0":L("d0.p")}),W=2,ch=[["q",1],["r",1]])
    add("Q31",a,"rooted descriptor checked even at nested depth","PROGRAM-INPUT:59,65; CHOICE:19,34")
    a=doc("Q32",{"a":0,"bad":C("q",2,0,"a")},"a",plain({"n0":L("d0.p")}),W=2,ch=[["q",1]])
    add("Q32",a,"unrooted bad entry has no admission effect","CHOICE:34; PROGRAM-INPUT:25,59")
    a=doc("Q33",{"a":0,"b":1},"a",call2(),{"f":ruled(["p","r"],[[x(),q("q",0,x())]],[L("f.r0.x")])},W=5,ch=[["q",1]])
    add("Q33",a,"linearity scans nested variables across the entire parameter vector","MATCH:11,44")
    a=doc("Q34",{"a":0},"a",call1(),{"f":ruled(["p"],[[x()],[q("q",0,q("absent",0,x()))]],[L("f.r0.x"),L("f.r1.x")])},W=4,ch=[["q",1]])
    add("Q34",a,"undeclared nested test in a never-selected head still refuses","MATCH:44; PROGRAM-INPUT:60,65,67")
    a=doc("Q35",{"a":0},"a",call1(),{"f":ruled(["p"],[[x()],[q("q",1, x())]],[L("f.r0.x"),L("f.r1.x")])},W=4,ch=[["q",1]])
    add("Q35",a,"first total head does not legalize later out-of-range pattern","MATCH:44; PROGRAM-INPUT:60,65,67")
    a=local("Q36")
    a["program"]["definitions"]["unused"]=plain({"n0":F("absent",0,"v"),"v":L("unused.p")})
    add("Q36",a,"undeclared written constructor is a ground in an unreached definition","MATCH:50; CASE:11; PROGRAM-INPUT:65")
    a=local("Q37",ch=[["q",1]])
    a["program"]["definitions"]["unused"]=plain({"n0":F("q",1,"v"),"v":L("unused.p")})
    add("Q37",a,"out-of-range written constructor in an unreached definition","MATCH:50; CASE:11; PROGRAM-INPUT:65")
    a=doc("Q38",{"a":0},"a",call1(),{"f":ruled(["p"],[],[])},grant={"W":1})
    add("Q38",a,"two independent grounds: empty rules plus absent C, no ordered report","PROGRAM-INPUT:55–65; MATCH:42")
    a=doc("Q39",{"a":0},"a",plain({"n0":L("d0.p"),"orphan":L("d0.p")}),W=2)
    add("Q39",a,"valid local syntax but exactly zero rooted paths","PROGRAM-INPUT:53")
    f=ruled(["p"],[[["con","q",0,[x(),x("y")]]]],[L("f.r0.x")])
    a=doc("Q40",{"a":0,"v":C("q",1,0,"a")},"v",call1(),{"f":f},W=4,ch=[["q",1]])
    add("Q40",a,"two subpatterns under one held-payload constructor are document error","PROGRAM-INPUT:46–47,65")
    a=doc("Q41",{"a":0},"a",plain({"n0":K("f")}),{"f":ruled([], [[]],[V("a")])},W=3)
    add("Q41",a,"nullary call is outside positive arity; document error before quote","PROGRAM-INPUT:65,135; CALL:17")
    # The first occurrence over a case mismatches choice and ordinal; do not read its slot.
    a=doc("Q42",{"a":0,"v":C("r",2,1,"a")},"v",call1(),{"f":ruled(["p"],[[q("q",0,x())]],[L("f.r0.x")])},W=3,ch=[["q",1],["r",2]])
    add("Q42",a,"header mismatch must not read payload; no order asserted between tag inequality components","MATCH:11; PROGRAM-INPUT:135")
    a=doc("Q43",{"a":0,"t":["tuple",[]]},"t",call1(),{"f":ruled(["p"],[[q()]],[V("a")])},W=4,ch=[["q",1]])
    add("Q43",a,"a tuple is not a case, no slot should be read","MATCH:11")
    # Pooled nonempty tuple as actual held payload of constructor, returned whole.
    a=doc("Q44",{"a":0,"t":["tuple",["a"]],"v":C("q",1,0,"t")},"v",call1(),{"f":ruled(["p"],[[q("q",0,x())]],[L("f.r0.x")])},W=4,ch=[["q",1]])
    add("Q44",a,"whole nonempty tuple held inside case, carried through pattern binder","MATCH:11,13")
    # Nonempty pending field vector when a case-only call fails; no enclosing quote,
    # but the evaluator may not qualify B4 formation with an unproved ruled value.
    a=doc("Q45",{"a":0},"a",plain({"n0":T("ok","bad"),"ok":L("d0.p"),"bad":K("f","v"),"v":V("a")}),
          {"f":ruled(["p"],[[q()]],[V("a")])},W=9,Cc=3,ch=[["q",1]])
    add("Q45",a,"text boundary, rule body form in live B4 formation operand unestablished even when the particular call fails","PROGRAM-INPUT:65; UNMATCHED:17–19",order="boundary")
    # Exact first selector and tail selector produce same rank of applicability only if
    # the counter erroneously resets; this non-tail nesting is an independent origin.
    a=doc("Q46",{"a":0},"a",plain({"n0":K("f","a"),"a":L("d0.p")}),
          {"f":ruled(["p"],[[x()],[x()]],[L("f.r0.x"),V("a")])},W=4)
    add("Q46",a,"successful first head suppresses inspecting later overlapping head","MATCH:3,13,36; MATCH:54")
    a=doc("Q47",{"a":0,"bad":C("q",1,1,"a"),"outer":C("r",1,0,"bad")},"outer",
          plain({"n0":L("d0.p")}),W=2,ch=[["q",1],["r",1]])
    add("Q47",a,"independently exercise ordinal checking one level below an admitted root","PROGRAM-INPUT:59; CHOICE:12,19")
    return pack

def main():
    pack=family()
    p=Path(sys.argv[1]) if len(sys.argv)>1 else Path("proposed")
    p.mkdir(parents=True,exist_ok=True)
    out=[]
    for k,episode in pack.items():
        d=episode["document"]
        (p/(k+".json")).write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n")
        out.append({"id":k,**{f:v for f,v in episode.items() if f!="document"}})
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()

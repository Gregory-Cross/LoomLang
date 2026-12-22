"""Independently hand-calculated small source anchors and coverage comparators."""
from collections import Counter
from copy import deepcopy
import random
from generator import A,B,B8,Build,I,L,V,P,T,K,F,Op,Ax,Av,Ltr,Var,Con,make,SHAPES,PLANTS,planted
from model import Caps, evaluate, HEAVY


def htests():
    checks = []
    def add(name, d, expected, observer="linked-exact"):
        measured = evaluate(d,observer)
        for k,v in expected.items():
            actual = measured
            for f in k:
                actual = actual[f]
            assert actual == v, (name,k,v,actual)
        checks.append({"check":name,"matched":[[list(k),v] for k,v in expected.items()]})
        return measured

    d=Build(A,1,0).finish(Op("add",I,L(0)))
    d["grant"]={"W":26,"C":1}
    d["selection"]=["d","n0",1]
    add("E3 0+0 needs 24 W; underfunded work keeps construction uncertainty",d, {
        ("paid",):[3,0],("events",3,"requested_work"):24,("events",3,"deficits"):[1,None],
        ("events",3,"construction_deficit_image"):[0,1],("events",3,"fragments"):["Quote","WorkCheck"],
        ("projection","selected_debit"):[0,0],("projection","available"):[23,1]})
    d["grant"]={"W":27,"C":0}
    add("E3 0+0 funded sizing then C refusal releases work and never debits",d,{
        ("paid",):[3,0],("events",3,"requested"):[24,1],("events",3,"released"):[24,0],
        ("projection","stop","axis"):"construction",("projection","available"):[24,0]})
    d["grant"]={"W":27,"C":1}
    add("E3 0+0 exact grant funds atomic result",d,{
        ("paid",):[27,1],("projection","selected_debit"):[24,1],
        ("projection","available"):[0,0],("projection","result"):0})
    d=Build(A,2,2).finish(Op("compare",L(2),None))
    d["selection"]=["d","n1",2]
    d["grant"]={"W":31,"C":2}
    add("E3 repeated written literal: two distinct visits and earlier sample retained",d,{
        ("paid",):[31,2],("events",1,"site"):["d","n1",1],("events",2,"site"):["d","n1",2],
        ("projection","selected_debit"):[1,0],("projection","available"):[28,2],
        ("projection","result"):["case","order",3,1,["tuple",[]]]})
    d=Build(A,3,4).finish(K("A",0,K("B",0,I)))
    add("E3 nested-case contribution is one for the outer payload",d,{
        ("events",2,"requested"):[5,2],("events",3,"requested"):[3,2],("paid",):[10,4]})
    g=Build(A,4,3)
    g.definition("f",("p",),V("p"))
    g.definition("g",("p",),V("p"))
    d=g.finish(F("g",F("f",I)))
    add("E3 nested call producer is caller Commit, not body read",d,{
        ("paid",):[6,0],("projection","result"):3,("events",2,"argument_origins"):[2],
        ("events",4,"argument_origins"):[3]})
    g=Build(B,5,5)
    g.definition("f",("p",),V("p"))
    d=g.finish(F("f",Ax(K("B",0,I),"A",[Av(0,lambda s,i:V(s+".b"+str(i)))],L(8))))
    r=add("E3 bare none passed to a call uses subject payment with separate structural origin",d,{
        ("paid",):[9,2],("events",3,"argument_origins"):[3],
        ("events",3,"structural_value_origins",0,"kind"):"analysis-none",
        ("projection","result"):["case","option",2,0,["tuple",[]]]})
    assert not r["analysis_subject_cuts"]
    g=Build(B,6,5)
    g.definition("f",("p",),rules=[([Con("A",0)],L(6))])
    d=g.finish(F("f",I))
    d["grant"]={"W":3,"C":0}
    add("E3 unmatched is failure after paid U2 call, not none or fuel",d,{
        ("paid",):[3,0],("projection","failure","payload","arguments"):[5],("projection","failure","held"):[]})
    d["grant"]["W"]=2
    add("E3 unaffordable call's matcher is unreached",d,{
        ("paid",):[2,0],("projection","stop","axis"):"work",("structure",2,0):"match.unreached"})
    d=Build(A,7,5).finish(("get",T(I),L(0)))
    d["grant"]={"W":11,"C":2}
    d["selection"]=["d","n0",1]
    for after in ("before-quote","hold","commit"):
        x=deepcopy(d)
        x["context"]["schedule"]={"selection":["d","n0",1],"after":after,"cause":"check-marker"}
        event=evaluate(x,"linked-exact")["events"][-1]
        assert ("subrow" in event) == (after=="commit")
        actual=add("get "+after+" distinguishes reservation from debit and slot read",x,{
            ("projection","stop","cause"):"check-marker",
            ("events",4,"outstanding_at_stop"):[3,0] if after=="hold" else [0,0],
            ("paid",):[11,2] if after=="commit" else [8,2],
            ("projection","selected_debit"):[3,0] if after=="commit" else [0,0]})
    d["grant"]["W"]=10
    e=add("underfunded get prices common row but does not decide inside",d,
          {("projection","stop","axis"):"work",("events",4,"row"):"get.tuple-natural"})
    assert "subrow" not in e["events"][-1]
    for i,x,y,w,c,z in ((8,5,0,11,3,[0,5]),(9,1,3,53,5,[0,1]),(10,5,1,110,7,[5,0])):
        d=Build(B8,i,x).finish(Op("divmod",I,L(y)))
        add(f"B8 disjoint divmod {x},{y}",d,{("paid",):[w,c],("projection","result"):["tuple",z]})
    g=Build(A,11,4)
    d=g.finish(T(I,K("A",0,I),L(7)))
    d["grant"]={"W":3,"C":2}
    add("earlier tuple operand stays in pending control frame when later child cuts",d,{
        ("paid",):[3,0],("pending_positions",0,"position"):2,
        ("pending_positions",0,"obtained",0,"saved_contribution"):3,
        ("pending_positions",0,"obtained",0,"position"):1})
    for i,wrap in enumerate((lambda x:x,lambda x:Ltr(L(0),lambda s:x)),12):
        g=Build(B,i,5)
        subject=Ax(I,"A",[Av(0,lambda s,j:I)],L(8))
        d=g.finish(Op("sub",wrap(subject),L(0)))
        d["grant"]={"W":0,"C":0}
        add("B14 live operand direct/through let before zero-work entry",d,
            {("status",):"tool-model",("cause",):"live-operand-analysis",("projection",):None})
    g=Build(B,14,5)
    g.definition("f",("p",),Ax(V("p"),"A",[Av(0,lambda s,j:V("p"))],L(8)))
    d=g.finish(("length",F("f",I)))
    add("B14 does not look through a call at a primitive operand",d,{
        ("status",):"classified",("projection","result"):["case","option",2,0,["tuple",[]]]})
    d=Build(A,15,4).finish(I)
    d["grant"]={"C":0}
    d["selection"][2]=0
    add("two independent grounds are not first-check priority",d,{
        ("status",):"tool-model",("ground_count",):2,("paid",):[0,0],("projection",):None})
    add("ordinary ignores syntactically present zero visit",d,{
        ("status",):"pre-entry",("report","cause"):"missing-required-grant"},"ordinary")
    return checks


def grant_matrix():
    """Frozen secondary one-short proof controls, separate from AP/detection pools."""
    seen = {}
    for i,shape in enumerate(SHAPES,1):
        # Sample a short fixed grid of seeds rather than dependence on primary order.
        for trial in range(4):
            d=make(shape,random.Random(18720261300+i*10+trial),i)
            full=evaluate(d,"linked-exact")
            for event in full.get("events",[]):
                if event["phase"]!="Commit":
                    continue
                rw,rc=event["requested"]
                u,v=event["available_before"]
                # For a known, committed row the target uses one less than its invoice.
                choices=[("work",{"W":4096-u+rw-1,"C":1024})]
                if rc:
                    choices.append(("construction",{"W":4096,"C":1024-v+rc-1}))
                    choices.append(("both",{"W":4096-u+rw-1,"C":1024-v+rc-1}))
                for mode,k in choices:
                    key=(event.get("subrow",event["row"]),mode)
                    if key in seen:
                        continue
                    x=deepcopy(d)
                    x["grant"]=k
                    x["selection"]=list(event["site"])
                    cut=evaluate(x,"linked-exact")
                    assert cut["outcome"]["kind"]=="stop" and cut["outcome"]["site"]==event["site"],(key,cut)
                    assert cut["outcome"]["axis"]==("construction" if mode=="construction" else "work")
                    assert cut["projection"]["selected_debit"]==[0,0]
                    paid=cut["paid"]
                    assert (paid[0],paid[1])==(4096-u,1024-v)
                    seen[key]={"row":key[0],"axis_setting":mode,"shape":shape,"parent_funded_site":event["site"],
                               "cut_event":cut["events"][-1],"paid":paid,"grant":k,
                               "baseline_event":event}
    return list(seen.values())


def extra_admission():
    # Positive-control recipe fixed by the inventory, independent of the census.
    cause_counts = Counter()
    checks = []
    for i,label in enumerate(PLANTS,201):
        _,d,reason,only=planted(label,random.Random(18720261399+i),i)
        a=evaluate(d,"linked-exact")
        assert a["status"]=="pre-entry" and a["report"]["cause"]==reason
        cause_counts[reason]+=1
        if only:
            assert evaluate(d,"ordinary")["status"]=="classified"
        checks.append({"plant":label,"actual":reason,"linked_only":only})
    return {"checks":checks,"cause_counts":dict(cause_counts)}


def msign(doc,mutant):
    a=evaluate(doc,"linked-exact")
    b=evaluate(doc,"linked-exact",mutant=mutant)
    return a,b


def observation(a):
    return (a.get("paid"),a.get("projection"))


def measure(d):
    return sum(len(f["sites"]) for f in d["program"]["definitions"].values())


def shrink():
    rows=[]
    # 05: take a work frontier where operand one can commit but operand two
    # still stops. Both stop for work; linked shows which literal actually paid.
    def order(extra, nested):
        g=Build(A,30,4)
        g.definition("f",("p","q"),V("p"))
        if extra:
            g.definition("unused",("p",),T(L(9),L(11)))
        x=g.finish(F("f",L(3),K("A",0,K("B",0,I) if nested else I)))
        x["grant"]={"W":2,"C":7}
        x["selection"]=["d","n1",1]
        return x
    # 09: preserve result content, the normal + changed paid pairs and the
    # quote-level discrepancy. Remove dead definitions only.
    def contribution(extra):
        g=Build(A,31,4)
        if extra:
            g.definition("unused",("p",),T(L(9),L(11),L(12)))
        x=g.finish(K("A",0,K("B",0,I)))
        x["selection"]=["d","n0",1]
        return x
    # 20: keep a real wrong-choice case subject and nonempty branch map; an
    # additional never-taken arm cannot affect the abstract access decision.
    def observe(extra, two):
        g=Build(B,32,4)
        root=g.choice("B",2,0,g.input)
        if extra:
            g.definition("unused",("p",),T(L(8),L(13)))
        arms=[Av(0,lambda s,i:I)]
        if two:
            arms.append(Av(1,lambda s,i:L(9)))
        return g.finish(Ax(P(root),"A",arms,L(7)))

    examples=[
        (5,[order(True,True),order(False,True),order(False,False)],
            "first left literal paid in model; a right case price now stops the reversed arm"),
        (9,[contribution(True),contribution(False)],
            "outer case contributes one for an already obtained ordinary case, not its contents"),
        (20,[observe(True,True),observe(False,True),observe(False,False)],
            "outside subject is a declared case of a different choice; no abstract payload read is lawful"),
    ]
    for mut, seq, premise in examples:
        before=msign(seq[0],mut)
        prev=measure(seq[0])+1
        stages=[]
        for d in seq:
            a,b=msign(d,mut)
            assert [observation(z) for z in (a,b)]==[observation(z) for z in before]
            if mut==5:
                assert a["events"][-1]["row"]=="local.read" and b["events"][-1]["row"]=="case.form"
            if mut==9:
                assert a["events"][-1]["requested"]==[3,2] and b["events"][-1]["requested"]==[7,2]
            if mut==20:
                assert [x[1][1] for x in a["structure"] if x[0]=="analysis.outside"] == [["tag"]]
                assert [x[1][1] for x in b["structure"] if x[0]=="analysis.outside"] == [["payload","tag"]]
            assert measure(d)<prev
            prev=measure(d)
            stages.append({"written_sites":prev,"document":d})
        rows.append({"mutant":mut,"premise":premise,"stages":stages,
                     "final_reference":a,"final_variant":b})
    return rows

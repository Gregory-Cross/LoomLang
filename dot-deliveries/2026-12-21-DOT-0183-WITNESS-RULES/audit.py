"""Separate arithmetic and shape assertions; no import of either evaluator."""
import json
from pathlib import Path
from collections import Counter

D=Path(".")
def load(p): return json.loads((D/p).read_text())
def P(c,q,w): return {"case":[c,q,w]}
def T(*a): return {"tuple":list(a)}
def main():
    fixed=load("B14-PREDICTIONS.json")
    first=load("B14-PREDICTIONS-V1.json")
    starts=load("../inputs/reference/ocaml/b14-program-starts.json")
    assert len(starts)==43 and starts[0]["start"]=="G08"
    assert len({s["context"]["program"] for s in starts})==17
    assert all(s["selection"]==["d0","n0",1] for s in starts)
    assert [s["start"] for s in starts]==[s["id"] for s in fixed]==[s["id"] for s in first]
    assert Counter(s["context"]["program"] for s in starts)["P11"]==3
    for s in starts:
        if s["context"]["program"]=="P11":
            assert [(i,r["body"]) for i,r in enumerate(s["program"]["definitions"]["d1"]["rules"])]==[(0,"n0"),(1,"n2")]
            assert s["program"]["definitions"]["d1"]["sites"]["n0"]==["call","d1",["n1"]]
    assert not any(x[0] in ("case","tuple","case_of") for s in starts for d in s["program"]["definitions"].values() for x in d["sites"].values())
    for a,b in zip(first,fixed):
        for o in ("ordinary","linked-exact"):
            x=a[o]; y=b[o]
            assert {k:v for k,v in x.items() if k!="private"}=={k:v for k,v in y.items() if k not in ("private","possible_effects","recovered_pending")}
            if x["disposition"]=="entered":
                assert [v for v in x["private"] if v.get("kind")!="pending-failure-position"]==y["private"]
                assert {k for k in y if k=="recovered_pending"}=={"recovered_pending"}
    assert sum(s["ordinary"].get("paid_steps",0) for s in fixed)==167
    expected=load("evidence-r2/PROPOSED-PREDICTIONS.json")
    def exact(k): return expected[k]["linked-exact"]
    # Tuple: debit, sample-time available, final pair, ordinary payload, paid count.
    controls={
      "Q01":((1,0),(1,0),(0,0),"result",0,5),
      "Q02":((1,0),(1,0),(0,0),"result",1,5),
      "Q03":((1,0),(1,0),(0,0),"result",0,5),
      "Q04":((1,0),(1,0),(0,0),"result",1,5),
      "Q05":((1,0),(1,0),(1,0),"failure",{"definition":"f","arguments":[P("q",0,0)],"held":[]},3),
      "Q06":((1,0),(1,0),(0,0),"result",0,4),
      "Q07":((1,0),(1,0),(0,0),"result",0,8),
      "Q08":((0,0),(0,0),(0,0),"stop","work",6),
      "Q09":((1,0),(1,0),(0,0),"result",0,4),
      "Q10":((1,0),(1,0),(0,0),"failure",{"definition":"f","arguments":[0],"held":[]},3),
      "Q11":((0,0),(0,0),(0,0),"stop","work",2),
      "Q12":((1,0),(1,0),(0,0),"result",1,5),
      "Q13":((1,0),(3,0),(0,0),"result",0,6),
      "Q14":((1,0),(1,0),(0,0),"result",0,4),
      "Q15":((4,2),(0,0),(0,0),"result",P("q",0,2),3),
      "Q16":((4,2),(0,0),(0,0),"result",T(2),3),
      "Q17":((8,3),(0,0),(0,0),"result",T(2,5),4),
      "Q18":((1,1),(0,0),(0,0),"result",T(),2),
      "Q19":((0,0),(3,1),(3,1),"stop","work",2),
      "Q20":((0,0),(4,1),(4,1),"stop","construction",2),
      "Q21":((1,0),(1,0),(0,0),"result",0,5),
      "Q44":((1,0),(1,0),(0,0),"result",T(0),4),
    }
    for k,(debit,sample,final,slot,value,paid) in controls.items():
        a=exact(k); p=a["projection"]
        assert tuple(p["selected_debit"])==debit and tuple(p["available"])==sample and tuple(a["available"])==final,(k,p)
        assert p[slot]==value and a["paid_steps"]==paid,(k,a)
    def events(a):
        return [e for e in a["private"] if e["kind"]=="event"]
    def rules(a):
        return [e for e in a["private"] if e["kind"]=="rule-selection"]
    x=events(exact("Q01"))[3]
    assert x["positions"]==[{"ref":"a","commit":2},{"ref":"a","commit":3}]
    x=rules(exact("Q02"))[0]
    assert x["rejected"][0]["discarded"]=={"x":"a"} and x["bindings"]=={"x":"b","y":"a"}
    x=[(a["visit"],a["activation"],a["commit"]) for a in events(exact("Q07")) if a["site"]==["f","r1"]]
    assert x==[(1,2,5),(2,3,7)]
    x=events(exact("Q08"))[-1]
    assert (x["site"],x["visit"],x["activation"],x["commit"])==(["f","r1"],2,3,None)
    assert x["positions"][0]["commit"]==6 and rules(exact("Q08"))[-1]["status"]=="unreached"
    assert events(exact("Q12"))[3]["positions"][0]["commit"]==3
    assert events(exact("Q13"))[4]["positions"][0]["commit"]==3
    assert events(exact("Q19"))[-1]["deficit"]==[1,1] and events(exact("Q19"))[-1]["hold"] is None
    assert events(exact("Q18"))[-1]["stage"]["interned"]
    assert exact("Q47")["ground"]["cause"]=="rooted-case-ordinal"
    assert exact("Q45")["disposition"]=="NOT RUN"
    notice={r["id"]:r for r in load("evidence-r2/NOTICE.json")}
    assert len(notice)==101
    n=notice["NESTED_CALL_WRONG_WITNESS"]["first_fixed"]["private-only"]
    assert n["id"]=="G22" and "positions" in n["difference"]["path"],n
    n=load("evidence-r2/minima/TUPLE_STAGE_REVERSE.json")
    assert n["notice"]["id"]=="Q17" and n["notice"]["difference"]["path"].startswith("/public"),n
    assert notice["ADMIT_REPEATED_DECLARATION"]["first_proposed"]["ordinary-or-pre-entry"]["id"]=="Q27"
    assert notice["ADMIT_BUILTIN_REDECLARATION"]["first_proposed"]["ordinary-or-pre-entry"]["id"]=="Q28"
    assert notice["FAILED_ARG_LOSES_OBTAINED_PREFIX"]["fixed_strongest"]=="never-separated"
    print(json.dumps({"fixed_starts":43,"fixed_paid_events_one_observer":167,
                      "worked_proposed_rows":len(controls),
                      "extra_selected_witness_checks":10,
                      "qualifier_assertions":9,"mutants":len(notice),"result":"PASS"},sort_keys=True))

if __name__=="__main__":
    main()

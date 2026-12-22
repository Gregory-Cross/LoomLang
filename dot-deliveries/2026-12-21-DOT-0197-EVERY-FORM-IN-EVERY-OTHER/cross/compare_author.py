"""Normalize only independently derived observations, not a native execution."""
import json
from pathlib import Path
import sys

import b14_probe
import evaluator               # Author's sealed, desk-only model under comparison.
import recheck                 # Separate frozen desk lane and offer derivatives.

HERE = Path(__file__).resolve().parent


def signature_a(events):
    return [(e["definition"],e["occurrence"],e["visit"],e["activation"],
             e["request"],e["available"]) for e in events]


def signature_b(events):
    return [(*e["site"],e["activation"],e["request"],e["after"]) for e in events]


def nsite(site):
    return (site["definition"],site["occurrence"],site["visit"],site["activation"])


def compare(offer, row):
    a = evaluator.evaluate(offer,observer="linked-exact")
    b = row["logical_projection"]
    assert a["phase"] == {"work":"WorkCheck","construction":"ConstructionCheck",
                           None:"Return"}[b.get("stop",{}).get("axis")], a
    assert a["value"] == b.get("result"), (a["value"],b)
    assert a["sample"] == b["linked"], (a["sample"],b["linked"])
    assert a["committed_pair"] == row["settled_debit"]
    assert len(a["paid"])==row["commit_count"]
    assert signature_a(a["paid"])==signature_b(row["commits"]), a["paid"]
    assert len(a["attempts"])==row["commit_count"]+(row["stopped"] is not None)
    t,u = a["terminal"],row["stopped"]
    if u:
        assert nsite(t)==(*u["site"],u["activation"]),(t,u)
        assert t["available_before"]==u["before"]
        assert t["committed_prefix"]==row["commit_count"]
        if "request_work" in u:
            assert t["request"]==[u["request_work"],None]
            assert t["deficits"] == [u["work_deficit"],None]
            assert t["construction_deficit_range"]==u["construction_deficits"]
            assert not t["holds"] and not t["released"]
        else:
            assert t["request"]==u["request"] and t["deficits"]==u["deficits"], (t,u)
            hold = [u["semantic_release"]] if u["semantic_release"] else []
            assert t["holds"]==hold and t["released"]==hold
    else:
        assert t is None
    selection=tuple(offer["selection"])
    seen = any(nsite(r)[:3]==selection for r in a["reached"])
    assert seen==row["selected_expression_entered"], (a,selection)
    return a


def origin_control():
    o = recheck.load("mixed/BareArg")
    o["program"]["definitions"] = {
        "d":{"parameters":["p"],"root":"n0","sites":{
            "n0":["call","g",["n1"]],"n1":["call","f",["n2"]],"n2":["local","d.p"]}},
        "f":{"parameters":["p"],"root":"a","sites":{
            "a":["case_of","x","option",[],"e"],"x":["local","f.p"],"e":["literal","v0"]}},
        "g":{"parameters":["p"],"root":"x","sites":{"x":["local","g.p"]}},
    }
    o["grant"]={"W":6,"C":0}
    i=recheck.Run(o).run()
    a=compare(o,i)
    logical=i["commits"][4]["suppliers"]
    outer=a["paid"][4]["current_operands"][0]
    assert logical==[3] and outer["supplier"]==3
    f_select=next(r for r in a["structural"] if r.get("route")=="Q-CaseNone")
    assert nsite(f_select)==("f","a",1,2)
    return {"offer":o,"author_outer_argument":outer,
            "common_supplier":3,"common_return":a["value"],"common_sample":a["sample"],
            "counter_reading_actual_origin":{"kind":"Q-CaseNone","site":"f.a","visit":1,
                                              "activation":2},
            "author_analysis":f_select}


def main():
    frozen = json.loads((HERE/"recheck.json").read_text())
    observed={}
    table={}
    for label,*_ in recheck.five:
        observed[label] = compare(recheck.load(label),frozen[label])
    for code,label,grant,*_ in recheck.cuts:
        offer = recheck.load(label)
        offer["grant"] = dict(zip(("W","C"),grant))
        observed[code] = compare(offer,frozen[code])
    unreached = recheck.load("mixed/MixB")
    unreached["selection"] = ["d","n6",1]
    observed["MixB-written-unreached"] = compare(unreached,frozen["MixB-written-unreached"])
    for label,a in observed.items():
        table[label] = {"phase":a["phase"],"committed":a["committed_pair"],
                        "count":len(a["paid"]),"sample":a["sample"],
                        "first_unpaid":nsite(a["terminal"]) if a["terminal"] else None}
    bare = observed["mixed/BareArg"]["paid"][2]["current_operands"]
    assert bare[0]["supplier"]==2 and bare[0]["origin"]["kind"]=="Q-CaseNone"
    assert bare[0]["origin"]["site"]=="d.n1"
    assert [x["site"] for x in observed["X2"]["cuts"]]==["d.n0"]
    assert observed["X3"]["terminal"]["pending"][-1]["obtained"][0]["contribution"]==1
    assert [x["contribution"] for x in observed["X4"]["terminal"]["current_operands"]]==[1,2]
    x5 = observed["X5"]["terminal"]["parent"]
    assert x5["form"]=="call-plain" and x5["role"]=="body"
    assert x5["callee_activation"]==2 and x5["activation"]==1
    assert observed["mixed/MixB"]["structural"][1]["rule"]==0
    b14={}
    source_controls = [(p,b14_probe.load("mixed/"+p)) for p in
                       ("Direct","ThroughLet","NoAnalysis","NoRules")]
    expected={
        "Direct":"B14", "ThroughLet":"B14", "NoAnalysis":"PreEntry", "NoRules":"PreEntry",
        "through-call-root-allowed":"WorkCheck",
        "through-call-arg-allowed":"WorkCheck",
        "let-initializer-allowed":"WorkCheck",
        "uncalled-callee-a3b":"WorkCheck",
        "uncalled-callee-a3a":"PreEntry",
        "callee-own-primitive-blocked":"B14",
        "double-peeled-body-blocked":"B14",
        "statically-live-but-subject-skips-arm":"B14",
        "post-all-variable-rule-body-screen-skipped":"WorkCheck",
    }
    for label,offer in source_controls+list(b14_probe.others()):
        offer["grant"]={"W":0,"C":0}
        if label=="post-all-variable-rule-body-screen-skipped":
            # The selected event is its existing paid add even at W=0.
            assert offer["selection"]==["d","n3",1]
        a=evaluator.evaluate(offer,observer="linked-exact")
        assert a["phase"]==expected[label],(label,a,expected[label])
        assert not a["paid"]
        b14[label]=a["phase"]
    obj={"cross_compared":table,"b14_source_controls":b14,
         "origin_control":origin_control(),"comparison":"normalized logical observations only"}
    json.dump(obj,sys.stdout,sort_keys=True,separators=(",",":"))
    print()


if __name__=="__main__": main()

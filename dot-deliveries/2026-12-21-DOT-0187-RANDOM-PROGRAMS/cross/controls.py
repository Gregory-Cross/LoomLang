"""Independent hand-predicted logical controls; only stdlib and submitted model."""
import importlib.util
import json
from pathlib import Path
import sys

CANDIDATE = Path(__file__).resolve().parents[1] / "q0187" / "delivery" / "model.py"

def read_model():
    spec = importlib.util.spec_from_file_location("candidate0187_model", CANDIDATE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

def plain(root, sites, args=("x",)):
    return {"parameters": list(args), "sites": sites, "root": root}

def ruled(sites, rules):
    return {"parameters": ["x"], "sites": sites, "rules": [
        {"patterns": [pat], "body": body} for pat, body in rules]}

def make(defs, pool, label, selection=("D","r",1), grant=(30,8),
         profile="a3a-pair", choices=(), schedule="no-external-interruption"):
    d = {
        "batch": "model-control", "start": "scope",
        "context": {"program": "control", "export": "b", "scope": "serial-root",
                    "admission_map": "test-map", "schedule": schedule,
                    "descriptors": {"profile": profile}},
        "program": {"entry": "D", "definitions": defs},
        "pool": pool, "builtin_pool": [], "declarations": list(choices),
        "admissions": {"H": label}, "offered": ["H"], "selection": list(selection),
        "grant": {"W": grant[0], "C": grant[1]},
    }
    if profile == "b8-pair":
        d["fixture_key"] = "model-control/b8"
        d["admission_mode"] = "program-choice-roots"
        d["builtin_pool"] = ["Empty", "None"]
    return d

def cvalue(name, count, alt, payload):
    return ["case",name,count,alt,payload]

EMPTY = ["tuple",[]]
NONE = cvalue("option",2,0,EMPTY)

def public(kind, body):
    out = {"public_actions":[],"later_readable_state":{}}
    out[kind] = body
    return out

def both(eval_, doc, kind, body, paid, debit, available):
    o, l = [eval_(doc,k) for k in ("ordinary","linked-exact")]
    expected = public(kind, body)
    assert o["status"] == l["status"] == "classified", (o,l)
    assert o["projection"] == expected, (o["projection"],expected)
    assert l["projection"] == dict(expected, selected_debit=debit,available=available), (l["projection"],expected,debit,available)
    sum_debit = [sum(e["debit"][i] for e in o["events"]) for i in range(2)]
    assert o["paid"] == l["paid"] == sum_debit == paid, (o["paid"],l["paid"],paid,sum_debit)
    assert [doc["grant"][k]-paid[i] for i,k in enumerate(("W","C"))] == o["final_available"] == l["final_available"]
    return l

def main():
    e = read_model().evaluate
    passed, exceptional = [], []
    def done(s): passed.append(s)
    add = {"D":plain("r",{"r":["prim","add",["lx","ly"]], "lx":["literal","Z"], "ly":["literal","Z"]})}
    a = both(e,make(add,{"Z":0},"Z",grant=(26,1)),"stop",{"axis":"work"},[3,0],[0,0],[23,1])
    ae = a["events"][-1]
    assert ae["deficits"] == [1,None] and ae["construction_width_enclosure"] == [1,2]
    assert ae["construction_deficit_image"] == [0,1] and ae["construction_status"] == "undetermined"
    assert ae["fragments"] == ["Quote","WorkCheck"]
    done("H1")
    a = both(e,make(add,{"Z":0},"Z",grant=(27,0)),"stop",{"axis":"construction"},[3,0],[0,0],[24,0])
    ae = a["events"][-1]
    assert ae["requested"] == [24,1] and ae["deficits"] == [0,1] and ae["released"] == [24,0]
    assert "SizePass" in ae["fragments"] and "Commit" not in ae["fragments"]
    done("H2")

    compare = {"D":plain("r",{"r":["prim","compare",["a","a"]],"a":["literal","Two"]})}
    a = both(e,make(compare,{"Two":2},"Two",("D","a",2),grant=(31,2)),
             "result",cvalue("order",3,1,EMPTY),[31,2],[1,0],[28,2])
    assert [(row["site"],row["activation"]) for row in a["events"]] == [
        (["D","entry",1],1),(["D","a",1],1),(["D","a",2],1),(["D","r",1],1)]
    assert a["events"][-1]["requested"] == [28,2]
    done("H3")

    nested = {"D":plain("r",{"r":["case","C",0,"q"],"q":["case","C",0,"a"],"a":["literal","Four"]})}
    a = both(e,make(nested,{"Four":4},"Four",grant=(10,4),choices=(("C",1),)),
             "result",cvalue("C",1,0,cvalue("C",1,0,4)),[10,4],[3,2],[0,0])
    assert [row["debit"] for row in a["events"]] == [[1,0],[1,0],[5,2],[3,2]]
    done("H4")

    calls = {"D":plain("r",{"r":["call","G",["fc"]],"fc":["call","F",["al"]],"al":["literal","Three"]}),
             "F":plain("b",{"b":["local","F.x"]}), "G":plain("b",{"b":["local","G.x"]})}
    a = both(e,make(calls,{"Three":3},"Three",("D","fc",1),grant=(6,0)),"result",3,[6,0],[1,0],[3,0])
    assert [(ev["site"][:2],ev.get("argument_origins")) for ev in a["events"]] == [
        (["D","entry"],None),(["D","al"],None),(["D","fc"],[2]),
        (["F","b"],None),(["D","r"],[3]),(["G","b"],None)]
    done("H5")

    empty = {"D":plain("r",{"r":["tuple",[]]})}
    for stage in ("before-quote", "hold", "commit", None):
        schedule = ({"selection":["D","r",1],"after":stage,"cause":"control"}
                    if stage is not None else "no-external-interruption")
        d = make(empty,{"Z":0},"Z",grant=(2,1),schedule=schedule)
        if stage in ("before-quote","hold"):
            a = both(e,d,"stop",{"cause":"control"},[1,0],[0,0],[1,1])
            f = a["events"][-1]
            assert f["outstanding_at_stop"] == f["released"] == ([1,1] if stage=="hold" else [0,0])
            assert "Commit" not in f["fragments"]
        else:
            obs = ("result",EMPTY) if stage is None else ("stop",{"cause":"control"})
            a = both(e,d,*obs,[2,1],[1,1],[0,0])
            assert a["events"][-1]["interned"]
        done("H6-" + (stage or "ordinary"))

    outside = {"D":plain("r",{"r":["call","F",["a"]],"a":["case_of","s","C",[[0,"body"]],"el"],
                               "s":["literal","Z"],"body":["literal","Five"],"el":["literal","Five"]}),
               "F":plain("b",{"b":["local","F.x"]})}
    a = both(e,make(outside,{"Z":0,"Five":5},"Z",grant=(4,0),profile="a3b-pair",choices=(("C",1),)),
             "result",NONE,[4,0],[1,0],[1,0])
    assert a["events"][2]["argument_origins"] == [2]
    assert all(row["site"][1] not in ("body","el") for row in a["events"])
    assert any(row[0] == "analysis.outside" for row in a["structure"])
    done("H7-supplier-and-observation")
    separate = a["events"][2].get("structural_value_origins")
    if separate == [{"kind":"analysis-none","site":["D","a",1,1]}]:
        done("H7-structural-origin")
    else:
        exceptional.append({"control":"H7-structural-origin",
              "finding":"call still does not distinguish the expected structural value origin"})

    heads = {"D":plain("r",{"r":["call","F",["a"]],"a":["local","D.x"]}),
             "F":ruled({"b0":["literal","Five"],"b1":["literal","Seven"]},
                       [(["var","v"],"b0"),(["con","C",0,[]],"b1")])}
    a = both(e,make(heads,{"K":cvalue("C",1,0,"Empty"),"Empty":EMPTY,"Five":5,"Seven":7},
                        "K",grant=(4,0),profile="a3b-pair",choices=(("C",1),)),
             "result",5,[4,0],[1,0],[1,0])
    assert a["events"][-1]["site"][:2] == ["F","b0"]
    done("H8")

    fails = {"D":plain("r",{"r":["tuple",["a","c","b"]],"a":["literal","Two"],"b":["literal","Seven"],
                               "c":["call","F",["p"]],"p":["literal","Four"]}),
             "F":ruled({"b":["literal","Two"]},[ (["con","C",0,[]],"b") ])}
    a = both(e,make(fails,{"Two":2,"Four":4,"Seven":7},"Two",grant=(12,4),profile="a3b-pair",choices=(("C",1),)),
             "failure",{"held":[],"payload":{"definition":"F","arguments":[4]}},[4,0],[0,0],[8,4])
    assert [row["site"][1] for row in a["events"]] == ["entry","a","p","c"]
    done("H9-nearest-failure-and-no-later-evaluation")
    expected_pending = {"position":2,"parent":["D","r",1],"end":"failure",
        "obtained":[{"position":1,"ref":["pool","Two"],"producer":2,"saved_contribution":2}]}
    if expected_pending in a.get("pending_positions", []):
        done("H9-private-pending")
    else:
        exceptional.append({"control":"H9-private-pending",
              "finding":"missing expected separate record for pending earlier obtained tuple field at failure"})

    tail = {"D":plain("r",{"r":["case_of","s","C",[[0,"j"],[1,"b"]],None],
                            "s":["local","D.x"],"j":["call","D",["a"]],"a":["local","D.r.b0"],
                            "b":["literal","Seven"]})}
    a = both(e,make(tail,{"K":cvalue("C",2,0,"K1"),"K1":cvalue("C",2,1,"Empty"),"Empty":EMPTY,"Seven":7},
                        "K",("D","s",2),(6,0),"a3b-pair",(("C",2),)),
             "result",7,[6,0],[1,0],[1,0])
    assert [(row["site"],row["activation"],row["physical_depth_model"]) for row in a["events"]] == [
        (["D","entry",1],1,1),(["D","s",1],1,1),(["D","a",1],1,1),
        (["D","j",1],1,1),(["D","s",2],2,1),(["D","b",1],2,1)]
    done("H10")

    divzero = {"D":plain("r",{"r":["prim","divmod",["a","b"]],"a":["literal","Four"],"b":["literal","Z"]})}
    a = both(e,make(divzero,{"Four":4,"Z":0,"Empty":EMPTY,"None":cvalue("option",2,0,"Empty")},
                    "Four",grant=(11,3),profile="b8-pair"),"result",["tuple",[0,4]],[11,3],[8,3],[0,0])
    assert "SizePass" not in a["events"][-1]["fragments"]
    done("H11")

    screened = {"D":plain("r",{"r":["prim","add",["w","y"]],"w":["case_of","s","C",[[0,"b"]],None],
                                "s":["literal","Z"],"b":["literal","One"],"y":["literal","One"]})}
    a = e(make(screened,{"Z":0,"One":1},"Z",profile="a3b-pair",choices=(("C",1),)),"ordinary")
    assert a["status"] == "tool-model" and a["cause"] == "live-operand-analysis" and not a["events"]
    b = e(make(screened,{"Z":0,"One":1},"Z",profile="a3a-pair",choices=(("C",1),)),"ordinary")
    assert b["status"] == "pre-entry" and b["report"]["cause"] == "missing-operation-row" and not b["events"]
    done("H12-profile-before-live-screen")

    get = {"D":plain("r",{"r":["get","a","i"],"a":["local","D.x"],"i":["literal","Z"]})}
    for stage in ("affordability", "hold"):
        sched = "no-external-interruption" if stage == "affordability" else {"selection":["D","r",1],"after":"hold","cause":"control"}
        a = both(e,make(get,{"T":["tuple",["Four"]],"Four":4,"Z":0},"T",grant=(5 if stage=="affordability" else 6,0), schedule=sched),
                 "stop",{"axis":"work"} if stage=="affordability" else {"cause":"control"},
                 [3,0],[0,0],[2 if stage=="affordability" else 3,0])
        inner = a["coverage"]["decided"]
        if inner.get("get.inside") or inner.get("get.outside"):
            exceptional.append({"control":"H13-" + stage,"finding":"tuple index decision counted before funded PositionCheck",
                                "observed_counts":{k:inner[k] for k in ("get.inside","get.outside") if k in inner}})
        else:
            done("H13-" + stage)
    tuned = {}
    small_order = make({"D":plain("r",{"r":["tuple",["a","b"]],"a":["literal","Z"],"b":["local","D.x"]})},
                       {"Z":0},"Z",("D","a",1),(2,0))
    l0, l5 = [e(small_order,"linked-exact",mutant=m) for m in (0,5)]
    assert l0["projection"]["stop"] == l5["projection"]["stop"] == {"axis":"work"}
    assert l0["projection"]["selected_debit"] == [1,0] and l5["projection"]["selected_debit"] == [0,0]
    for removed in ("a","b"):
        d = json.loads(json.dumps(small_order))
        sites = d["program"]["definitions"]["D"]["sites"]
        del sites[removed]
        sites["r"][1].remove(removed)
        d["selection"] = ["D",sites["r"][1][0],1]
        assert e(d,"linked-exact") == e(d,"linked-exact",mutant=5)
    tuned["order-at-work-frontier"] = {"sites":3,"baseline_sample":[1,0],"mutated_sample":[0,0]}

    small_case = make({"D":plain("r",{"r":["case","C",0,"a"],"a":["local","D.x"]})},
                      {"K":cvalue("C",1,0,"Z"),"Z":0},"K",grant=(5,2),choices=(("C",1),))
    l0, l9 = [e(small_case,"linked-exact",mutant=m) for m in (0,9)]
    assert l0["projection"]["result"] == cvalue("C",1,0,cvalue("C",1,0,0))
    assert l0["paid"] == [5,2] and l9["projection"]["stop"] == {"axis":"work"} and l9["paid"] == [2,0]
    d = json.loads(json.dumps(small_case))
    d["admissions"]["H"] = "Z"
    assert e(d,"linked-exact") == e(d,"linked-exact",mutant=9)
    tuned["nested-case-with-admitted-inner"] = {"sites":2,"base_paid":[5,2],"mutated_paid":[2,0]}

    small_tag = make({"D":plain("r",{"r":["case_of","a","C",[[0,"b"]],None],"a":["local","D.x"],
                                    "b":["local","D.r.b0"]})},
                      {"K":cvalue("B",1,0,"Z"),"Z":0},"K",("D","a",1),(2,0),profile="a3b-pair",
                      choices=(("B",1),("C",1)))
    l0, l20 = [e(small_tag,"linked-exact",mutant=m) for m in (0,20)]
    assert l0["projection"] == l20["projection"] and l0["paid"] == l20["paid"] == [2,0]
    probes = [[step[1][1] for step in trial["structure"] if step[0] == "analysis.outside"] for trial in (l0,l20)]
    assert probes == [[["tag"]],[["payload","tag"]]]
    d = json.loads(json.dumps(small_tag))
    d["admissions"]["H"] = "Z"
    assert e(d,"linked-exact") == e(d,"linked-exact",mutant=20)
    tuned["wrong-tag-read-difference"] = {"sites":3,"surface_identical":True,"ordered_abstract_reads":probes}
    print(json.dumps({"passed_controls":passed,"scope_or_timing_findings":exceptional,
                      "independent_small_witness_controls":tuned},sort_keys=True,indent=2))

if __name__ == "__main__":
    main()

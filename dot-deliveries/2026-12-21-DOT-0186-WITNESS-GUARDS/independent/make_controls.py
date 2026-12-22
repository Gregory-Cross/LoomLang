#!/usr/bin/env python3
"""Prospective B15 controls, isolated source-model checks, no installed key."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json

from blind_guard_model import Machine, ROOT, STARTS

ORIGINAL = {d["start"]:d for d in json.loads(STARTS.read_text())}
P = deepcopy(ORIGINAL["G01"]["pool"])

def f(params, sites, root="n0", conditions=(), result=None, rules=None):
    d = {"parameters":list(params), "sites":sites, "conditions":list(conditions)}
    if rules is None: d["root"] = root
    else: d["rules"] = rules
    if result: d["result_check"] = result
    return d

def ori(id, seed):
    d = deepcopy(ORIGINAL[seed])
    d.pop("fixture_key", None)
    d["start"] = id
    return d

def b(id, defs, w, c=0, offer="v1", select=("d0","n0",1), result=(), pool=None):
    subject = {"batch":"B15-proposed", "start":id,
               "context":{"admission":"A0","admission_map":"cross","build":"paper",
                          "descriptors":{"canonical":"K0","hash":"paper","profile":"b4-pair"},
                          "export":"b","program":id,"schedule":"no-external-interruption",
                          "scope":"serial-root"},
               "admission_mode":"program-choice-roots","rule_mode":"guard-free-first-match",
               "guard_mode":"supplied-membership","pool":deepcopy(P if pool is None else pool),
               "admissions":{"h0":offer},"offered":["h0"],"grant":{"W":w,"C":c},
               "declarations":[["ch0",2]],
               "program":{"entry":"d0","definitions":defs},"result_maps":{},
               "selection":list(select)}
    for name, changed in result:
        subject["result_maps"][name] = {k:changed.get(k, "accepted") for k in subject["pool"]}
    return subject

def call(target, children, members=None):
    return ["call", target, children, {} if members is None else members]

def local(who):
    return ["local",who]

def lit(ref):
    return ["literal",ref]

def rule(ps, body):
    return {"patterns":ps,"body":body}

V = lambda n: ["var",n]
CH = ["con","ch0",0,[]]
OUT = f(["p"],{"n0":call("d1",["n1"],{"0":"d2"}),"n1":local("d0.p")})
ID = f(["p"],{"n0":local("d1.p")})
YES = f(["p"],{"n0":lit("v4")})
NO = f(["p"],{"n0":lit("v3")})
OUT2 = f(["p"],{"n0":call("d1",["n1","n2"],{"0":"d2","1":"d2"}),
                "n1":local("d0.p"),"n2":local("d0.p")})
ID2 = f(["p","q"],{"n0":local("d1.q")})
NEST = f(["p"],{"n0":call("d3",["n1"]),"n1":local("d2.p")})
RESULT_STOP = f(["p"],{"n0":lit("v4")},result="R")
RESULT_FALSE_REJECT = f(["p"],{"n0":lit("v3")},result="R")

def spec(doc, outcome, paid, final=None, purchase=None, **fields):
    return doc, {"outcome":outcome,"commits":paid, **({"remaining":list(final)} if final is not None else {}),
                 **({"purchase":[list(x) for x in purchase]} if purchase is not None else {}),**fields}

def cases():
    a = ori("X01","G29")
    a["selection"] = ["d0","n2.membership(1)",1]
    yield spec(a,"work-stop",2,(0,0),((0,0),(0,0)),stop_site="d0.n2.membership(1)")
    a = ori("X02","G28")
    a["selection"] = ["d0","n2.membership(1)",1]
    yield spec(a,"work-stop",3,(0,0),((1,0),(0,0)),stop_site="d2.n1")
    defs = {"d0":OUT2,"d1":ID2,"d2":YES}
    yield spec(b("X03",defs,9,select=("d0","n0.membership(2)",1)),
               "returned",9,(0,0),((1,0),(3,0)),refs=["v1"])
    yield spec(b("X04",defs,8,select=("d1","n0",1)),
               "work-stop",8,(0,0),((0,0),(0,0)),stop_site="d1.n0")
    defs = {"d0":f(["p"],{"n0":call("d1",["n1","n2"]),"n1":local("d0.p"),"n2":lit("v5")}),
            "d1":f(["p","q"],{"n0":local("d1.p")}, conditions=[{"test":"d2","on":[1,0]}]),
            "d2":f(["p","q"],{"n0":lit("v4"),"n1":lit("v3")},
                   rules=[rule([CH,V("x")],"n0"),rule([V("x"),V("y")],"n1")])}
    yield spec(b("X05",defs,7,select=("d0","n0.condition(1)",1)),
               "returned",7,(0,0),((1,0),(3,0)),refs=["v1"])
    rev = deepcopy(defs)
    rev["d1"]["conditions"][0]["on"] = [0,1]
    yield spec(b("X05-SORTED",rev,7,select=("d0","n0.condition(1)",1)),
               "guard-rejection",5,(2,0),((1,0),(3,0)),target="d1",tag="condition(1)",refs=["v1","v5"])
    defs = {"d0":f(["p"],{"n0":call("d1",["n1"]),"n1":local("d0.p")}),
            "d1":f(["p"],{"n0":lit("v1"),"n1":lit("v2")},
                   conditions=[{"test":"d2","on":[0]}],
                   rules=[rule([CH],"n0"),rule([V("x")],"n1")]),
            "d2":NO}
    yield spec(b("X06",defs,6,offer="v5"),"guard-rejection",4,(2,0),((0,0),(2,0)),
               target="d1",tag="condition(1)",refs=["v5"])
    pool = {**P,"v9":["case","truth",2,1,"v1"]}
    for id,test_out in (("X07","v1"),("X08","v6"),("X09","v9")):
        defs = {"d0":OUT,"d1":ID,"d2":f(["p"],{"n0":lit(test_out)})}
        yield spec(b(id,defs,7,pool=pool,select=("d0","n0.membership(1)",1)),
                   "document-error",4,tag="malformed-truth-void-entire-prefix")
    defs = {"d0":f(["p"],{"n0":call("d1",["n1"]),"n1":local("d0.p")}),
            "d1":f(["p"],{"n0":local("d1.p")},conditions=[{"test":"d2","on":[0]}]),
            "d2":f(["p"],{"n0":lit("v4")},rules=[rule([CH],"n0")])}
    yield spec(b("X10",defs,5,select=("d0","n0.condition(1)",1)),
               "unmatched",3,(2,0),((1,0),(2,0)),target="d2",refs=["v1"])
    defs = {"d0":OUT,"d1":ID,"d2":RESULT_STOP}
    yield spec(b("X11",defs,4,result=[("R",{"v4":"exhausted"})]),
               "result-allowance-stop",4,(0,0),((0,0),(0,0)),target="d2",tag="result")
    defs = {"d0":OUT,"d1":ID,"d2":NEST,"d3":RESULT_STOP}
    yield spec(b("X12",defs,6,result=[("R",{"v4":"exhausted"})]),
               "result-allowance-stop",6,(0,0),((0,0),(0,0)),target="d3",tag="result")
    defs = {"d0":OUT,"d1":ID,"d2":RESULT_FALSE_REJECT}
    yield spec(b("X13",defs,4,select=("d0","n0.membership(1)",1),result=[("R",{"v3":"rejected"})]),
               "result-rejection",4,(0,0),((1,0),(1,0)),target="d2",tag="result",refs=["v3"])
    defs = {"d0":f(["p"],{"n0":call("d1",["n1"],{"0":"d3"}),
                         "n1":call("d2",["n2"]),"n2":local("d0.p")}),
            "d1":ID,"d2":f(["p"],{"n0":lit("v2")},result="R"),"d3":NO}
    yield spec(b("X14",defs,6,select=("d0","n1",1),result=[("R",{})]),
               "guard-rejection",6,(0,0),((1,0),(3,0)),target="d1",tag="membership(1)",refs=["v2"])
    defs = {"d0":OUT,"d1":ID,
            "d2":f(["p"],{"n0":lit("v4")},conditions=[{"test":"d3","on":[0]}]),"d3":NO}
    yield spec(b("X15",defs,9),"document-error",0,tag="implicit-test-has-conditions")
    defs = {"d0":OUT,"d1":ID,"d2":f(["p"],{"n0":["case","truth",1,"n1"],"n1":lit("v0")})}
    sel = ("d2","n0",1)
    yield spec(b("X16",defs,9,2,offer="v4",select=sel),"returned",7,(0,0),((3,2),(2,0)),refs=["v4"])
    yield spec(b("X17",defs,4,0,offer="v4",select=sel),"work-stop",4,(0,0),((0,0),(0,0)),stop_site="d2.n0")
    yield spec(b("X18",defs,7,1,offer="v4",select=sel),"construction-stop",4,(3,1),((0,0),(3,1)),stop_site="d2.n0")
    a = ori("X19","G22")
    a["program"]["definitions"]["d2"] = YES
    a["grant"] = {"W":13,"C":0}
    a["selection"] = ["d1","n1.membership(1)",2]
    yield spec(a,"returned",13,(0,0),((1,0),(4,0)),refs=["v1"])
    defs = {"d0":f(["p"],{"n0":call("d1",["n1"]),"n1":local("d0.p")}),
            "d1":f(["p"],{"n0":["tuple",["n1"]],"n1":lit("v1")},result="R")}
    yield spec(b("X20",defs,7,2,result=[("R",{})]),"NOT RUN",5,
               tag="unbound-result-record",target="d1",refs=["@1"])
    a = ori("X21","G14")
    a["grant"]["W"] = 4
    a["selection"] = ["d0","n2.membership(1)",1]
    yield spec(a,"work-stop",4,(0,0),((1,0),(1,0)),stop_site="d0.n2")
    a = ori("X22","G34")
    a["grant"]["W"] = 3
    a["selection"] = ["d0","n2",1]
    yield spec(a,"work-stop",3,(0,0),((1,0),(0,0)),stop_site="d1.n0")


def main():
    collected = list(cases())
    stages = []
    for doc, expected in collected:
        id = doc["start"]
        for ob in ("ordinary","linked"):
            actual = Machine(doc, ob).run(True)
            for key,value in expected.items():
                if key == "purchase" and ob == "ordinary":
                    assert "purchase" not in actual
                    continue
                assert actual.get(key) == value, (id,ob,key,value,actual)
            if id in ("X11","X12"):
                state = "result-check-exhausted" if id == "X11" else "body-cut"
                assert actual["structural"][-1]["step"] == state
            if id in ("X17","X18"):
                assert actual["events"][-1]["deficits"] == ([3,2] if id == "X17" else [0,1])
                assert actual["events"][-1]["hold"] is None and actual["events"][-1]["stage"] is None
            if id == "X19":
                t1 = [e for e in actual["events"] if e["kind"]=="T1"]
                assert [e["visit"] for e in t1] == [1,2]
                assert [e["activation"] for e in t1] == [2,4]
            stages.append({"start":id,"observer":ob,**actual})
    out = ROOT / "PROPOSED-STARTS"
    out.mkdir(exist_ok=True)
    for doc, expected in collected:
        (out / f"{doc['start']}.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n")
    (ROOT / "PROPOSED-OBSERVATIONS.json").write_text(json.dumps(stages,ensure_ascii=False,indent=2)+"\n")
    entered = sum((x["outcome"] not in ("pre-entry","document-error","NOT RUN")) for x in stages)
    print(f"{len(collected)} proposed starts, {len(stages)} observer outcomes, "
          f"{entered} entered purchases, no compiler")
    print(dict(Counter(y["outcome"] for _,y in collected)))
    print("X20 open: no fabricated public observation")

if __name__ == "__main__":
    main()

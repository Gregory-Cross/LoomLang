"""Independent role-table comparison and E3 row/B14 source controls.

Only the written profile rows and live primitive operand screen are computed.
Other grounds, descriptor/transport and expected-bytes validation are out
of scope. The synthetic controls use well-formed resolved document graphs
from/directly editing vetted fixtures. No author evaluator is imported.
"""
import csv
import json
from pathlib import Path
import sys

THIS = Path(__file__).resolve().parent
SRC = THIS.parents[1] / "inputs/compiler/m2/editions/E3"
D = THIS.parent


def load(name):
    return json.loads((SRC / (name+".json")).read_text(encoding="utf-8"))


def kids(node):
    op = node[0]
    if op in ("local","literal"):
        return []
    if op == "let":
        return node[1:]
    if op in ("call","prim","tuple"):
        return node[-1]
    if op in ("case","length"):
        return node[-1:]
    if op == "get":
        return node[1:]
    assert op == "case_of", node
    return [node[1], *(b for _,b in node[3]), *([] if node[4] is None else [node[4]])]


def screen(j):
    profile = j["context"]["descriptors"]["profile"]
    defs = j["program"]["definitions"]
    grounds = []
    if profile == "a3a-pair":
        for name, d in defs.items():
            if "rules" in d:
                grounds.append(["rule-selection",name])
            grounds.extend(["analysis",name,k] for k,v in d["sites"].items() if v[0]=="case_of")
    # This implements the phase gate for these grounds only, not a full
    # admission evaluator. Report priority when the other grounds are absent.
    if grounds:
        return {"row_grounds":grounds,"b14":"not-run"}
    to_visit = [j["program"]["entry"]]
    visited_defs = []
    found = []
    live = {}
    while to_visit:
        name = to_visit.pop()
        if name in visited_defs:
            continue
        visited_defs.append(name)
        d = defs[name]
        if "root" in d:
            roots = [d["root"]]
        else:
            roots = []
            for r in d["rules"]:
                roots.append(r["body"])
                if all(p[0]=="var" for p in r["patterns"]):
                    break
        to_walk = roots[:]
        seen = live[name] = []
        while to_walk:
            site = to_walk.pop()
            if site in seen:
                continue
            seen.append(site)
            node = d["sites"][site]
            op = node[0]
            if op == "call":
                to_visit.append(node[1])
            if op in ("prim","get","length"):
                for pos, k in enumerate(kids(node)):
                    peel = [k]
                    while d["sites"][k][0] == "let":
                        k = d["sites"][k][2]
                        peel.append(k)
                    if d["sites"][k][0] == "case_of":
                        found.append([name,site,pos+1,peel])
            to_walk.extend(kids(node))
    return {"row_grounds":[],"b14":found,"live_sites":live}


def graph(j, name="d"):
    return j["program"]["definitions"][name]["sites"]


def add_f(j, *, root, sites):
    j["program"]["definitions"]["f"] = {"parameters":["p"],"root":root,"sites":sites}


def others():
    j = load("mixed/Direct")
    sites = graph(j)
    sites.update(n2=["call","f",["n3"]])
    del sites["n4"]
    add_f(j,root="a",sites={"a":["case_of","x","option",[],"y"],
                           "x":["local","f.p"],"y":["literal","v0"]})
    yield "through-call-root-allowed",j
    # The callee's own live primitive must still screen its direct analysis.
    j= json.loads(json.dumps(j))
    graph(j,"f").update(z=["get","a","i"],i=["literal","v0"])
    j["program"]["definitions"]["f"]["root"]="z"
    yield "callee-own-primitive-blocked",j
    # Now f is uncalled so B14 does not inspect it at all; a3a still sees
    # its unrelated written analysis (below).
    j= json.loads(json.dumps(j))
    graph(j)["n2"]=["local","d.p"]
    del graph(j)["n3"]
    yield "uncalled-callee-a3b",j
    j= json.loads(json.dumps(j))
    j["context"]["descriptors"]["profile"]="a3a-pair"
    yield "uncalled-callee-a3a",j

    j = load("mixed/Direct")
    sites = graph(j)
    sites["n5"] = sites["n2"]
    sites["n2"]=["call","f",["n5"]]
    add_f(j, root="r", sites={"r":["local","f.p"]})
    yield "through-call-arg-allowed",j
    j = load("mixed/Direct")
    sites = graph(j)
    sites["n5"] = sites["n2"]
    sites["n2"]=["let","n5","n6"]
    sites["n6"]=["literal","v0"]
    yield "let-initializer-allowed",j

    j = load("mixed/ThroughLet")
    graph(j)["n2"]=["let","n3","n7"]
    graph(j)["n7"]=["let","n8","n4"]
    graph(j)["n8"]=["literal","v0"]
    yield "double-peeled-body-blocked",j

    j = load("mixed/Direct")
    j["program"]["definitions"]["d"]["root"]="test"
    graph(j).update(test=["case_of","ordinary","a",[[0,"n0"]],"else"],
                    ordinary=["local","d.p"], **{"else":["literal","v0"]})
    yield "statically-live-but-subject-skips-arm",j

    j = load("mixed/MixB")
    defs = j["program"]["definitions"]
    f = defs["f"]
    f["rules"] = [{"body":"read","patterns":[["var","p"]]},
                  {"body":"blocked","patterns":[["var","q"]]}]
    f["sites"] = {"read":["local","f.r0.p"],"blocked":["length","a"],
                  "a":["case_of","x","a",[],"l"],"x":["local","f.r1.q"],
                  "l":["literal","v0"]}
    yield "post-all-variable-rule-body-screen-skipped",j


def compare_table():
    left={}
    with (THIS/"taxonomy.tsv").open() as f:
        for row in csv.DictReader(f,delimiter="\t"):
            left[row["profile"],row["outer"],row["role"],row["inner"]]=row["admissibility"]
    right={}
    flags=[]
    with (D/"PAIR-TABLE.tsv").open() as f:
        for row in csv.DictReader(f,delimiter="\t"):
            key=(row["profile"],row["outer"],row["slot"],row["inner"])
            standing=row["standing"]
            if standing=="allowed-with-no-peeled-analysis":
                flags.append(key)
            right[key]=standing
    assert set(left)==set(right),(set(left)-set(right),set(right)-set(left))
    for key in left:
        a,b=left[key],right[key]
        if a=="PERMITTED":
            assert b.startswith("allowed"),(key,a,b)
        elif a=="B14-DIRECT-ANALYSIS":
            assert b=="forbidden-live-direct-analysis",(key,a,b)
        else:
            assert b=="forbidden-missing-row",(key,a,b)
    assert len(flags)==18
    return {"rows":len(left),"normalized_agreement":len(left),
            "let_peel_conditions":flags}


def main():
    j1={p:screen(d) for p,d in others()}
    expected = {
        "through-call-root-allowed":[],
        "through-call-arg-allowed":[],
        "let-initializer-allowed":[],
        "uncalled-callee-a3b":[],
        "callee-own-primitive-blocked":[["f","z",1,["a"]]],
        "double-peeled-body-blocked":[["d","n0",2,["n2","n7","n4"]]],
        "statically-live-but-subject-skips-arm":[["d","n0",2,["n2"]]],
        "post-all-variable-rule-body-screen-skipped":[],
    }
    for name,exp in expected.items():
        assert j1[name]["b14"]==exp,(name,exp,j1[name])
    assert j1["uncalled-callee-a3a"]=={"b14":"not-run","row_grounds":[["analysis","f","a"]]}
    assert "blocked" not in j1["post-all-variable-rule-body-screen-skipped"]["live_sites"]["f"]
    full=[]
    for p in sorted([*SRC.glob("gaps/*.json"),*SRC.glob("mixed/*.json")]):
        result=screen(json.loads(p.read_text(encoding="utf-8")))
        full.append({"source":str(p.relative_to(SRC)),**result})
    assert len(full)==62
    assert [item["source"] for item in full if item["row_grounds"]]==[
        "mixed/NoAnalysis.json","mixed/NoRules.json"]
    assert [item["source"] for item in full if isinstance(item["b14"],list) and item["b14"]]==[
        "mixed/Direct.json","mixed/ThroughLet.json"]
    json.dump({"comparison":compare_table(),"controls":j1,"frozen":full},
              sys.stdout,sort_keys=True,separators=(",",":"))
    print()


if __name__=="__main__": main()

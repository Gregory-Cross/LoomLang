"""Independent literal fixtures for 0193 before receiving any R1 model outputs.

Run from card root under the card lock and 1 GiB virtual memory limit.
Uses neither the generator nor either evaluator. All expectations are desk
inferences from the named pages, in logical notation rather than wire bytes.
"""
from copy import deepcopy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
NONE = ["case", "option", 2, 0, ["tuple", []]]
EMPTY = ["tuple", []]
B8 = "b8-pair"
A = "a3a-pair"
B = "a3b-pair"


def document(label, profile, pool, sites, root, *, offered="z", bind=(), grant=(32, 16), selected=None, schedule=None, extra=None):
    d = {
        "batch": "0193-cross-desk",
        "start": label,
        "context": {
            "admission": "CA0",
            "admission_map": "CM0",
            "build": "paper-countermodel",
            "descriptors": {"canonical": "source", "hash": "not-installed", "profile": profile},
            "export": "b",
            "program": "P",
            "schedule": schedule if schedule is not None else "no-external-interruption",
            "scope": "serial-root",
        },
        "pool": deepcopy(pool),
        "builtin_pool": ["e", "n"] if profile == B8 else [],
        "admissions": {"h": offered},
        "offered": ["h"],
        "grant": {"W": grant[0], "C": grant[1]},
        "declarations": deepcopy(list(bind)),
        "program": {
            "entry": "d",
            "definitions": {
                "d": {"parameters": ["x"], "sites": deepcopy(sites), "root": root},
                **(deepcopy(extra) if extra is not None else {}),
            },
        },
        "selection": ["d", selected or root, 1],
    }
    if profile == B8:
        d.update(fixture_key="0193-cross-desk/" + label, admission_mode="program-choice-roots")
    return d


def primitive(label, profile, op, x, y, grant, schedule=None, shared=False):
    p = {"z": 0, "a": 5, "b": 2, "c": 3, "u": 1}
    if x in ("e", "n") or y in ("e", "n") or profile == B8:
        p["e"] = ["tuple", []]
        p["n"] = ["case", "option", 2, 0, "e"]
    args = {"l": ["literal", x]}
    if not shared:
        args["r"] = ["literal", y]
    args["p"] = ["prim", op, ["l", "l" if shared else "r"]]
    return document(label, profile, p, args, "p", grant=grant, schedule=schedule)


def value(result, paid, final, sel, *, row=None, requested=None, past=0, deficit=None,
          origin=None, contributions=None, fragments=None, denied=None, extra=None, sites=None):
    exp = {"status": "classified", "paid": paid, "final_available": final,
           "ordinary": {"result": result},
           "linked_fields": {"selected_debit": sel, "available": final},
           "paid_prefix_before": past}
    for k, v in (("row", row), ("requested", requested), ("deficits", deficit),
                 ("origins", origin), ("contributions", contributions), ("fragments", fragments),
                 ("event_forbidden_members", denied), ("event", extra), ("event_sites", sites)):
        if v is not None:
            exp[k] = v
    return exp


def stop(key, why, paid, final, sel, **kw):
    x = value(None, paid, final, sel, **kw)
    x["ordinary"] = {"stop": {key: why}}
    return x


def b8_wrong_run():
    paid_frag = ["Quote", "WorkCheck", "FullHold", "Stage", "Commit"]
    denied = ["construction_width_enclosure", "abstract_accesses", "released", "interned"]
    specs = (
        ("D0", "divmod", "e", "z", 3, [1, 1], False),
        ("D1", "divmod", "a", "n", 5, [3, 1], False),
        ("C0", "compare", "n", "a", 5, [1, 3], False),
        ("C1", "compare", "e", "e", 3, [1, 1], True),
    )
    for b, op, x, y, w, contributors, shared in specs:
        row = op + ".wrong-kind"
        sites = [["d","entry",1],["d","l",1],["d","l" if shared else "r",2 if shared else 1],["d","p",1]]
        for mode in ("pay","short","hold"):
            after = {"selection":["d","p",1],"after":"hold","cause":"paper-boundary"} if mode=="hold" else None
            # Every other funding fact is fixed across pay/short/hold for each shape.
            c = 2 if b == "D1" else 0
            grant = (3+w-int(mode=="short"), c)
            d = primitive(b+"-"+mode,B8,op,x,y,grant,after,shared=shared)
            kw = {"past":3,"row":row,"requested":[w,0],"origin":[2,3],
                  "contributions":contributors,"sites":sites}
            if mode=="pay":
                pred = value(NONE,[3+w,0],[0,c],[w,0],deficit=[0,0],fragments=paid_frag,denied=denied,**kw)
            elif mode=="short":
                pred = stop("axis","work",[3,0],[w-1,c],[0,0],deficit=[1,0],fragments=["Quote","WorkCheck"],
                            denied=denied+["commit","value_ref","available_after"],extra={"phase":"WorkCheck","debit":[0,0]},**kw)
            else:
                pred = stop("cause","paper-boundary",[3,0],[w,c],[0,0],deficit=[0,0],
                            fragments=["Quote","WorkCheck","FullHold","HostStop","Release"],
                            denied=[m for m in denied if m!="released"]+["commit","value_ref","available_after"],
                            extra={"phase":"HostStop","outstanding_at_stop":[w,0],"released":[w,0],"debit":[0,0]},**kw)
            yield {"kind":"required","id":d["start"],"doc":d,"expected":pred}


def b8_fixed_pairs():
    # The values/numbers here are literal hand-derived tariffs, not produced by either model.
    arm = (
        ("N-comp","compare","b","c","compare.same-width",28,2,["case","order",3,0,EMPTY]),
        ("N-zero","divmod","a","z","divmod.zero",8,3,["tuple",[0,5]]),
        ("N-short","divmod","u","c","divmod.short",50,5,["tuple",[0,1]]),
    )
    for name, op, x, y, row, w, c, ret in arm:
        for s in (0,1):
            label = name+("-both-short" if s else "-pay")
            d = primitive(label,B8,op,x,y,(3+w-s,c-s))
            f = ["Quote","PairCheck"] + ([] if s else ["FullHold","Stage","Commit"])
            kw = {"row":row,"requested":[w,c],"past":3,"deficit":[s,s],"fragments":f}
            if s:
                e = stop("axis","work",[3,0],[w-1,c-1],[0,0],denied=["commit","value_ref","available_after","released"],**kw)
            else:
                e = value(ret,[3+w,c],[0,0],[w,c],**kw)
            yield {"kind":"required","id":label,"doc":d,"expected":e}
    for name, grant, e in (
        ("N-funded-W",(109,6),stop("axis","work",[3,0],[106,6],[0,0],
                                  row="divmod.funded",past=3,deficit=[1,1],fragments=["Quote","WorkCheck"],
                                  extra={"construction_width_enclosure":[7,7]},
                                  denied=["commit","value_ref","available_after","released"])),
        ("N-funded-C",(110,6),stop("axis","construction",[3,0],[107,6],[0,0],
              row="divmod.funded",requested=[107,7],past=3,deficit=[0,1],
              fragments=["Quote","WorkCheck","WorkHold","SizePass","ConstructionCheck","ReleaseWork"],
              extra={"released":[107,0]},denied=["commit","value_ref","available_after"])),
        ("N-funded-pay",(110,7),value(["tuple",[5,0]],[110,7],[0,0],[107,7],
              row="divmod.funded",requested=[107,7],past=3,deficit=[0,0],
              fragments=["Quote","WorkCheck","WorkHold","SizePass","ConstructionCheck","FullHold","Stage","Commit"])),
    ):
        yield {"kind":"required","id":name,"doc":primitive(name,B8,"divmod","a","u",grant),"expected":e}


def pool_depth():
    wrappers = {
        "tuples": {"z": 0, "m": ["tuple", ["z"]], "o": ["tuple", ["m"]]},
        "case-both": {"z": 0, "m": ["case","A",2,0,"z"], "o": ["tuple", ["m","m"]]},
        "shared-child": {"z": 0, "m": ["tuple", ["z"]], "o": ["tuple", ["m","z","m"]]},
    }
    for j, (shape, p) in enumerate(wrappers.items(),1):
        orderings = {"leaf-first":("z","m","o"), "middle-first":("m","z","o"),
                     "root-first":("o","m","z")}
        for ordering, perm in orderings.items():
            for depth in (2,3):
                for rooted in (False,True):
                    label = "H"+str(j)+"-"+ordering+"-"+str(depth)+("-rooted" if rooted else "-unrooted")
                    d = document(label,A,{n:p[n] for n in perm},{"p":["literal","z"]},"p",
                                 grant=(2,0),offered="o" if rooted else "z",bind=[["A",2]] if shape=="case-both" else [])
                    e = {"status":"bounded-unclassified","reason":"catalogue depth"} if depth == 2 else value(0,[2,0],[0,0],[1,0],row="literal.read",requested=[1,0],past=1)
                    yield {"kind":"required","id":label,"doc":d,"expected":e,"caps":{"depth":depth}}
    for name,p in (
        ("H-cycle",{"z":0,"m":["tuple",["o"]],"o":["tuple",["m"]]}),
        ("H-duplicate",{"z":0,"m":["tuple",["z"]],"o":["tuple",["z"]]}),
    ):
        d = document(name,A,p,{"p":["local","d.x"]},"p",grant=(2,0))
        yield {"kind":"required","id":name,"doc":d,"expected":{"status":"domain-unclassified"},"caps":{"depth":6}}


def e3_get_length():
    pool={"z":0,"n":["case","option",2,0,"e"],"e":EMPTY,"u":7,"v":12,"i":2,"j":3,
          "lastnone":["tuple",["u","v","n"]],"lastval":["tuple",["u","n","v"]]}
    f=["Quote","WorkCheck"]
    for prof, suffix in ((A,"a"),(B,"b")):
        for label,t,index,result,subrow,access in (
            ("GetInsideNone","lastnone","i",NONE,"get.inside",["selected-slot"]),
            ("GetLast","lastval","i",12,"get.inside",["selected-slot"]),
            ("GetOutsideNone","lastnone","j",NONE,"get.outside",None),
            ("GetWrong","u","i",NONE,None,None),
        ):
            wrong = label == "GetWrong"
            w = 6 if wrong else 4  # bits(7)=3, bits(2)=2; tuple contributes 1.
            row = "get.wrong-kind" if wrong else "get.tuple-natural"
            name = label+suffix
            sites = {"p":["get","l","r"],"l":["literal",t],"r":["literal",index]}
            d = document(name,prof,pool,sites,"p",grant=(3+w,0))
            e = value(result,[3+w,0],[0,0],[w,0],row=row,requested=[w,0],past=3,denied=[],
                      extra={"subrow":subrow} if subrow else {})
            if access is not None:
                e["event"]["abstract_accesses"] = access
            else:
                e["event_forbidden_members"].append("abstract_accesses")
            if subrow is None:
                e["event_forbidden_members"].append("subrow")
            yield {"kind":"required","id":name,"doc":d,"expected":e,
                   "inherited_check_hypothesis":f+["FullHold","Stage","Commit"]}
            if label in ("GetLast","GetWrong"):
                d = document(name+"-short",prof,pool,sites,"p",grant=(2+w,0))
                e = stop("axis","work",[3,0],[w-1,0],[0,0],row=row,requested=[w,0],past=3,
                         deficit=[1,0],denied=["abstract_accesses","subrow","commit","value_ref","released"])
                yield {"kind":"required","id":d["start"],"doc":d,"expected":e,
                       "inherited_check_hypothesis":f}
        for short in (0,1):
            name = "LengthWrong"+suffix+("-short" if short else "")
            d = document(name,prof,pool,{"p":["length","l"],"l":["literal","u"]},"p",grant=(6-short,0))
            kw={"row":"length.wrong-kind","requested":[4,0],"past":2}
            if short:
                e=stop("axis","work",[2,0],[3,0],[0,0],deficit=[1,0],denied=["commit","value_ref","released"],**kw)
            else:
                e=value(NONE,[6,0],[0,0],[4,0],**kw)
            yield {"kind":"required","id":name,"doc":d,"expected":e,
                   "inherited_check_hypothesis":f+([] if short else ["FullHold","Stage","Commit"])}
        name = "LengthTuple"+suffix
        d = document(name,prof,pool,{"p":["length","l"],"l":["literal","lastval"]},"p",grant=(5,2))
        e=value(3,[5,2],[0,0],[3,2],row="length.tuple",requested=[3,2],past=2,
                fragments=["Quote","PairCheck","FullHold","Stage","Commit"])
        yield {"kind":"required","id":name,"doc":d,"expected":e}
        for op in ("compare","add","sub"):
            name=op+"-wrong-"+suffix
            d=primitive(name,prof,op,"n","a",(8,0))
            e=value(NONE,[8,0],[0,0],[5,0],row=op+".wrong-kind",requested=[5,0],past=3,
                    deficit=[0,0],denied=["abstract_accesses","construction_width_enclosure","interned"])
            yield {"kind":"required","id":name,"doc":d,"expected":e,
                   "work_only_check_question":f+["FullHold","Stage","Commit"]}


def main():
    rows=[*b8_wrong_run(),*b8_fixed_pairs(),*pool_depth(),*e3_get_length()]
    assert len(rows)==len({x["id"] for x in rows}) == 83
    path=HERE/"FROZEN-CASES.jsonl"
    raw="".join(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n" for row in rows)
    if path.exists():
        assert path.read_text(encoding="utf8")==raw
        print("verified the original 83-case independent deck")
    else:
        path.write_text(raw,encoding="utf8",newline="\n")
        print("froze 83 independent cases; no model imported or executed")


if __name__=="__main__":
    main()

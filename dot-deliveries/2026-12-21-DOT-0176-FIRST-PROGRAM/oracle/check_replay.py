"""Small self-controls for the independent card 0176 document replay."""
from replay_document import Machine, NONE, ScopeLimit, read_program
import json
from pathlib import Path

def doc(sites, others=(), *, root="r", selection="r", W=100, C=100, pool=None, decl=None):
    return {
        "program":{"entry":"m","definitions":{
            "m":{"parameters":["x"],"root":root,"sites":sites}, **dict(others)}},
        "context":{"admission":"A","admission_map":"A","build":"B",
                   "descriptors":{"canonical":"paper","hash":"paper","profile":"a3b-pair"},
                   "export":"b","program":"fixture","schedule":"no-external-interruption",
                   "scope":"serial-root"},
        "admissions":{"h":"z"}, "offered":["h"], "pool":pool or {"z":0,"u":1,"v":3},
        "builtin_pool":[], "declarations":decl or {"tag":2},
        "selection":["m",selection,1], "grant":{"W":W,"C":C}, "start":"desk","batch":"Q",
    }

def function(sites,root="r"):
    return {"parameters":["x"],"root":root,"sites":sites}

def ev(d):
    return Machine(d).run()

def totals(r):
    return r["result"], tuple(r["work_C_debit"]), r["paid_commits"], r["max_compiled_rule_frames"]

def tag_loop(fn, callee, late=False):
    body = {
        "r":["case_of","p","order",[[2,"gt"],[0,"lt"],[1,"eq"]],None],
        "p":["prim","compare",["x0","z0"]],"x0":["local",fn+".x"],"z0":["literal","z"],
        "gt":["local",fn+".x"],"lt":["literal","z"],"one":["literal","u"],
    }
    if late:
        body |= {"eq":["let","rec","after"],"rec":["call",callee,["one"]],
                 "after":["local",fn+".eq"]}
    else:
        body |= {"eq":["call",callee,["one"]]}
    return function(body)

def chain(n):
    entries = []
    for i in range(1,n):
        sites = {"r":["call","f"+str(i+1),["a"]],"a":["local","f"+str(i)+".x"]} if i+1<n else {"r":["local","f"+str(i)+".x"]}
        entries.append(("f"+str(i),function(sites)))
    return doc({"r":["call","f1",["a"]],"a":["local","m.x"]}, entries,W=200)

def run():
    tests = {}
    d=doc({"r":["literal","z"]})
    tests["pooled_zero"] = ev(d)
    assert totals(tests["pooled_zero"]) == (0,(2,0),2,1)

    sites = {"r":["let","a","b"],"a":["tuple",["a1","a2"]],
             "b":["tuple",["b1","b2"]],**{s:["literal","z"] for s in ["a1","a2","b1","b2"]}}
    tests["same_tuple_full_charge"] = ev(doc(sites,W=15,C=6,selection="a"))
    assert totals(tests["same_tuple_full_charge"]) == ((0,0),(15,6),7,1)
    assert tests["same_tuple_full_charge"]["linked_exact"] == {"debit":(5,3),"available":(7,3)}
    for W,C,axis in [(14,6,"work"),(15,5,"construction"),(14,5,"work")]:
        r = ev(doc(sites, W=W, C=C, selection="a"))
        tests["same_tuple_short_"+str(W)+"_"+str(C)] = r
        assert r["allowance_stop"]["axis"] == axis and tuple(r["work_C_debit"]) == (10,3)
        assert r["allowance_stop"]["deficit_C_image"] == (max(0,6-C),)
        assert r["linked_exact"] == {"debit":(5,3),"available":(W-8,C-3)}

    core = {"r":["case_of","s","tag",[[1,"b"],[0,"elsebody"]],None],
            "s":["case","tag",1,"p"],"p":["literal","v"],"b":["local","m.r.b0"],
            "elsebody":["literal","z"]}
    tests["branch_position_not_ordinal"] = ev(doc(core,selection="b"))
    assert totals(tests["branch_position_not_ordinal"]) == (3,(7,2),4,1)
    no = {"r":["case_of","subject","tag",[[0,"b"]],"elsebody"],
          "subject":["literal","z"],"b":["literal","u"],"elsebody":["literal","v"]}
    tests["outside_choice_does_not_run_else"] = ev(doc(no,selection="elsebody"))
    assert totals(tests["outside_choice_does_not_run_else"]) == (NONE,(2,0),2,1)
    assert tests["outside_choice_does_not_run_else"]["linked_exact"] == {"debit":(0,0),"available":(98,100)}
    yes = no | {"subject":["case","tag",1,"p"], "p":["literal","v"]}
    tests["inside_choice_runs_else"] = ev(doc(yes,selection="elsebody"))
    assert totals(tests["inside_choice_runs_else"]) == (3,(7,2),4,1)

    nested = {"r":["call","g",["inner"]],"inner":["call","f",["what"]],
              "what":["local","m.x"]}
    fs = [("f",function({"r":["local","f.x"]})),("g",function({"r":["local","g.x"]}))]
    tests["nested_call_origin"] = ev(doc(nested,fs))
    assert totals(tests["nested_call_origin"]) == (0,(6,0),6,2)
    assert tests["nested_call_origin"]["call_positions_assigned"] == 2

    direct = {"r":["call","g",["ca"]],"ca":["case_of","ac","tag",[[0,"bod"]],"els"],
              "ac":["literal","z"],"bod":["literal","u"],"els":["literal","v"]}
    try:
        ev(doc(direct,fs))
        raise RuntimeError("bare structural value incorrectly assigned a new Commit")
    except AssertionError:
        tests["bare_none_call_origin"] = "REFUSED"
    carried = direct | {"r":["let","ca","kc"], "kc":["call","g",["use"]],
                        "use":["local","m.r"]}
    tests["bare_none_paid_read_origin"] = ev(doc(carried,fs,selection="use"))
    assert totals(tests["bare_none_paid_read_origin"]) == (NONE,(5,0),5,2)

    entry={"r":["call","f",["a"]],"a":["local","m.x"]}
    tests["direct_self_tail"] = ev(doc(entry,[("f",tag_loop("f","f"))]))
    tests["self_with_pending_local"] = ev(doc(entry,[("f",tag_loop("f","f",late=True))]))
    tests["different_tail_target"] = ev(doc(entry,[("f",tag_loop("f","g")),("g",tag_loop("g","f"))]))
    assert totals(tests["direct_self_tail"]) == (1,(58,4),12,2)
    assert totals(tests["self_with_pending_local"]) == (1,(59,4),13,3)
    assert totals(tests["different_tail_target"]) == (1,(58,4),12,3)
    assert [tests[k]["tail_frame_reuses"] for k in ("direct_self_tail","self_with_pending_local","different_tail_target")] == [1,0,0]

    tests["64_open_frames"] = ev(chain(64))
    assert tests["64_open_frames"]["max_compiled_rule_frames"] == 64
    try:
        ev(chain(65))
        raise RuntimeError("did not detect 65th frame")
    except ScopeLimit:
        tests["65_open_frames"] = "CAPPED"

    twice = {"r":["prim","add",["l","l"]],"l":["literal","z"]}
    tests["one_child_two_paid_primitive_positions"] = ev(doc(twice, W=27,C=1))
    assert totals(tests["one_child_two_paid_primitive_positions"]) == (0,(27,1),4,1)
    tests["add_work_short_header_image"] = ev(doc(twice, W=26,C=1))
    f = tests["add_work_short_header_image"]["allowance_stop"]
    assert f["axis"] == "work" and f["deficit_W"] == 1
    assert f["deficit_C_image"] == (0,1) and not f["size_pass_reached"]
    tests["add_construction_short_exact_size"] = ev(doc(twice, W=27,C=0))
    f = tests["add_construction_short_exact_size"]["allowance_stop"]
    assert f["axis"] == "construction" and f["size"] == 1 and f["size_pass_reached"]
    print(json.dumps(tests, indent=2))

if __name__ == "__main__":
    run()

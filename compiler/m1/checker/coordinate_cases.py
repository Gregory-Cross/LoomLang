"""Directed failure coordinates for the public M1 checker."""
from copy import deepcopy


def cases(forms, wire):
    tests, wanted = [], {}
    read = dict(block=0, site=1, instruction=1, argument=1)
    literal = dict(block=0, site=2, instruction=2, argument=2)
    call = dict(block=0, site=0, instruction=3)
    ret = dict(block=0, site=0, exit="return")
    origin = ["origins", 2]
    step = ["defs", 0, 2]
    def add(name, path, value, reason, where, gate="W1", case="P01"):
        form = deepcopy(forms[case])
        dest = form
        for k in path[:-1]:
            dest = dest[k]
        dest[path[-1]] = value
        tests.append((name, case, wire(form), gate, None))
        wanted[name] = (reason, where)

    add("short-path", origin + [3], [[0, 0, 1]], "argument path shape", dict(block=0,site=1,argument=1))
    add("bad-path-index", origin + [3], [[0, 0, 1, False]], "expected an exact natural", dict(block=0,site=1,argument=1))
    add("short-origin-row", origin, [0, 1], "origin row shape", dict(block=0,site=1))
    add("partial-owner", origin, [False, 1, "local", []], "expected an exact natural", dict(site=1))
    add("partial-site", origin, [0, False, "local", []], "expected an exact natural", dict(block=0))
    add("short-step", step + [1], ["local", 0, 2], "unknown instruction or wrong instruction length", read)
    add("bad-step-index", step + [2, 3], False, "expected an exact natural", literal)
    add("bad-argument-index", step + [3, 4, 1], False, "expected an exact natural", dict(call,argument=2))
    add("short-arguments", step + [3, 4], [0], "unknown instruction or wrong instruction length", dict(call,argument=2))
    add("malformed-exit", ["defs",0,3], ["stop",0], "block and return shape", dict(block=0,exit="return"))
    add("bad-exit-index", ["defs",0,3,1], False, "expected an exact natural", dict(block=0,exit="return"))
    add("entry-index", ["entry"], 4, "entry or reached block count outside M1", dict(block=4))
    add("origin-order", origin + [1], 0, "origin site order or duplicate", dict(block=0,site=0,argument=1))
    add("synthetic-path", ["origins",0,3], [[0,0,2,0]], "root origin declaration", dict(block=0,argument=2))
    add("same-tag-reuse", step+[2], ["local",1,2,0], "origin outside scope or reused", dict(read,instruction=2))
    add("foreign-origin", step+[1,2], 4, "origin outside scope or reused",
        dict(block=0,instruction=1,origin_block=1,origin_site=0))
    add("formal-range", step+[1,3], 3, "formal index outside scope", read)
    add("constant-range", step+[2,3], 3, "constant index out of range", literal)
    add("fresh-temp", step+[1,1], 5, "fresh sequential temporary", read)
    add("unknown-origin", step+[1,2], 99, "origin index out of range", dict(block=0,instruction=1))
    add("extra-enter-site", step+[2], ["enter",3], "root-only initial enter", literal, "W2")
    add("incomplete-block", step, forms["P01"]["defs"][0][2][:3], "block shape outside bounded M1 fragment",
        dict(block=0,instruction=3))
    shape = deepcopy(forms["P1"])
    shape["origins"].extend([[0,1,"local",[]],[0,2,"local",[]]])
    shape["defs"][0][2].extend([["local",1,2,0],["local",2,3,0]])
    tests.append(("wrong-step-shape","P1",wire(shape),"W1",None))
    wanted["wrong-step-shape"] = ("block shape outside bounded M1 fragment",dict(block=0,instruction=3,site=2))
    add("foreign-child-origin", ["defs",1,2,0,2], 2, "origin outside scope or reused",
        dict(block=1,instruction=0,origin_block=0,origin_site=1,origin_argument=1))
    bad = deepcopy(forms["P01"])
    bad["origins"][2][3][0][2], bad["origins"][3][3][0][2] = 2, 1
    bad["defs"][0][2][3][4] = [1,0]
    tests.append(("positional-order","P01",wire(bad),"W2",None))
    wanted["positional-order"] = ("arguments must be obtained in positional order",dict(call,argument=1))
    add("result-path", ["origins",1,3], [[0,0,1,0]], "result outside argument path",
        dict(call,argument=1), "W2")
    dead = deepcopy(forms["P1"])
    dead["origins"].append([1,0,"local",[]])
    dead["defs"].append([1,2,[["local",0,2,1]],["return",0]])
    tests.append(("unreachable-block","P1",wire(dead),"W1",None))
    wanted["unreachable-block"] = ("unreachable definition",dict(block=1))
    third = deepcopy(forms["P01"])
    third["defs"].append([2,2,[],["return",0]])
    tests.append(("excess-block","P01",wire(third),"W1",None))
    wanted["excess-block"] = ("entry or reached block count outside M1",dict(block=2))
    synthetic = deepcopy(forms["P01"])
    synthetic["origins"][1][2] = "entry"
    synthetic["defs"][0][2][0][1] = 1
    tests.append(("wrong-entry-origin","P01",wire(synthetic),"W2",None))
    wanted["wrong-entry-origin"] = ("synthetic root enter",dict(block=0,instruction=0,site=0))
    wanted.update({
        "changed-literal": ("literal closure", literal),
        "extra-origin": ("unmatched origin", dict(block=1,site=1)),
        "undefined-return": ("return of undefined temporary", ret),
        "wrong-return": ("return must transfer the live result", ret),
        "missing-enter": ("missing initial root enter", dict(read,instruction=0)),
    })
    mean = {
        "mean-entry": ("entry", 1, "mean entry", dict(block=0)),
        "mean-visit": ("reached_sites", [[0,2]], "source visit sequence", read),
        "mean-scopes": ("definition_scopes", [], "definition scopes", call),
        "mean-ops": ("operations", ["call","local"], "reached operations", literal),
    }
    for name, (key, value, reason, where) in mean.items():
        tests.append((name,"P01",wire(forms["P01"]),"G2",(key,value)))
        wanted[name] = (reason,where)
    return tests, wanted

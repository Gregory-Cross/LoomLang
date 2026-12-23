"""Programs outside the listing, one per gap, each predicted by own.py and run on the reference; then every planted fault on its smallest known witness.
usage: beyond.py REF FAULTY SHARED_DIR"""
import sys, os, json, copy
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, sys.argv[3]]
import own, ref
from build import document
def prog(sites, root="a", defs=None, pool=None, choices=None, **k):
    d = document("main", ("var", 0), **k); d["program"]["definitions"] = dict(defs or {}, d=dict(parameters=["p"], root=root, sites=sites))
    d["pool"].update(pool or {}); d["declarations"] += choices or []; return d
one = dict(parameters=["p"], root="b", sites={"b": ["local", "f.p"]})
L = lambda x: ["literal", x]; I = ["local", "d.p"]
G = {  # gap: document (number of written sites in the name)
 "literal of a compound, 1": prog({"a": L("none")}),
 "tuple of three, 4": prog({"a": ["tuple", ["b", "c", "e"]], "b": I, "c": L("one"), "e": L("zero")}),
 "case of a built-in choice, 2": prog({"a": ["case", "truth", 1, "b"], "b": I}),
 "case of a second declared choice, 2": prog({"a": ["case", "g", 4, "b"], "b": I}, choices=[["g", 5]]),
 "analysis of option, 4": prog({"a": ["case_of", "b", "option", [[0, "c"]], "e"], "b": L("none"), "c": L("one"), "e": I}),
 "analysis, arms written 1, 0, 5": prog({"a": ["case_of", "s", "c", [[1, "x"], [0, "y"]], None], "s": ["case", "c", 0, "v"], "v": I, "x": L("one"), "y": ["local", "d.a.b1"]}),
 "analysis with every arm and an else, 6": prog({"a": ["case_of", "s", "c", [[0, "x"], [1, "y"]], "z"], "s": ["case", "c", 1, "v"], "v": I, "x": L("one"), "y": ["local", "d.a.b1"], "z": L("zero")}),
 "analysis with else only, 3": prog({"a": ["case_of", "s", "c", [], "z"], "s": I, "z": L("zero")}),
 "call inside a tuple, 4": prog({"a": ["tuple", ["b"]], "b": ["call", "f", ["c"]], "c": I}, defs=dict(f=one)),
 "call of a call, 4": prog({"a": ["call", "f", ["b"]], "b": ["call", "f", ["c"]], "c": I}, defs=dict(f=one)),
 "two parameters, 4": prog({"a": ["call", "f", ["b", "c"]], "b": I, "c": L("one")}, defs=dict(f=dict(parameters=["p", "q"], root="b", sites={"b": ["local", "f.q"]}))),
 "larger body, 7": prog({"a": ["call", "f", ["b"]], "b": I}, defs=dict(f=dict(parameters=["p"], root="b", sites={"b": ["prim", "sub", ["x", "y"]], "x": ["prim", "add", ["u", "u"]], "u": ["local", "f.p"], "y": L("one")}))),
 "self call by rules, 9": prog({"a": ["call", "f", ["b"]], "b": ["case", "c", 1, "v"], "v": ["case", "c", 1, "w"], "w": ["case", "c", 0, "u"], "u": I}, defs=dict(f=dict(parameters=["p"], rules=[dict(patterns=[["con", "c", 1, [["var", "x"]]]], body="r"), dict(patterns=[["var", "y"]], body="t")], sites={"r": ["call", "f", ["s"]], "s": ["local", "f.r0.x"], "t": ["local", "f.r1.y"]}))),
 "endless self call, cut, 4": prog({"a": ["call", "f", ["b"]], "b": I}, defs=dict(f=dict(parameters=["p"], root="b", sites={"b": ["call", "f", ["c"]], "c": ["local", "f.p"]})), grant=(40, 3)),
 "nested pattern, 5": prog({"a": ["call", "f", ["b"]], "b": ["case", "c", 0, "e"], "e": ["case", "c", 1, "v"], "v": I}, defs=dict(f=dict(parameters=["p"], rules=[dict(patterns=[["con", "c", 0, [["con", "c", 0, [["var", "x"]]]]]], body="r")], sites={"r": ["local", "f.r0.x"]}))),
 "pattern without a subpattern, 4": prog({"a": ["call", "f", ["b"]], "b": ["case", "c", 0, "e"], "e": ["tuple", []]}, defs=dict(f=dict(parameters=["p"], rules=[dict(patterns=[["con", "c", 0, []]], body="r")], sites={"r": L("one")}))),
 "large natural in the pool, 2": prog({"a": ["prim", "add", ["b", "b"]], "b": L("big")}, pool={"big": 2**64 + 1}),
 "tuple of the pool, 3": prog({"a": ["get", "b", "c"], "b": L("t"), "c": L("one")}, pool={"t": ["tuple", ["one", "two"]]}),
 "failure inside a primitive, 5": prog({"a": ["prim", "add", ["b", "c"]], "b": ["call", "f", ["e"]], "e": I, "c": L("one")}, defs=dict(f=dict(parameters=["p"], rules=[dict(patterns=[["con", "c", 0, [["var", "x"]]]], body="r")], sites={"r": ["local", "f.r0.x"]}))),
 "selection of an inner event, 2": prog({"a": ["length", "b"], "b": I}, selection=("d", "b", 1)),
 "selection never reached, 4": prog({"a": ["case_of", "b", "c", [[0, "c"]], "e"], "b": I, "c": L("one"), "e": L("zero")}, selection=("d", "c", 1)),
 "short grant at a stop, 3": prog({"a": ["get", "b", "c"], "b": I, "c": I}, grant=(3, 0), schedule=dict(selection=["d", "a", 1], after="hold", cause="z")),
}
nested = ("of", ("of", ("var", 0), ((0, ("var", 0)),), ("var", 0)), ((0, ("var", 0)),), ("var", 0))
quad = ("lit", "2")
for _ in range(4): quad = ("rep", "add", quad)
wide = ("rep", "sub", ("rep", "add", ("lit", "2")))
six, five = ("rep", "add", ("prim", "add", ("lit", "1"), ("lit", "2"))), ("prim", "add", ("rep", "add", ("lit", "2")), ("lit", "1"))
def last(kind, t, dw, c):
    d = document(kind, t); e = [r for r in own.predict(d, "ordinary") if r[0] == "event"][-1][11]; return document(kind, t, grant=(e[0] - dw, c))
W = {  # fault: (in the listing's grammar?, witness)
 "noelse": ("size 5", document("main", ("of", ("case", 1, ("lit", "0")), ((0, ("lit", "0")),), ("lit", "1")))),
 "armpos": ("size 5", document("main", ("of", ("case", 1, ("lit", "0")), ((1, ("lit", "0")),), ("lit", "1")))),
 "getfirst": ("size 5", document("main", ("get", ("tuple", ("lit", "0"), ("lit", "1")), ("lit", "1")))),
 "carry": ("size 5", document("main", quad)),
 "lowfirst": ("size 9; size 3 with 5 and 6 in the pool", document("main", ("prim", "compare", five, six))),
 "nohit": ("size 3", document("main", ("rep", "add", ("tuple", ("lit", "0"))))),
 "cutorder": ("size 7, W=1", document("main", nested, grant=(1, 0))),
 "unreached": ("size 3, one work short at the call", document("rule1", ("lit", "0"), grant=(2, 0))),
 "sample": ("size 2, the leaf selected", document("main", ("length", ("lit", "0")), selection=("d", "s1", 1))),
 "subrange": ("size 3, one work short at the sub and C=8", last("main", wide, 1, 8)),
 "ruleprefix": ("size 4", document("rule1", ("case", 0, ("lit", "0")))),
 "third": ("not in it", G["tuple of three, 4"]), "args2": ("not in it", G["two parameters, 4"]), "act3": ("not in it", G["call of a call, 4"]),
 "deeptag": ("not in it", G["nested pattern, 5"]), "builtin": ("not in it", G["analysis of option, 4"]),
}
if __name__ == "__main__":
    REF, BAD = sys.argv[1:3]; os.environ["LOOM_FAULT"] = ""; n = bad = 0
    print("gap; sites; agreement of own prediction with the reference (both observers); end")
    for name, d in G.items():
        ok = []
        for o in ("ordinary", "linked-exact"):
            c, out, err = ref.run(REF, d, o); ok.append(c == 0 and own.observe(out) == own.predict(d, o)); n += 1
        bad += not all(ok); p = json.loads(out.splitlines()[-1])["projection"] if c == 0 else err[:150]
        print(" ", name, ok, {k: v for k, v in p.items() if k in ("result", "stop", "failure", "selected_debit")} if c == 0 else p)
    print("runs", n, "gaps that differ", bad)
    print("fault; smallest known witness; bytes differ; own prediction tells them apart")
    for f, (where, d) in W.items():
        os.environ["LOOM_FAULT"] = ""; a = ref.run(REF, d, "linked-exact"); z = ref.run(BAD, d, "linked-exact"); os.environ["LOOM_FAULT"] = f; b = ref.run(BAD, d, "linked-exact")
        w = own.predict(d, "linked-exact"); assert a == z and own.observe(a[1]) == w, f
        print(" ", f, ";", where, ";", b[:2] != a[:2], ";", b[0] != 0 or own.observe(b[1]) != w, "" if b[0] == 0 else "exit %d" % b[0])

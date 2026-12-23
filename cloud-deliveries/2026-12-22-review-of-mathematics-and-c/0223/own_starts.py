"""Own E3 starts that aim at C constructs. usage: python3 -B own_starts.py <out folder>"""
import json, sys
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
def save(name, sites, root="n0", declarations=(("a", 3),), pool=(), profile="a3b-pair", W=100000, C=100000, handle="v3", more=None, select=None, schedule="no-external-interruption", param="p"):
    base = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 0, "v1": 1, "v3": 3}; base.update(pool)
    definitions = {"d": {"parameters": [param], "root": root, "sites": sites}}; definitions.update(more or {})
    d = {"admissions": {"h0": handle}, "batch": "OWN", "builtin_pool": ["e", "none"],
         "context": {"admission": "A0", "admission_map": "M" + name, "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                     "export": "b", "program": "P" + name, "schedule": schedule, "scope": "serial-root"},
         "declarations": [list(x) for x in declarations], "grant": {"C": C, "W": W}, "offered": ["h0"], "pool": base,
         "program": {"definitions": definitions, "entry": "d"}, "selection": select or ["d", root, 1], "start": name}
    (out / (name + ".json")).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
L, V = (lambda x="d.p": ["local", x]), (lambda v="v1": ["literal", v])
P = lambda op, a, b: ["prim", op, [a, b]]
save("arith", {"n0": P("add", "n1", "n2"), "n1": P("sub", "n3", "n4"), "n2": V(), "n3": L(), "n4": V()})
save("let", {"n0": ["let", "n1", "n2"], "n1": V(), "n2": P("add", "n3", "n4"), "n3": L("d.n0"), "n4": L()})
save("tuple", {"n0": ["get", "n1", "n2"], "n1": ["tuple", ["n3", "n4", "n5"]], "n2": ["length", "n6"], "n3": L(), "n4": V(), "n5": ["tuple", []], "n6": ["tuple", ["n7"]], "n7": L()})
f = {"f": {"parameters": ["x", "y"], "root": "m0", "sites": {"m0": ["tuple", ["m1", "m2"]], "m1": L("f.y"), "m2": L("f.x")}}}
save("call", {"n0": ["call", "f", ["n1", "n2"]], "n1": L(), "n2": V()}, more=f)
save("zero-parameters", {"n0": L()}, more={"g": {"parameters": [], "root": "m", "sites": {"m": V()}}})
save("entry-called", {"n0": ["tuple", ["n1"]], "n1": ["case_of", "n2", "order", [[1, "n3"]], "n4"], "n2": P("compare", "n5", "n6"), "n5": L(), "n6": V("v0"),
     "n3": V(), "n4": ["call", "d", ["n7"]], "n7": P("sub", "n8", "n9"), "n8": L(), "n9": V()})
loop = {"n0": ["case_of", "n1", "order", [[1, "n4"]], "n5"], "n1": P("compare", "n2", "n3"), "n2": L(), "n3": V("v0"), "n4": V(),
        "n5": ["call", "d", ["n6"]], "n6": P("sub", "n7", "n8"), "n7": L(), "n8": V()}
save("self-tail-in-branch", loop)
save("self-tail-only", {"n0": ["call", "d", ["n1"]], "n1": L()}, W=60)
save("all-branches-jump", {"n0": ["case_of", "n1", "a", [], "n2"], "n1": L(), "n2": ["call", "d", ["n3"]], "n3": V()}, declarations=(("a", 1),), pool={"x": ["case", "a", 1, 0, "e"]}, handle="x")
arms3 = lambda: {"n0": ["case_of", "n1", "a", [[2, "n2"], [0, "n3"]], "n4"], "n1": ["case", "a", 2, "n5"], "n5": L(), "n2": P("add", "n6", "n7"), "n6": L("d.n0.b0"), "n7": L("d.p"), "n3": L("d.n0.b1"), "n4": V()}
save("choice", {"n0": ["case", "a", 1, "n1"], "n1": L()})
save("analysis-branches", arms3())
x = arms3(); x["n0"][4] = None; del x["n4"]; save("analysis-missing-branch", x)
x = arms3(); x["n1"] = L(); del x["n5"]; save("analysis-wrong-kind", x)
x = arms3(); x["n0"][2] = "zz"; save("analysis-undeclared-choice", x)
save("analysis-no-path", {"n0": ["case_of", "n1", "a", [], None], "n1": L()}, declarations=(("a", 0),))
save("shared-operand", {"n0": P("add", "n1", "n1"), "n1": P("add", "n2", "n2"), "n2": L()})
stop = lambda j, visit=1, c="cancelled": {"selection": ["d", j, visit], "after": "before-quote", "cause": c}
for cause in ("cancelled", "interrupted", "suspended"):
    save("stop-" + cause, {"n0": P("add", "n1", "n2"), "n1": L(), "n2": V()}, schedule=stop("n0", 1, cause))
save("rules", {"n0": ["call", "g", ["n1"]], "n1": L()}, more={"g": {"parameters": ["x"], "rules": [{"patterns": [["var", "u"]], "body": "m"}], "sites": {"m": L("g.r0.u")}}})
save("names", {"n??/": P("add", "n,1", "ü{b}"), "n,1": L("d.p??/%s"), "ü{b}": V("né𝕏 ;}")}, root="n??/", pool={"né𝕏 ;}": 7}, param="p??/%s")
save("name-5000", {"n" * 5000: P("add", "n1", "n2"), "n1": L(), "n2": V()}, root="n" * 5000)
for n in (130, 600):
    s = {"n0": ["case_of", "n1", "a", [[j, "b%d" % j] for j in range(n)], None], "n1": ["case", "a", n - 1, "n2"], "n2": L()}
    s.update({"b%d" % j: L("d.n0.b%d" % j) for j in range(n)}); save("arms-%d" % n, s, declarations=(("a", n),))
for n in (130, 300):
    s = {}
    for j in range(n): s.update({"c%d" % j: ["case_of", "s%d" % j, "a", [[0, "c%d" % (j + 1)]], None], "s%d" % j: ["case", "a", 0, "t%d" % j], "t%d" % j: V()})
    s["c%d" % n] = L(); save("nested-analyses-%d" % n, s, root="c0", declarations=(("a", 1),))
big = (1 << 63) + 5
save("number-2^63+5", {"n0": ["case_of", "n1", "a", [[big, "n3"]], "n4"], "n1": ["case", "a", big, "n2"], "n2": L(), "n3": L("d.n0.b0"), "n4": V()}, declarations=(("a", big + 1),))
save("number-2^64", {"n0": ["case", "a", 1 << 64, "n1"], "n1": L()}, declarations=(("a", (1 << 64) + 1),))
save("wide-tuple-1100", {"n0": ["tuple", ["x%d" % j for j in range(1100)]], **{"x%d" % j: L() for j in range(1100)}}, W=10**7, C=10**6)

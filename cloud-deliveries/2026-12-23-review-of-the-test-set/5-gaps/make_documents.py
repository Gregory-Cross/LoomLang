"""make_documents.py OUT [OUT2]: writes the proposed documents of this part. OUT2 gets the ones that were tried and not proposed."""
import json, sys
def doc(start, pool, offered, declarations, definitions, grant=(99, 99), selection=None):
    return {"batch": "e3", "start": start, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
            "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"h": offered}, "offered": ["h"],
            "grant": {"W": grant[0], "C": grant[1]}, "declarations": declarations, "program": {"entry": "d", "definitions": definitions}, "selection": ["d", definitions["d"]["root"] if selection is None else selection[1], 1], "builtin_pool": []}
def body(parameters, root, **sites): return {"parameters": parameters, "sites": {k: sites[k] for k in sites}, "root": root}
D = {}
# a: one formed value in several places
D["one-formed-value-twice-in-a-tuple-a-case-and-a-call"] = doc("repeated", {"n": 1}, "n", [["a", 1]], {
    "d": body(["p"], "x", x=["let", "s", "t"], s=["prim", "add", ["s1", "s2"]], s1=["local", "d.p"], s2=["local", "d.p"],
              t=["tuple", ["t1", "t2", "c"]], t1=["local", "d.x"], t2=["local", "d.x"], c=["call", "f", ["c1", "c2"]], c1=["local", "d.x"], c2=["local", "d.x"]),
    "f": body(["q", "r"], "y", y=["case", "a", 0, "z"], z=["tuple", ["z1", "z2", "z3"]], z1=["local", "f.q"], z2=["local", "f.r"], z3=["local", "f.q"])}, selection=("d", "t", 1))
# b: the subject is the only owner of what the branch variable names
D["branch-variables-outlive-their-subjects"] = doc("branch", {"n": 1}, "n", [["a", 1]], {
    "d": body(["p"], "r", r=["tuple", ["x", "y", "z"]],
              x=["case_of", "xs", "a", [[0, "xb"]], None], xs=["case", "a", 0, "xv"], xv=["prim", "add", ["x1", "x2"]], x1=["local", "d.p"], x2=["local", "d.p"], xb=["local", "d.x.b0"],
              y=["case_of", "ys", "a", [[0, "yb"]], None], ys=["case", "a", 0, "yv"], yv=["case", "a", 0, "y1"], y1=["local", "d.p"], yb=["local", "d.y.b0"],
              z=["case_of", "zs", "a", [[0, "zb"]], None], zs=["case", "a", 0, "zv"], zv=["tuple", ["z1"]], z1=["local", "d.p"], zb=["local", "d.z.b0"])})
# c, d: a call gives a fresh tuple of a natural, a case and a tuple; the operand is its only owner
D["a-tuple-dies-with-the-get-or-length-that-takes-it"] = doc("dying", {"zero": 0, "n": 1, "two": 2, "three": 3}, "n", [["a", 1]], {
    "d": body(["p"], "r", r=["tuple", ["g0", "g1", "g2", "g3", "l"]],
              g0=["get", "c0", "i0"], c0=["call", "f", ["a0"]], a0=["local", "d.p"], i0=["literal", "zero"],
              g1=["get", "c1", "i1"], c1=["call", "f", ["a1"]], a1=["local", "d.p"], i1=["literal", "n"],
              g2=["get", "c2", "i2"], c2=["call", "f", ["a2"]], a2=["local", "d.p"], i2=["literal", "two"],
              g3=["get", "c3", "i3"], c3=["call", "f", ["a3"]], a3=["local", "d.p"], i3=["literal", "three"],
              l=["length", "c4"], c4=["call", "f", ["a4"]], a4=["local", "d.p"]),
    "f": body(["q"], "t", t=["tuple", ["s", "c", "u"]], s=["prim", "add", ["s1", "s2"]], s1=["local", "f.q"], s2=["local", "f.q"],
              c=["case", "a", 0, "c1"], c1=["local", "f.q"], u=["tuple", ["u1"]], u1=["local", "f.q"])}, grant=(400, 99))
def ruled(parameters, rules, **sites): return {"parameters": parameters, "sites": sites, "rules": [{"patterns": p, "body": b} for p, b in rules]}
v = lambda x: ["var", x]
def con(c, j, *p): return ["con", c, j, list(p)]
L = lambda x: ["local", x]
# e, f: heads that fail at the second, third and fourth position and below the first tag, and a restart
D["four-heads-fail-and-a-self-call-starts-at-the-first-again"] = doc("restart", {"n": 1, "c": ["case", "a", 2, 0, "i"], "i": ["case", "a", 2, 0, "j"], "j": ["case", "a", 2, 1, "n"]}, "n", [["a", 2]], {
    "d": body(["p"], "x", x=["let", "s", "k"], s=["case", "a", 0, "t"], t=["tuple", ["t1"]], t1=L("d.p"),
              k=["call", "f", ["k1", "k2", "k3", "k4"]], k1=L("d.x"), k2=L("d.x"), k3=["case_of", "o", "a", [], "e"], o=L("d.p"), e=L("d.p"), k4=["literal", "c"]),
    "f": ruled(["q", "r", "s", "t"], [
        ([con("a", 0, v("u")), v("v"), v("w"), con("a", 1, v("z"))], "y"),
        ([v("u"), con("a", 1, v("v")), v("w"), v("z")], "l"),
        ([v("u"), v("v"), con("option", 0, con("a", 0, v("w"))), v("z")], "m"),
        ([v("u"), v("v"), v("w"), con("a", 0, con("a", 0))], "o"),
        ([v("u"), v("v"), v("w"), v("z")], "g")],
        y=["tuple", ["y1", "y2", "y3"]], y1=L("f.r0.u"), y2=L("f.r0.w"), y3=L("f.r0.z"), l=L("f.r1.u"), m=L("f.r2.u"), o=L("f.r3.u"),
        g=["call", "f", ["g1", "g2", "g3", "g4"]], g1=L("f.r4.u"), g2=L("f.r4.v"), g3=L("f.r4.w"), g4=["case", "a", 1, "g5"], g5=L("f.r4.z"))}, selection=("d", "k", 1))
D["a-failure-after-two-rejected-heads-names-three-arguments"] = doc("vector", {"n": 1, "m": 2, "c": ["case", "a", 2, 1, "n"]}, "n", [["a", 2]], {
    "d": body(["p"], "x", x=["call", "f", ["x1", "x2", "x3"]], x1=L("d.p"), x2=["literal", "c"], x3=["literal", "m"]),
    "f": ruled(["q", "r", "s"], [([v("u"), con("a", 0, v("w")), v("z")], "y"), ([v("u"), v("w"), con("a", 0, v("z"))], "k")], y=L("f.r0.u"), k=L("f.r1.u"))})
D["report-a-head-that-is-too-short"] = doc("short", {"n": 1}, "n", [], {
    "d": body(["p"], "x", x=L("d.p")), "f": ruled(["q", "r"], [([v("u"), v("w")], "y"), ([v("u")], "k")], y=L("f.r0.u"), k=L("f.r1.u"))}, selection=("d", "x", 1))
if __name__ == "__main__":
    for name, d in D.items():
        open(sys.argv[1] + "/" + name + ".json", "wb").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
    print(len(D), "documents")

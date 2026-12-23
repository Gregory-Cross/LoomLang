"""Do the rebuilt old helpers have the author's archived old prices? Runs the BASE evaluator. argv[1] = folder of unpacked archives."""
import sys, json, random, collections
from common0373 import *
A = sys.argv[1] + "/"; plant = len(sys.argv) > 2
grid = [json.loads(l) for l in open(A + "break-even")]; grid = [g for g in grid if "old" in g]
print("grid rows complete", len(grid), collections.Counter(g["helper"] for g in grid))
r = random.Random(373); bad = n = 0; lib = old("library"); newl = new("library")
if plant: lib["program"]["definitions"]["nmul"] = polymul()
for h in ("nmul", "ladder", "frac_rem"):
    rows = [g for g in grid if g["helper"] == h]; k = 5 + (4 if h == "ladder" else 0)  # wrapper: entry, call, and per argument local+literal+get
    for g in r.sample(rows, 25):
        args = (g["a"], g["b"]) + ((1,) if h == "ladder" else ())
        for doc, exe, prof, want in ((lib, BASE, "a3b-pair", g["old"]), (newl, DRAFT, "a4-pair", g["new"])):
            q = run(exe, start(at(doc, h), args, prof)); wrap = sum(4 + max(1, i.bit_length()) for i in range(len(args)))
            got = [q["W"] - 2 - wrap, q["C"], q["n"] - 2 - 3 * len(args)]; n += 1
            if got != want: bad += 1; print("DIFF", h, args, prof, got, want) if bad < 6 else None
print("helper runs", n, "different", bad)
chk = {(x["kind"], x["id"]): x for x in map(json.loads, open(A + "checkers"))}
for fam, ids in (("poly", "P00"), ("snf", "P00"), ("prime", "p2"), ("pell", "positive-2"), ("pell", "negative-2")):
    d = json.load(open(A + "sample-%s-%s-e4-input" % (fam, ids))); o = old(fam)
    d2 = json.loads(json.dumps(d)); d2["program"] = o["program"]; d2["context"]["descriptors"]["profile"] = "a3b-pair"; d2["grant"] = dict(W=10**9, C=10**9)  # the sample grant is exactly the new price
    x = run(BASE, d2); y = run(DRAFT, d); w = chk[fam, ids]
    print(fam, ids, "old", x["value"], [x["W"], x["C"], x["n"]], "archived", w["old"]["value"], w["old"]["cost"], x["ops"] == w["old"]["rows"], "| new", [y["W"], y["C"], y["n"]], "archived", w["new"]["cost"], y["value"] == x["value"])

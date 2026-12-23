"""python3 -B ledger.py SELFCHECK-start.json NATIVE-LOGS-FOLDER > ledger.out
The author's ledger of runs, read as data: every table named there is rebuilt here from its name; answer and price must be those of my interpreter."""
import collections, glob, json, sys
from tables import *
doc = json.load(open(sys.argv[1])); M = Model(doc); N = named(); r = collections.Counter(); ids = collections.Counter(); byt = 0
def build(i):
    k, *a = i.split("-"); n = [int(x) for x in a if x.isdigit()]
    if k == "cell" and a != ["tuple"]: return edit(P, [(*n, 1 - P[n[0]][n[1]])])
    if k == "badbit": return edit(P, [(*n, 2)])
    if k == "pair": return sym(P, [(*n, 1 - P[n[0]][n[1]])])
    if k == "plant": return sym(P, [(x, y, n[0]) for x, y in itertools.combinations(n[1:], 2)])
    return {"cell-tuple": edit(P, [(0, 1, ())]), "shape-short": P[:16], "shape-long": P + (P[0],), "row-short": (P[0][:-1],) + P[1:], "row-long": (P[0] + (0,),) + P[1:], "row-natural": (0,) + P[1:], "input-natural": 0,
     "lone-red": N["red four (13, 14, 15, 16) alone"], "lone-blue": N["blue four (13, 14, 15, 16) alone"], "renamed-positive": rename(P, [1, 0] + list(range(2, 17))), "baseline": P}.get(i)
for f in sorted(glob.glob(sys.argv[2] + "/*.jsonl")):
    for l in open(f):
        q = json.loads(l); byt += q["bytes"]; ids[q["id"], q["observer"]] += 1; t = build(q["id"])
        if t is None: r["not rebuilt: " + q["id"]] += 1; continue
        good = M.run(t) == ("return", q["result"], *q["paid_pair"], q["paid"]) and q["result"] == right(t) and q["exit"] == 0
        r["agrees" if good else "DIFFERS " + q["id"]] += 1
        if q["id"] == "pair-00-01": s = edit(P, [(1, 0, 0)]); print("planted: only the entry (1,0) changed ->", "agrees" if M.run(s) == ("return", q["result"], *q["paid_pair"], q["paid"]) else "DIFFERS")
print(dict(r), "lines", sum(ids.values()), "repeated ids", sum(v > 1 for v in ids.values()), "bytes", byt)

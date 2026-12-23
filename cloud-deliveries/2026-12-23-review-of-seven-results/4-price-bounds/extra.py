"""Three small questions. 1: the control 'reserved-param' with and without a dangling local. 2: the real size limit of a document. 3: the lean rule on the 1000 delivered 'cut' programs: own box when refusals are followed event by event, against the delivered price."""
from common import *
from ten_shapes import doc
def say(n, d):
    raw = enc(d); r = actual(raw); print(n, "| evaluator", r[0], str(r[2])[:110], "|", [(e or ("A " + A(raw, p)[0] + " B " + B(raw, p)[0])) for p, e in (proof(raw, "a"), proof(raw, "b"))])
d = json.loads(doc(0)); d["program"]["definitions"]["main"]["parameters"] = ["entry"]; say("reserved name, locals still read main.p (the author's control)", d)
for s in d["program"]["definitions"]["main"]["sites"].values():
    if s == ["local", "main.p"]: s[1] = "main.entry"
say("reserved name, locals read main.entry", d)
for n in (90000, 99000, 101000): d = json.loads(doc(0)); d["context"]["build"] = "x" * n; say("document with one label of %d characters" % n, d)
M = [json.loads(l) for i in range(20) for l in __import__("gzip").decompress(__import__("base64").b64decode(open("%s/archives/NATIVE-%03d.gz.b64" % (sys.argv[1], i), "rb").read())).splitlines()]
T = {"exact": 0, "interval": 0, "outside": 0}; ex = 0
for i in range(9, 10000, 10):
    d = json.loads(doc(i)); W, C = d["grant"]["W"], d["grant"]["C"]; S = d["program"]["definitions"]["main"]["sites"]; k = d["pool"][[S[s[2][1]][1] for s in S.values() if s[0] == "prim"][0]]; x = d["pool"][d["admissions"]["h"]]
    a, b = bits(x), bits(k); m = max(a, b); w = a + b + 3 * (m + 1) + 4 * bits(2 * (a + b + 2)); xs = (0, 1) if a == 1 else (1 << a - 1, (1 << a) - 1)
    box = set()                                            # paid triples at the ends of the input's width class
    for c in range(bits(xs[0] + k), bits(xs[1] + k) + 1):
        p = [min(W, 4), 0, min(W, 4)]
        if W >= 4 + w and C >= c: p = [4 + w, c, 5]
        box.add(tuple(p))
    lo = [min(p[j] for p in box) for j in range(3)]; hi = [max(p[j] for p in box) for j in range(3)]; q = M[i]["paid"]
    T["outside" if not all(l <= v <= u for l, v, u in zip(lo, q, hi)) else "exact" if lo == hi else "interval"] += 1; ex += hi[0] - q[0]
print("lean rule on 1000 cut programs:", T, "excess of upper W", ex, "(delivered: 35022)")

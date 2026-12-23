"""random_programs.py FROM TO [plant]: own random programs. Evaluator's price against both proofs; own check of all four verdicts. plant: narrows every bound by one unit in work, to see the judge fail."""
from gen import *
import collections, time, resource
resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
lo, hi = int(sys.argv[1]), int(sys.argv[2]); plant = len(sys.argv) > 3
st = collections.Counter(); v = collections.Counter(); why = collections.Counter(); bad = []; exact = [0, 0]; n = 0; forms = collections.Counter(); wide = 0; more = collections.Counter(); slow = 0
for i in range(lo, hi):
    d = make(i); raw = enc(d); run = actual(d); st[run[0]] += 1; adm = run[0] not in ("tool", "pre-entry"); t = time.time()
    if run[0] == "tool": why[" evaluator: " + " ".join(run[2].split()[:3])] += 1
    for w in "ab":
        c, e = proof(raw, w)
        if c is None: v[(w, "admitted" if adm else "not admitted", e.split()[0])] += 1; why[w + " " + e[:60]] += 1; continue
        ra, rb = A(raw, c)[0], B(raw, c)[0]; v[(w, "admitted" if adm else "not admitted", "checkA " + ra, "checkB " + rb)] += 1
        if not adm: continue
        b = c["bounds"]
        if plant: b = {"prefix": [[b["prefix"][0][0] + 1] + b["prefix"][0][1:], b["prefix"][1]], "result_width": b["result_width"]}
        n += 1; wide += b["prefix"][0] != b["prefix"][1]; exact["ab".index(w)] += b["prefix"][0] == b["prefix"][1] == list(run[1])
        if "CONDITIONAL" in (ra, rb) and not judge(b, run): bad.append((i, w, b, run))
        if w == "a" and wide and c["bounds"]["prefix"][0] != c["bounds"]["prefix"][1]:   # other inputs of the same widths: same claim, other runs
            for k in (1, 2):
                d2 = make(i, k); q = actual(d2); c2, e2 = proof(enc(d2), "b")
                if q[0] in ("tool", "pre-entry"): more["not admitted"] += 1; continue
                if c2 is None: more[e2.split()[0]] += 1; continue
                more["judged"] += 1; more["other price"] += q != run; more["same claim"] += c2["bounds"] == proof(raw, "b")[0]["bounds"]
                if not judge(c2["bounds"], q): bad.append((i, k, c2["bounds"], q))
    slow = max(slow, time.time() - t)
    if adm:
        for D in d["program"]["definitions"].values():
            for s in D["sites"].values(): forms[s[0] + ("." + s[1] if s[0] == "prim" else "")] += 1
print("programs", hi - lo, "runs", dict(st)); print("verdicts", {" ".join(k): x for k, x in sorted(v.items())})
print("reasons", dict(why.most_common(14))); print("sites in admitted programs", dict(forms))
print("bounds judged", n, "with an interval", wide, "exact a/b", exact, "slowest proof+checks %.2f s" % slow); print("other inputs of the same widths", dict(more))
print("FALSE ACCEPTED BOUNDS", len(bad), bad[:3])

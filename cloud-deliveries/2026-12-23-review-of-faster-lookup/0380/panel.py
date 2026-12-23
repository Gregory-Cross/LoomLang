"""panel.py REF SHARED DRAW PREDICTIONS STEP: the author's drawn programs (unpacked from the delivery's archives) in this machine and,
with the profile changed to a3b-pair and L dropped, in the reference evaluator. Every STEP-th program."""
import sys, json, collections; sys.dont_write_bytecode = True
sys.path[:0] = [sys.argv[2], __file__.rsplit("/", 1)[0]]; import ref; from turns import *
c = collections.Counter(); S = collections.defaultdict(int)
for i, (a, b) in enumerate(zip(open(sys.argv[3]), open(sys.argv[4]))):
    if i % int(sys.argv[5]): continue
    d = json.loads(a)["doc"]; p = json.loads(b); q = json.loads(json.dumps(d)); q["context"]["descriptors"]["profile"] = "a3b-pair"; q["grant"].pop("L")
    x = ref.run(sys.argv[1], q); w, e = ref_trace(ref.records(x[1])); c["programs"] += 1
    c["records same"] += differ(Machine(q, "all", "last").run(), w, e) is None
    for hold in ("scope", "last"):
        for arm, his in (("none", "base"), ("scc", "scc"), ("all", "all")):
            m = Machine(d, arm, hold).run(); h = p[hold].get(his) or p[hold].get("group")
            for mine, k in ((d["grant"]["W"] - m.W, "W"), (d["grant"]["C"] - m.C, "C"), (m.E, "E"), (m.maxR, "maxR"), (m.maxV, "maxV"), (m.peak, "peak"), (m.need, "need")): 
                c["%s %s" % (k, "equal" if mine == h[k] else "DIFFERENT")] += 1
                if mine != h[k] and c[k + " DIFFERENT"] < 3: print(p["key"], hold, arm, k, mine, h[k])
            S[hold, p["cycle"], arm, "R"] += m.maxR; S[hold, p["cycle"], arm, "peak"] += m.peak; S[hold, p["cycle"], "n"] += 1
print(dict(c))
for h in ("scope", "last"):
    for k in (2, 3, 4): n = S[h, k, "n"] // 3; print(h, k, n, {(a, q): round(S[h, k, a, q] / n, 3) for q in ("R", "peak") for a in ("none", "scc", "all")})

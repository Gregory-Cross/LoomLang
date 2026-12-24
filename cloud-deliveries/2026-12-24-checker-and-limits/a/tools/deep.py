"""python3 deep.py CHECKER.py CORPUS.pickle : for each start that gets a no for 64 frames, what the image does."""
import collections, json, pickle, sys
import probe, panel
from probe import lab
ck = probe.load(sys.argv[1]); c = collections.Counter()
rows = [(w, r) for w, r, t, _ in pickle.load(open(sys.argv[2], "rb")) if t] + [panel.fresh(s) for s in range(7300001, 7301001) if s % 5 in (2, 3)]
for w, raw in rows:
    d = json.loads(raw)
    if not isinstance(d["batch"], str): continue
    t = lab.text(raw)
    if b"depth guard" not in ck.examine(t, d, "ordinary")[1][:200]: continue
    e = lab.reference(raw, "ordinary", 10); im, _ = lab.build(raw, t); g = lab.run(im, probe.a1_emit.prepare(raw, "ordinary")[1])
    c["fresh" if w.startswith("fresh") else "stored", "evaluator " + str(e[0]), "image exit %s" % g[0], lab.verdict(e, g)] += 1
for k, n in c.items(): print(n, *k)

"""python3 -B compare.py SELFCHECK-0306.json SELFCHECK-0268.json few_fours.out > compare.out
The two starts side by side on this review's tables, in my interpreter (its totals are compared with the evaluator in the other outputs)."""
import collections, json, sys
from tables import *
A, B = (json.load(open(p)) for p in sys.argv[1:3]); few = [tuple(tuple(map(int, r)) for r in l.split()[3].split("/")) for l in open(sys.argv[3]) if l.startswith("T ")]
rng = random.Random(3)
sets = {"named": list(named().items()), "few fours, renamed": [("few", rename(t, rng.sample(range(17), 17))) for t in few for _ in range(20)], "mutants": [mutant(rng) for _ in range(2000)], "author's 5487 and baseline": list(author())}
for name, d in (("0306", A), ("0268", B)):
    print("==", name, "sites", sum(len(q["sites"]) for q in d["program"]["definitions"].values()), "definitions", len(d["program"]["definitions"]), "bytes", len(json.dumps(d, separators=(",", ":"))) + 1, "right table:", Model(d).run(P))
    m = Model(d); W = 0
    for s, ts in sets.items():
        r = collections.Counter(); w = 0
        for k, t in ts:
            x, g = right(t), m.run(t); w += g[2]
            r[("right" if x else "wrong table"), "ends " + g[0], "none" if g[1] == NONE else g[1]] += 1
        print("  %-28s %s  work in all %d" % (s, dict(r), w))
    print("  wrong tables of 'named' not answered 0:", [(k, "none" if m.run(t)[1] == NONE else m.run(t)[:2]) for k, t in sets["named"] if not right(t) and m.run(t)[1] != 0])

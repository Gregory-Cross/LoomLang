"""python3 walks.py CHECKER.py FIRST N : from the emitter's text of a drawn program through 60 tried changes of cells (attack.py's change: two cells become one, change places,
one row goes elsewhere, everywhere at once), keeping each that has a yes for this start. The end of each walk is compiled and run on five offers of the start.
A yes for an offer must be the evaluator's and the image's record."""
import collections, json, random, sys
from concurrent.futures import ProcessPoolExecutor
import probe, attack
from probe import lab
ck = probe.load(sys.argv[1])
def one(seed):
    d = attack.odd(seed); raw = lab.raw(d); r = random.Random(seed); c = collections.Counter(); bad = []
    try: g = lab.text(raw).decode()
    except Exception: return c, bad
    if len(g) > 25000 or not ck.examine(g.encode(), d)[0]: return c, bad
    start = g
    for _ in range(60):
        try: h = attack.change(r, g)
        except Exception: c["no change"] += 1; continue
        if h == g: continue
        c["tried"] += 1
        if ck.examine(h.encode(), d)[0]: g = h; c["kept"] += 1
    if g == start: return c, bad
    c["walked"] += 1
    for o in attack.offers(d):
        v, rows = probe.probe(ck, lab.raw(o), g.encode()); c[v] += 1
        if v == "HOLE": bad.append((seed, o["grant"], [x[:260] for x in rows])); open(f"walk-{seed}.c", "w").write(g); open(f"walk-{seed}.json", "wb").write(lab.raw(o))
    return c, bad
if __name__ == "__main__":
    a, n = int(sys.argv[2]), int(sys.argv[3]); t = collections.Counter(); bad = []
    with ProcessPoolExecutor(3) as p:
        for c, b in p.map(one, range(a, a + n)): t += c; bad += b
    print(dict(t)); print(len(bad), "to look at"); [print(*b) for b in bad[:12]]

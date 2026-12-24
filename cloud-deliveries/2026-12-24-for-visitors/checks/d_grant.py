"""D: does the allowance cover right evidence, wrong evidence of the right shape, and odd values? Prices from the evaluator."""
import sys; sys.path.insert(0, '.'); from prices import *; sys.path.insert(0, str(next(H.parents[1].glob("2026*0639*")))); from allowance_colour639 import pair, grant_if_evidence
def make(n, k, p):
    c = [rnd.randrange(k) for _ in range(n)]; q = sorted(rnd.sample(range(n), k))
    for i, a in enumerate(q): c[a] = i
    r = [0]*n
    for i in range(n):
        for j in range(i):
            if c[i] != c[j] and (rnd.random() < p or (i in q and j in q)): r[i] |= 1 << j; r[j] |= 1 << i
    return [n, k, r, c, q]
def go(x):
    r = shelf("21-colours/program.json", "value", x); w, c = pair(x[0], x[1]); return r["result"], r["W"]/w, r["C"]/c
ok = []; bad = []
for t in range(60):
    n = rnd.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 16, 20]); k = rnd.randrange(min(n, 1), min(n, 7)+1)
    x = make(n, k, rnd.random()); assert grant_if_evidence(x); ok.append(go(x)+(n, k))
    if not n: continue
    y = json.loads(json.dumps(x)); i = rnd.randrange(n)
    w = rnd.randrange(5)
    if w == 0: y[2][i] ^= 1 << rnd.randrange(n)
    elif w == 1: y[3][i] = rnd.randrange(k+1)
    elif w == 2 and k: y[4][rnd.randrange(k)] = rnd.randrange(n+1)
    elif w == 3: y[1] = min(n, k+1); y[4] = (y[4]+[n-1])[:y[1]]
    else: y[2] = [rnd.getrandbits(n) for _ in range(n)]
    bad.append(go(y)+(n, k))
print("right evidence:", len(ok), "answers", {r[0] for r in ok}, "largest part of the allowance: W %.3f C %.3f" % (max(r[1] for r in ok), max(r[2] for r in ok)), "smallest W %.3f" % min(r[1] for r in ok))
import collections; print("changed evidence:", len(bad), dict(collections.Counter(r[0] for r in bad)), "largest part: W %.3f C %.3f" % (max(r[1] for r in bad), max(r[2] for r in bad)))
for name, x in (("first input", json.loads((H/"examples/21-colours/input-1.json").read_text())["data"]), ("Nevada", json.loads((H/"examples/21-colours/input-2.json").read_text())["data"]), ("a colour of 60 digits", [3, 3, [6, 5, 3], [0, 1, 10**60], [0, 1, 2]]), ("a row of 60 digits", [3, 3, [6, 5, 10**60], [0, 1, 2], [0, 1, 2]])):
    print(name, pair(x[0], x[1]), go(x))

"""python3 -B hidden_twos.py REF SELFCHECK-0306.json SELFCHECK-0268.json > hidden_twos.out
The nastiest wrong table: symmetric, diagonal 0, all sums 8, no four of 0s and no four of 1s, but some cells are 2. Only the test 'cell < 2' can
refuse it. Found by a walk (seed fixed, bounded), then run on the evaluator; planted fault: the same program with that test always yes must say 1."""
import copy, sys
A, B = sys.argv[2:4]; sys.argv = [sys.argv[0], sys.argv[1], A, "/dev/null", "none", "0", "0"]
from evaluate import *
MASK = [[(17 * i + j) for i, j in itertools.combinations(q, 2)] for q in FOUR]
def cost(t):
    f = [x for r in t for x in r]; n = 0
    for m in MASK:
        x = f[m[0]]
        n += x < 2 and all(f[k] == x for k in m)
    return n
rng = random.Random(2); t = P; c = None; steps = 0; best = 99; end = 200000
while steps < end:
    steps += 1; a, b, x, y = rng.sample(range(17), 4)
    if t[a][b] < 2 and t[x][y] < 2 and t[b][x] > 0 and t[y][a] > 0:
        u = sym(t, [(a, b, t[a][b] + 1), (x, y, t[x][y] + 1), (b, x, t[b][x] - 1), (y, a, t[y][a] - 1)])
        if not any(2 in r for r in u): continue
        k = cost(u)
        if c is None or k <= c + (rng.random() < .03): t, c = u, k
        best = min(best, k)
        if k == 0: break
print("steps", steps, "of at most", end, "fewest fours", best)
if best == 0:
    print("/".join("".join(map(str, r)) for r in t)); print("sums", set(map(sum, t)), "symmetric", all(t[i][j] == t[j][i] for i in range(17) for j in range(17)), "cells 2:", sum(r.count(2) for r in t), "my checker", right(t))
    print("0306 program", Model(doc).run(t), "evaluator", go(with_table(doc, t)))
    d = copy.deepcopy(doc); s = d["program"]["definitions"]["validate_row"]["sites"]; s["s16"] = ["literal", "n3"]
    print("planted, cell < 3 instead of < 2: evaluator", go(with_table(d, t)))
    doc2 = json.load(open(B)); doc["batch"] = doc2["batch"]; print("0268 review start", Model(doc2).run(t), "evaluator", go(with_table(doc2, t)))

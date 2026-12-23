"""python3 -B search_part.py REF SELFCHECK-start.json > search_part.out
The search alone, without the sum test in front: main becomes clique(g, colour, 0,0,0,0,0). Every four-set alone in a table of the other colour must
give 1, with one of its six pairs taken out 0 (my interpreter, all of them; evaluator, a sample). Then a planted fault: candidates start at 1.
At the end: tables with exactly one four in each colour (sums free), found by joining the last point anew, given to the unchanged program."""
import copy, sys
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "/dev/null", "none", "0", "0"]
from evaluate import *
def only(c, start=0):
    d = copy.deepcopy(doc); s = d["program"]["definitions"]["main"]["sites"]; keep = {"s%d" % k: s["s%d" % k] for k in range(22, 30)}
    keep["s24"] = ["literal", "n%d" % c]; keep["s29"] = ["literal", "n%d" % start]
    d["program"]["definitions"]["main"].update(sites=keep, root="s22"); return d
def alone(q, c, out=None):
    e = set(itertools.permutations(q, 2)) - set(itertools.permutations(out, 2) if out else ())
    return tuple(tuple(0 if i == j else c if (i, j) in e else 1 - c for j in range(17)) for i in range(17))
def sweep(name, start):
    r = collections.Counter()
    for c in (0, 1):
        m = Model(only(c, start))
        for q in FOUR:
            r["four alone", m.run(alone(q, c))[1]] += 1
            for p in itertools.combinations(q, 2): r["a pair less", m.run(alone(q, c, p))[1]] += 1
    print(name, dict(r), flush=True)
sweep("interpreter:", 0); sweep("planted fault, candidates start at 1:", 1)
rng = random.Random(5); n = 0; r = collections.Counter()
for c in (0, 1):
    d = only(c); m = Model(d)
    for q in rng.sample(FOUR, 40):
        for w, t in ((1, alone(q, c)), (0, alone(q, c, rng.choice(list(itertools.combinations(q, 2)))))):
            g = go(with_table(d, t)); r["as expected and equal to the interpreter" if same(g, w, m.run(t)) else "DIFF"] += 1
print("evaluator:", dict(r), flush=True)
M = Model(doc); got = {}; r = collections.Counter()            # the last point of the right table joined anew in each of the 2^16 ways
tri = [[sum(1 << x for x in q) for q in itertools.combinations(range(16), 3) if P[q[0]][q[1]] == P[q[0]][q[2]] == P[q[1]][q[2]] == c] for c in (0, 1)]
for A in range(1 << 16):
    k = (sum(not A & q for q in tri[0]), sum(A & q == q for q in tri[1])); r[k] += 1
    if sum(k) < 3 and k not in got: got[k] = tuple(P[i][:16] + (A >> i & 1,) for i in range(16)) + (tuple(A >> i & 1 for i in range(16)) + (0,),)
print("last point joined in 65536 ways, (blue fours, red fours) -> how many:", {k: r[k] for k in sorted(r, key=sum)[:12]}); assert all(tuple(fours(t)) == k for k, t in got.items())
for k, t in sorted(got.items()): print(k, "sums", sorted(map(sum, t)), "program", M.run(t), "evaluator", go(with_table(doc, t)), "both searches alone", [Model(only(c)).run(t)[1] for c in (0, 1)])

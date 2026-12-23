"""usage: guards_second.py AUTHOR shard shards guards.log...   Second, wider look for a FALSE class at every loss that guards.py
called 'lax' or 'same': legal symmetric 2x2 forms only. Points: A in [-2,2]^3, x in [-2,2]^2. Factors: 5 forms, h,k in 0..1,
T with diagonal 0..1, corner 0..1, lower -1..1, w in [-1,1]^2, modes 0, 1, 3. Hits are confirmed on the reference evaluator."""
from guards import *
import guards
sh, N = int(sys.argv[2]), int(sys.argv[3]); t0 = time.time()
R = [json.loads(l) for f in sys.argv[4:] for l in open(f) if l[0] == '[']; R = [r for r in R if len(r) > 4 and r[3] in ('lax', 'same')]
W = []
for a, b, d in itertools.product(range(-2, 3), repeat=3):
    A = [[a, b], [b, d]]; W += [((2, zm(A), 2, zv(x)), decide(A)) for x in itertools.product(range(-2, 3), repeat=2)]
for a, b, d in ((0,0,0), (1,0,1), (-1,0,0), (-1,0,1), (1,1,1)):
    A = [[a, b], [b, d]]; c = decide(A)
    for h, k, t0_, t1, u, l in itertools.product((1, 0), (1, 0), (1, 0), (1, 0), (0, 1), (0, 1, -1)):
        for w in itertools.product((-1, 0, 1), repeat=2):
            for m, x in ((0, ()), (1, (0, 1)), (1, (1, -1)), (3, (0, 1))): W.append(((2, zm(A), m, (h, k, zm([[t0_, u], [l, t1]]), zv(w), zv(x))), c))
W.sort(key=lambda p: size(p[0])); P0 = machine(); assert all(answer(run(P0, v)) == valid(v) for v, _ in W)
found = 0; mine = [r for i, r in enumerate(R) if i % N == sh]
for r in mine:
    q = mutate(*r[:3]); P = machine(q); hit = None; endless = 0
    for v, c in W:
        x = run(P, v); a = answer(x); endless += x[0] == 'stop-work'
        if a is not None and a != c: hit = v, a, c; break
        if endless > 5: break
    if hit: found += 1; y = native(start(q, POOL, DECL, hit[0], 10**6, 10**6)); print(*r[:3], 'was', r[3], r[4], '|', text(hit[0]), 'says', hit[1], 'true', hit[2], 'reference', y[1], flush=True)
print('looked at', len(mine), 'inputs', len(W), 'unsound after all', found, 'seconds', round(time.time() - t0))

"""A-f.1 of the page on whole runs, at every L from 0 to a little above the most: python3 -B plateau.py N
and the statements of Plateau.lean, with two that it lacks, on every list of up to 5 requests from 1 to 5."""
import itertools, sys
import blind, gen
def run(d, L): d["grant"]["L"] = L; return blind.run(d)
starts = runs = refused = 0
for i in range(int(sys.argv[1])):
    d, r = gen.draw(i); full = run(d, 10 ** 9); M = full["largest_alive"]
    if M > 80: continue
    req = [v + c + g for v, c, g, _ in full["checks"]]; starts += 1; seen = {}
    for L in range(M + 3): seen[L] = run(d, L); runs += 1
    for L, x in seen.items():
        k = next((j for j, q in enumerate(req) if q > L), None)
        if k is None: assert {**x} == {**full}, i; continue
        refused += 1; m = max(req[:k], default=0); F = req[k]
        assert x["end"] == {"stop": {"axis": "live"}} and x["largest_alive"] == m and len(x["checks"]) == k + 1, (i, L)
        for L2, y in seen.items():
            same = y["events"] == x["events"] and y["end"] == x["end"]
            assert same == (m <= L2 < F), (i, L, L2)
    if M: assert sum(seen[M - 1]["checks"][-1][:3]) == M and req.index(M) == len(seen[M - 1]["checks"]) - 1, i
print("starts", starts, "runs", runs, "refused", refused, ": A-f.1 holds, and outside [M,F) the run is another one")
def scan(L, xs):
    for i, x in enumerate(xs):
        if x > L: return xs[:i], x
    return xs, None
n = 0
for k in range(6):
    for xs in itertools.product(range(1, 6), repeat=k):
        M = max(xs, default=0)
        for L in range(8):
            assert (scan(L, xs) == (xs, None)) == (M <= L); n += 1                      # complete_iff
            p, F = scan(L, xs)
            if F: 
                m = max(p, default=0)
                for L2 in range(8): assert (scan(L2, xs) == (p, F)) == (m <= L2 < F)    # refusal_plateau, and its converse (not in the file)
        if M: assert scan(M - 1, xs) == (xs[:xs.index(M)], M)                           # one less than M (not in the file)
print("lists x limits", n, ": all right")

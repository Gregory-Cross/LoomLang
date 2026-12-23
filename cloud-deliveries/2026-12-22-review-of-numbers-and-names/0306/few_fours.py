"""python3 -B few_fours.py SECONDS > few_fours.out
Looks for tables with ALL sums 8 (so the sum test passes) and as few one-coloured fours as possible: (blue, red) = (0,1), (1,0), (1,1).
Random walk by switches, seed fixed; a pair not found is reported 'capped', which is no proof that there is none."""
import sys, time
from tables import *
def main():
    rng = random.Random(306); end = time.time() + float(sys.argv[1]); best = {}; steps = 0
    one = {}
    for a in range(17):                                              # all switches from the right table: 1 step away
        for b in range(17):
            for c in range(17):
                for d in range(17):
                    if len({a, b, c, d}) == 4 and P[a][b] and P[c][d] and not P[a][c] and not P[b][d]:
                        t = sym(P, [(a, b, 0), (c, d, 0), (a, c, 1), (b, d, 1)])
                        if t not in one: one[t] = tuple(fours(t))
    from collections import Counter
    print("tables one switch away from the right one:", len(one), " (blue fours, red fours) -> how many:", dict(sorted(Counter(one.values()).items())))
    for t, n in one.items(): best.setdefault(n, t)
    goal = [(0, 1), (1, 0), (1, 1)]
    while time.time() < end and any(g not in best for g in goal):
        t = P
        for _ in range(rng.randrange(2, 12)): t = switch(rng, t)
        g = rng.choice([g for g in goal if g not in best]); cost = lambda n: abs(n[0] - g[0]) + abs(n[1] - g[1]); n = fours(t)
        for _ in range(1500):
            u = switch(rng, t); m = fours(u); steps += 1
            if cost(m) <= cost(n) + (rng.random() < .05): t, n = u, m
            best.setdefault(tuple(n), t)
            if tuple(n) == g or time.time() > end: break
    for g in goal: print("exactly", g, "found" if g in best else "NOT FOUND (capped)")
    print("steps", steps, "sums all 8:", all(sum(r) == 8 for t in best.values() for r in t))
    for g in sorted(best, key=sum)[:12]: print("T", g[0], g[1], "/".join("".join(map(str, r)) for r in best[g]))
main()

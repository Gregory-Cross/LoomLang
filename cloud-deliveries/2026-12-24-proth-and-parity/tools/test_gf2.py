"""Every system with n, m < 6 (60 random each): the finder's answer is checked against brute force."""
import random, sys
import gf2
bad = t = 0
for n in range(6):
    for m in range(6):
        for s in range(60):
            r = random.Random(s * 100 + n * 10 + m); rows = [r.getrandbits(n + 1) for _ in range(m)]
            solvable = any(gf2.check(n, rows, 0, w) for w in range(2 ** n))
            k, w = gf2.find(n, rows); t += 1
            bad += not gf2.check(n, rows, k, w) or k != (not solvable)
print(t, "systems, wrong", bad); sys.exit(bad > 0)

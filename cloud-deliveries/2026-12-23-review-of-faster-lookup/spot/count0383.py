"""Own count of 0383's grammar: every tree is really built, as text, and put into a set. usage: count0383.py [MAXSIZE]"""
import sys
from functools import lru_cache
@lru_cache(None)
def T(b, n):          # trees of n written sites under b bindings
    if n < 1: return ()
    if n == 1: return tuple(["0", "1", "2", "<>"] + ["v%d" % i for i in range(b)])
    o = ["%s(%s)" % (u, x) for x in T(b, n - 1) for u in ("len", "t1", "c.0", "c.1", "add2", "sub2", "cmp2")]
    for i in range(1, n - 1):
        j = n - 1 - i
        o += ["%s(%s,%s)" % (u, x, y) for x in T(b, i) for y in T(b, j) for u in ("add", "sub", "cmp", "get", "t2")] + ["let(%s,%s)" % (x, y) for x in T(b, i) for y in T(b + 1, j)]
    for i in range(1, n - 2):
        for j in range(1, n - 1 - i):
            k = n - 1 - i - j
            for x in T(b, i):
                for y in T(b + 1, j): o += ["of%d(%s,%s,else %s)" % (a, x, y, z) for a in (0, 1) for z in T(b, k)] + ["of(%s,%s,%s)" % (x, y, z) for z in T(b + 1, k)]
    return tuple(o)
for n in range(1, int(sys.argv[1]) + 1 if sys.argv[1:] else 6):
    core = list(T(1, n)) + ["%s call %s" % (f, x) for x in T(1, n - 2) for f in ("plain", "rule")] + ["two rules call " + x for x in T(1, n - 3)]
    print(n, len(core), len(set(core)))

"""Each rule of each kernel against every pair of values (0..7 ends, and tuples / cases / wide intervals) with a tariff typed here from EDITION.md E3-b; plus the tables' extremes. Counts: boxes, boxes that miss a value (must be 0), boxes wider than needed.
plant: my own tariff for compare one unit dearer, to see it fail."""
from common import *
import itertools, collections
pl = len(sys.argv) > 1; h = lambda v: bits(v) if type(v) is int else 1; NONE = ("c", "option", 0, ("t", ()))
def T(op, x, y):                       # (work, construction), result: lines of the table in E3-b
    if type(x) is not int or type(y) is not int:
        return h(x) + h(y) + 1, 0, NONE
    a, b = h(x), h(y); m = max(a, b); p = bits(2 * (a + b + 2))
    if op == "add": return a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y), x + y
    if op == "sub": return a + b + a + 4 * p + 2 * (m + 1), bits(max(0, x - y)), max(0, x - y)
    return a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0) + pl, 2, ("c", "order", 0 if x < y else 1 if x == y else 2, ("t", ()))
def G(t, i):
    if type(t) is int or t[0] != "t" or type(i) is not int: return h(t) + h(i) + 1, 0, NONE
    return (2 + bits(i), 0, t[1][i]) if i < len(t[1]) else (h(t) + h(i) + 1, 0, NONE)
def N(t): return (1 + bits(len(t[1])), bits(len(t[1])), len(t[1])) if type(t) is tuple and t[0] == "t" else (h(t) + 1, 0, NONE)
def inn(v, D):
    for s in D:
        if s[0] == "n":
            if type(v) is int and s[1] <= v <= s[2]: return True
        elif type(v) is not int and v[0] == s[0]:
            if s[0] == "t" and len(v[1]) == len(s[1]) and all(map(inn, v[1], s[1])): return True
            if s[0] == "c" and v[1:3] == s[1:3] and inn(v[3], s[3]): return True
    return False
S = [(("n", l, u), list(range(l, u + 1))) for l in range(8) for u in range(l, 8)]
F = frozenset; E = ("t", ())
def both(s):                           # shape for A (sorted tuples) and B (frozensets)
    if s[0] == "n": return s, s
    if s[0] == "t": q = [both(x) for x in s[1]]; return ("t", tuple((a,) for a, b in q)), ("t", tuple(F([b]) for a, b in q))
    a, b = both(s[3]); return ("c", s[1], s[2], (a,)), ("c", s[1], s[2], F([b]))
O = [(E, [E]), (("t", (("n", 1, 3),)), [("t", (k,)) for k in (1, 2, 3)]), (("t", (("n", 0, 1), ("n", 9, 9), ("n", 2, 5))), [("t", (a, 9, c)) for a in (0, 1) for c in (2, 3, 4, 5)]), (("c", "q", 2, ("n", 4, 9)), [("c", "q", 2, k) for k in range(4, 10)])]
C = collections.Counter()
def test(name, vals, ra, rb):
    for who, (R, P) in (("A", ra), ("B", rb)):
        lo = tuple(min(v[k] for v in vals) for k in (0, 1)); hi = tuple(max(v[k] for v in vals) for k in (0, 1)); C[name, who, "boxes"] += 1
        if not (P[0][0] <= lo[0] and P[0][1] <= lo[1] and P[1][0] >= hi[0] and P[1][1] >= hi[1] and P[0][2] == P[1][2] == 1 and all(inn(v[2], R) for v in vals)): C[name, who, "MISSES A VALUE"] += 1
        elif (P[0][:2], P[1][:2]) != (lo, hi): C[name, who, "wider than needed"] += 1
def kb(outs): u = kernel_b.Kernel.either(None, [(R, P, None) for R, P in outs]); return u[0], u[1]
X = S + O
for (x, xs), (y, ys) in itertools.product(X, X):
    kernel_a.reset(); kernel_b.reset(); (xa, xb), (ya, yb) = both(x), both(y); kind = "" if x[0] == y[0] == "n" else " wrong kind"
    for op in ("add", "sub", "compare"): test(op + kind, [T(op, v, w) for v in xs for w in ys], kernel_a.prim(op, (xa,), (ya,))[:2], kb([kernel_b.arith(op, xb, yb)]))
    test("get", [G(v, w) for v in xs for w in ys], kernel_a.getop((xa,), (ya,))[:2], kb([kernel_b.fetch(xb, yb)]))
for x, xs in X: kernel_a.reset(); kernel_b.reset(); a, b = both(x); test("length", [N(v) for v in xs], kernel_a.lengthop((a,))[:2], kb([kernel_b.size(b)]))
# wide intervals: ends of width classes, sampled values
r = random.Random(4); pts = sorted({max(0, (1 << k) + d) for k in range(0, 40, 3) for d in (-1, 0, 1)})
for _ in range(4000):
    l, u = sorted(r.sample(pts, 2)); s, t = sorted(r.sample(pts, 2)); xs = [v for v in pts if l <= v <= u] + [r.randint(l, u) for _ in range(4)]; ys = [v for v in pts if s <= v <= t] + [r.randint(s, t) for _ in range(4)]
    kernel_a.reset(); kernel_b.reset()
    for op in ("add", "sub", "compare"): test(op + " wide", [T(op, v, w) for v in xs for w in ys], kernel_a.prim(op, (("n", l, u),), (("n", s, t),))[:2], kb([kernel_b.arith(op, ("n", l, u), ("n", s, t))]))
for k, v in sorted(C.items()): print("%-20s %s %-18s %d" % (*k, v))

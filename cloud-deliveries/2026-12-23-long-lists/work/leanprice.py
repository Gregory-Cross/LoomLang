"""leanprice.py EVALUATOR: the price that lean/BuildList.lean states, worked out here, beside runs of the program itself."""
import sys, kit, programs as P, measure
from kit import L
b = lambda n: max(1, n.bit_length())
def sub_(x, y): a, c = b(x), b(y); return 2 * a + c + 4 * b(2 * (a + c + 2)) + 2 * (max(a, c) + 1), b(max(x - y, 0))
def cost(i):
    w, c = sub_(i, 1); pair = (b(i) + 1 + 2 + 1, 3)
    return (2 + 1 + b(i) + 1) + (2 + w) + (2 + pair[0]) + (1 + 2) + 1, c + 3 + 2
def price(n):
    t = [cost(n - j) for j in range(n)]
    return 1 + 3 + sum(x[0] for x in t) + (2 + 2 + b(0)) + 1, sum(x[1] for x in t)
P.PROGRAMS["build"] = ({"main": (("n",), ("call", "upto", "n", L(P.NIL))), "upto": P.upto}, P.CH, lambda n: n, lambda n: P.deep(P.rng(n)))
bad = [n for n in list(range(40)) + [63, 64, 65, 200] for r in [measure.one("build", n, sys.argv[1])] if (r["W"], r["C"]) != price(n)]
print("44 sizes, prices that differ:", bad); sys.exit(bool(bad))

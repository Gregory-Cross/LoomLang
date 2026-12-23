"""Prices: own interpreter against the author's table, the author's bound recomputed, scale of the ladder."""
import collections, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mutate import battery
run = build(PROGRAM)
LOOPS = {"edgesValid", "maskLoop", "potLoop", "edgesFinite", "edgesForward", "walk"}; D = PROGRAM["definitions"]
def K(d): return len(D[d]["sites"]) + sum(K(k[1]) for k in D[d]["sites"].values() if k[0] == "call" and k[1] not in LOOPS)
Ks = {d: K(d) for d in LOOPS | {"check"}}; print("K", Ks)
def big(x): return max(map(big, x), default=1) if type(x) is tuple else h(x)
def bound(x):
    n, m, b = x[0], len(x[3]), big(x); B = b + w(3*n + max(m, 5) + 1) + 2; q = w(4*B + 4)
    A = max(5*B + 3 + 4*q, 4*B + 4 + 4*q, 3*B + 4, 2*B + 3)
    E = 1 + Ks["check"] + (m+1)*(Ks["edgesValid"] + Ks["edgesForward"] + Ks["edgesFinite"]) + 2*(n+1)*Ks["maskLoop"] + (n+1)*Ks["potLoop"] + 3*(n+1)*Ks["walk"]
    return E*A, E*max(B, 4), E
worst = [0, 0, 0]; count = collections.Counter(); over = []
for kind, x, _ in battery(21, 1500, 20):
    r, *p = run(x); ok = decode(r) is not None
    shape = type(x) is tuple and len(x) == 5 and type(x[0]) is int and type(x[3]) is tuple
    if not shape: count["no n or m: bound says nothing"] += 1; continue
    b = bound(x); count["accepted" if ok else "refused"] += 1
    if any(a > c for a, c in zip(p, b)): over.append((x, p, b))
    if ok: worst = [max(u, a / c) for u, a, c in zip(worst, p, b)]
    if p[1] > p[0]: over.append(("C>W", x, p))
print("bound", dict(count), "above it", len(over), over[:1], "largest share of the bound W,C,E", [round(u, 3) for u in worst])
def ladder(n):
    l = lambda i: i % 5 - 2; E = []
    for i in range(1, n):
        E.append((i, i+1, l(i)))
        if i + 2 <= n: E.append((i, i+2, l(i) + l(i+1) + 1))
    d = [0, 0]
    for i in range(1, n): d.append(d[-1] + l(i))
    one = (1,) * n; path = tuple(2*i - 1 for i in range(1, n))
    return graph(n, 1, n, E, (0, one, one, tuple(map(pair, d[1:])), path)), ("shortest", d[n])
TABLE = {8: (24035, 1489, 5044), 16: (53780, 3551, 10644), 32: (117778, 8160, 21808), 64: (252840, 18375, 44148), 128: (538928, 40811, 88828),
         256: (1134324, 89665, 178212), 512: (2373470, 195298, 356944), 1024: (4950552, 422441, 714420), 1965: (9995631, 868989, 1371437), 1966: None}
for n, t in TABLE.items():
    x, d = ladder(n); r, *p = run(x); assert decode(r) == d == valid(x)
    print("ladder", n, *p, "as in PRICES.md" if tuple(p) == t else "over ten million" if t is None and p[0] > 10**7 else "DIFFERENT")
panel = json.load(open(PKG + "/PANEL.json")); tup_ = lambda v: tuple(map(tup_, v)) if type(v) is list else v
for r in panel["primary"]: print(r["name"], *run(tup_(r["root"])))

"""Reviewer's arithmetic: theorems, author's cost rows (LOW, WALKS, DENSITY, CASES), alternative tariff. usage: model_check.py AUTHOR_DIR"""
import json, sys, os
import mini; from shapes import *
D = sys.argv[1]; rd = lambda f: [json.loads(x) for x in open(os.path.join(D, f))]
def cost(defs, arg, body_only=True):
    m = Machine(defs); v = m.start("d", arg); return v, [m.w - 1, m.c, m.n - 1, m.prims]   # without the entry event
# theorems
def spec(x, a): return a >= 1 and ((x == 0 and a == 1) or (x > 0 and 2 ** (a - 1) <= x < 2 ** a))
N = 1 << 14; bad = 0
for x in list(range(N)) + EDGE:
    ok = [a for a in range(1, 100) if spec(x, a)]; bad += ok != [bits(x)]
print("WidthTotal+WidthUnique: x<2^14 and edges, a<100: bad", bad)
bad = n = 0
for x in list(range(1, 1 << 16)) + [e + d for e in EDGE for d in (0, 1, 2**31, 2**32) if e + d]:
    i = next(i for i in range(200) if x >> i & 1); z = x ^ (x - 1); n += 1
    bad += not (z == 2 ** (i + 1) - 1 and bits(z) == i + 1 and x & z == 1 << i and x & (x - 1) == x - 2 ** i and spec(z, i + 1))
print("XorLowWidth, singleton, clear-lowest:", n, "values, bad", bad)
bad = sum(bits(x ^ x) != 1 for x in range(8)); print("plant: XorLowWidth with i instead of i+1 fails at x=1:", not spec(1 ^ 0, 0))
print("at x=0 the unguarded low_x gives", cost(low_x, 0)[0], "; index-low(0) =", ex_low(0)[2], "; index-low(2) =", ex_low(2)[2], "(same answer)")
# author's rows
bad = 0
for r in rd("LOW.jsonl"):
    x = r["x"]; got = {}
    v, c = cost(old_b, x); c = [c[0] - 3, c[1], c[2] - 3, c[3]]   # the caller's two operands and call
    got["B"] = c; vs = [v]
    for k, d in (("width-xor", low_x), ("width-singleton", low_s), ("index-low", low_d)): v, got[k] = cost(d, x); vs.append(v)
    bad += got != r["arms"] or vs != [r["i"]] * 4
print("LOW.jsonl: 255 rows, 4 arms, [W,C,events,primitives]: bad", bad)
bad = low = 0
for r in rd("WALKS.jsonl"):
    a, ca = cost(walk_mask, r["x"]); b, cb = cost(walk_list, lst(r["positions"])); cb[3] = 0
    bad += not (a == b == lst(r["positions"]) and ca == r["mask"] and cb == r["cons"]); low += ca[0] <= cb[0] or ca[1] <= cb[1]
print("WALKS.jsonl: 256 rows, both walks: bad", bad, "; masks where the mask walk is not dearer:", low)
bad = 0
for r in rd("DENSITY.jsonl"):
    n, k = r["n"], r["k"]; s = list(range(k)) if r["where"] == "low" else list(range(n - k, n)); x = sum(1 << i for i in s)
    a, ca = cost(walk_mask, x); b, cb = cost(walk_list, lst(s)); cb[3] = 0
    bad += not (a == b and ca == r["mask"] and cb == r["cons"] and r["mask_initial_C"] == bits(x) and r["tuple_initial_C"] == k + 1 and r["labels_plus_tuple_C"] == k + 1 + sum(map(bits, s)))
print("DENSITY.jsonl: 32 rows: bad", bad)
bad = nv = 0; kinds = {}
for r in rd("CASES.jsonl"):
    if r["kind"] == "natural": w, c, a = ex_width(r["operand"])
    else: w, c, a = 2, 0, "none"
    bad += r["invoice"] != [w, c]
    for v in r["variants"]:
        nv += 1; W, C = v["grant"]; hk = v["hook"]
        if hk == "before-quote": e = ("host-stop", None, [0, 0], [W, C])
        elif w > W: e = ("work", None, [0, 0], [W, C])
        elif c > C: e = ("construction", None, [0, 0], [W, C])
        elif hk == "hold": e = ("host-stop", None, [0, 0], [W, C])
        elif hk == "commit": e = ("host-stop", None, [w, c], [W - w, C - c])
        else: e = ("return", a, [w, c], [W - w, C - c])
        kinds[(hk, e[0])] = kinds.get((hk, e[0]), 0) + 1
        bad += (v["end"], v["result"], v["debit"], v["remaining"]) != e
print("CASES.jsonl:", nv, "variants, bad", bad, {"%s/%s" % k: v for k, v in kinds.items()})
# claims from sums, and the alternative tariff
for alt in (False, True):
    mini.ALT = alt; lt = eq = gt = 0; tot = {}
    for x in range(1, 256):
        v, b = cost(old_b, x); b = [b[0] - 3, b[1]]; X = cost(low_x, x)[1]; S = cost(low_s, x)[1]; I = cost(low_d, x)[1]
        lt += X[0] < b[0]; eq += X[0] == b[0]; gt += X[0] > b[0]
        for n, q in (("B", b), ("X", X), ("S", S), ("I", I)): t = tot.setdefault(n, [0, 0]); t[0] += q[0]; t[1] += q[1]
    print("width priced", "(a+u,u)" if alt else "(1+u,u)", ": X<B", lt, "X=B", eq, "X>B", gt, tot)
mini.ALT = False
# does "lowest index at least 1 means X is cheaper than B" hold beyond 8 digits?
flip = None; wins = 0
for a in range(2, 3000):
    x = (1 << (a - 1)) | 2; b = cost(old_b, x)[1][0] - 3; X = cost(low_x, x)[1][0]
    if X >= b and flip is None: flip = (a, b, X)
    wins += X < b
print("index 1, x = 2^(a-1)+2, a = 2..2999: X cheaper", wins, "of 2998; first width a where it is not (a, B, X):", flip)
# initial construction thresholds
bad = 0
for x in range(1 << 12):
    a, k = bits(x), x.bit_count()
    bad += (a < k + 1) != (k > a - 1) or (a < 5 * k) != (k / a > 1 / 5) or (a < k + 1) != (k == a)
print("thresholds a<k+1 iff k=a, and a<5k: x<4096, bad", bad)
# the table walk, edition 3 only
tw = table_walk(8); win = tie = lose = 0; ex = None
for x in range(256):
    s = [i for i in range(8) if x >> i & 1]; v, c = cost(tw, x); w, q = cost(walk_list, lst(s)); assert v == w == lst(s) and c[1] == q[1]
    win += c[0] < q[0]; tie += c[0] == q[0]; lose += c[0] > q[0]
    if c[0] < q[0] and ex is None: ex = (x, c[:2], q[:2])
print("table walk of an 8-digit mask against the list walk, W (C is equal): lower", win, "equal", tie, "higher", lose, "; first lower", ex, "; all 8:", cost(tw, 255)[1][:2], cost(walk_list, lst(range(8)))[1][:2])
# width in edition 3 today
print("x  proposed (W,C)  with argument share  E3 loop (W,C) without entry")
for x in EDGE: a = bits(x); u = bits(a); v, c = cost(width_loop, x); assert v == a; print(x, (1 + u, u), (a + u, u), tuple(c[:2]))

"""The tables of this review (library). named(): each with the reason it is wrong; author(): the author's families rebuilt from their description;
switches(rng): tables with all sums 8; mutant(rng): random changes."""
import itertools, random
from model import *
P = paley(); lst = lambda t: [list(r) for r in t]; tup = lambda t: tuple(tuple(r) if type(r) is list else r for r in t)
def edit(t, ch):
    a = lst(t)
    for i, j, x in ch: a[i][j] = x
    return tup(a)
def sym(t, ch): return edit(t, [y for i, j, x in ch for y in ((i, j, x), (j, i, x))])
def rename(t, p): return tuple(tuple(t[p[i]][p[j]] for j in range(17)) for i in range(17))
def switch(rng, t):
    """edges ab, cd out, ac, bd in: symmetric, every sum kept"""
    while 1:
        a, b, c, d = rng.sample(range(17), 4)
        if t[a][b] and t[c][d] and not t[a][c] and not t[b][d]: return sym(t, [(a, b, 0), (c, d, 0), (a, c, 1), (b, d, 1)])
def named():
    n0 = lambda c: next((i, j) for i in range(17) for j in range(17) if P[i][j] == c and i != j)
    R = {"right": P, "colours exchanged": tuple(tuple(int(i != j and not P[i][j]) for j in range(17)) for i in range(17))}
    R.update({"16 rows": P[:16], "16 x 16": tuple(r[:16] for r in P[:16]), "18 rows, first repeated": P + (P[0],), "18 rows, last empty": P + ((),), "0 rows": (), "1 row": (P[0],),
     "row 0 without its end": (P[0][:-1],) + P[1:], "row 16 with one 0 more": P[:16] + (P[16] + (0,),), "row 16 of 34": P[:16] + (P[16] * 2,), "all rows with one 0 more": tuple(r + (0,) for r in P),
     "row 16 a natural": P[:16] + (17,), "row 16 none": P[:16] + (NONE,), "table inside a tuple": (P,), "17 times the table": (P,) * 17, "offered natural 17": 17, "offered natural 1": 1, "offered none": NONE,
     "all rows equal": (P[0],) * 17, "all 0": ((0,) * 17,) * 17, "all 1": ((1,) * 17,) * 17,
     "cell a tuple (1)": edit(P, [(0, 1, (1,))]), "cell the empty tuple": edit(P, [(0, 0, ())]), "cell none": edit(P, [(3, 3, NONE)]), "cell order.1": edit(P, [(0, 1, Case(("order", 1, ())))]),
     "cell 2^64": edit(P, [(0, 1, 2 ** 64)]), "cell 10^300": edit(P, [(0, 1, 10 ** 300)])})
    # the sums are 8 in every row from here on
    r0 = [j for j in range(17) if P[0][j]]; z0 = [j for j in range(1, 17) if not P[0][j]]
    R["sums 8: 2 for 1+1"] = edit(P, [(0, r0[0], 2), (0, r0[1], 0)])
    R["sums 8: 2 for 1+1, both ways"] = sym(P, [(0, 1, 2), (0, 2, 0), (1, 2, 0)])
    a = [[0] * 17 for _ in range(17)]
    for i in range(17): a[i][(i + 1) % 17] = 8
    R["sums 8: one 8 a row"] = tup(a)
    a = [[0] * 17 for _ in range(17)]
    for i in range(17):
        for d in (1, 2, 15, 16): a[i][(i + d) % 17] = 2
    R["sums 8: 2s, symmetric"] = tup(a)
    R["sums 8: diagonal 8, else 0"] = tuple(tuple(8 * (i == j) for j in range(17)) for i in range(17))
    R["sums 8: a diagonal 1"] = edit(P, [(0, 0, 1), (0, r0[0], 0)])
    R["sums 8: pair 0,1 out, 0 and 1 marked on the diagonal, symmetric"] = sym(P, [(0, 1, 0), (0, 0, 1), (1, 1, 1)])
    R["sums 8: row 0 moved"] = edit(P, [(0, r0[0], 0), (0, z0[0], 1)])
    lo = [j for j in range(16) if P[16][j]]; no = [j for j in range(16) if not P[16][j]]
    R["sums 8: only below the diagonal, row 16"] = edit(P, [(16, lo[0], 0), (16, no[0], 1)])
    R["sums 8: only above the diagonal, row 0"] = edit(P, [(0, r0[3], 0), (0, z0[4], 1)])
    R["sums 8: row 1 shifted"] = (P[0], P[1][1:] + P[1][:1]) + P[2:]
    R["sums 8: rows 3 and 4 exchanged"] = P[:3] + (P[4], P[3]) + P[5:]
    R["sums 8: turned tournament"] = tuple(tuple(int((j - i) % 17 in range(1, 9)) for j in range(17)) for i in range(17))
    R["sums 8: circle 1,2,3,4"] = tuple(tuple(int((j - i) % 17 in (1, 2, 3, 4, 13, 14, 15, 16)) for j in range(17)) for i in range(17))
    # one four alone in the other colour
    for q in ((0, 1, 2, 3), (13, 14, 15, 16)):
        e = {p for p in itertools.permutations(q, 2)}
        R["red four %s alone" % (q,)] = tuple(tuple(int((i, j) in e) for j in range(17)) for i in range(17))
        R["blue four %s alone" % (q,)] = tuple(tuple(int(i != j and (i, j) not in e) for j in range(17)) for i in range(17))
    return R
def author():
    yield "right", P
    for i in range(17):
        for j in range(17): yield "cell", edit(P, [(i, j, 1 - P[i][j])]); yield "badbit", edit(P, [(i, j, 2)])
    for i, j in itertools.combinations(range(17), 2): yield "pair", sym(P, [(i, j, 1 - P[i][j])])
    for q in FOUR:
        for c in (0, 1): yield "plant", sym(P, [(i, j, c) for i, j in itertools.combinations(q, 2)])
    N = named()
    for k in ("16 rows", "18 rows, first repeated", "row 0 without its end", "offered natural 1", "red four (13, 14, 15, 16) alone", "blue four (13, 14, 15, 16) alone"): yield k, N[k]
    yield "row 0 one more", (P[0] + (0,),) + P[1:]
    yield "row 0 a natural", (0,) + P[1:]
    yield "cell-tuple", edit(P, [(0, 1, ())])
def mutant(rng):
    """(kind, table): random change of a randomly renamed right table"""
    p = list(range(17)); rng.shuffle(p); t = rename(P, p); k = rng.choice(["rename", "cells", "pairs", "switch", "row-swap", "row-move", "value", "kind", "length", "diag"])
    i, j = rng.sample(range(17), 2)
    if k == "cells": t = edit(t, [(rng.randrange(17), rng.randrange(17), rng.randrange(2)) for _ in range(rng.randrange(1, 4))])
    if k == "pairs":
        for _ in range(rng.randrange(1, 4)): a, b = rng.sample(range(17), 2); t = sym(t, [(a, b, rng.randrange(2))])
    if k == "switch":
        for _ in range(rng.randrange(1, 4)): t = switch(rng, t)
    if k == "row-swap": a = list(t); a[i], a[j] = a[j], a[i]; t = tuple(a)
    if k in ("row-move", "value", "diag"):
        one = rng.choice([x for x in range(17) if t[i][x]]); two = rng.choice([x for x in range(17) if t[i][x] and x != one]); z = rng.choice([x for x in range(17) if not t[i][x] and x != i])
        t = edit(t, {"row-move": [(i, one, 0), (i, z, 1)], "value": [(i, one, 0), (i, two, 2)], "diag": [(i, one, 0), (i, i, 1)]}[k])
    if k == "kind": t = edit(t, [(i, j, rng.choice([(), (0,), (1,), NONE, Case(("order", 1, ())), 2 ** 40]))])
    if k == "length": a = list(t); a[i] = rng.choice([a[i][:-1], a[i] + (0,), a[i][:j], a[i] + a[j], ()]); t = tuple(a)
    return k, t

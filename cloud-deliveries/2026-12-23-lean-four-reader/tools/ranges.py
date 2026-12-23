#!/usr/bin/env python3
"""ranges.py [WIDTH]: two sentences on the digits read that Digits.lean doesn't prove, tried on all pairs of numbers up to WIDTH digits.
(a) equal headers and equal digits in the ranges give the same RANGES; (b) equal headers and equal digits in the ranges of the SIZE pass alone
give the same quote (work, construction). Table and prices written again from OPERATIONS.md and the table in Digits.lean."""
import sys
W = int(sys.argv[1]) if len(sys.argv) > 1 else 6
w = lambda n: max(1, n.bit_length())
cols = lambda a, b: [(0, 0, a - 1), (1, 0, b - 1)]
def bitw(a, b, t, c):
    size = [(s, min(t, v) - 1, c - 1) for s, v in ((0, a), (1, b)) if min(t, v) >= c]
    return size, [(0, 0, min(c, a) - 1), (1, 0, min(c, b) - 1)]
def digits(op, x, y):
    a, b = w(x), w(y)
    if op in ("add", "sub"): return cols(a, b), cols(a, b)
    if op == "compare": d = w(x ^ y) - 1; return None, ([(0, a - 1, d), (1, a - 1, d)] if a == b else [])
    if op == "and": return bitw(a, b, min(a, b), w(x & y))
    if op == "or": return bitw(a, b, max(a, b), w(x | y))
    if op == "xor": return bitw(a, b, max(a, b), w(x ^ y))
    if op == "shl": return [(1, b - 1, 0)] + ([(0, 0, 0)] if a == 1 else []), ([] if x == 0 else [(0, 0, a - 1)])
    if op == "shr": return ([(1, b - 1, 0)], [] if a <= y else [(0, y, a - 1)]) if b <= w(a) else (None, [])
    if op == "mul": c = w(x * y); return cols(a, b), cols(min(a, c), min(b, c))
    if y == 0: return None, None
    if a < b: return None, [(0, a - 1, 0)]
    d = [(0, a - 1, 0), (1, b - 1, 0)] + ([] if x // y == 0 else [(1, 0, b - 1)]); return d, d
def cons(op, x, y):                                            # the work follows from the headers in all rows, but for the row itself
    return {"add": lambda: w(x + y), "sub": lambda: w(max(0, x - y)), "compare": lambda: 2, "and": lambda: w(x & y), "or": lambda: w(x | y), "xor": lambda: w(x ^ y),
            "shl": lambda: w(x << y), "shr": lambda: w(x >> y), "mul": lambda: w(x * y), "divmod": lambda: 3 if y == 0 else 3 + w(x // y) + w(x % y)}[op]()
def places(rs): return [(s, i) for s, p, q in rs or [] for i in range(min(p, q), max(p, q) + 1)]
bad = {}
N = 2 ** W; seen = 0
for op in "add sub compare and or xor shl shr mul divmod".split():
    groups = {}
    for x in range(N):
        for y in range(N): groups.setdefault((w(x), w(y), x == 0, y == 0), []).append((x, y))
    for g in groups.values():
        for x, y in g:
            size, stage = digits(op, x, y)
            whole, first = places((size or []) + (stage or [])), places(size)
            val = lambda n, m, ps: [((n, m)[s] >> i) & 1 for s, i in ps]
            mine, part = val(x, y, whole), val(x, y, first)
            for u, v in g:
                seen += 1
                if val(u, v, whole) == mine and digits(op, u, v) != (size, stage): bad.setdefault((op, "a"), (x, y, u, v))
                if val(u, v, first) == part and cons(op, u, v) != cons(op, x, y): bad.setdefault((op, "b"), (x, y, u, v))
print(f"{seen} pairs of pairs, widths up to {W}; counterexamples: {bad or 'none'}")

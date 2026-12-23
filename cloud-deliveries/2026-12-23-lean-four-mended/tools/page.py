#!/usr/bin/env python3
"""Tables E4-b of the page of edition 4, written down from its words, beside the Lean text.

    page.py FILE     FILE is the output of events.lean, one line for each operation and pair of numbers

A line of FILE: op x y row work cons lo hi value size stage. Exit 1 on a difference or if a row is missing."""
import collections, sys

bits = lambda n: max(1, n.bit_length())


def low(b): return 0 if b == 1 else 2 ** (b - 1)


def spec(op, x, y):
    a, b = bits(x), bits(y)
    m, n = max(a, b), min(a, b)
    p = bits(2 * (a + b + 2))
    u, l = 2 ** b - 1, low(b)
    both = [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")]
    row = op + ".natural"
    if op in ("and", "or", "xor"):
        v = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
        R = n if op == "and" else m
        T, g, c = 4 * p, R + 1, bits(v)
        S = {"and": {a} if a == b else set(range(1, n + 1)), "or": {m}, "xor": {m} if a != b else set(range(1, max(1, a - 1) + 1))}[op]
        size = [(i, min(R, w) - 1, c - 1, "column") for i, w in ((1, a), (2, b)) if min(R, w) >= c]
        stage = [(i, 0, min(c, w) - 1, "column") for i, w in ((1, a), (2, b))]
    elif op == "mul":
        v = x * y
        R, T, g, c = a + b, 8 * p, 2 * (a * b + a + b), bits(v)
        S = {1, m} if n == 1 else {a + b - 1, a + b}
        size, stage = both, [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]
    elif op == "shl":
        v = x * 2 ** y
        R = a + u
        T, g, c = 4 * bits(2 * (R + 2)), b + 1 + R, 1 if x == 0 else a + y
        S = set(range(a + l, a + u + 1)) if a >= 2 else {1, 2} if b == 1 else {1} | set(range(1 + l, 2 + u))
        size = [(2, b - 1, 0, "amount")] + ([(1, 0, 0, "zero-test")] if a == 1 else [])
        stage = [(1, 0, a - 1, "copy")] if x else []
    elif op == "shr":
        v = x // 2 ** y if y < a else 0               # x < 2^a, so nothing is left
        near = b <= bits(a)
        T = 4 * bits(2 * (a + 2))
        R = max(1, a - l) if near else 1
        g, c = (b + R, max(1, a - y)) if near else (1, 1)
        S = set(range(max(1, a - u), max(1, a - l) + 1)) if near else {1}
        size = [(2, b - 1, 0, "amount")] if near else None
        stage = [(1, y, a - 1, "copy")] if y < a else []
    elif y == 0:
        row, v, R, T, g, c, S, size, stage = "divmod.zero", (0, x), 3, 0, 1, 3, {3}, None, None
    else:
        q = 0                                    # by subtraction of multiples, not by the machine's division
        r = x
        for i in range(a, -1, -1):
            if r >= y << i: r -= y << i; q += 1 << i
        v, R = (q, r), a + 4
        if a < b:
            row, T, g, c, S, size, stage = "divmod.short", 8 * p, 2 * R, a + 4, {a + 4}, None, [(1, a - 1, 0, "remainder-emission")]
        else:
            B, K = b + 1, a - b + 1
            row, T, g, c = "divmod.funded", B + 8 * p, 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3, 3 + bits(q) + bits(r)
            S = {a + 4} if b == 1 else set(range(5, R + 1))
            size = stage = [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")] + ([(2, 0, b - 1, "subtract")] if q else [])
    w = a + b + R + T + g
    assert c in S and c <= R, (op, x, y)
    show = lambda l: "null" if l is None else ";".join(",".join(map(str, r)) for r in l) or "[]"
    return " ".join([row, *map(str, (w, c, min(S), max(S))), "%d,%d" % v if op == "divmod" else str(v), show(size), show(stage)])


rows, bad, n = collections.Counter(), 0, 0
for line in open(sys.argv[1], encoding="utf-8"):
    op, x, y, rest = line.rstrip("\n").split(" ", 3)
    want = spec(op, int(x), int(y))
    n += 1
    rows[want.split()[0]] += 1
    if want != rest:
        bad += 1
        if bad < 6: print("page", want, "\nLean", rest, "\n  for", op, x, y)
print(f"{n} events, {bad} differ;", dict(rows))
sys.exit(bad > 0 or len(rows) != 9 or n == 0)

#!/usr/bin/env python3
"""The sets S of table E4-b against counting: every pair of numbers of at most 6 digits. For divmod.funded also the sharper set."""
import collections, itertools
bits = lambda n: max(1, n.bit_length())
nums = {w: [n for n in range(64) if bits(n) == w] for w in range(1, 7)}
got = collections.defaultdict(set)
for a, b in itertools.product(nums, nums):
    for x in nums[a]:
        for y in nums[b]:
            for op, v in (("and", x & y), ("or", x | y), ("xor", x ^ y), ("mul", x * y), ("shr", x >> y), ("shl", x << y)): got[op, a, b].add(bits(v))
            if y and a >= b: got["div", a, b].add(3 + bits(x // y) + bits(x % y))
def S(op, a, b):
    m, n, u, l = max(a, b), min(a, b), 2 ** b - 1, 0 if b == 1 else 2 ** (b - 1)
    R = lambda i, j: set(range(i, j + 1))
    if op == "and": return {a} if a == b else R(1, n)
    if op == "or": return {m}
    if op == "xor": return {m} if a != b else R(1, max(1, a - 1))
    if op == "mul": return {1, m} if n == 1 else {a + b - 1, a + b}
    if op == "shl": return R(a + l, a + u) if a > 1 else {1, 2} if b == 1 else {1} | R(1 + l, 1 + u)
    if op == "shr": return R(max(1, a - u), max(1, a - l)) if b <= bits(a) else {1}
    return {a + 4} if b == 1 else R(max(5, a - b + 4), a + 4) - ({7} if (a, b) == (3, 2) else set())
bad = [k for k in got if got[k] != S(*k)]
print(len(got), "pairs of widths,", len(bad), "sets differ", bad[:5])
raise SystemExit(bool(bad))

"""Reviewer's own price model for edition 3, written from EDITION.md E3-b only (no evaluator, no author file)."""
def bits(n): return max(1, n.bit_length())
def p_(a, b): return bits(2 * (a + b + 2))
def add(x, y):
    a, b = bits(x), bits(y); m = max(a, b)
    return (a + b + m + 1 + 4 * p_(a, b) + 2 * (m + 1), bits(x + y)), x + y
def sub(x, y):
    a, b = bits(x), bits(y); m = max(a, b); r = max(x - y, 0)
    return (a + b + a + 4 * p_(a, b) + 2 * (m + 1), bits(r)), r
def compare(x, y):
    a, b = bits(x), bits(y)
    return (a + b + 3 + 4 * p_(a, b) + 1 + (2 * a if a == b else 0), 2), (0 if x < y else 1 if x == y else 2)
def length(j): return (1 + bits(j), bits(j)), j
def get_inside(i): return (2 + bits(i), 0)
def wrong(*h): return (sum(h) + 1, 0)
EDGE = [0, 1, 2, 3, 4, 2**31 - 1, 2**31, 2**32 - 1, 2**32, 2**32 + 1, 2**63 - 1, 2**63, 2**64 - 1, 2**64,
        2**95 - 1, 2**95, 2**96 - 1, 2**96]

"""Smallest program of the listing's grammar on which comparing equal widths from the low bit gives another answer. Search over arithmetic trees with lets of naturals
(leaves 0, 1, 2 and binders; add, sub, repeated or not), sizes up to 8. Lets of compounds, analyses and calls are not in the search: they are bounded by hand in REVIEW.md."""
import functools
@functools.lru_cache(None)
def vals(env, n):  # naturals some tree of exactly n sites can give
    if n < 1: return frozenset()
    if n == 1: return frozenset({0, 1, 2}) | frozenset(env)
    out = {2 * x for x in vals(env, n - 1)} | {0}
    for i in range(1, n - 1):
        a, b = vals(env, i), vals(env, n - 1 - i)
        out |= {x + y for x in a for y in b} | {max(0, x - y) for x in a for y in b}
        for v in a: out |= vals(tuple(sorted(set(env) | {v})), n - 1 - i)
    return frozenset(out)
def wrong(x, y):
    if x.bit_length() != y.bit_length() or x == y: return False
    d = x ^ y; low = d & -d; return (x < y) != ((x & low) < (y & low))
@functools.lru_cache(None)
def hit(env, n):
    r = []
    for i in range(1, n - 1):
        r += [(x, y, env) for x in vals(env, i) for y in vals(env, n - 1 - i) if wrong(x, y)][:1]
        for v in vals(env, i): r += hit(tuple(sorted(set(env) | {v})), n - 1 - i)[:1]
    return r[:1]
for n in range(3, 10): print("size", n, hit((2,), n), flush=True)

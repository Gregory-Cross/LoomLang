"""Moving k arguments to places 0..k-1. (1) every injective layout, k<=4, in n places; one free place is enough, none is not when there is a cycle.
(2) operands stacked in order above the bindings (the layout the room formula counts): going up from the first, no write hits an unmoved one."""
from itertools import permutations
def cycles_move(src, n):
    s = [None] * n
    for v, p in enumerate(src): s[p] = v
    left = {p: v for v, p in enumerate(src) if p != v}; steps = 0
    while left:
        go = [p for p, v in left.items() if s[v] is None]
        if go: p = go[0]; v = left.pop(p); s[v], s[p] = s[p], None
        else:
            free = [q for q in range(n) if s[q] is None]
            if not free: return None, steps
            p = next(iter(left)); v = left.pop(p); s[free[-1]], s[p] = s[p], None; left[free[-1]] = v
        steps += 1
    return s[:len(src)], steps
tot = stuck = 0
for n in range(1, 7):
    for k in range(1, min(n, 4) + 1):
        for src in permutations(range(n), k):
            got, steps = cycles_move(src, n); tot += 1
            if got is None: assert k == n; stuck += 1
            else: assert got == list(range(k)) and steps <= k + k // 2, (src, got, steps)
print("layouts", tot, "stuck without a free place", stuck)
def up(k, off, order):
    s = [None] * (off + k)
    for v in range(k): s[off + v] = v
    for v in order(k):
        s[v] = s[off + v]
    return s[:k] == list(range(k))
print("stacked, first to last:", all(up(k, o, range) for k in range(1, 9) for o in range(0, 9)), " planted last to first:", all(up(k, o, lambda k: reversed(range(k))) for k in range(1, 9) for o in range(0, 9)))

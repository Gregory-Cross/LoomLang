"""Own check of SHORT-PROOF.md: builds w exactly as Step 1 and 2 say, for every partition of n <= NMAX.
Usage: python3 check_short_proof.py [NMAX] [fault]; faults:
noreverse (blocks never reversed), oneleft (one of the two left blocks of O_k is not reversed)."""
import sys
from fractions import Fraction as F
from collections import Counter

def partitions(n, m=None):
    m = n if m is None else m
    if n == 0:
        yield ()
        return
    for k in range(min(n, m), 0, -1):
        for r in partitions(n - k, k):
            yield (k,) + r

def g(x): return abs(2 * x - 1)

def orbit(k):
    if k == 1: return [F(1)]
    if k == 2: return [F(1, 3)]
    N = 2**k - 1
    return [1 - F(2**i, N) for i in range(1, k)] + [F(1, N)]

def build(p, fault=None):
    size = {}
    for k, m in Counter(p).items():
        for x in orbit(k):
            assert x not in size and x != F(1, 2)
            size[x] = 2 * m if k == 2 else m
    start, s = {}, 0
    for x in sorted(size):
        start[x] = s; s += size[x]
    v = [None] * s
    for x, b in size.items():
        y = g(x)
        assert size[y] == b
        rev = x < F(1, 2)
        if fault == 'noreverse': rev = False
        if fault == 'oneleft' and x.denominator > 3 and x == F(1, x.denominator): rev = False
        for i in range(b):
            v[start[x] + i] = start[y] + (b - 1 - i if rev else i)
    w = [None] * s
    for i, a in enumerate(v): w[a] = i
    return [a + 1 for a in v], [a + 1 for a in w]

def ctype(w):
    seen, t = set(), []
    for i in range(1, len(w) + 1):
        c = 0
        while i not in seen:
            seen.add(i); i = w[i - 1]; c += 1
        if c: t.append(c)
    return tuple(sorted(t, reverse=True))

def inv(w): return sum(w[i] > w[j] for i in range(len(w)) for j in range(i + 1, len(w)))
def maj(w): return sum(j for j in range(1, len(w)) if w[j - 1] > w[j])
def valley(v):
    c = v.index(min(v))
    return all(v[i] > v[i + 1] for i in range(c)) and all(v[i] < v[i + 1] for i in range(c, len(v) - 1))

if __name__ == '__main__':
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    fault = sys.argv[2] if len(sys.argv) > 2 else None
    assert (inv([3, 1, 2]), maj([3, 1, 2])) == (2, 1)   # the two counts do differ on some word
    for k in range(1, 60):                               # the orbits themselves
        o = orbit(k)
        assert len(set(o)) == (1 if k == 2 else k)
        assert all(g(o[i]) == o[(i + 1) % len(o)] for i in range(len(o)))
    total = bad = 0
    for n in range(1, nmax + 1):
        for p in partitions(n):
            v, w = build(p, fault)
            ok = sorted(w) == list(range(1, n + 1)) and valley(v) and ctype(w) == p and inv(w) == maj(w)
            total += 1; bad += not ok
            if not ok and bad <= 2: print('FAIL', p, 'v', v, 'w', w, ctype(w), inv(w), maj(w))
    print(f'nmax={nmax} fault={fault} partitions={total} failures={bad}')
    if nmax >= 6 and not fault: print('example (3,2,1):', build((3, 2, 1)))

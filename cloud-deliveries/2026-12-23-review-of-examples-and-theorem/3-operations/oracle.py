"""Mathematical answers for the libraries of 0316, written from the meaning of each command. Python integers and Fractions only."""
from fractions import Fraction as F
from math import gcd
E = ('t',)
def show(v):
    if isinstance(v, int): return str(v)
    if v[0] == 't': return '⟨' + ','.join(map(show, v[1:])) + '⟩'
    return f'{v[1]}.{v[2]}({show(v[3])})'
isn = lambda v: isinstance(v, int)
isc = lambda v, c: isinstance(v, tuple) and v[0] == 'c' and v[1] == c
ist = lambda v, n: isinstance(v, tuple) and v[0] == 't' and len(v) == n + 1
class Bad(Exception): pass
def dz(v):
    if not isc(v, 'zrow') or not isn(v[3]): raise Bad
    return v[3] if v[2] == 0 else -v[3] - 1
def ez(n): return ('c', 'zrow', 0, n) if n >= 0 else ('c', 'zrow', 1, -n - 1)
def order(a, b): return ('c', 'order', 0 if a < b else 1 if a == b else 2, E)
def divide(a, b):
    if b == 0: return 0, a
    r = a % abs(b); return (a - r) // b, r           # Euclid: 0 <= r < |b|
def integer(v):
    _, _, j, x = v
    if j == 0: return ez(x)
    if j == 1: return ez(-dz(x))
    if j == 7: return abs(dz(x))
    if j == 8:
        try: a, b, q, r = map(dz, x[1:])
        except Bad: return 0
        return int((q, r) == divide(a, b))
    a, b = map(dz, x[1:])
    if j == 4: return order(a, b)
    if j == 6:
        q, r = divide(a, b); return ('t', ez(q), ez(r))
    return ez({2: a + b, 3: a - b, 5: a * b}[j])

out = lambda c, j, x=E: ('c', c, j, x)
class Zero(Exception): pass
def dq(v, canonical=True):
    """Fraction from <integer, denominator>. Bad if malformed or not reduced, Zero if the denominator is 0."""
    if not ist(v, 2) or not isn(v[2]): raise Bad
    n = dz(v[1])
    if v[2] == 0: raise Zero
    if canonical and gcd(abs(n), v[2]) != 1: raise Bad
    return F(n, v[2])
def eq(x): return ('t', ez(x.numerator), x.denominator)
def fraction(v):
    _, _, j, x = v
    try:
        if j == 0: return out('qout', 0, ('t', ez(dz(x)), 1))
        if j == 1: return out('qout', 0, eq(dq(x, False)))
        if j == 2: return out('qout', 0, eq(-dq(x)))
        if j == 7: return out('qout', 0, eq(1 / dq(x)))
        if j == 9: 
            if not (isn(x[1]) and isn(x[2])): raise Bad
            return gcd(x[1], x[2])
        if j in (10, 11):
            if not isn(x): raise Bad
            return out('qout', 0, eq(sum((F(1, k) for k in range(1, x + 1)), F(0))))
        if j in (12, 13):
            try:
                a, b, c, u, w = dq(x[1]), dq(x[2]), dq(x[3], False), dz(x[4]), dz(x[5])
                n, d = dz(x[3][1]), x[3][2]
                return int(u * n + w * d == 1 and c == (a + b if j == 12 else a * b))
            except (Bad, Zero): return 0
        if j == 14:
            a, b, c, d, e, f = (dq(t) for t in x[1:])
            D = a * d - b * c
            if D == 0: return out('qout', 3)
            return out('qout', 0, ('t', eq((e * d - b * f) / D), eq((a * f - e * c) / D), 1))
        a = dq(x[1]); b = dq(x[2])
        if j == 6: return out('qout', 0, order(a, b))
        return out('qout', 0, eq({3: lambda: a + b, 4: lambda: a - b, 5: lambda: a * b, 8: lambda: a / b}[j]()))
    except Bad: return out('qout', 2)
    except (Zero, ZeroDivisionError): return out('qout', 1)

def items(v):
    while True:
        if v == E: return
        if not ist(v, 2): raise Bad
        yield v[1]; v = v[2]
def dp(v):
    p = {}; last = None
    for t in items(v):
        if not ist(t, 2) or not ist(t[1], 3) or not all(map(isn, t[1][1:])): raise Bad
        e = t[1][1:]
        try: c = dq(t[2])
        except Zero: raise Bad
        if c == 0 or (last is not None and e <= last): raise Bad
        p[e] = c; last = e
    return p
def ep(p):
    v = E
    for e in sorted((e for e in p if p[e]), reverse=True): v = ('t', ('t', ('t', *e), eq(p[e])), v)
    return v
def padd(a, b, s=1):
    r = dict(a)
    for e, c in b.items(): r[e] = r.get(e, F(0)) + s * c
    return {e: c for e, c in r.items() if c}
def pmul(a, b):
    r = {}
    for e, c in a.items():
        for f, d in b.items():
            g = tuple(map(sum, zip(e, f))); r[g] = r.get(g, F(0)) + c * d
    return {e: c for e, c in r.items() if c}
def dn(d, v):
    """nested form -> dict on exponent tuples"""
    if d == 0:
        try: return {(): dq(v)}
        except Zero: raise Bad
    p = {}; last = None
    for t in items(v):
        if not ist(t, 2) or not isn(t[1]) or (last is not None and t[1] <= last): raise Bad
        last = t[1]; q = dn(d - 1, t[2])
        if not any(q.values()): raise Bad
        p.update({(t[1],) + e: c for e, c in q.items()})
    return p
def en(d, p):
    if d == 0: return eq(p[()])
    v = E
    for k in sorted({e[0] for e in p}, reverse=True): v = ('t', ('t', k, en(d - 1, {e[1:]: c for e, c in p.items() if e[0] == k})), v)
    return v
def polynomial(v):
    _, _, j, x = v
    ok = lambda y: out('pout', 0, y)
    try:
        if j == 7:
            s = {(0, 0, 0): F(1)}
            for t in items(x):
                if not ist(t, 2): raise Bad
                s = padd(s, pmul(dp(t[1]), dp(t[2])), -1)
            return int(not s)
        if not ist(x, 2): raise Bad
        if j == 6:
            s = dp(x[1])
            for t in items(x[2]):
                if not ist(t, 2): raise Bad
                w = dq(t[1])
                if w <= 0: raise Bad
                g = dp(t[2]); s = padd(s, {e: w * c for e, c in pmul(g, g).items()}, -1)
            return int(not s)
        if j in (8, 9):
            a, b = dn(3, x[1]), dn(3, x[2]); return ok(en(3, padd(a, b) if j == 8 else pmul(a, b)))
        a = dp(x[1])
        if j == 3: c = dq(x[2]); return ok(ep({e: c * d for e, d in a.items()}))
        if j == 4:
            if not ist(x[2], 3): raise Bad
            pt = [dq(t) for t in x[2][1:]]
            return ok(eq(sum((c * pt[0]**e[0] * pt[1]**e[1] * pt[2]**e[2] for e, c in a.items()), F(0))))
        b = dp(x[2])
        if j == 5: return ok(int(a == b))
        return ok(ep([lambda: padd(a, b), lambda: padd(a, b, -1), lambda: pmul(a, b)][j]()))
    except (Bad, Zero): return 0 if j in (6, 7) else out('pout', 1)

def ds(v):
    if not isc(v, 'signed') or not isn(v[3]) or (v[2] == 1 and v[3] == 0): raise Bad
    return -v[3] if v[2] else v[3]
def vec(v, n):
    if not ist(v, n): raise Bad
    return [ds(x) for x in v[1:]]
def system(v):
    try:
        if not ist(v, 5): raise Bad
        m, n, A, b, cert = v[1:]
        if not (isn(m) and isn(n) and ist(A, m)) or not isc(cert, 'certificate'): raise Bad
        A = [vec(r, n) for r in A[1:]]; b = vec(b, m)
        if cert[2] == 0:
            if not ist(cert[3], 2) or not isn(cert[3][1]) or cert[3][1] == 0: raise Bad
            d = cert[3][1]; z = vec(cert[3][2], n)
            r = all(sum(x * y for x, y in zip(row, z)) == d * c for row, c in zip(A, b))
        else:
            y = vec(cert[3], m)
            r = all(sum(A[i][j] * y[i] for i in range(m)) == 0 for j in range(n)) and sum(p * q for p, q in zip(y, b)) != 0
    except Bad: r = False
    return ('c', 'truth', int(r), E)
def answer(kind, v):
    if kind == 'gcd': return show(gcd(v[2], v[3]))
    return show({'integer': integer, 'fraction': fraction, 'polynomial': polynomial, 'system': system}[kind](v))

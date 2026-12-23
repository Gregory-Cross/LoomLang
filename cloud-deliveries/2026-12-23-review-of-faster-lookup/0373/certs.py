"""Own certificates for all families, made here from the definitions (no input of the author's)."""
import math, random
from common0373 import Case, E, z, linked
def pell(d, mode, spoil=None):
    a0 = math.isqrt(d); m, q, a, rows = 0, 1, a0, []; p1, p0, q1, q0 = a0, 1, 1, 0
    while True:
        m = a * q - m; q = (d - m * m) // q; a = (a0 + m) // q; rows.append((m, q, a))
        if a == 2 * a0: break
        p1, p0 = a * p1 + p0, p1; q1, q0 = a * q1 + q0, q1
    odd = len(rows) % 2; x, y = p1, q1; assert x * x - d * y * y == (-1) ** len(rows)
    if mode == 0 and odd: x, y = 2 * x * x + 1, 2 * x * y
    if mode == 2: x = y = 0
    if mode == 0: assert x * x - d * y * y == 1
    return (d, x, y, mode, a0, tuple(rows))
def mm(A, B): return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]
def unimodular(n, r, steps, big):
    I = lambda: [[int(i == j) for j in range(n)] for i in range(n)]
    U, V = I(), I()                          # V = U^-1
    for _ in range(steps):
        i, j = r.sample(range(n), 2) if n > 1 else (0, 0)
        if n == 1: U = [[-U[0][0]]]; V = [[-V[0][0]]]; continue
        k = r.randint(-big, big)
        U[i] = [x + k * y for x, y in zip(U[i], U[j])]
        for row in V: row[j] -= k * row[i]
    assert mm(U, V) == I(); return U, V
def snf(seed, m, n, big=3, steps=4, d0=2):
    r = random.Random(seed); U, Ui = unimodular(m, r, steps, big); V, Vi = unimodular(n, r, steps, big)
    k = min(m, n); q = [r.randint(1, 4) for _ in range(k - 1)]; ds = [d0]
    for x in q: ds.append(ds[-1] * x)
    Dm = [[ds[i] if i == j else 0 for j in range(n)] for i in range(m)]; A = mm(mm(Ui, Dm), Vi); Bm = mm(U, A); assert mm(Bm, V) == Dm
    Z = lambda M: tuple(tuple(map(z, t)) for t in M)
    return (m, n, Z(A), Z(Dm), Z(U), Z(Ui), Z(V), Z(Vi), Z(Bm), tuple(map(z, q)))
def ob(seed, m, n, g):
    """y'A = g q and y'b = g t + r with 0 < r < g: then Ax = b has no integer solution."""
    r = random.Random(seed); y = [1] + [r.randint(-9, 9) for _ in range(m - 1)]
    A = [[r.randint(-30, 30) for _ in range(n)] for _ in range(m)]; q = [r.randint(-9, 9) for _ in range(n)]
    for j in range(n): A[0][j] = g * q[j] - sum(y[i] * A[i][j] for i in range(1, m))
    b = [r.randint(-50, 50) for _ in range(m)]
    while sum(u * v for u, v in zip(y, b)) % g == 0: b[0] += 1
    t, rr = divmod(sum(u * v for u, v in zip(y, b)), g)
    return (m, n, tuple(tuple(map(z, t_)) for t_ in A), tuple(map(z, b)), tuple(map(z, y)), z(g), tuple(map(z, q)), z(t), z(rr))
P = lambda xs: linked(map(z, xs))
def pmul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): c[i + j] += x * y
    return c
def factor(a, b): return (P(pmul(a, b)), Case("claim", 0, (P(a), P(b))))
def eisen(f, p, s): return (P(f), Case("claim", 1, (p, s)))
def modrows(f, rows): return (P(f), Case("claim", 2, linked((p, linked(linked(g) for g in gs)) for p, gs in rows)))
def factors(n):
    r, q = [], 2
    while q * q <= n:
        k = 0
        while n % q == 0: n //= q; k += 1
        if k: r.append((q, k))
        q += 1
    return r + ([(n, 1)] if n > 1 else [])
def pratt(n):
    if n == 2: return Case("pcert", 0, E)
    fs = factors(n - 1); g = 2
    while any(pow(g, (n - 1) // q, n) == 1 for q, _ in fs) or pow(g, n - 1, n) != 1: g += 1
    return Case("pcert", 1, (g, tuple((q, k, (n - 1) // q, pratt(q)) for q, k in fs)))
def prime(n): return (n, Case("claim", 0, pratt(n)))
def composite(n, a, b): return (n, Case("claim", 1, (a, b)))
def fr(a, b):
    g = math.gcd(a, b) or 1; return (z(a // g), b // g)

"""Reviewer's own mathematics, independent of the package: Smith form with transforms by pivoting, the invariant factors by gcds
of minors, solubility over Z by gcds of minors, and the predicates that a certificate must satisfy. Matrices are (rows, m, n)."""
from itertools import combinations
from math import gcd
def eye(n): return [[int(i == j) for j in range(n)] for i in range(n)]
def mul(X, Y, p, q, r): return [[sum(X[i][h] * Y[h][j] for h in range(q)) for j in range(r)] for i in range(p)]
def det(M):
    if not M: return 1
    return sum((-1) ** j * M[0][j] * det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)) if M[0][j])
def minors_gcd(A, m, n, k):
    g = 0
    for R in combinations(range(m), k):
        for S in combinations(range(n), k): g = gcd(g, det([[A[i][j] for j in S] for i in R]))
    return g
def factors(A, m, n):
    """d_1 .. d_min from determinantal divisors alone."""
    out, last = [], 1
    for k in range(1, min(m, n) + 1):
        g = minors_gcd(A, m, n, k) if last else 0
        out.append(g // last if last else 0); last = g
    return out
def soluble(A, b, m, n):
    """A x = b in integers iff rank and gcd of rank-size minors agree with the bordered matrix."""
    M = [A[i] + [b[i]] for i in range(m)]
    for k in range(min(m, n + 1), -1, -1):
        g = minors_gcd(M, m, n + 1, k)
        if g: return minors_gcd(A, m, n, k) == g
def smith(A, m, n):
    """Pivoting. Returns the whole certificate."""
    D = [r[:] for r in A]; U, Ui, V, Vi = eye(m), eye(m), eye(n), eye(n)
    def radd(i, j, s):                                   # row i += s row j
        for M in (D, U): M[i] = [x + s * y for x, y in zip(M[i], M[j])]
        for r in Ui: r[j] -= s * r[i]
    def cadd(i, j, s):                                   # col i += s col j
        for M in (D, V):
            for r in M: r[i] += s * r[j]
        Vi[j] = [x - s * y for x, y in zip(Vi[j], Vi[i])]
    def rswap(i, j):
        for M in (D, U): M[i], M[j] = M[j], M[i]
        for r in Ui: r[i], r[j] = r[j], r[i]
    def cswap(i, j):
        for M in (D, V):
            for r in M: r[i], r[j] = r[j], r[i]
        Vi[i], Vi[j] = Vi[j], Vi[i]
    for k in range(min(m, n)):
        while True:
            nz = [(abs(D[i][j]), i, j) for i in range(k, m) for j in range(k, n) if D[i][j]]
            if not nz: break
            _, i, j = min(nz)
            if i != k: rswap(i, k)
            if j != k: cswap(j, k)
            p = D[k][k]
            for i in range(k + 1, m): radd(i, k, -(D[i][k] // p))
            for j in range(k + 1, n): cadd(j, k, -(D[k][j] // p))
            if any(D[i][k] for i in range(k + 1, m)) or any(D[k][j] for j in range(k + 1, n)): continue
            bad = [i for i in range(k + 1, m) for j in range(k + 1, n) if D[i][j] % p]
            if not bad: break
            radd(k, bad[0], 1)
        if D[k][k] < 0:
            for M in (D, U): M[k] = [-x for x in M[k]]
            for r in Ui: r[k] = -r[k]
    d = [D[i][i] for i in range(min(m, n))]
    return dict(m=m, n=n, A=[r[:] for r in A], D=D, U=U, Ui=Ui, V=V, Vi=Vi, B=mul(U, A, m, m, n), q=[y // x if x else 0 for x, y in zip(d, d[1:])])
def shaped(X, m, n): return len(X) == m and all(len(r) == n for r in X)
def snf_true(c):
    """What the page promises, as a predicate; determinant instead of an inverse, minors instead of quotients."""
    m, n = c["m"], c["n"]; k = min(m, n)
    if m < 0 or n < 0 or not all(shaped(c[x], a, b) for x, a, b in (("A", m, n), ("D", m, n), ("B", m, n), ("U", m, m), ("Ui", m, m), ("V", n, n), ("Vi", n, n))): return False
    if len(c["q"]) != max(0, k - 1) or any(x < 0 for x in c["q"]): return False
    if c["B"] != mul(c["U"], c["A"], m, m, n) or c["D"] != mul(c["B"], c["V"], m, n, n): return False
    if abs(det(c["U"])) != 1 or abs(det(c["V"])) != 1 or mul(c["Ui"], c["U"], m, m, m) != eye(m) or mul(c["Vi"], c["V"], n, n, n) != eye(n): return False
    d = factors(c["A"], m, n)
    return all(c["D"][i][j] == (d[i] if i == j else 0) for i in range(m) for j in range(n)) and all(d[i + 1] == c["q"][i] * d[i] for i in range(k - 1))
def ob_true(c):
    m, n, g = c["m"], c["n"], c["g"]
    if m < 0 or n < 0 or not shaped(c["A"], m, n) or len(c["b"]) != m or len(c["y"]) != m or len(c["q"]) != n: return False
    if g < 2 or any(sum(c["y"][i] * c["A"][i][j] for i in range(m)) != g * c["q"][j] for j in range(n)): return False
    v = sum(p * q for p, q in zip(c["y"], c["b"])); return v % g != 0 and c["r"] == v % g and c["t"] == v // g
def obstruction(A, b, m, n):
    """From the Smith form: a certificate if one exists, else None."""
    s = smith(A, m, n)
    for i in range(m):
        y = s["U"][i]; c = sum(p * q for p, q in zip(y, b)); d = s["D"][i][i] if i < n else 0
        if d and c % d: return dict(m=m, n=n, A=A, b=b, y=y, g=d, q=s["Vi"][i], t=c // d, r=c % d)
        if not d and c: g = abs(c) + 1; return dict(m=m, n=n, A=A, b=b, y=y, g=g, q=[0] * n, t=c // g, r=c % g)

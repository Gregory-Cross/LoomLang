"""Own certificates by minors and fraction-free (Bareiss) determinants: the size bound s! M^s, its proof step by step, and the sharper Hadamard size.
usage: python3 -B minors.py PACKET_FOLDER"""
import json, random, sys
from itertools import combinations, product
from math import factorial
from pathlib import Path
def det(M):
    M = [list(r) for r in M]; n = len(M); s = 1; p = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            r = next((i for i in range(k + 1, n) if M[i][k]), None)
            if r is None: return 0
            M[k], M[r] = M[r], M[k]; s = -s
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                x = M[i][j] * M[k][k] - M[i][k] * M[k][j]; assert x % p == 0; M[i][j] = x // p
        p = M[k][k]
    return s * M[-1][-1] if n else 1
def basis(A, m, n):
    """Rank and one nonzero minor (I, J) of that size, by greedy extension (bordering minors)."""
    I, J = [], []
    while True:
        x = next(((i, j) for i in range(m) if i not in I for j in range(n) if j not in J if det([[A[p][q] for q in J + [j]] for p in I + [i]])), None)
        if x is None: return I, J
        I.append(x[0]); J.append(x[1])
def certificate(A, b, n, flip=1):
    """Section 5 of the report: Cramer on E for a solution, a bordered row for a contradiction. flip = -1 plants a wrong sign."""
    m = len(A); I, J = basis(A, m, n); s = len(I); E = [[A[i][j] for j in J] for i in I]; e = det(E); z = [0] * n
    for k, j in enumerate(J): z[j] = det([[b[i] if q == k else A[i][J[q]] for q in range(s)] for i in I]) * (1 if e > 0 else -1)
    if all(sum(x * y for x, y in zip(r, z)) == abs(e) * t for r, t in zip(A, b)): return s, ("solution", abs(e), z)
    for r in range(m):
        if r in I: continue
        y = [0] * m; y[r] = e
        for k, i in enumerate(I): y[i] = -flip * det([[A[r if p == i else p][j] for j in J] for p in I])
        if sum(u * v for u, v in zip(y, b)): return s, ("row", y)
    return s, None
def good(A, b, n, c):
    if c is None: return False
    if c[0] == "solution": return c[1] > 0 and all(sum(x * y for x, y in zip(r, c[2])) == c[1] * t for r, t in zip(A, b))
    return all(sum(y * r[j] for y, r in zip(c[1], A)) == 0 for j in range(n)) and sum(u * v for u, v in zip(c[1], b)) != 0
def check(A, b, n, st):
    s, c = certificate(A, b, n); M = max([1] + [abs(x) for r in A for x in r] + [abs(x) for x in b]); top = max([0] + [abs(x) for x in ([c[1]] + c[2] if c and c[0] == "solution" else c[1] if c else [])])
    st["n"] += 1; st["bad"] += not good(A, b, n, c); st["over s!M^s"] += top > factorial(s) * M ** s; st["over Hadamard"] += top * top > s ** s * M ** (2 * s); st["tight"] += s > 0 and top == factorial(s) * M ** s
    st["plant sign caught"] += c is not None and c[0] == "row" and s > 0 and not good(A, b, n, certificate(A, b, n, -1)[1]); st[c[0] if c else "none"] = st.get(c[0] if c else "none", 0) + 1
    return c, top
def fresh(): return {"n": 0, "bad": 0, "over s!M^s": 0, "over Hadamard": 0, "tight": 0, "plant sign caught": 0}
if __name__ == "__main__":
    for m, n, R in ((0, 0, 1), (0, 2, 1), (2, 0, 2), (1, 1, 3), (1, 2, 2), (2, 1, 2), (2, 2, 1), (3, 1, 1), (3, 2, 1), (2, 3, 1)):
        st = fresh(); v = range(-R, R + 1)
        for t in product(v, repeat=m * n + m): check([list(t[i * n:(i + 1) * n]) for i in range(m)], list(t[m * n:]), n, st)
        print("all", m, "x", n, "entries up to", R, st)
    rng = random.Random(273); st = fresh()
    for _ in range(3000):
        m, n = rng.randint(1, 5), rng.randint(1, 5); check([[rng.randint(-4, 4) for _ in range(n)] for _ in range(m)], [rng.randint(-4, 4) for _ in range(m)], n, st)
    print("random up to 5x5", st)
    st = fresh(); worst = 0; mine = 0; agree = 0
    for f in sorted(Path(sys.argv[1]).glob("SYSTEMS-*.jsonl")):
        for l in f.read_text().splitlines():
            r = json.loads(l); c, top = check(r["A"], r["b"], r["n"], st); a = r["certificate"]; agree += c[0] == a[0]
            worst = max([worst] + [abs(x) for x in ([a[1]] + a[2] if a[0] == "solution" else a[1])]); mine = max(mine, top)
            st["rank differs"] = st.get("rank differs", 0) + (certificate(r["A"], r["b"], r["n"])[0] != a[-1])
    print("packet systems", st, "same alternative", agree, "largest number: author", worst, "minors", mine)

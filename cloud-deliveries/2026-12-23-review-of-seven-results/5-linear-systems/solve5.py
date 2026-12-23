"""Reader 5's own row reduction over Q. certificate(A,b,n) -> the "certificate" object of the page's JSON input."""
from fractions import Fraction as F
from math import lcm
def certificate(A, b, n):
    m = len(b)
    R = [[F(x) for x in A[i]] + [F(b[i])] + [F(int(i == k)) for k in range(m)] for i in range(m)]
    done, piv = 0, []
    for j in range(n):
        k = next((i for i in range(done, m) if R[i][j] != 0), None)
        if k is None: continue
        R[done], R[k] = R[k], R[done]
        p = R[done][j]; R[done] = [x / p for x in R[done]]
        for i in range(m):
            if i != done and R[i][j] != 0:
                f = R[i][j]; R[i] = [x - f * y for x, y in zip(R[i], R[done])]
        piv.append(j); done += 1
    for r in R[done:]:
        if r[n] != 0:
            L = lcm(*[x.denominator for x in r[n+1:]])
            return {"multipliers": [int(x * L) for x in r[n+1:]]}
    x = [F(0)] * n
    for i, j in enumerate(piv): x[j] = R[i][n]
    d = lcm(1, *[v.denominator for v in x])
    return {"numerators": [int(v * d) for v in x], "denominator": d}
def right(A, b, n, c):
    """The two definitions, nothing else. None if the certificate is not right, else 'solution' or 'contradiction'."""
    if "multipliers" in c:
        u = c["multipliers"]
        ok = all(sum(u[i] * A[i][j] for i in range(len(b))) == 0 for j in range(n)) and sum(x * y for x, y in zip(u, b)) != 0
        return "contradiction" if ok else None
    z, d = c["numerators"], c["denominator"]
    return "solution" if d > 0 and all(sum(a * x for a, x in zip(A[i], z)) == d * b[i] for i in range(len(b))) else None
if __name__ == "__main__":
    import json
    for A, b in (([[2,3,-1],[1,-1,2],[3,1,4],[1,4,-3]], [1,2,0,-1]), ([[2,-1,3],[1,4,-2],[5,2,4],[4,-11,13]], [3,1,7,8])):
        c = certificate(A, b, len(A[0])); print(json.dumps({"A": A, "b": b, "certificate": c}), right(A, b, len(A[0]), c))

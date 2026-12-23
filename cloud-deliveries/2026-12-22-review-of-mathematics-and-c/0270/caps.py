"""My own reading of the report's section 4: e_d from the program tree, F_d, N, W, C bounds, the capacity table, and small checks of both.
usage: python3 -B caps.py PACKET_FOLDER"""
import json, sys
from math import factorial
from pathlib import Path
def bits(x): return max(1, x.bit_length())
def esites(d):
    """Largest number of paid sites on one path through one activation."""
    S = d["sites"]
    def f(s):
        t, *a = S[s]
        if t in ("local", "literal"): return 1
        if t == "let": return f(a[0]) + f(a[1])
        if t == "case_of": return f(a[0]) + max([f(b) for _, b in a[2]] + ([f(a[3])] if a[3] is not None else []))
        kids = {"call": lambda: a[1], "prim": lambda: a[1], "tuple": lambda: a[0], "case": lambda: [a[2]], "length": lambda: a, "get": lambda: a}[t]()
        return 1 + sum(map(f, kids))
    return f(d["root"])
def price_max(B):
    """Largest work of one event of the ordinary program when every width is at most B, by enumeration of all widths (no closed form)."""
    best = 0
    for u in range(1, B + 1):
        for v in range(1, B + 1):
            M = max(u, v); p = bits(2 * (u + v + 2))
            best = max(best, u + v + 3 * (M + 1) + 4 * p, 2 * u + v + 4 * p + 2 * (M + 1), u + v + 4 + 4 * p + (2 * M if u == v else 0), u + v + 3, 2 + u, 1 + u)
    return best
_P = {}
def P(B):
    if B not in _P: _P[B] = 5 * B + 3 + 4 * bits(4 * B + 4)
    return _P[B]
_E = {}
def caps(defs, m, n, a, k, mul=False):
    t = max(m, n); B = a + k + bits(t + 1) + 2; T = m * n + m + t; Q = m * (n + 1); L = 2 ** min(a, k) - 1
    F = dict(check=1, witness=1, natok=T + 3, positive=T + 3, eqn=m + 5 + t, neqn=1, signedok=T, vecok=m + 2, vecScan=T + m + 2, rows=m + 1, prod=Q,
             solveRows=m + 1, sameDiff=m, zeros=n + 1, dot=(n + 1) * (m + 1), dotcol=n * (m + 1), mul=Q, mulLoop=Q * (L + 1))
    if not _E: _E.update({d: esites(x) for d, x in defs.items()})
    N = 1 + sum(F[d] * _E[d] for d in F if not (mul and d in ("mul", "mulLoop")))
    U = 4 * (a + k) + 8 * bits(2 * (a + k + 2)) + 2 * a * k
    W = N * P(B) + (Q * (2 + U) if mul else 0); C = N * max(B, 3) + (Q * (a + k) if mul else 0)
    return F, N, W, C, B, dict(_E)
if __name__ == "__main__":
    pk = Path(sys.argv[1]); defs = json.loads((pk / "START-SOLUTION.json").read_text())["program"]["definitions"]
    print("e_d", caps(defs, 1, 1, 1, 1)[5])
    print("P(B) against enumeration, B = 1..80:", all(price_max(B) == P(B) for B in range(1, 81)), "| plant P(B)-1:", all(price_max(B) == P(B) - 1 for B in range(1, 81)))
    for mu in (False, True):
        f = caps(defs, 6, 6, 3, 20, mu); print("6x6, a=3, k=20, mul", mu, "W", f[2], "C", f[3])
    table = json.loads((pk / "SYMBOLIC-CAPACITY.json").read_text()); ok = 0
    for r in table:
        a = r["a"]; mu = r["arm"] == "future"; kf = (lambda s: 16) if r["certificate_policy"] == "fixed-16" else (lambda s: bits(factorial(s) * (2 ** a - 1) ** s))
        W = [caps(defs, s, s, a, kf(s), mu)[2] for s in range(1, 301)]
        best = max([0] + [s for s in range(1, 301) if W[s - 1] <= 10 ** 9]); mono = all(x < y for x, y in zip(W, W[1:])); ok += best == r["certified_square_s"] and mono and W[best - 1] == r["W_at_s"]
        # the same table with the sharper Hadamard size s^(s/2) M^s
        if r["certificate_policy"] != "fixed-16":
            from math import isqrt
            h = lambda s: bits(isqrt(s ** s * (2 ** a - 1) ** (2 * s)))
            print("a", a, r["arm"], "largest s", best, "| with Hadamard's size", max([0] + [s for s in range(1, 301) if caps(defs, s, s, a, h(s), mu)[2] <= 10 ** 9]))
    print("capacity rows equal and strictly growing (s = 1..300):", ok, "of", len(table))

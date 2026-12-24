"""Thirty polynomials that are never negative. Each is written down in one way, its squares in another."""
from fractions import Fraction
from itertools import combinations
class Q:
    def __init__(s, d): s.d = {e: c for e, c in d.items() if c}
    def __add__(s, o): o = lift(o); return Q({e: s.d.get(e, 0) + o.d.get(e, 0) for e in {**s.d, **o.d}})
    __radd__ = __add__
    def __neg__(s): return Q({e: -c for e, c in s.d.items()})
    def __sub__(s, o): return s + -lift(o)
    def __rsub__(s, o): return lift(o) - s
    def __mul__(s, o):
        o = lift(o); r = {}
        for e, c in s.d.items():
            for f, k in o.d.items(): g = tuple(a + b for a, b in zip(e, f)); r[g] = r.get(g, 0) + c * k
        return Q(r)
    __rmul__ = __mul__
    def __pow__(s, n):
        r = lift(1)
        for _ in range(n): r = r * s
        return r
    def terms(s): return [(c, list(e)) for e, c in sorted(s.d.items(), reverse=True)] or []
N = 6
def lift(x): return x if isinstance(x, Q) else Q({(0,) * N: x})
X = [Q({tuple(int(i == j) for j in range(N)): 1}) for i in range(N)]; x, y, z, u, v, w = X
def cut(p, n): return [(c, e[:n]) for c, e in p.terms()]
M = x**4*y**2 + x**2*y**4 - 3*x**2*y**2 + 1
S = lambda *q: [(1, a) for a in q]
B = [("Motzkin's polynomial times x²+y²+1, four times", 2, 4*(x**2+y**2+1)*M, [(4, x**2*y-y), (4, x*y**2-x), (4, x**2*y**2-1), (1, x*y**3-x**3*y), (3, x*y**3+x**3*y-2*x*y)]),
 ("x²+y²+z² ≥ xy+yz+zx, twice", 3, 2*(x**2+y**2+z**2-x*y-y*z-z*x), S(x-y, y-z, z-x)), ("x²+y² ≥ 2xy", 2, x**2+y**2-2*x*y, S(x-y)), ("x²−2x+1", 1, x**2-2*x+1, S(x-1)), ("4(x²+x+1)", 1, 4*x**2+4*x+4, [(1, 2*x+1), (3, lift(1))]),
 ("Cauchy for two pairs", 4, (x**2+y**2)*(z**2+u**2)-(x*z+y*u)**2, S(x*u-y*z)), ("Cauchy for three pairs", 6, (x**2+y**2+z**2)*(u**2+v**2+w**2)-(x*u+y*v+z*w)**2, S(x*v-y*u, x*w-z*u, y*w-z*v)),
 ("mean of squares, 3 numbers", 3, 3*(x**2+y**2+z**2)-(x+y+z)**2, S(x-y, y-z, z-x)), ("mean of squares, 5 numbers", 5, 5*sum(a*a for a in X[:5])-sum(X[:5], lift(0))**2, S(*(a-b for a, b in combinations(X[:5], 2)))),
 ("x⁴+y⁴ ≥ x³y+xy³, doubled", 2, 4*(x**4+y**4-x**3*y-x*y**3), [(1, 2*x**2-x*y-y**2), (3, x*y-y**2)]), ("(x²−1)²", 1, x**4-2*x**2+1, S(x**2-1)), ("x⁴−4x+3", 1, x**4-4*x+3, [(1, x**2-1), (2, x-1)]), ("x⁶−6x+5... as 2 squares and rest", 1, x**4+x**2+1, [(1, x**2), (1, x), (1, lift(1))]),
 ("zero", 0, lift(0), []), ("a constant", 0, lift(7), [(7, lift(1))]), ("7x²", 1, 7*x**2, [(7, x)]), ("Peyrl and Parrilo, example 1, 15 times", 2, 30*x**4+30*x**3*y-15*x**2*y**2+75*y**4, [(3, -2*x**2+5*y**2), (5, x**2+3*x*y), (13, x**2)]),
 ("a⁴+b⁴+c⁴ ≥ abc(a+b+c), doubled", 3, 2*(x**4+y**4+z**4-x*y*z*(x+y+z)), S(x**2-y**2, y**2-z**2, z**2-x**2, x*y-y*z, y*z-z*x, z*x-x*y)), ("Sophie Germain's x⁴+4y⁴", 2, x**4+4*y**4, [(1, x**2), (4, y**2)]), ("x²y²+1 ≥ 2xy", 2, x**2*y**2+1-2*x*y, S(x*y-1)),
 ("x²+y²+1 ≥ xy+x+y, doubled", 2, 2*(x**2+y**2+1-x*y-x-y), S(x-y, x-1, y-1)), ("four terms and one", 5, x**2+y**2+z**2+u**2+v**2-0*x, S(x, y, z, u, v)), ("4(a²+b²+c²+d²+e²) ≥ 4a(b+c+d+e)", 5, 4*(x**2+y**2+z**2+u**2+v**2)-4*x*(y+z+u+v), S(x-2*y, x-2*z, x-2*u, x-2*v)),
 ("the discriminant (a−c)²+4b²", 3, (x+z)**2-4*(x*z-y**2), [(1, x-z), (4, y)]), ("Euler's product of 2-square sums less one square", 4, (x**2+y**2)*(z**2+u**2)-(x*z-y*u)**2, S(x*u+y*z)), ("x⁸+x⁴−2x⁶", 1, x**8-2*x**6+x**4, S(x**4-x**2)), ("large: 10⁴⁰(x−1)²", 1, 10**40*(x-1)**2, [(10**40, x-1)]), ("one square with a cancelled middle, (x+y)²+(x−y)²", 2, 2*x**2+2*y**2, S(x+y, x-y)),
 ("Robinson-like x²+x²y²+1−2xy·x... (xy−x)²", 2, x**2*y**2-2*x**2*y+x**2, S(x*y-x)), ("unneeded square with weight 0", 1, x**2, [(1, x), (0, x+5)])]
def table(): return [(n, cut(p, k), [(w, cut(lift(q), k)) for w, q in W]) for n, k, p, W in B]
def check(p, W):
    """An independent judge: multiplies out with dictionaries."""
    pad = lambda e: tuple(e) + (0,) * (N - len(e)); d = {}
    for c, e in p: d[pad(e)] = d.get(pad(e), 0) + c
    for w, q in W:
        for a, e in q:
            for b, f in q: g = tuple(i + j for i, j in zip(pad(e), pad(f))); d[g] = d.get(g, 0) - w * a * b
    return all(w >= 0 for w, _ in W) and not any(d.values())
if __name__ == "__main__":
    print(len(B)); print([n for n, p, W in table() if not check(p, W)])

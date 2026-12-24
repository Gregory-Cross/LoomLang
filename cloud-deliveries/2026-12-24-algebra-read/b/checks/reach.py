"""How far does the evidence reach? A random sample of polynomials that can't be split (sympy decides), and which of them have evidence of kind 1 or 2.
reach.py [seed]   needs sympy; about a minute."""
import random, sys
from math import comb
from sympy import Poly, symbols, GF, primerange
x = symbols('x'); rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 654)
FOUR, MORE = (2, 3, 5, 7), tuple(primerange(2, 60)); TO13 = (2, 3, 5, 7, 11, 13)

def degrees(f, p):                               # degrees of the parts modulo p
    return [g.degree() for g, m in Poly(f[::-1], x, domain=GF(p)).factor_list()[1] for _ in range(m)]
def sums(ds):
    s = 1
    for d in ds: s |= s << d
    return s
def exclude(f, primes, one=False):
    n = len(f) - 1; every = sum(1 << k for k in range(1, n // 2 + 1)); left = every
    for p in primes:
        s = sums(degrees(f, p)) & every
        if one and not s: return True
        left &= s
        if not left: return not one
    return not left
def eis(f, primes, shifts):
    n = len(f) - 1
    for s in shifts:
        F = [sum(f[i] * comb(i, j) * s ** (i - j) for i in range(j, n + 1)) for j in range(n)]
        for p in primes:
            if all(c % p == 0 for c in F) and F[0] % (p * p): return True
    return False

print('degree, size of coefficients: can\'t be split of drawn | the program: Eisenstein, one prime, all four, any | parts modulo primes to 13, Eisenstein to 59 | primes to 59, shifts -5..5, any')
for size, count in ((5, 400), (100, 400)):
    for n in (2, 3, 4, 5, 6):
        drawn = [[rnd.randint(-size, size) for _ in range(n)] + [1] for _ in range(count)]
        irr = [f for f in drawn if Poly(f[::-1], x, domain='ZZ').is_irreducible]
        E = [eis(f, FOUR, (0, 1)) for f in irr]; O = [exclude(f, FOUR, True) for f in irr]; M = [exclude(f, FOUR) for f in irr]
        W = [exclude(f, MORE) or eis(f, MORE, range(-5, 6)) for f in irr]
        T = [exclude(f, TO13) or eis(f, MORE, (0, 1)) for f in irr]
        pc = lambda l: f'{100 * sum(l) / len(irr):.0f} %'
        print(f'{n}, {size}: {len(irr)} of {count} | {pc(E)}, {pc(O)}, {pc(M)}, {pc([a or b for a, b in zip(E, M)])} | {pc(T)} | {pc(W)}', flush=True)

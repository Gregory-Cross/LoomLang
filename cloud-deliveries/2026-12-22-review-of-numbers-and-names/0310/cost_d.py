"""Question d: price of computing vs checking a sum/product of fractions, with the reviewer's meter, over families and widths.
Run: python3 -B cost_d.py PROGRAM.json BITS[,BITS...] [REF|- [FAMILIES]]   (with REF: also runs each start on the evaluator and requires agreement)
Families: rand (random n-bit coprime operands), samed (equal n-bit denominators: large common factor g), fib (F_k/F_k+1 + 1/1: Euclid worst case), bigg (equal denominators P*Q, sum m/Q: common factor g much wider than the result), biggm (P*x/d times y/(P*e): wide common factor for products)."""
import sys, json, random, math, time
from fractions import Fraction as F
from e3model import *
from calls10 import CTX
import checkers
from rand_diff import zr, bez, int_of as int_of_
def frc(q): return (zr(q.numerator), q.denominator)
def fib(k):
    a, b = 0, 1
    for _ in range(k): a, b = b, a + b
    return a
def family(name, n, r):
    if name == "rand":
        while True:
            x = F(r.getrandbits(n) * r.choice([1, -1]), r.getrandbits(n) | (1 << (n - 1)))
            y = F(r.getrandbits(n) * r.choice([1, -1]), r.getrandbits(n) | (1 << (n - 1)))
            if x.denominator.bit_length() == n and y.denominator.bit_length() == n: return x, y
    if name == "samed":
        d = r.getrandbits(n) | (1 << (n - 1)) | 1
        while True:
            x, y = r.getrandbits(n), r.getrandbits(n)
            if math.gcd(x, d) == 1 and math.gcd(y, d) == 1: return F(x, d), F(-y, d)
    if name == "bigg":   # common denominator d = P*Q (P of n bits, Q of n/8 bits), sum reduces to m/Q: g about 2n bits, D small
        Q = r.getrandbits(max(2, n // 8)) | 1 | (1 << (max(2, n // 8) - 1))
        while True:
            Pp = r.getrandbits(n) | (1 << (n - 1)) | 1; d = Pp * Q
            x = r.randrange(1, d); m = r.randrange(1, Q) if Q > 1 else 1
            y = m * Pp - x
            if math.gcd(x, d) == 1 and math.gcd(abs(y), d) == 1 and y != 0: return F(x, d), F(y, d)
    if name == "biggm":  # a = P*x/d, b = y/(P*e): the product's common factor is P (n bits), the result xy/(de) is small
        k = max(2, n // 8)
        while True:
            Pp = r.getrandbits(n) | (1 << (n - 1)) | 1; x, d, y, e = (r.getrandbits(k) | 1 for _ in range(4))
            a, b = F(Pp * x, d), F(y, Pp * e)
            if a.numerator == Pp * x and b.denominator == Pp * e: return a, b
    k = 1
    while fib(k).bit_length() < n: k += 1
    return F(fib(k - 1), fib(k)), F(1)
def claim(op, x, y):
    q = x + y if op == "add" else x * y
    rn, rd = (x.numerator * y.denominator + y.numerator * x.denominator, x.denominator * y.denominator) if op == "add" else (x.numerator * y.numerator, x.denominator * y.denominator)
    g = rd // q.denominator; assert rn == g * q.numerator
    u, v = bez(q.numerator, q.denominator)
    return frc(q), g, zr(u), zr(v)
def price(prog, pool, k, fields, ref=None, t=None, decl=None, tag=""):
    v = Case("rcmd", k, tuple(fields)); m = Meter(prog); res = show(m.run("rmain", v, pool))
    out = [m.W, m.C, m.E, res]
    if ref:
        rc, rres, pair, n, e = run_ref(ref, doc(t, v, tag, program=prog, declarations=decl))
        assert rc == 0 and pair == [m.W, m.C] and n == m.E and str(rres) == res, (tag, rc, rres, pair, n, out, e)
    return out
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); t["context"] = CTX; prog, decl = checkers.build(t); pool = literal_pool(t)
    ref = sys.argv[3] if len(sys.argv) > 3 else None
    r = random.Random(310); FAMS = sys.argv[4].split(",") if len(sys.argv) > 4 else ("rand", "samed", "bigg", "biggm", "fib")
    if ref == "-": ref = None
    print("op fam bits | calc W,C | author-checker W,C | g-checker W,C | g-checker-relaxed W,C | core: calc W,C | g-core W,C | author-core W,C  (results)")
    for n in map(int, sys.argv[2].split(",")):
        for op in ("add", "mul"):
            for fam in FAMS:
                x, y = family(fam, n, r); c, g, u, v = claim(op, x, y); a, b = frc(x), frc(y)
                K = (lambda i: i) if op == "add" else (lambda i: {0: 7, 1: 8, 2: 9, 4: 10, 5: 11}[i])
                rows = []
                for i, f in ((0, [a, b]), (1, [a, b, c, u, v]), (2, [a, b, c, g, u, v]), (3, [a, b, c, g, u, v]), (4, [a, b]), (5, [a, b, c, g, u, v]), (6, [a, b, c, u, v])):
                    if op == "mul" and i in (3, 6): rows.append(None); continue
                    rows.append(price(prog, pool, K(i), f, ref, t, decl, "d-%s-%s-%d-%d" % (op, fam, n, i)))
                # planted wrong claims must be rejected by the g-checker: wrong g, unreduced claim with matching g
                bad1 = price(prog, pool, K(2), [a, b, c, g + 1, u, v], ref, t, decl, "d-bad1-%s-%s-%d" % (op, fam, n))[3]
                cc = (zr(int_of_(c[0]) * 2), c[1] * 2) if True else None
                bad2 = price(prog, pool, K(2), [a, b, cc, g // 2 if g % 2 == 0 else g, u, v], ref, t, decl, "d-bad2-%s-%s-%d" % (op, fam, n))[3]
                f2 = lambda p: "-" if p is None else "%d,%d" % (p[0], p[1])
                print("%s %s %d | %s | %s | %s | %s | %s | %s | %s  (%s; wrong-g %s, unreduced %s; g bits %d)" % (op, fam, n, *[f2(p) for p in rows],
                      "/".join(p[3] if p else "-" for p in rows), bad1, bad2, g.bit_length()), flush=True)

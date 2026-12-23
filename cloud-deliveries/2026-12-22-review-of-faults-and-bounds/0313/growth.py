"""How the prices grow.  growth.py PROGRAM.json"""
import sys, os, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e3 import *
from itertools import product
M = Machine(json.load(open(sys.argv[1])), 40_000_000); rnd = random.Random(1)
def row(n, op, v, want=None):
    t = time.time(); r = M.run(op, v); assert want is None or r == want, (n, r); print("  %-44s W %10d C %9d E %9d  %.1fs" % (n, *M.m, time.time() - t), flush=True)
def sq(g): return pmul(g, g)
def go():
    print("one square, dense in X (t terms, square 2t-1)")
    for t in (2, 4, 8, 16, 32, 64): g = {(i, 0, 0): Fr(1) for i in range(t)}; row("t=%d" % t, "sos", (enc(sq(g)), lst([(fr(1), enc(g))])), 1)
    print("one square, generic support (square t(t+1)/2 terms)")
    for t in (2, 4, 8, 16, 32): g = {(2**i, 0, 0): Fr(1) for i in range(t)}; row("t=%d s=%d" % (t, len(sq(g))), "sos", (enc(sq(g)), lst([(fr(1), enc(g))])), 1)
    print("one square, all monomials of degree <= d in 3 variables")
    for d in (1, 2, 3, 4): g = {e: Fr(1) for e in product(range(d + 1), repeat=3) if sum(e) <= d}; row("d=%d t=%d s=%d" % (d, len(g), len(sq(g))), "sos", (enc(sq(g)), lst([(fr(1), enc(g))])), 1)
    print("n squares x_i^2 with separate supports")
    for n in (1, 4, 16, 64): gs = [{(i, 0, 0): Fr(1)} for i in range(n)]; row("n=%d" % n, "sos", (enc({(2 * i, 0, 0): Fr(1) for i in range(n)}), lst((fr(1), enc(g)) for g in gs)), 1)
    print("coefficient size: x^2/q^2 = 1*(x/q)^2, q odd with b bits; and integer coefficient of b bits")
    for b in (4, 8, 16, 32, 64, 128): q = rnd.getrandbits(b) | 1 | 1 << (b - 1); row("denominator, b=%d" % b, "sos", (enc({(2, 0, 0): Fr(1, q * q)}), lst([(fr(1), enc({(1, 0, 0): Fr(1, q)}))])), 1)
    for b in (4, 32, 128): q = rnd.getrandbits(b) | 1 << (b - 1); row("integer, b=%d" % b, "sos", (enc({(2, 0, 0): Fr(q * q)}), lst([(fr(1), enc({(1, 0, 0): Fr(q)}))])), 1)
    print("exponent size (checker) and evaluation of X^n at 1/2")
    for n in (1, 2**10, 2**40): row("x^(2n), n=%d" % n, "sos", (enc({(2 * n, 0, 0): Fr(1)}), lst([(fr(1), enc({(n, 0, 0): Fr(1)}))])), 1)
    for n in (2, 8, 32, 128): row("eval X^%d at 1/2" % n, "eval", (enc({(n, 0, 0): Fr(1)}), (fr(Fr(1, 2)), fr(0), fr(0))))
    print("sequential against halved merging is an open choice; flat against nested, dense cubes {0..k}^3")
    for k in (1, 2, 3, 4):
        a = {e: Fr(1) for e in product(range(k + 1), repeat=3)}; b = {(0, 0, i): Fr(1) for i in range(k + 1)}
        for nme, x, y in (("cube+cube", a, a), ("cube*line", a, b)) + ((("cube*cube", a, a),) if k < 4 else ()):
            for enc_, pre in ((enc, ""), (nenc, "nested")): row("%s k=%d t=%d %s" % (nme, k, len(a), pre or "flat"), pre + ("add" if "+" in nme else "mul"), (enc_(x), enc_(y)), Case("pout", 0, enc_((padd if "+" in nme else pmul)(x, y))))
big(go)

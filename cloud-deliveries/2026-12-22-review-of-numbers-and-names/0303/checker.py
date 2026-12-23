"""The division checker: soundness and completeness on a box, the family a=b=n, where it is cheaper. Run: python3 -B checker.py REF PROGRAM.json"""
import itertools, json, random, sys
from collections import Counter
from lib import *
REF, prog = sys.argv[1], json.load(open(sys.argv[2])); ev = Eval(prog); G = random.Random(7)
def right(a, b, q, r): return q == 0 and r == a if b == 0 else a == q * b + r and 0 <= r < abs(b)
def box(ans, n): return Counter((right(*c), ans(c)) for c in itertools.product(range(-n, n + 1), repeat=4))
own = lambda c: ev.run(call("check", [Z(z) for z in c]))[0]
print("own evaluator, |a|,|b|,|q|,|r| <= 6, (claim right, answer):", dict(box(own, 6)))
print("reference evaluator, bound 3:", dict(box(lambda c: reference(REF, document(prog, call("check", [Z(z) for z in c])))[0], 3)))
D = prog["program"]["definitions"]["check"]["sites"]; keep = D["s189"][2][:]; D["s189"][2].reverse()
print("planted (rule 10 compares |b| with r), bound 3:", dict(box(own, 3))); D["s189"][2][:] = keep
dv = lambda a, b: formula("div", [Z(a), Z(b)])
def ck(a, b): q, r = (0, a) if b == 0 else ((a - a % abs(b)) // b, a % abs(b)); return formula("check", [Z(a), Z(b), Z(q), Z(r)])
def famD(n): return plus(R(62), K(n, 0), K(n, n), K(n, n), K(2 * n, n), A(n, n), A(1, 1), A(0, 1), S(n, n), Tu(1, bits(n)), Tu(1, 1), Tu(1, 1), F(1), F(0))
def famV(n): return plus(R(43), K(n, 0), K(n, 0), K(1, 0), K(1, 1), K(n, n), A(n, 0))
ns = list(range(1, 20001)) + [G.getrandbits(k) | 1 << k - 1 for k in range(15, 4097, 13)]
d = [(famD(n)[0] - famV(n)[0], famD(n)[1] - famV(n)[1]) for n in ns]
print("a=b=n,", len(ns), "values to 4096 bits: REPORT's D and V equal the recurrences:", all((famD(n), famV(n)) == (dv(n, n), ck(n, n)) for n in ns),
      "| W saved, least", min(x for x, _ in d), "| C saved", sorted({y for _, y in d}))
print("the REPORT's two K(1,.) and two A(.,1) terms:", K(1, 0), K(1, 1), A(1, 1), A(0, 1), "| least W saved without its 19R:", min(x for x, _ in d) - 19)
def tally(pairs):
    t = Counter(); rat = []
    for a, b in pairs: x, y = dv(a, b), ck(a, b); t["cheaper in both" if y[0] < x[0] and y[1] < x[1] else "cheaper in W only" if y[0] < x[0] else "not cheaper in W"] += 1; rat.append(y[0] / x[0])
    rat.sort(); return dict(t), "check/div in W: least %.2f middle %.2f most %.2f" % (rat[0], rat[len(rat) // 2], rat[-1])
print("|a|,|b| <= 6:", *tally(itertools.product(range(-6, 7), repeat=2)))
for q0, name in ((0, "q = 0"), (1, "|q| = 1"), (2, "|q| = 2..9"), (3, "|q| about 2^16"), (4, "|q| about 2^64"), (5, "|q| about 2^200")):
    for sa in (1, -1)[:1 if q0 == 0 else 2]:                        # a < 0 always has |q| >= 1
        L = []
        while len(L) < 400:
            b = G.getrandbits(128) | 1 << 127; m = [0, 1, G.randint(2, 9), G.getrandbits(16) | 1 << 15, G.getrandbits(64) | 1 << 63, G.getrandbits(200) | 1 << 199][q0]
            r = G.randrange(b); a = m * b + r if sa > 0 else -(m * b - r)
            if sa > 0 or a < 0: L.append((a, b * G.choice([1, -1])))
        print("b of 128 bits, a %s 0, %s:" % (">=" if sa > 0 else "<", name), *tally(L))
print("divisor 0, a of 1, 16, 128, 1024 bits: div", [dv(1 << k - 1, 0) for k in (1, 16, 128, 1024)], "check", [ck(1 << k - 1, 0) for k in (1, 16, 128, 1024)])
for z in (3, 1 << 20, 1 << 127): print("mul with 3 and a number of", bits(z), "bits: mul(3,z)", formula("mul", [Z(3), Z(z)]), "mul(z,3)", formula("mul", [Z(z), Z(3)]))

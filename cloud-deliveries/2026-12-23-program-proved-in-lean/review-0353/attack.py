"""Wrong and right certificates against the program, by my interpreter and my oracle; then planted faults."""
import copy, itertools, random, sys, time
from collections import Counter
from common import *
def mul(d, u, v): return u[0] * v[0] + d * u[1] * v[1], u[0] * v[1] + u[1] * v[0]
def mutants(v, rnd):
    d, x, y, mode, a0, per = v; P, M = plus(d), minus(d); E = (a0, per); z = Tag("truth", 0, ()); L = len(per)
    for g, k in (("plus", 0), ("minus", 1), ("sentinel", 2)):
        for n, u in (("trivial (1,0)", (1, 0)), ("(0,1)", (0, 1)), ("(0,0)", (0, 0)), ("(1,1)", (1, 1)), ("fund+", P), ("fund-", M),
                     ("square", mul(d, P, P)), ("cube", mul(d, P, mul(d, P, P))), ("cube-", M and mul(d, M, mul(d, M, M)))):
            if u: yield "claim " + n, (d, *u, k, *E)
    for i in range(5):
        for e in (1, -1):
            if v[i] + e >= 0: yield "scalar +-1", v[:i] + (v[i] + e,) + v[i + 1:]
        yield "wrong kind", v[:i] + (rnd.choice([(), z, (v[i],), NONE]),) + v[i + 1:]
    yield "swap x y", (d, y, x, mode, *E)
    for k in (3, 4, 7): yield "mode", (d, x, y, k, *E)
    for n, q in (("empty", ()), ("twice", per * 2), ("thrice", per * 3), ("cut last", per[:-1]), ("cut first", per[1:]), ("reversed", per[::-1]),
                 ("one row more", per + per[:1]), ("with row 0", ((0, 1, a0),) + per), ("kind", 7), ("kind", z), ("nested", (per,))):
        for k in (0, 1, 2):
            for u in {(x, y), (0, 0), P, *([M] if M else [])}: yield "period " + n, (d, *u, k, a0, q)
    for _ in range(12):
        i, j = rnd.randrange(L), rnd.randrange(3); r = list(per[i]); r[j] = max(0, r[j] + rnd.choice((-2, -1, 1, 2, a0, d))); r = tuple(r)
        yield "row field", (d, x, y, mode, a0, per[:i] + (r,) + per[i + 1:])
    i = rnd.randrange(L); r = per[i]
    for q in (r + (0,), r[:2], (), z, 5, ((), *r[1:]), (r[0], z, r[2]), (*r[:2], (r[2],)), r[::-1]):
        yield "row shape", (d, x, y, mode, a0, per[:i] + (q,) + per[i + 1:])
    if L > 1: yield "row dropped", (d, x, y, mode, a0, per[:i] + per[i + 1:])
    # a coefficient split 1 less: keeps recurrences, breaks the floor only
    if r[2] > 1:
        c = r[2] - 1; m = c * r[1] - r[0]
        if 0 < m <= a0 and (d - m * m) % r[1] == 0: yield "floor only", (d, x, y, mode, a0, per[:i] + ((r[0], r[1], c), (m, (d - m * m) // r[1], 1)) + per[i + 1:])
    yield "evidence of d+1", (d, x, y, mode, *(evidence(d + 1) if isqrt(d + 1) ** 2 != d + 1 else (a0 + 1, ())))
    yield "outer longer", v + (0,)
    yield "outer shorter", v[:5]
def forged(maxd):
    """For every d, squares too: all rows from the exact recurrence with ANY a in 1..2a0, m>=0, depth <= 3, claims 0..2."""
    for d in range(0, maxd):
        for a0 in range(max(0, isqrt(d) - 1), isqrt(d) + 2):
            def go(m, q, a, rows, depth):
                yield tuple(rows)
                if depth == 3 or q == 0: return
                m2 = a * q - m
                if m2 < 0 or m2 * m2 > d or (d - m2 * m2) % q: return
                q2 = (d - m2 * m2) // q
                for a2 in range(0, 2 * a0 + 2): yield from go(m2, q2, a2, rows + [(m2, q2, a2)], depth + 1)
            for rows in go(0, 1, a0, [], 0): yield d, a0, rows
def fitting(a0, per):
    """The claims that this evidence, true or not, would support: accepted as soon as the rows pass."""
    A, A1, Q, Q1, c = 1, 0, 0, 1, a0
    for r in per: A, A1, Q, Q1, c = c * A + A1, A, c * Q + Q1, Q, r[2]
    return [(A, Q, 1), (2 * A * A + 1, 2 * A * Q, 0)] if len(per) % 2 else [(A, Q, 0), (0, 0, 2)]
def attack(doc, quick=False):
    mc, rnd, tally, wrong = Machine(doc), random.Random(353), Counter(), Counter(); ex = {}
    def one(kind, v):
        want, got = truth(v), show(mc.run(v)); tally[kind, "accept" if want[0] == "p" else "refuse"] += 1
        if got != want: wrong[kind, want, got] += 1; ex.setdefault((kind, want, got), v)
    for d in range(2, 30 if quick else 131):
        if isqrt(d) ** 2 == d: continue
        for v in certs(d):
            one("true", v)
            for k, w in mutants(v, rnd): one(k, w)
    # all small documents: d 0..8, a0 0..3, zero to two rows with m 0..3, q 0..3, a 0..4
    if not quick:
        rows = list(itertools.product(range(4), range(4), range(5)))
        for d in range(9):
            for a0 in range(4):
                for n in range(3):
                    if n == 2 and not a0 * a0 < d < (a0 + 1) ** 2: continue   # refused before the rows are read (seen for n<2)
                    for per in itertools.product(rows, repeat=n):
                        for c in fitting(a0, per): one("all small evidence", (d, *c, a0, per))
        for d in (2, 3, 5, 6, 7, 8, 10, 11, 12, 13):
            E = evidence(d)
            for x, y, k in itertools.product(range(12), range(8), range(4)): one("all small claims", (d, x, y, k, *E))
    for d, a0, rows in forged(12 if quick else 40):
        for c in fitting(a0, rows): one("forged rows", (d, *c, a0, rows))
    for d in range(1, 12):
        for a0 in (d, d + 1, d - 1): one("square d", (d * d, 1, 0, 0, a0, ((a0, 1, 2 * a0),))); one("square d", (d * d, 0, 0, 2, a0, ((a0, 1, 2 * a0),)))
    return tally, wrong, ex
# ---- planted faults: change a site and give the tree a fresh copy of the arm that is taken instead
def clone(f, k):
    s = f["sites"]; n = copy.deepcopy(s[k]); new = f"z{len(s)}"; s[new] = None
    def c(j): return clone(f, j)
    op = n[0]; assert op != "let"
    if op == "call": n[2] = [c(j) for j in n[2]]
    elif op == "prim": n[2] = [c(j) for j in n[2]]
    elif op == "case": n[3] = c(n[3])
    elif op == "tuple": n[1] = [c(j) for j in n[1]]
    elif op == "get": n[1], n[2] = c(n[1]), c(n[2])
    elif op == "length": n[1] = c(n[1])
    elif op == "case_of": n[1], n[3] = c(n[1]), [[i, c(b)] for i, b in n[3]]
    s[new] = n; return new
def text(f, k):
    n = f["sites"][k]; op = n[0]
    if op == "local": return n[1].split(".")[1]
    if op == "literal": return n[1]
    if op in ("prim", "call"): return n[1] + "(" + ",".join(text(f, j) for j in n[2]) + ")"
    return op
def drop(doc, name, test, good, also):
    """In each analysis of `test` in `name`, let the arms `also` do what the arm `good` does."""
    f = doc["program"]["definitions"][name]; hit = 0
    for k in [k for k, n in f["sites"].items() if n[0] == "case_of" and text(f, n[1]) == test]:
        n = f["sites"][k]; arms = dict(map(tuple, n[3]))
        for i in also: arms[i] = clone(f, arms[good])
        n[3] = [[i, arms[i]] for i in range(3)]; hit += 1
    assert hit, test; return hit
def faults():
    def f1(D):  # an inner row may have q = 1 (several periods)
        f = D["program"]["definitions"]["loop"]; s = f["sites"]; c = 0
        for k in list(s):
            if s[k] and s[k][0] == "case_of" and s[dict(map(tuple, s[k][3]))[2]][0] == "call" and s[dict(map(tuple, s[k][3]))[2]][1] == "loop":
                a = dict(map(tuple, s[k][3])); a[1] = clone(f, a[2]); s[k][3] = [[i, a[i]] for i in range(3)]; c += 1
        assert c == 8
    def f2(D): drop(D, "finish", "compare(odd,zero)", 1, (0, 2))        # no squaring, and mode 2 for odd L
    def f3(D): drop(D, "finish", "compare(y,zero)", 1, (0, 2))          # sentinel y
    def f4(D): drop(D, "pair", "compare(y,q)", 1, (0, 2))               # y not compared
    def f5(D):                                                          # floor test, right half
        f = D["program"]["definitions"]["loop"]; c = 0
        for k in list(f["sites"]):
            n = f["sites"][k]
            if n[0] == "prim" and n[1] == "add" and text(f, k).startswith("add(s22,one)"): n[2] = [n[2][0], clone(f, n[2][0])]; c += 1
        assert c == 4   # now 2a in place of a+1
    def same(name, test, side, by):   # replace one operand of a comparison, so that the test always passes
        def g(D):
            f = D["program"]["definitions"][name]; c = 0
            for k in list(f["sites"]):
                n = f["sites"][k]
                if n[0] == "prim" and n[1] == "compare" and text(f, k) == test:
                    new = f"y{len(f['sites'])}"; f["sites"][new] = by; n[2] = [new, n[2][1]] if side == 0 else [n[2][0], new]; c += 1
            assert c, test
        return g
    zero = ["literal", "zero"]
    return {"inner q=1 allowed": f1, "parity ignored": f2, "sentinel y ignored": f3, "y ignored": f4, "2a for a+1 in the floor": f5,
            "m<=a0 dropped": same("loop", "compare(s14,a0)", 0, zero),
            "a*q <= a0+m dropped": same("loop", "compare(mul(s22,s18),add(a0,s14))", 0, zero),
            "a0+m < (a+1)q dropped": same("loop", "compare(add(a0,s14),mul(add(s22,one),s18))", 0, zero),
            "a0^2 < d dropped": same("main", "compare(mul(s26,s26),s10)", 0, zero),
            "period not empty dropped, one test": same("main", "compare(s97,zero)", 0, ["literal", "one"])}
def main():
    t = time.time(); doc = load(); tally, wrong, ex = attack(doc, len(sys.argv) > 1)
    print("documents", sum(tally.values()), "of them to accept", sum(n for (k, a), n in tally.items() if a == "accept"))
    for (k, a), n in sorted(tally.items()): print(f"  {k}: {a} {n}")
    print("wrong answers", dict(wrong), ex)
    for n, f in faults().items():
        D = load()
        try: f(D)
        except (AssertionError, KeyError) as e: print("FAULT NOT PLANTED", n, repr(e)); continue
        ta, wr, ex = attack(D, True)
        print("planted:", n, "-> wrong", sum(wr.values()), "of", sum(ta.values()), {k: c for k, c in wr.most_common(3)}, "smallest", str(min(ex.values(), key=lambda v: len(str(v)), default=None))[:120])
    print("seconds", round(time.time() - t), file=sys.stderr)
if __name__ == "__main__": big(main)

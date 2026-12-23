"""Attacks on the two checkers and the library.  attack.py PROGRAM.json [REF|-] [n] [evaluator sample size]
Hand-made cases, damaged and random certificates against the strict judge of e3.py; library against own algebra; a sample on the evaluator;
then planted faults: every reached refusal `zero of the checking functions is turned into `one, one at a time, and the same bank must notice."""
import sys, random, copy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e3 import *
prog = json.load(open(sys.argv[1])); REF = sys.argv[2] if len(sys.argv) > 2 else "-"; N = int(sys.argv[3]) if len(sys.argv) > 3 else 3000; NE = int(sys.argv[4]) if len(sys.argv) > 4 else 60
rnd = random.Random(313)
def mono(*e, c=1): return {tuple(e): Fr(c)}
X, Y, Z, ONE = mono(1, 0, 0), mono(0, 1, 0), mono(0, 0, 1), mono(0, 0, 0)
def rq(k=6): return Fr(rnd.randint(-k, k), rnd.choice([1, 1, 1, 2, 3, 4, 6]))
def rp(t=3, d=2, k=5): return clean({tuple(rnd.randint(0, d) for _ in range(3)): rq(k) for _ in range(rnd.randint(0, t))})
def sosv(f, gs): return (enc(f), lst((fr(w), enc(g)) for w, g in gs))
def nsv(fh): return lst((enc(f), enc(h)) for f, h in fh)
def sosum(gs):
    f = {}
    for w, g in gs: f = padd(f, psc(pmul(g, g), w))
    return f
def rgs(): return [(abs(rq()) + Fr(1, rnd.choice([1, 2, 3])), rp()) for _ in range(rnd.randint(0, 3))]
def rns():
    """a true system: pick f1.., h1.., and close the sum with f_last = 1 - rest, h_last = 1, or a constant trick"""
    fh = [(rp(2), rp(2)) for _ in range(rnd.randint(0, 2))]; s = {}
    for f, k in fh: s = padd(s, pmul(f, k))
    c = rnd.choice([1, 2, -3, Fr(1, 2)]); fh.append((psc(padd(ONE, s, -1), c), psc(ONE, Fr(1) / c))); rnd.shuffle(fh); return fh
JUNK = [0, 1, 2, 3, (), (0,), (0, 0), (0, 0, 0), (1, 0, 0), (0, 0, 0, 0), ((), ()), NONE, Case("order", 1, ()), Case("truth", 0, ()), Case("zsign", 0, 1), Case("zrow", 0, 0), Case("zrow", 1, 0),
        Case("zrow", 1, 1), Case("zrow", 0, ()), Case("zrow", 1, Case("zrow", 0, 1)), Case("option", 1, 1), Case("pcmd", 6, ()), Case("pout", 0, 1), fr(1), fr(-1), fr(0), (zr(0), 2), (zr(2), 2), (zr(1), 0), (zr(0), 0),
        (zr(1), 1, 1), (zr(-2), 2), (1, 1), (Case("zsign", 0, 1), 1), (zr(1), zr(1)), (zr(1), NONE), enc(X), enc(ONE), enc(psc(ONE, -1))]
def nodes(v, path=()):
    yield path
    kids = [v.v] if type(v) is Case else v if istup(v) else ()
    for i, k in enumerate(kids): yield from nodes(k, path + (i,))
def put(v, path, fn):
    if not path: return fn(v)
    if type(v) is Case: return Case(v.ch, v.j, put(v.v, path[1:], fn))
    return v[:path[0]] + (put(v[path[0]], path[1:], fn),) + v[path[0] + 1:]
def damage(v):
    path = rnd.choice(list(nodes(v)))
    def fn(x):
        r = rnd.random()
        if isnat(x) and r < .6: return max(0, x + rnd.choice([-1, 1, 1, 2]))
        if type(x) is Case and r < .3: return Case(x.ch, 1 - x.j if x.j < 2 else 0, x.v)
        if type(x) is Case and r < .5: return Case(rnd.choice(["truth", "zsign", "option", "pout"]), x.j % 2, x.v)
        if istup(x) and x and r < .15: return x + (rnd.choice(JUNK),)
        if istup(x) and x and r < .3: return x[:-1]
        if istup(x) and len(x) == 2 and r < .4: return (x[1], x[0])
        if istup(x) and len(x) == 2 and istup(x[1]) and len(x[1]) == 2 and r < .6: return (x[1][0], (x[0], x[1][1]))     # exchange two cells
        if istup(x) and len(x) == 2 and r < .75: return (x[0], x)                                                    # repeat a cell
        return rnd.choice(JUNK)
    return put(v, path, fn)
# ---- 1 hand-made (name, op, value, expected answer written by hand)
s2 = sosv
A = padd(X, Y, -1); f2 = sosum([(1, A), (2, Z)])
half = enc(X)
HAND = [
 ("zero=empty", "sos", ((), ()), 1), ("one=empty", "sos", (enc(ONE), ()), 0), ("-1=empty", "sos", (enc(psc(ONE, -1)), ()), 0), ("empty system", "ns", (), 0),
 ("zero=1*0^2", "sos", s2({}, [(1, {})]), 1), ("lagrange", "sos", s2(f2, [(1, A), (2, Z)]), 1), ("squares permuted", "sos", s2(f2, [(2, Z), (1, A)]), 1), ("square negated", "sos", s2(f2, [(1, psc(A, -1)), (2, Z)]), 1),
 ("square split", "sos", s2(f2, [(1, A), (1, Z), (1, Z)]), 1), ("weight 8, half square", "sos", s2(f2, [(1, A), (8, psc(Z, Fr(1, 2)))]), 1),
 ("weights exchanged", "sos", s2(f2, [(2, A), (1, Z)]), 0), ("two errors that cancel in x^2 only", "sos", s2(f2, [(Fr(1, 2), A), (Fr(1, 2), padd(X, Y)), (2, Z)]), 0),
 ("missing square", "sos", s2(f2, [(1, A)]), 0), ("extra zero square", "sos", s2(f2, [(1, A), (2, Z), (5, {})]), 1), ("zero weight", "sos", s2(f2, [(1, A), (2, Z), (0, X)]), 0),
 ("negative weight, true", "sos", s2(psc(pmul(X, X), -1), [(-1, X)]), 0), ("negative and positive cancel, true", "sos", s2({}, [(1, X), (-1, X)]), 0), ("weights 2-1, true", "sos", s2(pmul(X, X), [(2, X), (-1, X)]), 0),
 ("-1 as 1*1^2", "sos", s2(psc(ONE, -1), [(1, ONE)]), 0), ("weight -0", "sos", (enc({}), (((Case("zrow", 1, 0), 1), enc({})), ())), 0),
 ("weight 2/2", "sos", (enc(pmul(X, X)), (((zr(2), 2), half), ())), 0), ("weight 1/0", "sos", (enc({}), (((zr(1), 0), ()), ())), 0), ("weight 0/0", "sos", (enc({}), (((zr(0), 0), ()), ())), 0), ("weight natural", "sos", (enc(pmul(X, X)), ((1, half), ())), 0),
 ("weight sign of another choice", "sos", (enc(pmul(X, X)), (((Case("truth", 0, 1), 1), half), ())), 0), ("weight numerator nested", "sos", (enc(pmul(X, X)), (((Case("zrow", 0, zr(1)), 1), half), ())), 0),
 ("item with 3 fields", "sos", (enc(pmul(X, X)), ((fr(1), half, ()), ())), 0), ("cell with 3 fields", "sos", (enc(pmul(X, X)), ((fr(1), half), (), ())), 0), ("end mark 0", "sos", (enc(pmul(X, X)), ((fr(1), half), 0)), 0), ("end mark none", "sos", (enc(pmul(X, X)), ((fr(1), half), NONE)), 0), ("end mark <0>", "sos", (enc(pmul(X, X)), ((fr(1), half), (0,))), 0),
 ("payload triple", "sos", (enc({}), (), ()), 0), ("payload single", "sos", (enc({}),), 0), ("payload natural", "sos", 5, 0), ("payload none", "sos", NONE, 0), ("payload empty", "sos", (), 0), ("proposition 0", "sos", (0, ()), 0), ("proposition none", "sos", (NONE, ()), 0),
 ("prop. with zero term", "sos", ((((0, 0, 0), fr(0)), ()), ()), 0), ("prop. x twice cancelling", "sos", ((((1, 0, 0), fr(1)), (((1, 0, 0), fr(-1)), ())), ()), 0), ("prop. descending", "sos", (lst([((2, 0, 0), fr(1)), ((0, 0, 2), fr(1))]), lst([(fr(1), enc(X)), (fr(1), enc(Z))])), 0),
 ("prop. x^2 as 2/2", "sos", (lst([((2, 0, 0), (zr(2), 2))]), lst([(fr(1), enc(X))])), 0), ("square x as half+half", "sos", (enc(pmul(X, X)), lst([(fr(1), lst([((1, 0, 0), fr(Fr(1, 2)))] * 2))])), 0),
 ("exponent of 2 places", "sos", (enc(pmul(X, X)), lst([(fr(1), lst([((1, 0), fr(1))]))])), 0), ("exponent of 4 places", "sos", (enc(pmul(X, X)), lst([(fr(1), lst([((1, 0, 0, 0), fr(1))]))])), 0), ("exponent signed", "sos", (enc(pmul(X, X)), lst([(fr(1), lst([((zr(1), 0, 0), fr(1))]))])), 0),
 ("linear", "ns", nsv([(X, ONE), (padd(ONE, X, -1), ONE)]), 1), ("linear permuted", "ns", nsv([(padd(ONE, X, -1), ONE), (X, ONE)]), 1), ("f and h exchanged", "ns", nsv([(ONE, X), (ONE, padd(ONE, X, -1))]), 1),
 ("constant system 1", "ns", nsv([(ONE, ONE)]), 1), ("constant 2", "ns", nsv([(psc(ONE, 2), psc(ONE, Fr(1, 2)))]), 1), ("sum -1", "ns", nsv([(ONE, psc(ONE, -1))]), 0), ("sum 2", "ns", nsv([(ONE, psc(ONE, 2))]), 0), ("sum 0", "ns", nsv([(X, {}), ({}, X)]), 0),
 ("only h exchanged", "ns", nsv([(padd(pmul(X, X), ONE, -1), X), (X, psc(ONE, -1))]), 0), ("missing multiplier", "ns", ((enc(X), enc(ONE)), ((enc(padd(ONE, X, -1)),), ())), 0), ("extra multiplier", "ns", ((enc(X), enc(ONE), enc(ONE)), ((enc(padd(ONE, X, -1)), enc(ONE)), ())), 0),
 ("extra equation with h=0", "ns", nsv([(X, ONE), (padd(ONE, X, -1), ONE), (Y, {})]), 1), ("payload natural ", "ns", 1, 0), ("payload none ", "ns", NONE, 0), ("system x^2+1, h=1", "ns", nsv([(padd(pmul(X, X), ONE), ONE)]), 0),
 ("big exponent", "sos", s2(mono(2**70, 0, 2), [(1, mono(2**69, 0, 1))]), 1), ("big exponent off by one", "sos", s2(mono(2**70 + 1, 0, 2), [(1, mono(2**69, 0, 1))]), 0), ("big coefficient", "sos", s2(psc(pmul(X, X), Fr(2**90, 3**40)), [(Fr(2**90, 3**40), X)]), 1),
]
def certs(n):
    """random right, wrong and damaged ones; the judge decides"""
    for i in range(n):
        k = i % 8
        if i % 2 == 0:
            gs = rgs(); f = sosum(gs)
            if k == 0: rnd.shuffle(gs); yield "sos", s2(f, gs)
            elif k == 2: yield "sos", damage(s2(f, gs))
            elif k == 4:                                                    # two errors at once: weight*k^2, square/k (right) or /k with weight*k (wrong)
                if gs:
                    j = rnd.randrange(len(gs)); w, g = gs[j]; t = Fr(rnd.randint(1, 3), rnd.randint(1, 3)); gs[j] = (w * t * rnd.choice([t, 1]), psc(g, rnd.choice([1, -1]) / t))
                yield "sos", s2(f, gs)
            else:                                                           # one coefficient of one part moved, sometimes the proposition too
                if gs: j = rnd.randrange(len(gs)); w, g = gs[j]; gs[j] = (w * rnd.choice([1, 1, -1]), padd(g, {tuple(rnd.randint(0, 1) for _ in range(3)): rq(2)}) )
                yield "sos", s2(rnd.choice([f, sosum(gs)]), gs)
        else:
            fh = rns()
            if k == 1: yield "ns", nsv(fh)
            elif k == 3: yield "ns", damage(nsv(fh))
            elif k == 5: a = [x for x, _ in fh]; b = [y for _, y in fh]; rnd.shuffle(b); yield "ns", nsv(zip(a, b))
            else: j = rnd.randrange(len(fh)); f, g = fh[j]; fh[j] = (f, padd(g, {(0, 0, rnd.randint(0, 1)): rq(1)})); yield "ns", nsv(fh)
def libwant(op, v):
    """strict expectation for a library operation on any value"""
    try:
        need(istup(v) and len(v) == 2); p = rpoly(v[0])
        if op == "scale": w = enc(psc(p, rfr(v[1])))
        elif op == "eval": need(istup(v[1]) and len(v[1]) == 3); w = fr(pev(p, [rfr(x) for x in v[1]]))
        else: q = rpoly(v[1]); w = int(p == q) if op == "eq" else enc(pmul(p, q) if op == "mul" else padd(p, q, -1 if op == "sub" else 1))
        return Case("pout", 0, w)
    except Bad: return Case("pout", 1, ())
def attempt(M, op, v):
    try: return M.run(op, v)
    except Unmatched: return "unmatched"
    except Cap: return "capped"
def bank(M, rows, stop=False):
    tab = Counter(); wrong = []
    for op, v, want, why in rows:
        got = attempt(M, op, v)
        if got != want: wrong.append((op, why, got, v))
        tab[(op, why, str(got) if isnat(got) or type(got) is str else show(got)[:20])] += 1
        if wrong and stop: break
    return tab, wrong
def main():
    M = Machine(prog)
    for n, op, v, want in HAND:
        j = judge(op, v); assert j[0] == want, ("hand and judge differ", n, j)
    rows = [(op, v) + judge(op, v) for _, op, v, _ in HAND] + [(op, v) + judge(op, v) for op, v in certs(N)]
    # all junk as a payload, as an item, as each part
    for a in JUNK:
        for op, v in [("sos", a), ("ns", a), ("sos", (a, ())), ("sos", ((), a)), ("sos", ((), (a, ()))), ("sos", ((), ((a, ()), ()))), ("sos", ((), ((fr(1), a), ()))), ("ns", (a, ())), ("ns", ((a, enc(ONE)), ())), ("ns", ((enc(ONE), a), ()))]: rows.append((op, v) + judge(op, v))
    tab, wrong = bank(M, rows); print("CHECKERS", len(HAND), "hand,", len(rows), "in all")
    for k, c in sorted(tab.items()): print("  %-4s %-24s -> %s : %d" % (*k, c))
    print("  disagreements with the judge:", len(wrong), [(w[0], w[1], w[2], show(w[3])[:200]) for w in wrong[:3]])
    # library
    lib = Counter(); bad = 0
    for i in range(N):
        a, b = rp(5, 3), rp(5, 3)
        if i % 5 == 0: b = padd(psc(a, -1), rp(1))
        pt = [rq(3) for _ in range(3)]; c = rq()
        for op, v, w in [("add", (enc(a), enc(b)), enc(padd(a, b))), ("sub", (enc(a), enc(b)), enc(padd(a, b, -1))), ("mul", (enc(a), enc(b)), enc(pmul(a, b))), ("scale", (enc(a), fr(c)), enc(psc(a, c))), ("eval", (enc(a), tuple(map(fr, pt))), fr(pev(a, pt))),
                         ("eq", (enc(a), enc(b)), int(a == b)), ("eq", (enc(a), enc(dict(a))), 1), ("nestedadd", (nenc(a), nenc(b)), nenc(padd(a, b))), ("nestedmul", (nenc(a), nenc(b)), nenc(pmul(a, b)))]:
            if i % 4 == 3 and op[0] != "n":
                v = damage(v); w = libwant(op, v)
            else: w = Case("pout", 0, w)
            got = attempt(M, op, v); ok = got == w; bad += not ok; lib[(op, got.j if type(got) is Case else got, "ok" if ok else "WRONG")] += 1
            if not ok and bad < 4: print("  LIB", op, show(v)[:300], got, w)
    print("LIBRARY", sum(lib.values()), "runs, wrong:", bad); print("  " + ", ".join("%s pout.%s %s %d" % (*k, c) for k, c in sorted(lib.items(), key=str)))
    # evaluator sample: hand cases first
    if REF != "-":
        agree = Counter()
        small = [r for r in rows[len(HAND):] if len(show(r[1])) < 400]
        for op, v, want, why in rows[:len(HAND)] + rnd.sample(small, NE):
            got = attempt(M, op, v); m = list(M.m); rc, pj, pv = evaluator(REF, document(prog, op, v))
            ok = rc == 0 and pj["projection"].get("result") == got == want and pv["terminal"].get("committed_pair", pv.get("committed_pair")) == m[:2] and pv.get("committed_prefix_after") == m[2] if rc == 0 else False
            agree[(op, got, "agrees with evaluator in answer, W, C, E" if ok else "DIFFERS rc=%s" % rc)] += 1
            if not ok: print("  DIFF", rc, str(pj)[:300], str(pv)[:900], m); break
        for k, c in sorted(agree.items()): print("EVALUATOR", *k, c)
    # planted faults
    chk = ["p_sos", "p_soswalk", "p_nswalk", "p_valid", "p_termvalid", "p_expvalid", "q_rawstatus", "q_status", "q_isint", "p_eqcore", "p_qeq", "q_order_eq"]; dead = seen = 0; rows2 = rows[:]; deadlist = []
    one = lambda t: lst([t]); ds = [((0, 0, zr(1)), fr(1)), ((0, zr(1), 0), fr(1)), ((0, 0, NONE), fr(1)), ((0, 0, 0), (zr(1), NONE)), ((0, 0, 0), fr(0)), ((0, 0, 0), (zr(3), 6)), ((0, 0, 0), (Case("zrow", 1, ()), 1))]
    pairs = [(one(t), one(t)) for t in ds] + [(enc(a), enc(b)) for a in (X, Y, ONE, {}, padd(X, Y), psc(X, 2), psc(X, Fr(1, 2)), psc(X, -1)) for b in (X, Y, ONE, {}, padd(X, Y), psc(X, 2), psc(X, Fr(1, 2)), psc(X, -1))]
    rows2 += [("eq", v, libwant("eq", v), "library") for v in pairs]; assert not bank(M, rows2)[1]
    parent = lambda S, s: next((j for x in S.values() if x[0] == "case_of" for j, b in x[3] if b == s), "root")
    surv = []; acc = Counter()
    for fn in chk:
        S = prog["program"]["definitions"][fn]["sites"]
        for s, n in S.items():
            flip = {"zero": "one", "two": "zero"}.get(n[1]) if n[0] == "literal" else None
            if fn == "q_rawstatus" and n == ["literal", "one"]: flip = "zero"
            if flip is None: continue
            # leave indices and comparison operands alone: only literals that are a whole answer
            if any((x[0] in ("prim", "get") and s in (x[2] if x[0] == "prim" else x[1:])) or (x[0] == "call" and s in x[2]) for x in S.values()): continue
            if (fn, s) not in M.reached: dead += 1; deadlist.append((fn, s, parent(S, s))); continue
            q = copy.deepcopy(prog); q["program"]["definitions"][fn]["sites"][s] = ["literal", flip]
            _, wr = bank(Machine(q), rows2, stop=True)
            if wr: seen += 1; acc[(wr[0][1], str(wr[0][2])[:12])] += 1
            else: surv.append((fn, s))
    print("PLANTED faults seen:", seen, "| literals never reached:", dead, dict(Counter("arm %s" % x[2] for x in deadlist)), [x for x in deadlist if x[2] != 2], "| reached but not seen:", surv); print("  first notice (judge's reason, wrong answer):", dict(acc))
def plant_on_evaluator():
    """the positivity check removed, on the reference evaluator: -x^2 = (-1) x^2 must now be accepted"""
    q = copy.deepcopy(prog); S = q["program"]["definitions"]["p_soswalk"]["sites"]; v = sosv(psc(pmul(X, X), -1), [(-1, X)])
    print("PLANT on evaluator: before", evaluator(REF, document(prog, "sos", v))[1]["projection"].get("result"), end=" ")
    for x in S.values():                                  # case numerator zrow: arm 1 (negative) answers one
        if x[0] == "case_of" and x[2] == "zrow": S[dict(x[3])[1]] = ["literal", "one"]
    print("after", evaluator(REF, document(q, "sos", v))[1]["projection"].get("result"))
big(main)
if REF != "-": big(plant_on_evaluator)

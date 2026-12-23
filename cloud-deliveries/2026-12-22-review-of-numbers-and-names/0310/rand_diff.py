"""Random differential test of the author's E3 fraction library on the reference evaluator against the reviewer's oracle
(Python Fraction + the promises of REPORT §3 for wrong shapes) and the reviewer's meter (prices).
Run: python3 -B rand_diff.py PROGRAM.json REF N SEED OUT.jsonl [ORACLE_FAULT]
ORACLE_FAULT plants an oracle fault (read-rejects-unreduced | status-ignores-gcd | checker-skips-bezout) to show the test can fail."""
import sys, json, random, math
from fractions import Fraction as F
from multiprocessing import Pool
from e3model import *
from calls10 import CTX, P, N, fr, cmd
NONE_ = Case("option", 0, ())
def zr(i): return P(i) if i >= 0 else N(-i - 1)
def int_of(v):
    if isinstance(v, Case) and v.name == "zrow" and isinstance(v.payload, int) and not isinstance(v.payload, bool):
        return v.payload if v.j == 0 else -v.payload - 1
    return None
FAULT = None
def rawstat(t):
    if istup(t) and len(t) == 2 and int_of(t[0]) is not None and isinstance(t[1], int):
        return 1 if t[1] == 0 else 0
    return 2
def status(t):
    s = rawstat(t)
    if s == 0 and math.gcd(abs(int_of(t[0])), t[1]) != 1 and FAULT != "status-ignores-gcd": return 2
    return s
def val(t): return F(int_of(t[0]), t[1])
def canon(q): return (zr(q.numerator), q.denominator)
def ok(v): return Case("qout", 0, v)
def err(s): return Case("qout", 1 if s == 1 else 2, ())
def unary(op, a):
    s = status(a)
    if s: return err(s)
    q = val(a)
    if op == "neg": return ok(canon(-q))
    return Case("qout", 1, ()) if q == 0 else ok(canon(1 / q))
def binary(op, a, b):
    for x in (a, b):
        s = status(x)
        if s: return err(s)
    x, y = val(a), val(b)
    if op == "add": return ok(canon(x + y))
    if op == "sub": return ok(canon(x - y))
    if op == "mul": return ok(canon(x * y))
    if op == "cmp": return ok(order(0 if x < y else 1 if x == y else 2))
    return Case("qout", 1, ()) if y == 0 else ok(canon(x / y))
def checker(op, a, b, c, u, v):
    if status(a) or status(b) or rawstat(c) or int_of(u) is None or int_of(v) is None: return 0
    Nn, Dd = int_of(c[0]), c[1]
    if int_of(u) * Nn + int_of(v) * Dd != 1 and FAULT != "checker-skips-bezout": return 0
    want = val(a) + val(b) if op == "checkadd" else val(a) * val(b)
    return 1 if F(Nn, Dd) == want else 0
def harm(n): return ok(canon(sum((F(1, k) for k in range(1, n + 1)), F(0))))
def oracle(op, x):
    """Promise for the fraction function op on argument x (already extracted from the command)."""
    if op == "fromint": return ok((x, 1)) if int_of(x) is not None else Case("qout", 2, ())
    if op == "read":
        s = rawstat(x)
        if FAULT == "read-rejects-unreduced" and s == 0: s = status(x)
        return err(s) if s else ok(canon(val(x)))
    if op in ("neg", "inv"): return unary(op, x)
    if op in ("add", "sub", "mul", "cmp", "div"): return binary(op, *x)
    if op == "gcd":
        a, b = x
        return math.gcd(a, b) if isinstance(a, int) and isinstance(b, int) else Case("qout", 2, ())
    if op in ("harmeach", "harmfinal"): return harm(x) if isinstance(x, int) else Case("qout", 2, ())
    if op in ("checkadd", "checkmul"): return checker(op, *x)
    if op == "solve":
        for t in x:
            s = status(t)
            if s: return err(s)
        a, b, c, d, e, f = map(val, x); det = a * d - b * c
        if det == 0: return Case("qout", 3, ())
        return ok((canon((e * d - b * f) / det), canon((a * f - e * c) / det), 1))
OPS = "fromint read neg add sub mul cmp inv div gcd harmeach harmfinal checkadd checkmul solve".split()
ARITY = {"add": 2, "sub": 2, "mul": 2, "cmp": 2, "div": 2, "gcd": 2, "checkadd": 5, "checkmul": 5, "solve": 6}
def rint(r):
    k = r.random()
    return r.randint(-3, 3) if k < .4 else r.randint(-60, 60) if k < .8 else r.randint(-10**12, 10**12)
def rfrac(r):
    while True:
        n, d = rint(r), abs(rint(r)) or 1
        g = math.gcd(abs(n), d); return fr(n // g, d // g)
def wrong(r):
    """(shape class, value)"""
    n, d = rint(r), abs(rint(r)) + 1
    k = r.randrange(20)
    W = [("W1", r.randint(0, 40)), ("W1", NONE_), ("W1", order(r.randrange(3))), ("W1", zr(n)),
         ("W2", ()), ("W2", (zr(n),)), ("W2", (zr(n), d, r.randint(0, 5))),
         ("W3", (abs(n), d)), ("W3", (Case("zsign", r.randrange(2), abs(n)), d)), ("W3", (order(1), d)), ("W3", ((), d)),
         ("W4", (Case("zrow", r.randrange(2), ()), d)), ("W4", (Case("zrow", r.randrange(2), zr(1)), d)),
         ("W5", (zr(n), zr(d))), ("W5", (zr(n), ())), ("W5", (zr(n), NONE_)),
         ("W6", (zr(n), 0)), ("W6", (zr(n), 0)),
         ("W7", None), ("W7", None)]
    c, v = W[k]
    if c == "W7":
        q = F(n, d); m = r.randint(2, 9)
        if r.random() < .2: v = (P(0), r.randint(2, 50))
        else: v = (zr(q.numerator * m), q.denominator * m)
    return c, v
def operand(r, pw):
    if r.random() < pw: return wrong(r)
    return "ok", rfrac(r)
def bez(n, d):
    """u, v with u*n + v*d = 1 for coprime n, d>0 (extended Euclid on integers)."""
    def eg(a, b):
        if b == 0: return (a, 1, 0)
        g, x, y = eg(b, a % b); return (g, y, x - (a // b) * y)
    g, x, y = eg(n, d)
    if g < 0: x, y = -x, -y
    assert x * n + y * d == 1; return x, y
def make(r):
    op = r.choice(OPS); classes = []
    if op == "fromint":
        if r.random() < .35: c, v = wrong(r); x = v if c != "W7" else NONE_; classes.append(c)
        else: x = zr(rint(r)); classes.append("ok")
    elif op in ("read", "neg", "inv"):
        c, x = operand(r, .45); classes.append(c)
    elif op in ("add", "sub", "mul", "cmp", "div"):
        xs = []
        for _ in range(2):
            c, v = operand(r, .3)
            if c == "ok" and r.random() < .15: v = fr(0, 1)
            xs.append(v); classes.append(c)
        x = tuple(xs)
    elif op == "gcd":
        xs = []
        for _ in range(2):
            if r.random() < .25: c, v = wrong(r); v = v if c != "W7" else (); classes.append(c)
            else: v = abs(rint(r)); classes.append("ok")
            xs.append(v)
        x = tuple(xs)
    elif op in ("harmeach", "harmfinal"):
        if r.random() < .3: c, x = wrong(r); x = x if c != "W7" else zr(2); classes.append(c)
        else: x = r.randint(0, 9); classes.append("ok")
    elif op in ("checkadd", "checkmul"):
        ca, a = operand(r, .2); cb, b = operand(r, .2); classes += [ca, cb]
        if ca == cb == "ok":
            q = val(a) + val(b) if op == "checkadd" else val(a) * val(b)
        else: q = F(rint(r), abs(rint(r)) + 1)
        c = canon(q); u, v = bez(q.numerator, q.denominator); u, v = zr(u), zr(v)
        k = r.randrange(10)
        if k == 0: c = (zr(q.numerator * 2), q.denominator * 2); classes.append("claim-unreduced")
        elif k == 1: c = canon(q + 1); classes.append("claim-wrong")
        elif k == 2: u = zr(int_of(u) + 1); classes.append("witness-wrong")
        elif k == 3: cc, c = wrong(r); classes.append("claim-" + cc)
        elif k == 4: u = Case("zsign", 0, 1); classes.append("witness-kind")
        else: classes.append("claim-ok")
        x = (a, b, c, u, v)
    else:
        xs = []
        for _ in range(6):
            c, v = operand(r, .06); xs.append(v); classes.append(c)
        if r.random() < .15 and all(cl == "ok" for cl in classes): xs[2], xs[3] = xs[0], xs[1]  # singular
        x = tuple(xs)
    return op, x, classes
def job(a):
    i, op, x, prog_path, ref = a
    t = json.load(open(prog_path)); t["context"] = CTX
    v = cmd(OPS.index(op), x)
    m = Meter(t["program"]); mres = show(m.run("main", v, literal_pool(t)))
    rc, res, pair, n, e = run_ref(ref, doc(t, v, "r%05d" % i))
    return i, rc, str(res), pair, n, e, mres, [m.W, m.C], m.E
if __name__ == "__main__":
    prog, ref, n, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    if len(sys.argv) > 6: FAULT = sys.argv[6]
    r = random.Random(seed); cases = [make(r) for _ in range(n)]
    with Pool(2) as p: results = p.map(job, [(i, op, x, prog, ref) for i, (op, x, cl) in enumerate(cases)], chunksize=8)
    stats = {}; fails = 0
    with open(out, "w") as f:
        for (op, x, cl), (i, rc, res, pair, ne, e, mres, mp, me) in zip(cases, results):
            want = show(oracle(op, x)) if not isinstance(oracle(op, x), int) else str(oracle(op, x))
            okv = rc == 0 and res == want; okp = (pair == mp and ne == me)
            wrongshape = any(c not in ("ok", "claim-ok") for c in cl)
            key = (op, "wrong" if wrongshape else "valid")
            s = stats.setdefault(key, [0, 0, 0]); s[0] += 1; s[1] += okv; s[2] += okp
            if not (okv and okp): fails += 1
            f.write(json.dumps({"i": i, "op": op, "arg": show(x) if not isinstance(x, int) else x, "classes": cl, "ref": res,
                                "oracle": want, "value_ok": okv, "ref_pair": pair, "ref_events": ne, "meter": mp + [me], "price_ok": okp}, ensure_ascii=False) + "\n")
    tot = sum(s[0] for s in stats.values()); w = sum(s[0] for k, s in stats.items() if k[1] == "wrong")
    print("calls %d, with a wrong shape %d (%.0f%%), failures %d, oracle fault %s" % (tot, w, 100.0 * w / tot, fails, FAULT))
    for k in sorted(stats): print("%-10s %-5s n=%4d value-agree=%4d price-agree=%4d" % (k[0], k[1], *stats[k]))

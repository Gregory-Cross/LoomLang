"""Shared parts, not run by itself: values, start documents, an evaluator of the program text with prices, the shape model, the REPORT's formulas.
Values: natural = int; tuple = ("t", (..)); case = ("c", choice, number, payload). Written from E3-b/c, PROGRAM.json and REPORT.md only."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref
sys.setrecursionlimit(100000)
E = ("t", ()); NONE = ("c", "option", 0, E); OPS = ["fromnat", "neg", "add", "sub", "cmp", "mul", "div", "size", "check"]
CNT = {"option": 2, "order": 3, "truth": 2, "zrow": 2, "zcmd": 9}
nat = lambda v: isinstance(v, int)
P = lambda v: ("c", "zrow", 0, v); N = lambda v: ("c", "zrow", 1, v); T = lambda *v: ("t", v); O = lambda j: ("c", "order", j, E)
Z = lambda z: P(z) if z >= 0 else N(-z - 1)
isz = lambda v: not nat(v) and v[0] == "c" and v[1] == "zrow"
proper = lambda v: isz(v) and nat(v[3])
def dec(v): return v[3] if v[2] == 0 else -v[3] - 1
def text(v):
    if nat(v): return str(v)
    if v[0] == "t": return "⟨" + ",".join(map(text, v[1])) + "⟩"
    return "%s.%d(%s)" % (v[1], v[2], text(v[3]))
bits = lambda x: max(1, x.bit_length()); h = lambda v: bits(v) if nat(v) else 1
def document(prog, value, key="x", W=10**15, C=10**15, defs=None):
    pool = {"zero": 0, "one": 1, "two": 2, "three": 3, "empty": ["tuple", []]}; seen = {0: "zero", 1: "one", 2: "two", 3: "three", E: "empty"}
    def add(v):
        if v in seen: return seen[v]
        if nat(v): r = v if v < 2**53 else ["natural", v.bit_length(), "".join(reversed(bin(v)[2:]))]
        elif v[0] == "t": r = ["tuple", [add(x) for x in v[1]]]
        else: r = ["case", v[1], CNT[v[1]], v[2], add(v[3])]
        seen[v] = "v%d" % len(pool); pool[seen[v]] = r; return seen[v]
    top = add(value)
    return {"batch": "R", "start": key, "context": {"admission": "a", "admission_map": "m", "build": "b", "descriptors": {"canonical": "K0", "hash": "H0",
        "profile": "a3b-pair"}, "export": "b", "program": "p", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool,
        "admissions": {"input": top}, "offered": ["input"], "grant": {"W": W, "C": C}, "declarations": prog["declarations"], "program": defs or prog["program"],
        "selection": ["main", "entry", 1], "builtin_pool": []}
def call(op, args): return ("c", "zcmd", OPS.index(op), args[0] if op in ("fromnat", "neg", "size") else ("t", tuple(args)))
def reference(REF, d):
    """(result text, W, C, paid events) or a string saying what went wrong"""
    x, out, err = ref.run(REF, d); L = ref.records(out) if x == 0 else []
    if x or not L or L[-1]["kind"] != "public-projection": return "exit %d %s" % (x, err[:200])
    last = [r for r in L if r["kind"] == "private-event"][-1]; pr = L[-1]["projection"]
    return (str(pr["result"]) if "result" in pr else json.dumps(pr, sort_keys=True), *last["committed_pair"], last["committed_prefix_after"])
# ---- prices of E3-b
def pw(a, b): return bits(2 * (a + b + 2))
def A(x, y): a, b = bits(x), bits(y); return a + b + 3 * (max(a, b) + 1) + 4 * pw(a, b), bits(x + y)
def S(x, y): a, b = bits(x), bits(y); return 2 * a + b + 4 * pw(a, b) + 2 * (max(a, b) + 1), bits(max(0, x - y))
def K(x, y): a, b = bits(x), bits(y); return a + b + 4 + 4 * pw(a, b) + (2 * a if a == b else 0), 2
# ---- evaluator of the program text
class Eval:
    def __init__(s, prog): s.D = prog["program"]["definitions"]; s.pool = prog["pool"]
    def lit(s, l): v = s.pool[l]; return v if nat(v) else E
    def pay(s, w, c=0): s.W += w; s.C += c; s.n += 1
    def run(s, v): s.W = s.C = s.n = 0; s.pay(1); return s.body("main", [v]), s.W, s.C, s.n
    def body(s, f, a):
        D = s.D[f]
        if "root" in D: return s.ev(f, D["sites"], D["root"], {"%s.%s" % (f, p): x for p, x in zip(D["parameters"], a)})
        for i, R in enumerate(D["rules"]):
            env = {}
            def m(p, v):
                if p[0] == "var": env["%s.r%d.%s" % (f, i, p[1])] = v; return True
                return not nat(v) and v[0] == "c" and v[1:3] == (p[1], p[2]) and (m(p[3][0], v[3]) if p[3] else v[3] == E)
            if all(m(p, v) for p, v in zip(R["patterns"], a)): return s.ev(f, D["sites"], R["body"], env)
        raise Exception("unmatched")
    def ev(s, f, G, k, env):
        g = G[k]; o = g[0]; e = lambda j: s.ev(f, G, j, env)
        if o == "local": s.pay(1); return env[g[1]]
        if o == "literal": s.pay(1); return s.lit(g[1])
        if o == "let": v = e(g[1]); return s.ev(f, G, g[2], {**env, "%s.%s" % (f, k): v})
        if o == "call": a = [e(x) for x in g[2]]; s.pay(1); return s.body(g[1], a)
        if o == "tuple": a = tuple(e(x) for x in g[1]); s.pay(sum(map(h, a)) + len(a) + 1, len(a) + 1); return ("t", a)
        if o == "case": v = e(g[3]); s.pay(h(v) + 2, 2); return ("c", g[1], g[2], v)
        if o == "case_of":
            v = e(g[1])
            if nat(v) or v[0] != "c" or v[1] != g[2]: return NONE
            for j, b in g[3]:
                if j == v[2]: return s.ev(f, G, b, {**env, "%s.%s.b%d" % (f, k, j): v[3]})
            return e(g[4])
        if o == "get":
            t = e(g[1]); i = e(g[2])
            if nat(t) or t[0] != "t" or not nat(i) or i >= len(t[1]): s.pay(h(t) + h(i) + 1); return NONE
            s.pay(2 + bits(i)); return t[1][i]
        x, y = map(e, g[2])
        if not (nat(x) and nat(y)): s.pay(h(x) + h(y) + 1); return NONE
        s.pay(*{"add": A, "sub": S, "compare": K}[g[1]](x, y))
        return x + y if g[1] == "add" else max(0, x - y) if g[1] == "sub" else O((x > y) - (x < y) + 1)
# ---- what each function answers on EVERY value, by shape (written by hand from the text, Python integers for the arithmetic)
def model(op, a):
    if op == "fromnat": return P(a[0])
    if op == "check": return m_check(*a)
    if not all(map(isz, a)): return NONE
    x, y = a[0], a[-1]; u, v = x[3], y[3]; ok = nat(u) and nat(v); same = x[2] == y[2]; pos = x[2] == 0
    if op == "size": return u if pos else u + 1 if ok else NONE
    if op == "neg": return Z(-dec(x)) if ok else NONE if pos else P(NONE)
    if op == "add": return Z(dec(x) + dec(y)) if ok else (P if pos else N)(NONE) if same else NONE
    if op == "sub": return Z(dec(x) - dec(y)) if ok else NONE if same else (P if pos else N)(NONE)
    if op == "cmp": return O(0 if y[2] == 0 else 2) if not same else O((dec(x) > dec(y)) - (dec(x) < dec(y)) + 1) if ok else NONE
    if op == "mul":
        if ok: return Z(dec(x) * dec(y))
        if same and pos: return P(0) if u == 0 else P(NONE)
        if same: return P(NONE)
        p = u if pos else v
        return NONE if not nat(p) else P(0) if p == 0 else N(NONE)
    if op == "div":
        if y == P(0): return T(P(0), x)
        if ok: d = dec(y); r = dec(x) % abs(d); return T(Z((dec(x) - r) // d), P(r))
        if y[2] == 0 and not nat(v): return NONE
        return NONE if not pos else T(P(NONE), P(NONE)) if y[2] == 0 else T(NONE, P(NONE))
def m_check(a, b, q, r):
    if not all(map(isz, (a, b, q, r))): return 0
    if all(map(proper, (a, b, q, r))):
        a, b, q, r = map(dec, (a, b, q, r)); return int(q == 0 and r == a) if b == 0 else int(0 <= r < abs(b) and a == q * b + r)
    x, y, z, w = a[3], b[3], q[3], r[3]
    if b[2] == 0 and not nat(y): return NONE
    if b == P(0):
        if q[2] == 1 or a[2] != r[2]: return 0
        return NONE if not nat(z) else 0 if z else NONE
    if r[2] == 1: return 0
    d = y + (b[2] == 1) if nat(y) else None
    if d is None or not nat(w): return NONE
    if w >= d: return 0
    if (a[2] ^ b[2]) != q[2] and not (a[2] == 0 and b[2] == 1): return 0        # sign of q cannot fit
    if a[2] == 0 and b[2] == 1 and q[2] == 0: return NONE if not nat(z) else 0 if z else NONE
    if not nat(z): return NONE
    return 0 if a[2] == 1 and z == 0 and q[2] == 0 else NONE
# ---- the formulas of REPORT.md section 4, retyped
def plus(*t): return sum(x[0] for x in t), sum(x[1] for x in t)
R = lambda k: (k, 0)
F = lambda x: (bits(x) + 2, 2)
Tu = lambda u, v: (u + v + 3, 3)
def packneg(x): return plus(R(3), K(x, 0), F(0)) if x == 0 else plus(R(4), K(x, 0), S(x, 1), F(x - 1))
def mixed(x, y): return plus(R(5), K(x, y), S(x, y), S(x - y, 1), F(x - y - 1)) if x > y else plus(R(4), K(x, y), S(y, x), F(y - x))
def diff(x, y): return plus(R(5), K(x, y), S(y, x), S(y - x, 1), F(y - x - 1)) if x < y else plus(R(4), K(x, y), S(x, y), F(x - y))
def ladder(n, d, w):
    if d > n: return plus(R(2), K(d, n), R(2), Tu(1, bits(n)))
    j, r = divmod(n, 2 * d); z = 2 * w * j
    t = plus(R(2), K(d, n), R(13), A(d, d), A(w, w), ladder(n, 2 * d, 2 * w), K(d, r))
    return plus(t, R(1)) if d > r else plus(t, R(8), A(z, w), S(r, d), Tu(bits(z + w), bits(r - d)))
def nmul(a, b):
    if a == 0: return plus(R(3), K(a, 0))
    return plus(R(5), K(a, 0), K(b, 0)) if b == 0 else plus(R(12), K(a, 0), K(b, 0), ladder(b, 1, a))
def mulmix(x, y): return plus(R(3), K(x, 0), F(0)) if x == 0 else plus(R(7), K(x, 0), A(y, 1), nmul(x, y + 1), S(x * (y + 1), 1), F(x * (y + 1) - 1))
def divpn(q, r): return plus(R(3), packneg(q), F(r), Tu(1, 1))
def divpp(q, r): return plus(R(2), F(q), F(r), Tu(1, 1))
def vplus(a, d, q, r):
    t = plus(R(2), K(q, 0))
    if q == 0: return plus(t, R(3), K(a, r))
    t = plus(t, R(2), K(q, 1))
    return plus(t, R(4), A(d, r), K(a, d + r)) if q == 1 else plus(t, R(6), nmul(d, q), A(d * q, r), K(a, d * q + r))
def vminus(a, d, q, r):
    t = plus(R(2), K(q, 0))
    if q == 0: return plus(t, R(1))
    t = plus(t, R(2), K(q, 1))
    return plus(t, R(4), A(a, r), K(d, a + r)) if q == 1 else plus(t, R(6), nmul(d, q), A(a, r), K(d * q, a + r))
def formula(op, a):
    """price from the REPORT, proper integers. For check the REPORT leaves the head dispatch to a script: that part here is the reviewer's."""
    if op == "fromnat": return plus(R(4), R(1), F(a[0]))
    a = list(map(dec, a)); s = [z < 0 for z in a]; p = [-z - 1 if z < 0 else z for z in a]; x, y = p[0], p[-1]
    if op == "neg": return plus(R(4), plus(R(3), A(x, 1), F(x + 1)) if s[0] else plus(R(1), packneg(x)))
    if op == "size": return plus(R(4), plus(R(3), A(x, 1)) if s[0] else R(2))
    if op == "add":
        b = plus(R(5), mixed(*((x, y) if s[1] else (y, x)))) if s[0] != s[1] else plus(R(5), A(x, y), A(x + y, 1), F(x + y + 1)) if s[0] else plus(R(4), A(x, y), F(x + y))
    elif op == "sub":
        b = plus(R(5), diff(*((y, x) if s[0] else (x, y)))) if s[0] == s[1] else plus(R(4), A(x, y), F(x + y)) if s[0] else plus(R(5), A(x, y), A(x + y, 1), F(x + y + 1))
    elif op == "cmp": b = plus(R(3), (3, 2)) if s[0] != s[1] else plus(R(4), K(*((y, x) if s[0] else (x, y))))
    elif op == "mul":
        b = plus(R(5), mulmix(*((x, y) if s[1] else (y, x)))) if s[0] != s[1] else \
            plus(R(7), A(x, 1), A(y, 1), nmul(x + 1, y + 1), F((x + 1) * (y + 1))) if s[0] else plus(R(5), nmul(x, y), F(x * y))
    elif op == "div":
        b = plus(R(2), R(0) if s[1] else plus(R(2), K(y, 0)))
        if a[1] == 0: b = plus(b, R(2), F(0), Tu(1, 1))
        else:
            M, d = abs(a[0]), abs(a[1]); q, r = divmod(M, d); mag = lambda g, u: plus(R(2), A(u, 1)) if g else R(1)
            b = plus(b, mag(s[0], x), mag(s[1], y), R(15 if s[0] else 14), ladder(M, d, 1))
            if not s[0]: o = divpn(q, r) if s[1] else divpp(q, r)
            elif r == 0: o = plus(R(2), K(0, 0), divpp(q, 0) if s[1] else divpn(q, 0))
            elif s[1]: o = plus(R(6), K(r, 0), A(q, 1), F(q + 1), S(d, r), F(d - r), Tu(1, 1))
            else: o = plus(R(5), K(r, 0), F(q), S(d, r), F(d - r), Tu(1, 1))
            b = plus(b, o)
    elif op == "check": return plus(R(25), rule(a, s, p))
    return plus(R(13), b)
def rule(a, s, p):
    x, y, z, w = p; M = abs(a[0]); b = R(0)
    if not s[1]:
        b = plus(R(2), K(y, 0))
        if y == 0:
            if s[2] or s[0] != s[3]: return plus(b, R(1))
            b = plus(b, R(2), K(z, 0)); return plus(b, R(1)) if z else plus(b, R(3), K(x, w))
    if s[3]: return plus(b, R(1))
    d = abs(a[1]); b = plus(b, plus(R(2), A(y, 1)) if s[1] else R(1), R(2), K(w, d))
    if w >= d or (s[1] and s[0] and s[2]) or (not s[1] and s[0] != s[2]): return plus(b, R(1))
    if s[1] and not s[0] and not s[2]: b = plus(b, R(2), K(z, 0)); return plus(b, R(1)) if z else plus(b, R(3), K(x, w))
    arg = lambda g, u: plus(R(2), A(u, 1)) if g else R(1)
    return plus(b, R(3), arg(s[0], x), arg(s[2], z), (vminus if s[0] else vplus)(M, d, abs(a[2]), w))

#!/usr/bin/env python3
"""gen.py OUT : start documents for the seven later operations (profile a4-pair), one per line. Deterministic.

A small model of the prices (written from the table of the operations and the table of edition 3) is used only to put allowances at,
just below and far below a price. A wrong model makes a start less sharp; it can hide no difference, since the answers come from the two
evaluators alone. Allowances of an exact start leave 0 and 0, which the comparison counts, so the model is itself checked.
Start names: op-family-number[-variant]."""
import json, random, sys
from pathlib import Path

OPS = ["and", "or", "xor", "shl", "shr", "mul", "divmod"]
rnd = random.Random(20261223)
bits = lambda n: max(1, n.bit_length())
nat = lambda v: isinstance(v, int)
h = lambda v: bits(v) if nat(v) else 1
NONE = ("case", "option", 2, 0, ("tuple",))
EMPTY = ("tuple",)
PAIR, SOME, FALSE = ("tuple", 1, 2), ("case", "option", 2, 1, 5), ("case", "truth", 2, 0, EMPTY)


def price(op, x, y):
    """work, construction, value"""
    if not (nat(x) and nat(y)):
        return h(x) + h(y) + 1, 0, NONE
    a, b = bits(x), bits(y)
    m, p = max(a, b), bits(2 * (a + b + 2))
    if op in ("and", "or", "xor"):
        v = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
        r = min(a, b) if op == "and" else m
        return a + b + r + 4 * p + r + 1, bits(v), v
    if op == "shl":
        r = a + 2 ** b - 1
        return a + b + r + 4 * bits(2 * (r + 2)) + b + 1 + r, a + y if x else 1, (x << y if y < 200000 else None)
    if op == "shr":
        near = b <= bits(a)
        r = max(1, a - (0 if b == 1 else 2 ** (b - 1))) if near else 1
        return a + b + r + 4 * bits(2 * (a + 2)) + (b + r if near else 1), max(1, a - y), (x >> y if y < a else 0)
    if op == "mul":
        return a + b + a + b + 8 * p + 2 * (a * b + a + b), bits(x * y), x * y
    if op == "divmod":
        if y == 0:
            return a + b + 4, 3, ("tuple", 0, x)
        if a < b:
            return a + b + a + 4 + 8 * p + 2 * (a + 4), a + 4, ("tuple", 0, x)
        B, K = b + 1, a - b + 1
        return a + b + a + 4 + B + 8 * p + 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3, 3 + bits(x // y) + bits(x % y), ("tuple", x // y, x % y)
    if op == "add":
        return a + b + m + 1 + 4 * p + 2 * (m + 1), bits(x + y), x + y
    if op == "sub":
        return a + b + a + 4 * p + 2 * (m + 1), bits(max(0, x - y)), max(0, x - y)
    if op == "compare":
        return a + b + 4 + 4 * p + (2 * m if a == b else 0), 2, ("case", "order", 3, (x > y) - (x < y) + 1, EMPTY)


class Doc:
    """An expression tree becomes a document. ("in",) ("lit",v) (op,e,e) ("tuple",e..) ("case",n,e) ("get",e,e) ("let",name,e,e)
    ("var",name) ("call",f,e..) with fs[f] = (parameters, body) ("match",choice,e,[e..])"""

    def __init__(s, body, x, fs=()):
        s.pool, s.fs, s.events, s.visits, s.x = {}, dict(fs), [], {}, x
        s.ref(x)
        s.defs = {"d": s.define("d", ["p"], body)}
        for f, (ps, e) in s.fs.items():
            s.defs[f] = s.define(f, ps, e)
        s.body, s.where = body, {}

    def ref(s, v):
        for k, w in s.pool.items():
            if w[0] == v and type(w[0]) is type(v):
                return k
        k = "abcdefghijklmnopqrstuvwxyz"[len(s.pool)] + str(len(s.pool))
        s.pool[k] = (v, None)
        if not nat(v):
            entry = ["tuple", [s.ref(c) for c in v[1:]]] if v[0] == "tuple" else ["case", v[1], v[2], v[3], s.ref(v[4])]
            s.pool[k] = (v, entry)
        return k

    def define(s, f, ps, e):
        sites = {}

        def put(e, env):
            o = f"s{len(sites)}"
            sites[o] = None
            t = e[0]
            if t == "in":
                n = ["local", f"{f}.{ps[0]}"]
            elif t == "var":
                n = ["local", env[e[1]]]
            elif t == "lit":
                n = ["literal", s.ref(e[1])]
            elif t == "tuple":
                n = ["tuple", [put(c, env) for c in e[1:]]]
            elif t == "case":
                n = ["case", "truth", e[1], put(e[2], env)]
            elif t == "let":
                i = put(e[2], env)
                n = ["let", i, put(e[3], {**env, e[1]: f"{f}.{o}"})]
            elif t == "call":
                n = ["call", e[1], [put(c, env) for c in e[2:]]]
            elif t == "get":
                n = ["get", *(put(c, env) for c in e[1:])]
            elif t == "match":
                sub = put(e[2], env)
                n = ["case_of", sub, e[1], [[i, put(b, env)] for i, b in enumerate(e[3])], None]
            else:
                n = ["prim", t, [put(c, env) for c in e[1:]]]
            sites[o] = n
            return o
        root = put(e, {q: f"{f}.{q}" for q in ps})
        return {"parameters": list(ps), "root": root, "sites": sites}

    def run(s):
        """The priced events of the full run: (place, name of the operation, work, construction)."""
        s.events, s.visits = [], {}

        def pay(f, o, name, w, c):
            s.visits[f, o] = s.visits.get((f, o), 0) + 1
            s.events.append(((f, o, s.visits[f, o]), name, w, c))

        def at(f, o, env):
            n = s.defs[f]["sites"][o]
            t = n[0]
            if t == "local":
                pay(f, o, t, 1, 0)
                return env[n[1]]
            if t == "literal":
                pay(f, o, t, 1, 0)
                return s.pool[n[1]][0]
            if t == "let":
                v = at(f, n[1], env)
                return at(f, n[2], {**env, f"{f}.{o}": v})
            if t == "case_of":
                v = at(f, n[1], env)
                return at(f, n[3][v[3]][1], env)
            if t == "case":
                v = at(f, n[3], env)
                pay(f, o, t, h(v) + 2, 2)
                return ("case", n[1], 2, n[2], v)
            vs = [at(f, c, env) for c in (n[1] if t == "tuple" else n[1:] if t == "get" else n[2])]
            if t == "tuple":
                pay(f, o, t, sum(map(h, vs)) + len(vs) + 1, len(vs) + 1)
                return ("tuple", *vs)
            if t == "call":
                pay(f, o, t, 1, 0)
                g = s.defs[n[1]]
                return at(n[1], g["root"], {f"{n[1]}.{q}": v for q, v in zip(g["parameters"], vs)})
            if t == "get":
                u, i = vs
                inside = not nat(u) and u[0] == "tuple" and nat(i) and i < len(u) - 1
                pay(f, o, "get", 2 + bits(i) if inside else h(u) + h(i) + 1, 0)
                return u[1 + i] if inside else NONE
            w, c, v = price(n[1], *vs)
            pay(f, o, n[1], w, c)
            return v
        pay("d", "entry", "entry", 1, 0)
        at("d", s.defs["d"]["root"], {"d.p": s.x})
        return s.events


out, had = [], set()


def emit(name, doc, W, C, schedule=None, select=None, group="seven"):
    if W < 0 or C < 0:
        return
    target = list(select or next((list(e[0]) for e in doc.events if e[1] in OPS), ["d", "entry", 1]))
    d = {"batch": group, "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B",
         "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P",
         "schedule": schedule or "no-external-interruption", "scope": "serial-root"},
         "pool": {k: (e if e is not None else v) for k, (v, e) in doc.pool.items()}, "admissions": {"h": doc.ref(doc.x)}, "offered": ["h"],
         "grant": {"W": W, "C": C}, "declarations": [], "program": {"entry": "d", "definitions": doc.defs}, "selection": target, "builtin_pool": []}
    body = json.dumps({**d, "start": ""}, separators=(",", ":"))
    if body not in had:
        had.add(body)
        out.append(json.dumps(d, separators=(",", ":")))


def shape(op, x, y, k):
    """x and y reach the operation in one of five ways."""
    if k == 0:
        return Doc((op, ("in",), ("lit", y)), x)
    if k == 1:
        return Doc((op, ("lit", x), ("in",)), y)
    if k == 2:
        return Doc(("call", "f", ("in",), ("lit", y)), x, {"f": (["u", "v"], (op, ("var", "u"), ("var", "v")))})
    if k == 3:
        return Doc(("let", "r", (op, ("in",), ("lit", y)), ("tuple", ("var", "r"), ("var", "r"))), x)
    return Doc((op, ("get", ("in",), ("lit", 0)), ("get", ("in",), ("lit", 1))), ("tuple", x, y))


def target(doc):
    """prefix of work and construction, and the price, of the first later operation; and the totals."""
    ev = doc.run()
    i = next(i for i, e in enumerate(ev) if e[1] in OPS)
    return (sum(e[2] for e in ev[:i]), sum(e[3] for e in ev[:i]), ev[i][2], ev[i][3], sum(e[2] for e in ev), sum(e[3] for e in ev), list(ev[i][0]))


def variants(name, doc, which):
    pw, pc, w, c, W, C, site = target(doc)
    stop = lambda after, cause="c": {"selection": site, "after": after, "cause": cause}
    for v in which:
        if v == "ample": emit(name + "-ample", doc, W + 50, C + 9)
        if v == "exact": emit(name + "-exact", doc, W, C)
        if v == "work": emit(name + "-work", doc, pw + w - 1, C)
        if v == "cons" and c: emit(name + "-cons", doc, W, pc + c - 1)
        if v == "cons0" and c: emit(name + "-cons0", doc, W, pc)
        if v == "both": emit(name + "-both", doc, pw + w - 1, max(0, pc + c - 1))
        if v == "none": emit(name + "-none", doc, pw, pc)
        if v == "half": emit(name + "-half", doc, pw + w // 2, pc + c // 2)
        if v == "read": emit(name + "-read", doc, pw - 1, C)
        if v == "before": emit(name + "-before", doc, W, C, stop("before-quote"))
        if v == "hold": emit(name + "-hold", doc, W, C, stop("hold", "timer"))
        if v == "commit": emit(name + "-commit", doc, W, C, stop("commit", "power-loss"))
        if v == "holdcut": emit(name + "-holdcut", doc, W, max(0, pc + c - 1), stop("hold"))
        if v == "holdwork": emit(name + "-holdwork", doc, pw + w - 1, C, stop("hold"))
        if v == "beforecut": emit(name + "-beforecut", doc, pw, pc, stop("before-quote"))
        if v == "other": emit(name + "-other", doc, W, C, stop("commit"), ["d", "entry", 1])
        if v == "later": emit(name + "-later", doc, W, C, {"selection": [*site[:2], 2], "after": "hold", "cause": "c"}, [*site[:2], 2])


FULL = ["ample", "exact", "work", "cons", "cons0", "both", "none", "half", "read", "before", "hold", "commit", "holdcut", "holdwork", "beforecut", "other", "later"]
SOME_ = ["exact", "work", "cons"]

wide = {n: (rnd.getrandbits(n) | 1 << (n - 1)) for n in (63, 64, 65, 127, 128, 200, 1000, 1001, 1024)}
borders = [(0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2), (3, 3), (3, 1), (1, 3), (0, 7), (7, 0), (0, 8), (8, 0),
           (2, 3), (3, 2), (4, 3), (3, 4), (4, 4), (5, 4), (4, 5), (4, 6), (7, 7), (7, 8), (8, 7), (8, 8), (8, 9), (9, 8), (12, 8), (8, 12),
           (6, 1), (1, 6), (6, 5), (5, 6), (15, 16), (16, 15), (16, 16), (17, 16), (16, 17), (31, 33), (33, 31), (24, 16), (16, 24)]
for op in OPS:
    # shifts by large amounts belong to the family below
    pairs = [(x, y) for x, y in borders]
    pairs += [(rnd.getrandbits(rnd.randint(1, 12)), rnd.getrandbits(rnd.randint(1, 5 if op == "shl" else 12))) for _ in range(20)]
    for i, (x, y) in enumerate(pairs):
        name = f"{op}-border-{i}"
        full = (x, y) in ((0, 0), (1, 1), (0, 7), (7, 0), (8, 7), (7, 8), (5, 4), (8, 9), (16, 15))
        variants(name, shape(op, x, y, i % 5), FULL if full else SOME_ + [["none"], ["ample"], ["hold"], ["before"], ["commit"]][i % 5])
    # wrong kinds, left, right and both
    kinds = [(PAIR, 3), (3, PAIR), (SOME, 0), (0, SOME), (PAIR, SOME), (SOME, PAIR), (EMPTY, 200), (200, FALSE), (PAIR, PAIR), (FALSE, FALSE)]
    for i, (x, y) in enumerate(kinds):
        variants(f"{op}-kind-{i}", shape(op, x, y, i % 5), FULL if i in (0, 1, 4) else ["exact", "work", "none", "commit"])
    # no operand value from the pool: a none that an analysis or an earlier wrong kind gives
    variants(f"{op}-kind-made", Doc((op, ("add", ("in",), ("lit", PAIR)), ("lit", 6)), 6), FULL[:4] + ["hold", "commit"])
    # wide ones
    if op != "shl":
        W = wide
        ws = [(W[64], W[64]), (W[64], W[64] ^ 1), (W[65], W[64]), (W[64], W[65]), (W[127], W[128]), (W[128], W[127]), (W[200], W[200] ^ 1 << 198),
              (W[200], 1), (1, W[200]), (W[1000], W[1000]), (W[1001], W[1000]), (W[1000], W[1001]), (W[1000], 3), (3, W[1000]), (2 ** 1023, 2 ** 1023 - 1),
              (2 ** 1024 - 1, 2 ** 512 + 1), (2 ** 64, 2 ** 64 - 1), (2 ** 64 - 1, 2 ** 64), (W[1024], 0), (0, W[1024])]
        for i, (x, y) in enumerate(ws):
            variants(f"{op}-wide-{i}", shape(op, x, y, i % 5), SOME_ + (["hold", "commit"] if i % 3 == 0 else []))

# Left shifts: amounts on both sides of the rule b >= bits(W) + 2, W the work left at the shift
n = 0
for left in (0, 1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 64, 127, 128, 1023, 1024, 2 ** 64 - 1, 2 ** 64):
    for db in (0, 1, 2, 3):
        b = bits(left) + db
        for x in ((0, 1, 5) if db in (1, 2) else (1, 6)):
            for y in {2 ** (b - 1), 2 ** b - 1}:
                doc = shape("shl", x, y, (n % 5) if (n % 5) != 3 else 0)
                doc.events = []
                # the prefix does not depend on the amount being payable
                pre = {0: 3, 1: 3, 2: 4, 4: 1 + 2 * (1 + 1 + 0)}[(n % 5) if (n % 5) != 3 else 0]
                if n % 5 == 4:
                    pre = 1 + (1 + 1 + 3) + (1 + 1 + 3)
                site = ["f", doc.defs["f"]["root"], 1] if "f" in doc.defs else ["d", doc.defs["d"]["root"], 1]
                emit(f"shl-amount-{n}", doc, pre + left, (0, 1, 50)[n % 3], select=site)
                n += 1
for i, (x, y) in enumerate([(1, 2 ** 999), (0, 2 ** 1000 - 1), (wide[200], wide[1000]), (wide[1000], wide[64]), (1, wide[65])]):
    doc = shape("shl", x, y, i % 3)
    site = ["f", doc.defs["f"]["root"], 1] if "f" in doc.defs else ["d", doc.defs["d"]["root"], 1]
    emit(f"shl-hopeless-{i}", doc, 5000, 5000, select=site)
    for after in ("before-quote", "hold", "commit"):
        emit(f"shl-hopeless-{i}-{after}", doc, 5000, 5000, {"selection": site, "after": after, "cause": "c"}, site)
for i, (x, y) in enumerate([(wide[64], 0), (wide[64], 1), (wide[65], 64), (wide[127], 65), (wide[200], 200), (wide[1000], 1000), (1, 1000), (0, 1000), (0, 255), (0, 256), (1, 255), (1, 256), (3, 1023)]):
    variants(f"shl-wide-{i}", shape("shl", x, y, i % 5), SOME_ + ["hold", "half"])

# Right shifts: b against bits(a), and y about a
n = 0
for a in (1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 64, 200):
    x = 2 ** a - 1 - (rnd.getrandbits(a - 1) if a > 1 else 0)
    c = bits(a)
    for y in sorted({a - 1, a, a + 1, 2 ** (c - 1), 2 ** c - 1, 2 ** c, 2 ** (c + 1) - 1, 2 ** (c + 1), 0}):
        variants(f"shr-amount-{n}", shape("shr", x, y, n % 5), SOME_ if n % 2 else ["exact", "work", ["hold", "cons", "commit", "half"][n // 2 % 4]])
        n += 1

# Divisions with a chosen quotient and remainder
n = 0
for y in (1, 2, 3, 5, 8, 15, 16, 21, 2 ** 20 + 7, wide[64]):
    for x in sorted({0, y - 1, y, y + 1, 2 * y - 1, 2 * y, 7 * y, 7 * y + y - 1, 8 * y - 1, y * y, (1 << bits(y)) - 1, 1 << (bits(y) - 1), 1 << bits(y)}):
        variants(f"divmod-chosen-{n}", shape("divmod", x, y, n % 5), SOME_ + [["none"], ["hold"], ["commit"], []][n % 4])
        n += 1

# Programs in which a later operation follows on a result, so that names given to formed values show
V, L, I = lambda n: ("var", n), lambda v: ("lit", v), ("in",)
q, r = lambda e: ("get", e, L(0)), lambda e: ("get", e, L(1))
chains = {
    "horner": (("divmod", ("add", ("mul", I, L(10)), L(7)), L(10)), None),
    "rebuild": (("let", "t", ("divmod", I, L(5)), ("add", ("mul", q(V("t")), L(5)), r(V("t")))), None),
    "names": (("let", "t", ("divmod", I, L(5)), ("let", "s", ("shl", r(V("t")), L(2)), ("tuple", V("s"), q(V("t")), V("t"), ("xor", V("s"), q(V("t"))), V("s")))), None),
    "twice": (("let", "t", ("divmod", I, L(6)), ("divmod", q(V("t")), r(V("t")))), None),
    "thrice": (("tuple", ("divmod", I, L(3)), ("divmod", I, L(3)), ("divmod", L(0), L(3))), None),
    "zero-between": (("tuple", ("mul", I, L(2)), ("divmod", I, ("sub", I, I)), ("or", I, L(1)), ("divmod", I, L(9))), None),
    "bits": (("or", ("and", I, L(12)), ("xor", ("shr", I, L(2)), ("shl", L(3), L(1)))), None),
    "same-value": (("tuple", ("and", I, I), ("or", I, I), ("xor", I, I), ("mul", I, L(1)), ("shr", I, L(0)), ("shl", I, L(0))), None),
    "pair-fed": (("shl", ("divmod", I, L(3)), L(1)), None),
    "none-fed": (("mul", ("and", ("divmod", I, L(3)), I), L(4)), None),
    "gcd-step": (("call", "f", ("divmod", I, L(8)), L(8)), {"f": (["t", "m"], ("divmod", V("m"), r(V("t"))))}),
    "call-twice": (("tuple", ("call", "f", I, L(4)), ("call", "f", L(4), I)), {"f": (["a", "b"], ("mul", ("divmod", V("a"), V("b")), ("xor", V("a"), V("b"))))}),
    "case-of-order": (("match", "order", ("compare", ("and", I, L(4)), L(4)), [("shl", I, L(1)), ("divmod", I, L(4)), ("mul", I, I)]), None),
    "division-not-reached": (("match", "truth", L(FALSE), [("xor", I, L(5)), ("divmod", I, L(5))]), None),
    "division-not-reached-2": (("match", "order", ("compare", I, L(1)), [("shr", I, L(1)), ("mul", I, L(3)), ("tuple", ("shr", I, L(1)), ("and", I, L(1)))]), {"g": (["z"], ("divmod", V("z"), V("z")))}),
    "case-payload": (("case", 1, ("divmod", I, L(4))), None),
}
for name, (body, fs) in chains.items():
    for x in (0, 1, 7, 29, 2 ** 40 + 3):
        doc = Doc(body, x, fs or {})
        ev = doc.run()
        W, C = sum(e[2] for e in ev), sum(e[3] for e in ev)
        emit(f"chain-{name}-{x}-exact", doc, W, C)
        emit(f"chain-{name}-{x}-ample", doc, 2 * W, 2 * C, select=ev[-1][0])
        emit(f"chain-{name}-{x}-work", doc, W - 1, C, select=ev[-1][0])
        emit(f"chain-{name}-{x}-cons", doc, W, C - 1)
        sites = [e for e in ev if e[1] in OPS]
        for j, e in enumerate(sites[-2:]):
            for after in ("before-quote", "hold", "commit"):
                if (x, after) != (0, "hold"):
                    emit(f"chain-{name}-{x}-{j}-{after}", doc, W, C, {"selection": list(e[0]), "after": after, "cause": "c"})

# Divisions by zero, with and without a zero in the pool. shape 0 always holds 0 in the pool as the divisor; here y - y makes it.
for i, x in enumerate((0, 1, 5, 2 ** 64)):
    made = Doc(("divmod", I, ("sub", L(9), L(9))), x)
    held = Doc(("tuple", L(0), ("divmod", I, ("sub", L(9), L(9))), ("divmod", L(0), ("sub", L(9), L(9)))), x)
    for t, doc in (("made", made), ("held", held)):
        ev = doc.run()
        i_ = next(j for j, e in enumerate(ev) if e[1] == "divmod")
        w, c = sum(e[2] for e in ev[:i_ + 1]), sum(e[3] for e in ev[:i_ + 1])
        W, C = sum(e[2] for e in ev), sum(e[3] for e in ev)
        for v, (g, k) in dict(exact=(W, C), work=(w - 1, C), cons=(W, c - 1), none=(w - ev[i_][2], c - 3)).items():
            emit(f"divmod-zero-{t}-{i}-{v}", doc, g, k)
        for after in ("before-quote", "hold", "commit"):
            emit(f"divmod-zero-{t}-{i}-{after}", doc, W, C, {"selection": list(ev[i_][0]), "after": after, "cause": "c"})

# Refused before entry: a missing grant, an operation without a row under its profile, an unknown operation, wrong operand count
for op in OPS:
    doc = shape(op, 6, 3, 0)
    W, C = target(doc)[4:6]
    had_n = len(out)
    emit(f"{op}-entry", doc, W + 1, C + 1)
    base = out.pop() if len(out) > had_n else None
    d = json.loads(base)
    def push(n, change):
        e = json.loads(base); e["start"] = f"{op}-refused-{n}"; change(e); out.append(json.dumps(e, separators=(",", ":")))
    push("grant", lambda e: e["grant"].pop("W"))
    push("profile", lambda e: e["context"]["descriptors"].update(profile="a3b-pair"))
    push("name", lambda e: e["program"]["definitions"]["d"]["sites"]["s0"].__setitem__(1, op + "x"))
    push("one", lambda e: e["program"]["definitions"]["d"]["sites"].update(s0=["prim", op, ["s1"]]) or e["program"]["definitions"]["d"]["sites"].pop("s2"))
    push("visit", lambda e: e["selection"].__setitem__(2, 0))

names = [json.loads(l)["start"] for l in out]
assert len(set(names)) == len(names) and len(set(out)) == len(out)
Path(sys.argv[1]).write_bytes(("\n".join(out) + "\n").encode())
print(len(out), "documents")

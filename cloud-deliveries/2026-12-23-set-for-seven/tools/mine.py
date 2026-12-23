"""The starts that this delivery adds to the pieces. python3 mine.py > OUT.jsonl    each line: [name, document]
A program is written as a nested expression: an int or a pool label is a literal, "p" the parameter, (op, l, r), ("T", ...), ("case", c, j, e),
("let", i, b) with "l" for the nearest let, ("get", t, i), ("len", t), ("call", f, ...), ("of", subject, choice, [bodies], else), ("same", op, e) one child
in both places, ("@", name, e) names the site. A grant is given as what is left at the event under test (site t): W "w-1" or 7, C "c-1" or 0."""
import json, itertools, random
from writer import Run, CHOICES, write, bits, SEVEN
BIG = 10 ** 60
OPS = SEVEN
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def nat(n): return n if n < 2 ** 40 else ["natural", bits(n), bin(n)[2:][::-1]]

class Prog:
    def __init__(s, pool): s.pool, s.labels = pool, {json.dumps(v): k for k, v in pool.items()}; s.defs = {}
    def lab(s, e):
        if isinstance(e, str): return e
        v = json.dumps(nat(e))
        if v not in s.labels: k = f"v{e}" if e < 10 ** 6 else f"w{len(s.pool)}"; s.pool[k] = nat(e); s.labels[v] = k
        return s.labels[v]
    def define(s, d, params, body=None, rules=None):
        S = {}; n = [0]
        def new():
            n[0] += 1; return f"n{n[0]}"
        def go(e, lets):
            o = None
            if isinstance(e, tuple) and e[0] == "@": o, e = e[1], e[2]
            o = o or new(); S[o] = None
            if isinstance(e, int): S[o] = ["literal", s.lab(e)]
            elif isinstance(e, str): S[o] = ["local", lets[-1]] if e == "l" else ["local", lets[-2]] if e == "ll" else ["local", e[1:]] if e[0] == "$" else ["local", f"{d}.{e}"] if e in params else ["literal", e]
            elif e[0] in OPS + ("add", "sub", "compare", "pow", "div"): S[o] = ["prim", e[0], [go(e[1], lets), go(e[2], lets)]]
            elif e[0] == "same": k = go(e[2], lets); S[o] = ["prim", e[1], [k, k]]
            elif e[0] == "T": S[o] = ["tuple", [go(q, lets) for q in e[1:]]]
            elif e[0] == "case": S[o] = ["case", e[1], e[2], go(e[3], lets)]
            elif e[0] == "let": i = go(e[1], lets); S[o] = ["let", i, go(e[2], lets + [f"{d}.{o}"])]
            elif e[0] == "get": S[o] = ["get", go(e[1], lets), go(e[2], lets)]
            elif e[0] == "len": S[o] = ["length", go(e[1], lets)]
            elif e[0] == "call": S[o] = ["call", e[1], [go(q, lets) for q in e[2:]]]
            elif e[0] == "of":
                q = go(e[1], lets); S[o] = ["case_of", q, e[2], [[j, go(b, lets + [f"{d}.{o}.b{i}"])] for i, (j, b) in enumerate(e[3])], None if e[4] is None else go(e[4], lets)]
            else: raise ValueError(e)
            return o
        if rules is None: s.defs[d] = {"parameters": params, "root": go(body, []), "sites": S}
        else: s.defs[d] = {"parameters": params, "rules": [{"patterns": p, "body": go(b, [])} for p, b in rules], "sites": S}
    def doc(s, name, W=BIG, C=BIG, param=1, sel=None, hook=None, t="t", visit=1, decl=(), profile="a4-pair", builtin=(), choices=CHOICES, d="d", **extra):
        lab = s.lab(param)
        q = {"admissions": {"h": lab}, "batch": "E4S", "builtin_pool": list(builtin), "context": {"admission": "A", "admission_map": "M", "build": "B",
             "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
             "declarations": [list(x) for x in decl], "grant": {"C": BIG, "W": BIG}, "offered": ["h"], "pool": s.pool, "program": {"definitions": s.defs, "entry": "d"},
             "selection": sel or [d, t, visit], "start": name, **extra}
        if isinstance(W, str) or isinstance(C, str) or W != BIG or C != BIG:
            q["context"]["schedule"] = {"selection": [d, t, visit], "after": "before-quote", "cause": "x"}
            r = Run(json.loads(dump(q)), "ordinary", choices); r.go(); f = r.facts[-1]
            if not f["hook"]: raise ValueError("the event under test isn't reached: " + name)
            q["context"]["schedule"] = "no-external-interruption"
            left = lambda g, v: v if isinstance(g, int) else v if g == "" else None
            val = lambda g, v: g if isinstance(g, int) else v + int(g[1:] or 0)
            c = f["c"] if f["c"] is not None else 0; w = f["w"] if f["w"] is not None else 0
            q["grant"] = {"W": BIG - f["W"] + max(0, val(W, w)), "C": BIG - f["C"] + max(0, val(C, c))}
        if hook: q["context"]["schedule"] = {"selection": [d, t, visit], "after": hook, "cause": "test"}
        return [name, dump(q)]

def one(name, op, x, y, W="w", C="c", hook=None, pool=None, wrap=None, **k):
    """x (the parameter) op y."""
    p = Prog(dict(pool or {})); l = p.lab(x); e = ("@", "t", (op, "p", y)); p.define("d", ["p"], wrap(e) if wrap else e)
    return p.doc(name, W, C, param=l, hook=hook, **k)
def tour(name, items, last, pool=None, W="w", C="c", hook=None, **k):
    """items one after the other, then last, which is the event under test."""
    p = Prog(dict(pool or {})); e = last if last[0] == "@" else ("@", "t", last)
    for i in reversed(items): e = ("let", i, e)
    p.define("d", ["p"], e); return p.doc(name, W, C, hook=hook, **k)

WIDTHS = (31, 32, 33, 62, 63, 64, 65)
def words(op):
    out = []
    for i, w in enumerate(WIDTHS):
        x, y = (1 << w) - 1 - (5 << 3), (1 << WIDTHS[-1 - i]) - 3
        if op in ("shl", "shr"): out += [(op, x, w)] if w not in (62,) else [(op, x, 30)]
        else: out += [(op, x, y)] + ([(op, y, x)] if op != "divmod" else [(op, x, (1 << w) - 1 - (7 << 3)), (op, (1 << 70) + 9, y)])
    return out
A = (1 << 200) - (1 << 77) - 19; B = (1 << 193) - (1 << 130) + (1 << 64) - 1; ONES = (1 << 128) - 1
def small(op): return [(op, x, y) for x, y in ((0, 0), (0, 1), (1, 0), (1, 1), (0, 6), (6, 0), (1, 6), (6, 1))]
TOUR = {
    "mul": small("mul") + words("mul") + [("mul", x, y) for x, y in ((3, 4), (4, 4), (2, 2), (3, 3), (5, 5), (100, 100), (127, 64), (64, 127), (63, 65), (0, 1 << 70), (1 << 70, 0), (ONES, ONES), (ONES, 2 * ONES + 1), (A, B), (B, 3))],
    "funded": [("divmod", x, y) for x, y in ((0, 1), (1, 1), (6, 1), (7, 7), (4, 7), (7, 2), (6, 2), (12, 3), (13, 5), (4, 3), (100, 100), (100, 127), (127, 100), (255, 16), (256, 255), (32, 1), (62, 3), (8191, 127), (A, B), (A, 3), (ONES * ONES, ONES), (256811940123195797558, 68719476760), ((1 << 128) - 1, (1 << 64) + 1), ((1 << 192) - 1, (1 << 128) - (1 << 64)), (B, B - 1))] + words("divmod"),
    "short": [("divmod", x, y) for x, y in ((0, 2), (1, 2), (3, 4), (3, 7), (3, 8), (31, 32), (5, 1 << 64), ((1 << 63) - 1, 1 << 63), (B, A))],
    "div0": [("divmod", x, y) for x, y in ((0, 0), (1, 0), (3, 0), (15, 0), (63, 0), (127, 0), ((1 << 64) - 1, 0), (A, 0))],
    "shl": small("shl") + words("shl") + [("shl", x, y) for x, y in ((15, 1), (31, 1), (12, 1), (13, 5), (5, 3), (63, 3), (127, 4), (7, 7), (A, 65), (1, 33), (3, 31), (3, 32), (3, 65), (B, 1), (B, 127))],
    "near": [("shr", x, y) for x, y in ((0, 0), (0, 1), (1, 0), (1, 1), (6, 0), (6, 1), (6, 2), (6, 3), (5, 4 - 1), (16, 1), (31, 5), (31, 4), (32, 4), (63, 6), (255, 8), (256, 9), (127, 6), (0b1011011, 3), (6, 2), (8191, 2), (16383, 3), (A, 65), (A, 64), (A, 63), (A, 199), (A, 200), (A, 255), (A, 127), (B, 33))] + words("shr"),
    "far": [("shr", x, y) for x, y in ((0, 2), (1, 2), (3, 4), (6, 4), (31, 8), (63, 1 << 40), (8191, 16), (16383, 16), (127, 8), (A, 1 << 64), (A, 256), ((1 << 65) - 1, 1 << 70))],
}
for q in ("and", "or", "xor"):
    TOUR[q] = small(q) + words(q) + [(q, x, y) for x, y in ((12, 10), (10, 12), (12, 12), (12, 13), (9, 5), (85, 10), (10, 85), (85, 42), (64, 63), (63, 64), (8, 7), (100, 27), (51, 85), (A, B), (B, A), (A, A), (A, A ^ 1), (A, A ^ (1 << 66)), (3, 4), (4, 6), (7, 6), (100, 64), (64, 100))]
LAST = {"mul": ("mul", 5, 6), "funded": ("divmod", 13, 5), "short": ("divmod", 5, 9), "div0": ("divmod", 9, 0), "shl": ("shl", 5, 3), "near": ("shr", 45, 2), "far": ("shr", 5, 9),
        "and": ("and", 12, 10), "or": ("or", 9, 5), "xor": ("xor", 12, 10)}
VAL = {"t": ["tuple", ["a", "b"]], "a": 1000, "b": 7, "w": ["tuple", ["t", "a", "b", "t"]], "c": ["case", "option", 2, 1, "a"]}
def wrong(op): return [(op, x, y) for x, y in (("t", 6), (6, "t"), ("c", 1000), (1000, "c"), ("t", "c"), ("w", "w"), ("t", 0), (0, "t"))]

def starts():
    # 1. dense starts that return, each row paid to the last unit
    for f in TOUR:
        yield tour(f"all-{f}", TOUR[f], LAST[f])
        for h in ("commit", "hold", "before-quote"): yield tour(f"all-{f}-{h}", TOUR[f], LAST[f], hook=h)
    for op in OPS:
        yield tour(f"kinds-{op}", wrong(op) + [("mul", 2, 3)], (op, "t", 6), pool=VAL)
        for h in ("commit", "hold", "before-quote"): yield tour(f"kinds-{op}-{h}", wrong(op) + [("mul", 2, 3)], (op, "t", 6), pool=VAL, hook=h)
        yield one(f"kind-{op}-pool-none", op, "t", 6, pool=dict(VAL, e=["tuple", []], n=["case", "option", 2, 0, "e"]), builtin=["n"])
        yield one(f"kind-{op}-work", op, "t", 1000, W="w-1", pool=VAL); yield one(f"kind-{op}-case-work", op, 1000, "c", W="w-3", pool=VAL)
        for v in ("e", "n"): yield one(f"kind-{op}-{v}", op, 6, v, pool=dict(VAL, e=["tuple", []], n=["case", "option", 2, 0, "e"]))
    yield tour("kinds-all", [q for op in OPS for q in wrong(op)] + [("xor", 6, 3)], ("divmod", "t", 0), pool=VAL)
    old = [(op, x, y) for op in ("add", "sub", "compare") for x, y in ((0, 0), (1, 1), (6, 1), (1, 6), (6, 6), (12, 10), (12, 13), (A, B), (A, A), (A, A ^ (1 << 66)), (ONES, 1), (1 << 128, 1))]
    yield tour("old-three", old, ("mul", 3, 5), pool={}); yield tour("old-three-wrong", [(op, *q) for op in ("add", "sub", "compare") for q in (("t", 6), (6, "c"), ("t", "c"))], ("mul", 3, 5), pool=VAL)
    # 2. a stop at each row: one unit short of work with C over the ends of S, one unit short of construction, both short
    PAIRS = {"mul": ((1, 1), (1, 6), (6, 1), (0, 0), (3, 3), (5, 6), (12, 3), (A, B)), "funded": ((1, 1), (6, 1), (0, 1), (7, 7), (13, 5), (4, 7), (A, B)), "short": ((5, 9), (0, 2)), "div0": ((9, 0), (0, 0)),
             "shl": ((1, 1), (0, 1), (1, 2), (0, 2), (1, 3), (0, 5), (5, 1), (5, 3), (5, 0), (0, 0), (A, 7)), "near": ((5, 1), (45, 2), (45, 6), (7, 3), (1, 1), (0, 0), (5, 0), (A, 130)), "far": ((5, 9), (0, 2), (A, 1 << 64)),
             "and": ((12, 10), (12, 3), (3, 12), (1, 1), (0, 1), (12, 1)), "or": ((9, 5), (3, 12), (0, 0), (A, B)), "xor": ((12, 10), (12, 12), (12, 3), (3, 12), (1, 1), (1, 0), (A, A))}
    OPOF = {"funded": "divmod", "short": "divmod", "div0": "divmod", "near": "shr", "far": "shr"}
    for f, ps in PAIRS.items():
        op = OPOF.get(f, f)
        for x, y in ps:
            a, b, m = bits(x), bits(y), max(bits(x), bits(y)); n = f"{x if x < 10**6 else 'A'}-{y if y < 10**6 else 'B'}"
            if f in ("short", "div0"):
                yield one(f"{f}-{n}-w", op, x, y, W="w-1"); yield one(f"{f}-{n}-c", op, x, y, C="c-1"); yield one(f"{f}-{n}-wc", op, x, y, W="w-2", C="c-1"); yield one(f"{f}-{n}-c0", op, x, y, W="w+5", C=0)
                continue
            ends = {0, 1, 2, a - 1, a, a + 1, m - 1, m, m + 1, a + b - 1, a + b - 2, a + b, a + 4, 5, a + y if y < 99 else 3}
            for C in sorted(q for q in ends if q >= 0): yield one(f"{f}-{n}-w-C{C}", op, x, y, W="w-1", C=C)
            yield one(f"{f}-{n}-w9", op, x, y, W="w-9"); yield one(f"{f}-{n}-c", op, x, y, W="w+4", C="c-1"); yield one(f"{f}-{n}-wex-c", op, x, y, C="c-1"); yield one(f"{f}-{n}-c0", op, x, y, W="w", C=0); yield one(f"{f}-{n}-F", op, x, y)
    for op in ("add", "sub"):
        for x, y in ((6, 5), (1, 1), (6, 1), (1, 6), (9, 6), (0, 0)):
            for C in (0, 1, 2, 3, 4, 50): yield one(f"{op}-{x}-{y}-w-C{C}", op, x, y, W="w-1", C=C)
            yield one(f"{op}-{x}-{y}-c", op, x, y, C="c-1")
        for h in ("hold", "commit"): yield one(f"{op}-{h}", op, 6, 5, hook=h)
    # 3. the certified stop of shl
    for x in (0, 1, 5, 6, A):
        for y in (4, 5, 8, 15, 16, 31, 255, 1 << 20, 1 << 64, 1 << 130):
            b, a = bits(y), bits(x)
            for W in {0, 1, 2 ** (b - 2) if b < 40 else 9, (2 ** (b - 2) if b < 40 else 9) - 1, 2 ** min(b - 1, 80) - 1}:
                L, U = 2 ** min(b - 1, 200) + a, 2 ** min(b, 200) + a - 1
                for C in {0, 1, 2, L - 1, L, U - 1, U, U + 7}:
                    if (W < 2 or C in (0, 1, L)) and (y < 300 or C < 3): yield one(f"far-shl-{x if x < 9 else 'A'}-{y if y < 10**6 else str(b) + 'b'}-{bits(W)}.{W % 10}-{C if C < 10**6 else str(bits(C)) + "b" + str(C % 100)}", "shl", x, y, W=W, C=C)
    # 4. stops of the schedule around each row, and refusals before them
    for f, last in LAST.items():
        op, x, y = last
        for h in ("before-quote", "hold", "commit"):
            yield one(f"stop-{f}-{h}", op, x, y, hook=h); yield one(f"stop-{f}-{h}-open", op, x, y, hook=h, wrap=lambda e: ("of", ("T", e), "option", [(0, 1), (1, 1)], None))
            yield one(f"stop-{f}-{h}-open2", op, x, y, hook=h, wrap=lambda e: ("of", ("of", ("T", e), "truth", [], 2), "option", [(0, 1), (1, 1)], None))
        yield one(f"stop-{f}-late-w", op, x, y, W="w-1", hook="hold"); yield one(f"stop-{f}-late-c", op, x, y, C="c-1", hook="commit"); yield one(f"stop-{f}-late-c2", op, x, y, C="c-1", hook="hold")
        q = Prog({}); q.define("d", ["p"], ("mul", ("T", 1), ("@", "t", last))); yield q.doc(f"stop-{f}-unreached", hook="commit", visit=1, W="w+99", C="c+9")[:1] + [q.doc(f"stop-{f}-unreached", hook="commit", W="w+99", C="c+9")[1].replace('"selection":["d","t",1]},"scope"', '"selection":["d","t",2]},"scope"')]
    # 5. names
    q = Prog({}); q.define("d", ["p"], ("let", ("divmod", 13, 5), ("let", ("divmod", 5, 13), ("T", ("get", "l", 1), ("get", "ll", 0), ("get", "l", 0), ("@", "t", ("mul", 2, 2)))))); yield q.doc("names-after-division", "w+9", "c+5")
    for z in (0, 1):
        q = Prog({"z": 0} if z else {}); q.define("d", ["p"], ("let", ("sub", 1, "p"), ("let", ("@", "t", ("divmod", 9, "l")), ("T", ("get", "l", 1), ("add", ("get", "l", 1), 1), "ll", "l"))))
        yield q.doc(f"computed-zero-{'pool' if z else 'none'}", "w+99", "c+30")
        for h in ("hold", "commit", "before-quote"): yield q.doc(f"computed-zero-{'pool' if z else 'none'}-{h}", "w", "c", hook=h)
        q = Prog({"z": 0} if z else {})
        e = ("mul", 2, 3)
        for op, l, r in (("xor", 6, 6), ("and", 4, 3), ("shr", 6, 3), ("shr", 6, 64), ("mul", "l", 5), ("shl", "l", 3), ("or", "l", "l"), ("divmod", "l", 3), ("shl", 6, "l"), ("shr", 6, "l")): e = ("let", (op, l, r), ("let", ("sub", 1, 1), e))
        q.define("d", ["p"], ("let", ("sub", 1, 1), ("@", "t", ("T", e)))); yield q.doc(f"formed-zeros-{'pool' if z else 'none'}", "w", "c")
    for op in OPS:
        q = Prog({}); q.define("d", ["p"], ("@", "t", ("same", op, "p"))); yield q.doc(f"same-{op}", "w", "c", param=6)
        q = Prog({}); q.define("d", ["p"], ("@", "t", ("same", op, ("add", "p", 2)))); yield q.doc(f"same-formed-{op}", "w", "c", param=3)
    # 6. order of events and surroundings
    for op in OPS:
        for side in (0, 1):
            l, r = (("@", "t", ("mul", 3, 3)), 2) if side == 0 else (2, ("@", "t", ("mul", 3, 3)))
            q = Prog({}); q.define("d", ["p"], (op, l, r)); yield q.doc(f"operand-{op}-{'lr'[side]}-w", "w-1", "c+9", sel=["d", "n1", 1]); yield q.doc(f"operand-{op}-{'lr'[side]}-F", "w+500", "c+90", sel=["d", "n1", 1])
            q = Prog({}); q.define("f", ["q"], rules=[([["con", "option", 1, [["var", "x"]]]], "$f.r0.x")]); bad = ("@", "t", ("call", "f", 2)); q.define("d", ["p"], (op, bad, 3) if side == 0 else (op, 3, bad)); yield q.doc(f"unmatched-{op}-{'lr'[side]}", 9, 9)
            an = ("of", ("T", 1), "option", [(0, 1), (1, 1)], None)
            q = Prog({}); q.define("d", ["p"], ("@", "t", (op, an, 3) if side == 0 else (op, 3, an))); yield raw(q, f"screen-{op}-{'lr'[side]}")
        an = ("of", ("T", 1), "option", [(0, 1), (1, 1)], None)
        q = Prog({}); q.define("d", ["p"], ("@", "t", (op, ("let", 1, ("let", 2, an)), 3))); yield raw(q, f"screen-let-{op}")
        q = Prog({}); q.define("g", ["q"], (op, an, 3)); q.define("d", ["p"], ("@", "t", (op, 13, 2))); yield q.doc(f"screen-dead-{op}", "w", "c")
        for pr in ("a3a-pair", "a3b-pair"): q = Prog({}); q.define("d", ["p"], ("@", "t", (op, 13, 2))); yield raw(q, f"old-{pr[:3]}-{op}", profile=pr)
    q = Prog({}); q.define("d", ["p"], ("@", "t", ("divmod", 13, 2))); yield raw(q, "member-divmod", divmod="floor"); q = Prog({}); q.define("d", ["p"], ("@", "t", ("pow", 13, 2))); yield raw(q, "no-such-operation")
    for n, e in (("branch", ("of", ("case", "option", 1, 13), "option", [(1, ("@", "t", ("divmod", "l", 5)))], ("T",))), ("branch-shl", ("of", ("case", "option", 1, 13), "option", [(1, ("@", "t", ("shl", "l", 5)))], ("T",))),
                 ("deep", ("@", "t", ("or", ("xor", ("and", 13, 11), ("shl", 3, 2)), ("mul", ("shr", 45, 2), ("add", 1, 2))))), ("pair-result", ("@", "t", ("divmod", 13, 5))), ("zero-result", ("@", "t", ("divmod", 13, 0))),
                 ("analysis-of-none", ("of", ("@", "t", ("shr", ("T", 1), 2)), "option", [(0, 5)], 6))):
        q = Prog({}); q.define("d", ["p"], e); yield q.doc("in-" + n, "w+40", "c+9"); yield q.doc("in-" + n + "-other", "w+40", "c+9", sel=["d", "entry", 1]); yield q.doc("in-" + n + "-w", "w-1", "c+9")
    for n in range(2):
        q = Prog({}); body = ("@", "t", ("divmod", "q", "r"))
        if n: q.define("f", ["q", "r"], rules=[([["con", "truth", 0, []], ["var", "x"]], 5), ([["var", "x"], ["var", "y"]], ("@", "t", ("divmod", "$f.r1.x", "$f.r1.y")))])
        else: q.define("f", ["q", "r"], body)
        q.define("d", ["p"], ("T", ("call", "f", 13, 5), ("call", "f", 5, 13), ("call", "f", 9, 0)))
        for v in (1, 2, 3): yield q.doc(f"in-{'rule' if n else 'call'}-{v}", "w+400", "c+90", d="f", visit=v); yield q.doc(f"in-{'rule' if n else 'call'}-{v}-w", "w-1", "c+9", d="f", visit=v)
        for h in ("before-quote", "hold", "commit"): yield q.doc(f"in-{'rule' if n else 'call'}-2-{h}", "w", "c", d="f", visit=2, hook=h)
    # 7. pre-entry reports, large numbers, a budget used up before the row under test
    base = lambda: (lambda q: (q.define("d", ["p"], ("let", 3, ("@", "t", ("divmod", 13, 5)))), q)[1])(Prog({}))
    for n, k in (("unknown", {"sel": ["d", "nowhere", 1]}), ("structural", {"sel": ["d", "n1", 1]}), ("visit-zero", {"sel": ["d", "t", 0]})): yield raw(base(), "report-" + n, W=400, C=20, **k)
    yield raw(base(), "report-no-C", grant={"W": 400}); yield raw(base(), "report-handle", offered=["k"])
    for op, x, y in (("mul", 1 << 20000, 1 << 20000), ("mul", 1 << 40, 5), ("divmod", (1 << 20000) + 1, (1 << 9000) + 5), ("shl", 3, 1 << 35), ("shl", 3, (1 << 70) + 1)): yield one(f"dear-{op}-{bits(x)}-{bits(y)}", op, x, y, W="w-1" if op != "mul" or y < 9 else 7, C=5)
    for W in (1 << 64, (1 << 64) + 5, (1 << 32) - 1): yield one(f"grant-{bits(W)}-{W % 10}", "mul", 13, 11, W=W, C=1 << 64)
    for x in (0, 1): 
        for n, (y, C) in enumerate(((2, 0), (2, 1), (2, 2), (4, 1), (6, 2), (1, 0), (1, 1))):
            q = Prog({}); q.define("d", ["p"], ("@", "t", ("shl", ("sub", 1 if x else 1, 0 if x else 1), y))); yield q.doc(f"spent-shl-{x}-{n}", "w-1", C); yield q.doc(f"spent-shl-{x}-{n}-c", "w", C)

def later():
    """the starts written after the first score of the planted faults"""
    yield tour("all-funded-odd", [("divmod", 57, 5), ("divmod", 23, 2), ("divmod", (1 << 200) + 11, 1), ("divmod", ((1 << 90) + 11) * 77 + 5, 77)], ("divmod", 93, 8))
    yield tour("all-mul-ones", [("mul", (1 << 300) - 1, (1 << 290) - 1), ("mul", (1 << 257) - 1, (1 << 600) - 1)], ("mul", 7, 5))
    for op, x, y in (("sub", 6, 9), ("sub", 2, 300), ("divmod", 45, 5), ("divmod", 200, 3), ("divmod", 6, 1), ("shr", 45, 2), ("shr", 45, 1), ("shr", 45, 9)):
        for C in (0, 1, 3, 6, 50): yield one(f"sharp-{op}-{x}-{y}-C{C}", op, x, y, W="w-1", C=C)
    P = {"mul": (13, 6), "divmod": (45, 5), "shl": (13, 5), "shr": (45, 2), "and": (12, 27), "or": (12, 27), "xor": (12, 27), "add": (12, 27), "sub": (45, 5)}
    for op, (x, y) in P.items():                          # the refused visit is the second one, and construction was spent before
        for C in (2, 5, 60):
            q = Prog({}); q.define("f", ["q", "r"], ("@", "t", (op, "q", "r"))); q.define("d", ["p"], ("T", ("call", "f", 3, 2), ("call", "f", x, y))); yield q.doc(f"second-{op}-C{C}", "w-1", C, d="f", visit=2, sel=["f", "t", 2])
        q = Prog({}); q.define("d", ["p"], ("mul", 2, ("xor", 3, ("@", "t", (op, x, y))))); yield q.doc(f"pending-two-{op}", "w-1", 60); yield q.doc(f"pending-two-{op}-F", "w+200", "c+30")
    q = Prog({}); q.define("d", ["p"], ("mul", 2, ("xor", 3, ("@", "t", ("compare", 6, 5))))); yield q.doc("pending-two-compare", "w", "c+30")
    q = Prog({}); q.define("d", ["p"], ("shl", 2, ("xor", 3, ("@", "t", ("divmod", ("T", 1), 5))))); yield q.doc("pending-two-wrong", "w-1", 5)
    an = ("of", ("T", 1), "option", [(0, 1), (1, 1)], None)
    for op in SEVEN: q = Prog({}); q.define("d", ["p"], ("@", "t", (op, ("let", an, 6), 3))); yield raw(q, f"screen-initializer-{op}")
    q = Prog({}); q.define("d", ["p"], ("@", "t", ("div", 13, 2))); yield raw(q, "no-such-div")
    # one start for each ground before entry, each with a division in the program
    div = ("@", "t", ("divmod", 13, 5))
    def ground(name, e=None, rules=None, decl=(), pool=None, params=("q",), **k):
        q = Prog(dict(pool or {}))
        if rules is not None: q.define("f", list(params), rules=rules)
        q.define("d", ["p"], div if e is None else ("T", div, e)); o = raw(q, "report-" + name, **k); j = json.loads(o[1]); j["declarations"] = [list(x) for x in decl]; return [o[0], dump(j)]
    of = lambda c, arms, other=None: ("of", ("T", 1), c, arms, other)
    yield ground("redeclared", decl=[("option", 2)]); yield ground("declared-twice", decl=[("a", 2), ("a", 2)]); yield ground("undeclared", ("case", "a", 0, 1)); yield ground("case-number", ("case", "option", 7, 1))
    yield ground("analysis-undeclared", of("a", [(0, 1)], 2)); yield ground("arm-twice", of("option", [(0, 1), (0, 2)], 3)); yield ground("arm-number", of("option", [(5, 1)], 3)); yield ground("not-covered", of("option", [(0, 1)]))
    bad = {"e": ["tuple", []], "c": ["case", "a", 2, 1, "e"]}; yield ground("literal-undeclared", "c", pool=bad); yield ground("literal-count", "c", pool=bad, decl=[("a", 3)])
    yield ground("literal-number", ("T", "c"), pool={"e": ["tuple", []], "c": ["case", "option", 2, 4, "e"]}); yield ground("listed-undeclared", pool=bad, builtin=["c"])
    yield ground("no-rules", rules=[]); v = ["var", "x"]; yield ground("head-arity", rules=[([v, ["var", "y"]], 1)]); yield ground("variable-twice", rules=[([v, v], 1)], params=("q", "r"))
    yield ground("pattern-undeclared", rules=[([["con", "a", 0, [v]]], 1)]); yield ground("pattern-number", rules=[([["con", "option", 1, [["con", "truth", 2, []]]]], 1)])
    yield ground("two-grounds", ("T", ("case", "a", 0, 1), ("case", "option", 7, 1)))

def raw(q, name, W=10 ** 6, C=10 ** 6, sel=None, grant=None, **k):
    d = q.doc(name, sel=sel, **k); o = json.loads(d[1]); o["grant"] = grant if grant is not None else {"W": W, "C": C}
    return [name, dump(o)]

if __name__ == "__main__":
    import sys
    seen = set()
    for n, d in itertools.chain(starts(), later()):
        if n in seen: sys.exit("two starts with the name " + n)
        seen.add(n); print(json.dumps([n, d], ensure_ascii=False))

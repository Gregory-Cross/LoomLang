"""gen.py N SEED OUT: N distinct programs drawn with a fixed seed, each with a family of allowances, stops and selections.
The model is used to find the exact price, the boundaries of events and the visited sites; no expected answer is stored."""
import collections, json, random, sys
import model as M
SEVEN = M.SEVEN


class Program:
    def __init__(s, r):
        s.r, s.pool, s.by, s.defs = r, {}, {}, {}
        s.sig = []                                             # helper functions: name, arity
        s.wide = r.random() < 0.12
        s.decl = {"a": 3} if r.random() < 0.2 else {}
        for i in range(r.choice([0, 0, 1, 1, 2])): s.sig.append((f"f{i}", r.choice([1, 1, 2])))

    def label(s, entry):
        k = json.dumps(entry)
        if k not in s.by:
            s.by[k] = f"v{len(s.by)}"
            e = entry
            if isinstance(e, int) and s.r.random() < 0.3:
                b = bin(e)[2:][::-1]; e = ["natural", len(b), b]
            s.pool[s.by[k]] = e
        return s.by[k]

    def number(s, small=False):
        r = s.r
        if small: return r.choice([0, 1, 2, 3, r.randrange(12), r.randrange(40)])
        c = r.random()
        if c < 0.12: return 0
        if c < 0.2: return 1
        w = r.randint(100, 900) if s.wide and c > 0.6 else r.choice([r.randint(1, 5), r.randint(1, 12), r.randint(1, 40)])
        n = r.getrandbits(w) | 1 << (w - 1)
        if c > 0.9: n = 1 << (w - 1)
        elif c > 0.85: n = (1 << w) - 1
        return n

    def site(s, d, node):
        s.k += 1
        o = f"n{s.k}"
        s.sites[o] = node
        return o

    def num(s, d, n, scope, small=False):
        """an expression that most often gives a number"""
        r = s.r
        near = [b for b, k in scope if k == ("s" if small else "n") or k == "n" and r.random() < 0.3 and not small]
        c = r.random()
        if n <= 0 or c < 0.12:
            if near and r.random() < 0.6: return s.site(d, ["local", r.choice(near)])
            return s.site(d, ["literal", s.label(s.number(small))])
        if c < 0.55 or small and c < 0.8:
            op = r.choice(["mul", "shr", "and", "or", "xor", "add", "sub", "shl", "mul"] if not small else ["shr", "and", "sub", "xor", "add"])
            if op == "xor" and r.random() < 0.15 or op in ("sub", "and", "mul") and r.random() < 0.12:
                x = s.num(d, n - 1, scope, small); return s.site(d, ["prim", op, [x, x]])       # one child in both places
            if op == "shl" and r.random() < 0.15:                                      # an amount whose shift nobody can pay
                return s.site(d, ["prim", op, [s.num(d, n - 1, scope), s.site(d, ["literal", s.label(1 << r.randint(31, 300) | s.number())])]])
            return s.site(d, ["prim", op, [s.num(d, n - 1, scope, small), s.num(d, n - 1, scope, small or op in ("shl", "shr"))]])
        if c < 0.75:
            q = s.site(d, ["prim", "divmod", [s.num(d, n - 1, scope), s.divisor(d, n - 1, scope)]])
            i = s.site(d, ["literal", s.label(r.choice([0, 1, 1, 0, 2] if r.random() < 0.2 else [0, 1]))])
            return s.site(d, ["get", q, i])
        if c < 0.83: return s.let(d, n, scope, lambda m, sc: s.num(d, m, sc, small))
        if c < 0.86: return s.site(d, ["length", s.pair(d, n - 1, scope)])
        if c < 0.92 and s.sig[s.at:]:
            return s.call(d, n, scope)
        if c < 0.94: return s.guard(d, n, scope, lambda m, sc: s.num(d, m, sc, small))
        if c < 0.97: return s.pair(d, n - 1, scope)                                    # a wrong kind
        p = [b for b, k in scope if k == "p"]
        if p: return s.site(d, ["get", s.site(d, ["local", r.choice(p)]), s.site(d, ["literal", s.label(r.randrange(2))])])
        return s.site(d, ["literal", s.label(s.number(small))])

    def divisor(s, d, n, scope):
        c = s.r.random()
        if c < 0.12: return s.site(d, ["literal", s.label(0)])
        if c < 0.27:
            x = s.site(d, ["literal", s.label(s.number(True))])
            return s.site(d, ["prim", s.r.choice(["xor", "sub"]), [x, x]])               # a computed zero
        if c < 0.6: return s.num(d, min(n, 1), scope, True)
        return s.num(d, n, scope)

    def let(s, d, n, scope, body):
        r = s.r
        s.k += 1; o = f"n{s.k}"; s.sites[o] = None
        kind = r.choice("nps")
        init = s.pair(d, n - 1, scope) if kind == "p" else s.num(d, n - 1, scope, kind == "s")
        s.sites[o] = ["let", init, body(n - 1, scope + [(f"{d}.{o}", kind)] * 2)]
        return o

    def call(s, d, n, scope):
        f, k = s.r.choice(s.sig[s.at:])
        return s.site(d, ["call", f, [s.num(d, n - 2, scope) if s.r.random() < 0.8 else s.guard(d, n - 2, scope, lambda m, sc: s.num(d, m, sc)) for _ in range(k)]])

    def guard(s, d, n, scope, body):
        """an analysis; it never stands directly as the operand of an operation: a call or a tuple is put around it by any()"""
        r = s.r
        lo = s.num(d, n - 2, scope)
        s.k += 1; o = f"n{s.k}"; s.sites[o] = None
        c = r.random()
        if c < 0.8: sub, ch, k = s.site(d, ["prim", "compare", [lo, s.num(d, n - 2, scope)]]), "order", 3
        elif c < 0.9 and s.decl: j = r.randrange(3); sub, ch, k = s.site(d, ["case", "a", j, lo]), "a", 3
        else: sub, ch, k = lo, r.choice(["order", "option", "truth"]), 0
        if k == 0: k = 3 if ch == "order" else 2
        js = r.sample(range(k), r.randint(1, k))
        arms = [[j, body(n - 2, scope + [(f"{d}.{o}.b{i}", "p")])] for i, j in enumerate(js)]
        s.sites[o] = ["case_of", sub, ch, arms, None if len(js) == k else body(n - 2, scope)]
        s.analyses.add(o)
        return o

    def pair(s, d, n, scope):
        r, c = s.r, s.r.random()
        p = [b for b, k in scope if k == "p"]
        if p and c < 0.25: return s.site(d, ["local", r.choice(p)])
        if n <= 0 or c < 0.4:
            z = r.random()
            if z < 0.25: return s.site(d, ["literal", s.label(["tuple", []])])
            if z < 0.4: return s.site(d, ["literal", s.label(["case", "option", 2, r.randrange(2), s.label(r.choice([["tuple", []], 0, 5]))])])
            return s.site(d, ["literal", s.label(["tuple", [s.label(s.number()) for _ in range(r.randint(1, 4))]])])
        if c < 0.75: return s.site(d, ["prim", "divmod", [s.num(d, n - 1, scope), s.divisor(d, n - 1, scope)]])
        if c < 0.8: return s.site(d, ["prim", "compare", [s.num(d, n - 1, scope), s.num(d, n - 1, scope)]])
        if c < 0.85: return s.site(d, ["case", *r.choice([["option", 0], ["option", 1], ["truth", 1], ["order", 2]]), s.num(d, n - 1, scope)])
        return s.site(d, ["tuple", [s.any(d, n - 1, scope) for _ in range(r.randint(0, 3))]])

    def any(s, d, n, scope):
        c = s.r.random()
        if c < 0.1: return s.guard(d, n, scope, lambda m, sc: s.any(d, m, sc) if m > 1 else s.num(d, m, sc))
        return s.pair(d, n, scope) if c < 0.25 else s.num(d, n, scope)

    def definition(s, name, params, at, depth):
        s.sites, s.k, s.at, s.analyses = {}, 0, at, set()
        root = s.any(name, depth, [(f"{name}.{p}", k) for p, k in params])
        s.defs[name] = {"parameters": [p for p, _ in params], "root": root, "sites": s.sites}

    def screen(s):
        """E3-d/B14: no operand may be an analysis, also behind lets"""
        for f in s.defs.values():
            for n in f["sites"].values():
                for k in n[2] if n[0] == "prim" else n[1:] if n[0] in ("get", "length") else []:
                    while f["sites"][k][0] == "let": k = f["sites"][k][2]
                    if f["sites"][k][0] == "case_of": return False
        return True


def gcd(p):
    """g(x,y) = x if y = 0, else g(y, x mod y): a self call, a visit for each round"""
    r = p.r
    z, one = p.label(0), p.label(1)
    p.defs["g"] = {"parameters": ["u", "v"], "root": "r", "sites": {
        "r": ["case_of", "c", "order", [[1, "x"]], "t"], "c": ["prim", "compare", ["y", "z"]], "y": ["local", "g.v"], "z": ["literal", z], "x": ["local", "g.u"],
        "t": ["call", "g", ["y2", "m"]], "y2": ["local", "g.v"], "m": ["get", "q", "o"], "o": ["literal", one], "q": ["prim", "divmod", ["x3", "y3"]],
        "x3": ["local", "g.u"], "y3": ["local", "g.v"]}}
    a, b = p.label(r.getrandbits(r.randint(1, 30))), p.label(r.getrandbits(r.randint(1, 30)))
    p.defs["d"] = {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "g", ["a", "b"]], "a": ["literal", a], "b": ["literal", b]}}


def program(r):
    p = Program(r)
    if r.random() < 0.03: gcd(p)
    else:
        for i, (f, k) in reversed(list(enumerate(p.sig))): p.definition(f, [(f"x{j}", r.choice("nnsp")) for j in range(k)], i + 1, r.randint(2, 4))
        p.definition("d", [("p", r.choice("nnp"))], 0, r.randint(2, 5))
    x = p.label(["tuple", [p.label(p.number()), p.label(p.number())]] if r.random() < 0.3 else p.number())
    bp = [p.label(["tuple", []])] if r.random() < 0.2 else []
    if r.random() < 0.1:
        e = p.label(["tuple", []]); p.label(["case", "option", 2, 0, e])                  # there, but not used
    return {"admissions": {"h": x}, "batch": "E4", "builtin_pool": bp, "context": {"admission": "A", "admission_map": "M", "build": "B",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption",
            "scope": "serial-root"}, "declarations": p.decl, "grant": {"C": 10 ** 9, "W": 10 ** 9}, "offered": ["h"], "pool": p.pool,
            "program": {"definitions": p.defs, "entry": "d"}, "selection": ["d", "entry", 1], "start": ""}, p.screen()


def main():
    n, seed, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    r = random.Random(seed)
    M.FAULT = None
    seen, count, no = set(), collections.Counter(), 0
    with open(out, "w") as f:
        while no < n:
            d, ok = program(r)
            key = json.dumps([d["program"], d["pool"], d["admissions"]], sort_keys=True)
            if not ok or key in seen: count["drawn again: screen or repeated"] += 1; continue
            try: m = M.Machine(d).run()
            except M.TooBig: count["drawn again: shift too long"] += 1; continue
            sevens = [e for e in m.short if e["event"] in SEVEN]
            if not sevens or len(m.short) > 260 or max((M.bits(int(e["key"][1])) for e in m.short if e.get("key", [""])[0] == "natural"), default=0) > 6000:
                count["drawn again: none of the seven, or too long"] += 1; continue
            seen.add(key); no += 1
            count["events of the seven"] += len(sevens)
            formed = {json.dumps(e["formed"]) for e in m.short if "formed" in e} | {json.dumps(p[1]) for e in m.short for p in e.get("parts", [])}
            count["of them with a computed operand"] += sum(any(json.dumps(o) in formed for o in e["operands"]) for e in sevens)
            count["divmod.zero by a computed zero"] += sum(e["row"] == "divmod.zero" and e["operands"][1][0] == "formed" for e in sevens)
            count["divmod.zero by the pool's zero"] += sum(e["row"] == "divmod.zero" and e["operands"][1][0] != "formed" for e in sevens)
            count["divisions in a called definition"] += sum(e["event"] == "divmod" and e["place"][0] != "d" for e in sevens)
            count["programs with a number of 100 or more digits"] += any(e.get("key", [""])[0] == "natural" and len(e["key"][1]) > 30 for e in m.short)
            W, C = m.paid
            i = 0
            def put(kind, w, c, sched=None):
                nonlocal i
                i += 1; count["kind " + kind] += 1
                sel = r.choice(m.short)["place"] if r.random() < 0.8 else [*r.choice(m.short)["place"][:2], r.randint(1, 4)]
                x = {**d, "grant": {"C": max(0, c), "W": max(0, w)}, "selection": sel, "start": f"p{no}-{i}-{kind}"}
                if sched: x["context"] = {**d["context"], "schedule": sched}
                f.write(json.dumps(x, separators=(",", ":"), ensure_ascii=False) + "\n")
            put("ample", 10 ** 9, 10 ** 9); put("exact", W, C); put("work-1", W - 1, C)
            if C: put("cons-1", W, C - 1)
            for _ in range(2):
                e = r.choice(sevens)
                w, c = 10 ** 9 - e["after"][0], 10 ** 9 - e["after"][1]
                put("edge", w, c); put("edge-work", w - 1, c)
                if c: put("edge-cons", w, c - 1)
                put("edge-work-cons", w - 1, c - r.randint(1, max(1, e["price"][1])))
            e = r.choice(sevens)
            put("low-work", 10 ** 9 - e["after"][0] - r.randint(1, e["price"][0]), r.choice([C, r.randint(0, C)]))
            shl = [(l, f["e4_price"]) for l in m.lines if l.get("event") == "shl" for f in l["fragments"] if "e4_price" in f and "alpha" in f["e4_price"] and "divisor_classification" not in f["e4_price"] and f["e4_price"].get("b", 0) >= 3]
            if shl:
                l, q = r.choice(shl); b = q["b"]                                     # W so small that b >= bits(W)+2, or just not
                used, c = 10 ** 9 - l["balances_before"][0], 10 ** 9 - l["balances_before"][1]
                left = r.choice([0, 1, 2 ** (min(b, 28) - 2) - 1, 2 ** (min(b, 28) - 2), r.randrange(2 ** (min(b, 28) - 2))])
                put("small-W-at-shl", used + left, c + r.choice([0, 1, r.randrange(2 ** min(b + 1, 29)), 2 ** min(b, 29) + q["a"] - 1, 2 ** min(b, 29) + q["a"]]))
            for a in ("before-quote", "hold", "commit"):
                ds = [e for e in sevens if e["event"] in ("divmod", "mul")] or sevens
                e = r.choice(ds if r.random() < 0.85 else m.short)
                put(a, *((10 ** 9, 10 ** 9) if r.random() < 0.6 else (10 ** 9 - e["after"][0], 10 ** 9 - e["after"][1])),
                    {"selection": e["place"], "after": a, "cause": r.choice(["halt", "x y"])})
    print(json.dumps(dict(sorted(count.items())), indent=0))
main()

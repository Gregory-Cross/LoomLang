"""Drawn programs, written for this review. draw(seed, ops) -> (pool, declarations, input label, program).
Seven families by seed % 7, each made so that one thing really happens:
0 loop by jump      1 recursion that waits   2 definitions by rules over a chain of cases   3 child in both positions
4 free              5 the entry or a rule's body jumps, arguments hold calls of their own    6 two definitions in turns"""
import random
COUNT = {"option": 2, "order": 3, "truth": 2, "k": 4}

class D:
    def __init__(s, seed, ops=()):
        s.r = random.Random(seed * 1009 + 17); s.fam = seed % 7; s.focused = seed >= 100000; s.ops = ops; r = s.r
        s.pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "0": 0, "1": 1, "2": 2, "N": r.choice([3, 4, 5, 7]),
                  "B": r.getrandbits(r.choice([5, 30, 70])) + 8, "p": ["tuple", ["1", "B"]], "s": ["case", "option", 2, 1, "B"],
                  "q": ["case", "k", 4, 3, "p"], "t": ["tuple", ["s", "e", "2"]]}
        c = "e"
        for i in range(r.randint(1, 5)): s.pool["c%d" % i] = ["case", "option", 2, 1, c if i else "none"]; c = "c%d" % i
        s.chain = c; s.defs = {}; s.sig = {}
    # terms: ("x",binder) ("lit",l) ("let",v,i,b) ("case_of",s,c,[(j,v,b)],else) ("call",d,[..]) ("tuple",[..]) ("case",c,j,p) ("prim",op,l,r|None) ("length",t) ("get",t,i)
    def emit(s, d, body, env, sites):
        name = "s%d" % len(sites); sites[name] = None; go = lambda t, e=env: s.emit(d, t, e, sites)
        k = body[0]
        if k == "x": f = ["local", env[body[1]]]
        elif k == "lit": f = ["literal", body[1]]
        elif k == "let": i = go(body[2]); f = ["let", i, go(body[3], {**env, body[1]: d + "." + name})]
        elif k == "case_of":
            a = go(body[1]); f = ["case_of", a, body[2], [[j, go(b, {**env, v: "%s.%s.b%d" % (d, name, n)})] for n, (j, v, b) in enumerate(body[3])], go(body[4]) if body[4] else None]
        elif k == "call": f = ["call", body[1], [go(x) for x in body[2]]]
        elif k == "tuple": f = ["tuple", [go(x) for x in body[1]]]
        elif k == "case": f = ["case", body[1], body[2], go(body[3])]
        elif k == "prim": l = go(body[2]); f = ["prim", body[1], [l, l if body[3] is None else go(body[3])]]
        elif k == "length": f = ["length", go(body[1])]
        elif k == "get": f = ["get", go(body[1]), go(body[2])]
        sites[name] = f; return name
    def define(s, d, params, body):
        sites = {}; root = s.emit(d, body, {p: d + "." + p for p in params}, sites); s.defs[d] = {"parameters": params, "root": root, "sites": sites}
    def define_rules(s, d, params, rules):
        sites, out = {}, []
        for n, (pats, vs, body) in enumerate(rules):
            out.append({"patterns": pats, "body": s.emit(d, body, {v: "%s.r%d.%s" % (d, n, v) for v in vs}, sites)})
        s.defs[d] = {"parameters": params, "rules": out, "sites": sites}
    n = 0
    def var(s): s.n += 1; return "v%d" % s.n
    def leaf(s, sc):
        r = s.r
        if sc and r.random() < .8: return ("x", r.choice(sc) if r.random() < .5 else r.choice(sc[-2:]))
        return ("lit", r.choice(["0", "1", "2", "B", "p", "s", "q", "t", "e", "none", "N"]))
    def term(s, sc, n, an=True, hole=None):
        """hole: a function that gives a recursive call, used with small chance at an operand place."""
        r = s.r
        if n <= 0:
            return hole(sc) if hole and r.random() < .25 else s.leaf(sc)
        x = r.random(); go = lambda m=1, a=False: s.term(sc, n - m, a, hole)
        op = lambda: r.choice(s.ops) if s.ops and r.random() < .75 else r.choice(["add", "add", "add", "sub", "compare"])
        if x < .20: v = s.var(); return ("let", v, s.term(sc, n - 1, True, hole), s.term(sc + [v], n - 1, an, hole))
        if x < .36 and an: return s.analysis(sc, n, hole, lambda q: s.term(q, n - 1, True, hole))
        if x < .52: return ("tuple", [s.term(sc, n - 1, True, hole) for _ in range(r.randint(0, 3))])
        if x < .60: c = r.choice(list(COUNT)); return ("case", c, r.randrange(COUNT[c]), s.term(sc, n - 1, True, hole))
        if x < .82: return ("prim", op(), go(), None if r.random() < .3 else go())
        if x < .87: return ("length", go())
        if x < .93: return ("get", go(), ("lit", r.choice("012")) if r.random() < .7 else go())
        if hole and r.random() < .5: return hole(sc)
        free = [d for d in s.sig if d.startswith("h")]
        if free: d = r.choice(free); return ("call", d, [s.term(sc, n - 1, True, hole) for _ in range(s.sig[d])])
        return ("prim", "add", go(), go())
    def analysis(s, sc, n, hole, body):
        r = s.r; c = r.choice(["option", "option", "order", "k"]); js = r.sample(range(COUNT[c]), r.randint(1, COUNT[c])); full = len(js) == COUNT[c]; bs = []
        subj = s.leaf(sc) if r.random() < .5 else ("prim", "compare", s.leaf(sc), s.leaf(sc)) if c == "order" else ("case", c, r.randrange(COUNT[c]), s.leaf(sc)) if r.random() < .7 else s.term(sc, n - 1, True, hole)
        for j in js: v = s.var(); bs.append((j, v, body(sc + [v])))
        return ("case_of", subj, c, bs, None if full and r.random() < .7 else body(sc))
    def tail(s, sc, depth, call):
        """A body with calls in whole-result position below lets and branches."""
        r = s.r; x = r.random()
        if depth <= 0 or x < .15: return call(sc)
        if x < .65: v = s.var(); return ("let", v, s.term(sc, r.randint(0, 2)), s.tail(sc + [v], depth - 1, call))
        return s.analysis(sc, 1, None, lambda q: s.tail(q, depth - 1, call))
    def counted(s, d, k, rec):
        """d(n, ...) : at 0 a base, else rec(scope). The test is by compare or, as often, the other way round."""
        ps = ["n"] + ["a%d" % i for i in range(k - 1)]; v = s.var(); base = s.term(ps, s.r.randint(0, 2))
        test = ("prim", "compare", ("x", "n"), ("lit", "0"))
        if s.r.random() < .5: body = ("case_of", test, "order", [(2, v, rec(ps + [v]))], base)
        else: body = ("case_of", test, "order", [(1, v, base)], rec(ps))
        if s.r.random() < .4: w = s.var(); body = ("let", w, s.term(ps, 1), body)
        s.sig[d] = k; s.define(d, ps, body)
    def down(s): return ("prim", "sub", ("x", "n"), ("lit", "1"))
    def pattern(s, vs, n):
        r = s.r
        if n == 0 or r.random() < .35: v = s.var(); vs.append(v); return ["var", v]
        c = r.choice(["option", "option", "k", "order"]); return ["con", c, r.randrange(COUNT[c]), [] if r.random() < .3 else [s.pattern(vs, n - 1)]]
    def focus(s):
        """Added after three faults stayed silent (seeds from 100000): calls below a shared child, whose definition binds formed values,
        leaves some of them unread and forms more afterwards, by rules or not."""
        r = s.r; big = lambda q: ("prim", "add", ("lit", "B"), ("x", r.choice(q))) if r.random() < .6 else ("tuple", [("x", r.choice(q)), ("lit", "1")])
        def body(ps, n):                                          # reads some of ps, forms, may forget the rest; ends as a number
            v = s.var(); t = ("prim", r.choice(["add", "sub"]), ("lit", "B"), ("lit", "1")) if r.random() < .5 else ("length", ("tuple", [("x", r.choice(ps)), ("lit", "2")]))
            if n == 0: return ("length", ("x", r.choice(ps))) if r.random() < .5 else t
            return r.choice([lambda: ("let", v, big(ps), body(ps + [v], n - 1)), lambda: ("let", v, t, body(ps + [v], n - 1)),
                             lambda: ("case_of", ("case", "option", r.randrange(2), big(ps)), "option", [(1, v, body(ps + [v], n - 1))], body(ps, n - 1))])()
        k = r.randint(1, 3); s.sig["f"] = k; ps = ["a%d" % i for i in range(k)]
        if r.random() < .5: s.define("f", ps, body(ps, r.randint(1, 3)))
        else:
            rules = []
            for i in range(r.randint(1, 2)): vs = []; pat = [s.pattern(vs, 1) for _ in ps]; vs and rules.append((pat, vs, body(vs, r.randint(0, 2))))
            ws = ["y%d" % i for i in range(k)]; rules.append(([["var", w] for w in ws], ws, body(ws, r.randint(0, 2)))); s.define_rules("f", ps, rules)
        def arg(q): return big(q) if r.random() < .6 else ("case", "option", r.randrange(2), big(q))
        q = ["x"]; lets = [(s.var(), big(["x"])) for _ in range(r.randint(0, 3))]; q += [v for v, _ in lets]
        inner = ("call", "f", [arg(q) for _ in ps])
        if r.random() < .5: v = s.var(); inner = ("let", v, big(q), inner if r.random() < .5 else ("let", v + "r", inner, r.choice([("x", v + "r"), ("prim", "add", ("x", v + "r"), ("length", ("tuple", [("x", v)])))])))
        t = ("prim", r.choice(["add", "sub", "compare"]), inner, None)
        if r.random() < .4: t = ("prim", "add", t, None) if t[1] != "compare" else t
        z = s.var(); t = ("let", z, t, r.choice([("x", z), ("tuple", [("x", z), ("x", r.choice(q))])]))
        for v, i in reversed(lets): t = ("let", v, i, t)
        s.define("main", ["x"], t); return s.pool, [["k", 4]], r.choice("NB"), {"entry": "main", "definitions": s.defs}
    def draw(s):
        if s.focused: return s.focus()
        r, fam = s.r, s.fam; inp = "N"
        if s.ops and fam >= 3: return s.numbers()
        if r.random() < .6:                                       # a helper, sometimes by rules
            k = r.randint(1, 2)
            if r.random() < .5: s.define("h0", ["u", "w"][:k], s.term(["u", "w"][:k], r.randint(1, 3)))
            else:
                rules = []
                for i in range(r.randint(1, 3)):
                    vs = []; ps = [s.pattern(vs, 2) for _ in range(k)]; rules.append((ps, vs, s.term(vs, r.randint(0, 2))))
                if r.random() < .8: vs = []; ps = [s.pattern(vs, 0) for _ in range(k)]; rules.append((ps, vs, s.term(vs, r.randint(0, 2))))
                s.define_rules("h0", ["u", "w"][:k], rules)
            s.sig["h0"] = k
        k = r.randint(1, 4); args = lambda sc, m=1: [s.term(sc, r.randint(0, m)) for _ in range(k - 1)]
        top = lambda: s.define("main", ["x"], s.wrap(("call", "f", [("x", "x")] + args(["x"])), ["x"]))
        if fam == 0:
            s.counted("f", k, lambda sc: s.tail(sc, r.randint(0, 4), lambda q: ("call", "f", [s.down()] + args(q, 2)))); top()
        elif fam == 1:
            used = [0]
            def hole(q):
                used[0] += 1
                return ("call", "f", [s.down()] + args(q)) if used[0] <= 2 else s.leaf(q)
            def rec(sc):
                t = s.term(sc, r.randint(1, 3), True, hole)
                return t if used[0] else r.choice([("tuple", [s.leaf(sc), hole(sc), s.leaf(sc)]), ("prim", "add", s.leaf(sc), hole(sc)), ("let", "zz", hole(sc), s.term(sc + ["zz"], 1))])
            s.counted("f", k, rec); top()
        elif fam == 2:
            inp = s.chain; ps = ["l"] + ["a%d" % i for i in range(k - 1)]; vs = ["t"]; pats = [["con", "option", 1, [["var", "t"]]]]
            for _ in ps[1:]: pats.append(s.pattern(vs, r.choice([0, 0, 0, 1])))
            again = lambda q: ("call", "f", [("x", "t")] + args(q, 2))
            body = s.tail(vs, r.randint(0, 3), again) if r.random() < .7 else ("tuple", [s.leaf(vs), again(vs)])
            rules = [(pats, vs, body)]
            if r.random() < .3: rules.insert(0, ([["con", "k", 0, []]] + [["var", "z%d" % i] for i in range(k - 1)], ["z%d" % i for i in range(k - 1)], ("lit", "1")))
            if r.random() < .85: ws = ["y%d" % i for i in range(k)]; rules.append(([["var", w] for w in ws], ws, s.term(ws, r.randint(0, 2))))
            s.sig["f"] = k; s.define_rules("f", ps, rules)
            s.define("main", ["x"], s.wrap(("call", "f", [("x", "x")] + args(["x"])), ["x"]))
        elif fam == 3:
            def twice(sc, n):
                if n == 0: return s.leaf(sc)
                v = s.var(); inner = r.choice([lambda: twice(sc, n - 1), lambda: ("let", v, s.term(sc, 1), twice(sc + [v], n - 1)), lambda: ("let", v, twice(sc, n - 1), ("x", v)),
                                               lambda: ("prim", "add", s.leaf(sc), twice(sc, n - 1))])()
                return ("prim", r.choice(["add", "add", "sub"] + list(s.ops)), inner, None)
            v, w = s.var(), s.var(); inp = r.choice("NB2")
            s.define("main", ["x"], ("let", v, s.term(["x"], 1), ("let", w, twice(["x", v], r.randint(1, 3)), s.term(["x", v, w], r.randint(0, 2)))))
        elif fam == 4:
            inp = r.choice(["N", "B", "s", "q", "t", "p", s.chain]); s.define("main", ["x"], s.term(["x"], r.randint(2, 5)))
        elif fam == 5:                                            # main jumps to itself; one argument may hold a waiting call of main
            rec = lambda q: ("call", "main", [s.down() if r.random() < .75 else ("call", "main", [("prim", "sub", s.down(), ("lit", "1"))])])
            ps = ["n"]; v = s.var()
            s.define("main", ps, ("case_of", ("prim", "compare", ("x", "n"), ("lit", "0")), "order", [(2, v, s.tail(ps + [v], r.randint(0, 4), rec))], ("lit", r.choice("01")) if r.random() < .8 else s.term(ps, 2)))
        else:
            for a, b in (("f", "g"), ("g", "f")): s.counted(a, k, lambda sc: s.tail(sc, r.randint(0, 2), lambda q: ("call", r.choice([b, b, a]), [s.down()] + args(q))))
            top()
        return s.pool, [["k", 4]], inp, {"entry": "main", "definitions": s.defs}
    # with the seven operations: numbers everywhere, divisions whose parts are taken out, kept, passed on and matched
    def num(s, sc, n):
        r = s.r; go = lambda: s.num(sc, n - 1)
        if n <= 0 or r.random() < .12: return ("x", r.choice(sc)) if r.random() < .75 else ("lit", r.choice(["0", "1", "2", "N", "B"]))
        x = r.random(); small = lambda: ("lit", r.choice("0122N"))
        if x < .30: return ("get", ("prim", "divmod", go(), small() if r.random() < .4 else go()), ("lit", r.choice("01")))
        if x < .50: v = s.var(); return ("let", v, go(), s.num(sc + [v], n - 1))
        if x < .62: return ("prim", r.choice(["shl", "shr"]), go(), small())
        if x < .90: return ("prim", r.choice(["mul", "and", "or", "xor", "add", "sub"]), go(), None if r.random() < .25 else go())
        v = s.var(); d = ("x", v); i = lambda k: ("get", d, ("lit", k)); a, b = r.sample("01", 2)
        return ("let", v, ("prim", "divmod", go(), go()), r.choice([i(a), ("prim", "mul", i(a), i(b)), ("let", v + "q", i(a), ("prim", "add", go(), ("x", v + "q")))]))
    def numbers(s):
        r = s.r; inp = r.choice("NB"); part = lambda t, k: ("get", t, ("lit", k)); k = r.randrange(4)
        if k == 0:                                                # Euclid, with an accumulator that may keep parts alive
            v, w = s.var(), s.var(); d = ("prim", "divmod", ("x", "a"), ("x", "b")); s.sig["f"] = 3
            keep = r.choice([("x", "c"), ("tuple", [("x", "c"), part(("x", v), "0")]), part(("x", v), "0"), ("x", v), ("prim", "xor", ("x", "a"), ("x", "b"))])
            nxt = ("call", "f", [("x", "b"), part(("x", v), "1"), keep])
            if r.random() < .4: nxt = ("let", w, s.num(["a", "b"], 2), nxt)
            s.define("f", ["a", "b", "c"], ("case_of", ("prim", "compare", ("x", "b"), ("lit", "0")), "order", [(1, "z", r.choice([("x", "a"), ("x", "c"), ("tuple", [("x", "a"), ("x", "c")])]))], ("let", v, d, nxt)))
            s.define("main", ["x"], s.wrap(("call", "f", [s.num(["x"], 2), s.num(["x"], 1), ("lit", "e")]), ["x"]))
        elif k == 1:                                              # parts as payloads and arguments of a definition by rules
            s.sig["f"] = 2; c = r.choice(["option", "k"]); v = s.var()
            s.define_rules("f", ["a", "b"], [([["con", c, 1, [["var", "u"]]], ["var", "w"]], ["u", "w"], r.choice([s.num(["u", "w"], 2), ("tuple", [("x", "u"), s.num(["u"], 1)]), s.num(["w"], 2)])),
                                             ([["var", "u"], ["con", c, 1, [["var", "w"]]]], ["u", "w"], s.num(["w"], 2)), ([["var", "u"], ["var", "w"]], ["u", "w"], ("tuple", [("x", "w"), s.num(["w"], 1)]))])
            p = lambda q: ("case", c, 1, part(q, r.choice("01"))) if r.random() < .6 else part(q, r.choice("01"))
            s.define("main", ["x"], ("let", v, ("prim", "divmod", s.num(["x"], 2), s.num(["x"], 1)), s.wrap(("call", "f", [p(("x", v)), p(("prim", "divmod", ("x", "x"), s.num(["x"], 1)))]), ["x"])))
        elif k == 2:                                              # a loop that builds with shifts and digits
            s.counted("f", 2, lambda sc: ("call", "f", [s.down(), s.num([q for q in sc if not q.startswith("v")], 3)])); inp = "N"
            s.define("main", ["x"], ("call", "f", [("x", "x"), s.num(["x"], 1)]))
        else: s.define("main", ["x"], s.num(["x"], r.randint(3, 5)))
        return s.pool, [["k", 4]], inp, {"entry": "main", "definitions": s.defs}
    def wrap(s, call, sc):
        r = s.r
        if r.random() < .3: return call
        v = s.var(); return ("let", v, call, s.term(sc + [v], r.randint(0, 2)))

def draw(seed, ops=()): return D(seed, ops).draw()
def document(prog, grant, schedule=None, profile="a4-live"):
    pool, decl, inp, program = prog
    return {"admissions": {"h": inp}, "batch": "E3", "builtin_pool": ["e", "none"], "declarations": decl, "grant": grant, "offered": ["h"], "pool": pool,
            "selection": ["main", "entry", 1], "start": "S", "program": program,
            "context": {"admission": "A0", "admission_map": "M", "build": "B0", "export": "b", "program": "P", "scope": "serial-root",
                        "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "schedule": schedule or "no-external-interruption"}}

"""Own random programs, aimed at what the 6,000 numbers of 0305 never draw, and a few written by hand. `documents(seed)` gives (name, document) pairs:
the funded start and variants of it. No rules: the compiled subset has none. Not derived from the author's generator."""
import copy, json, random
NAMES = ["c", "ä", "", "z 1", "日", "option2"]
def base(name, program, pool, offered, declarations, builtin, profile, grant=None):
    return {"batch": "own", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
            "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"h": offered, "other": offered}, "offered": ["h"],
            "grant": grant or {"C": 5000, "W": 60000}, "declarations": declarations, "program": program, "selection": [program["entry"], "entry", 1], "builtin_pool": builtin}
class Maker:
    def __init__(self, seed):
        self.r = r = random.Random("0305-review-%d" % seed); self.n = 0; self.defs, self.arity = {}, {}
        names = r.sample(NAMES, r.randrange(1, 4)); self.choices = {x: r.choice([0, 1, 2, 3, 5]) for x in names}; self.choices[names[0]] = r.choice([2, 3])
        self.declarations = dict(self.choices) if r.random() < .3 else [list(x) for x in self.choices.items()]
        self.all = {"option": 2, "order": 3, "truth": 2, **self.choices}; self.usable = [c for c, k in self.all.items() if k]
        self.pool, self.content, self.analyses = {}, {}, False
        for k in [0, 1, 2, 3] + r.sample([4, 5, 7, 8, 200, 2**31, 2**32 - 1, 2**32, 2**63, 2**64 - 1, 2**64, 2**65 + 1, 2**127, 2**128 + 7, 2**200 - 1], 5): self.value(k)
        for _ in range(r.randrange(2, 7)):
            some = [r.choice(list(self.pool)) for _ in range(r.randrange(0, 5))]
            if r.random() < .5: self.value(["tuple", some])
            else: c = r.choice(self.usable); self.value(["case", c, self.all[c], r.randrange(self.all[c]), r.choice(list(self.pool))])
    def value(self, v):
        if isinstance(v, int) and (v.bit_length() > 64 or self.r.random() < .15): v = ["natural", max(1, v.bit_length()), bin(v)[:1:-1]]
        key = json.dumps(int(v[2][::-1], 2) if isinstance(v, list) and v[0] == "natural" else v)
        if key not in self.content: self.content[key] = l = self.r.choice(["v%d", "é%d", "x%d"]) % len(self.pool); self.pool[l] = v
        return self.content[key]
    def put(self, d, node): self.n += 1; s = "s%d" % self.n; self.defs[d]["sites"][s] = node; return s
    def lit(self, d, k): return self.put(d, ["literal", self.value(k)])
    def any_lit(self, d): return self.put(d, ["literal", self.r.choice(list(self.pool))])
    def let(self, d, env, init, body):
        l = "l%d" % self.n; self.n += 1; self.defs[d]["sites"][l] = None; b = body(env + [d + "." + l]); self.defs[d]["sites"][l] = ["let", init, b]; return l
    def analysis(self, d, env, depth, subject=None):
        r = self.r; self.analyses = True; a = "a%d" % self.n; self.n += 1; self.defs[d]["sites"][a] = None
        c = r.choice([x for x in self.all]) if r.random() < .9 else "order"; k = self.all[c]; subject = subject or self.expr(d, env, depth - 1, choice=c)
        numbers = r.sample(range(k), r.randrange(0, k + 1)); full = len(numbers) == k
        arms = [[j, self.expr(d, env + [d + "." + a + ".b%d" % i], depth - 1)] for i, j in enumerate(numbers)]
        other = self.expr(d, env, depth - 1) if not full or r.random() < .3 else None
        self.defs[d]["sites"][a] = ["case_of", subject, c, arms, other]; return a
    def expr(self, d, env, depth, operand=False, choice=None):
        """operand: no analysis may stand here, also not below lets (B14). choice: prefer a case of this choice."""
        r = self.r
        if choice and self.all[choice] and r.random() < .4: return self.put(d, ["case", choice, r.randrange(self.all[choice]), self.expr(d, env, depth - 1)])
        if depth <= 0: return self.put(d, ["local", r.choice(env)]) if env and r.random() < .6 else self.any_lit(d)
        k = r.choices(["leaf", "let", "tuple", "case", "prim", "same", "length", "get", "analysis", "call"], [3, 3, 3, 3, 4, .6, 1, 3, 0 if operand else 4, 3])[0]
        e = lambda **m: self.expr(d, env, depth - 1, **m)
        if k == "let": return self.let(d, env, e(), lambda v: self.expr(d, v, depth - 1, operand))
        if k == "tuple": return self.put(d, ["tuple", [e() for _ in range(r.choice([0, 1, 2, 2, 3, 5]))]])
        if k == "case": c = r.choice(self.usable); return self.put(d, ["case", c, r.randrange(self.all[c]), e()])
        if k == "prim": return self.put(d, ["prim", r.choice(["add", "sub", "compare"]), [e(operand=True), e(operand=True)]])
        if k == "same": x = e(operand=True); return self.put(d, ["prim", r.choice(["add", "sub", "compare"]), [x, x]])
        if k == "length": return self.put(d, ["length", e(operand=True)])
        if k == "get":
            t = self.put(d, ["tuple", [e() for _ in range(r.randrange(0, 4))]]) if r.random() < .5 else e(operand=True)
            return self.put(d, ["get", t, self.lit(d, r.choice([0, 0, 1, 2, 3, 8, 200])) if r.random() < .8 else e(operand=True)])
        if k == "analysis": return self.analysis(d, env, depth)
        if k == "call" and self.arity:
            f = r.choice(list(self.arity)); a, loop = self.arity[f]
            args = [self.lit(d, r.choice([0, 1, 2, 3, 3])) if loop and i == 0 else e() for i in range(a)]
            return self.put(d, ["call", f, args])
        return self.put(d, ["local", r.choice(env)]) if env and r.random() < .7 else self.any_lit(d)
    def function(self, f):
        r = self.r; ps = ["p%d" % i for i in range(r.randrange(1, 4))]; self.defs[f] = {"parameters": ps, "sites": {}}; env = [f + "." + p for p in ps]
        self.defs[f]["root"] = self.expr(f, env, r.randrange(1, 4)); self.arity[f] = (len(ps), False)
    def loop(self, f, g=None):
        """f counts its first parameter down. Its own call stands in tail position, below a let, or below work that is left to do; or it goes through g."""
        r = self.r; self.analyses = True; ps = ["n", "x"][:r.randrange(1, 3)]; g = g or f
        for h in {f, g}: self.defs[h] = {"parameters": ps, "sites": {}}
        for h, to in ((f, g), (g, f)) if g != f else ((f, f),):
            env = [h + "." + p for p in ps]; P = lambda *n: self.put(h, list(n)); n = lambda: P("local", h + ".n")
            def again(env):
                args = [P("prim", "sub", [n(), self.lit(h, 1)])] + [self.expr(h, env, 1) for _ in ps[1:]]; c = P("call", to, args); k = r.randrange(6)
                return self.put(h, ["tuple", [c, self.any_lit(h)]]) if k == 0 else self.put(h, ["prim", "add", [c, n()]]) if k == 1 else self.let(h, env, c, lambda v: P("local", v[-1])) if k == 2 else c
            step = lambda env: self.let(h, env, self.expr(h, env, 1), again) if r.random() < .5 else again(env)
            test = P("prim", "compare", [n(), self.lit(h, 0)]); done = self.expr(h, env, 1)
            self.defs[h]["root"] = P("case_of", test, "order", [[1, done]], step(env))
            if r.random() < .3: self.defs[h]["root"] = self.let(h, env, self.any_lit(h), lambda v, x=self.defs[h]["root"]: x)
        self.arity[f] = (len(ps), True)
    def document(self, name):
        r = self.r
        for i in range(r.randrange(0, 3)): self.function("f%d" % i)
        if r.random() < .5: self.loop("g")
        if r.random() < .25: self.loop("h", "k")
        self.defs["main"] = {"parameters": ["p"], "sites": {}}; self.defs["main"]["root"] = self.expr("main", ["main.p"], r.randrange(2, 5))
        labels = list(self.pool); items = list(self.defs.items()); r.shuffle(items)
        builtin = [r.choice(labels) for _ in range(r.randrange(0, 4))]
        return base(name, {"entry": "main", "definitions": dict(items)}, self.pool, r.choice(labels), self.declarations, builtin, "a3b-pair" if self.analyses or r.random() < .5 else "a3a-pair")
def variants(d, events, r, count):
    """Stops and refusals at events of the funded run. An event: (site triple, balances before, request, paid pair after)."""
    for _ in range(count):
        x = copy.deepcopy(d); i = r.randrange(len(events)) if r.random() < .9 else 0; site, spent, request, _ = events[i]; k = r.randrange(9); (w, c), (dw, dc) = spent, request
        x["selection"] = list(events[r.randrange(len(events))][0]) if r.random() < .8 else [*site[:2], site[2] + 1]
        short = lambda q: r.choice([q - 1, 0, r.randrange(q)]) if q else 0
        if k == 0: x["grant"] = {"W": w + short(dw), "C": c + short(dc)}
        elif k == 1: x["grant"]["W"] = w + short(dw)
        elif k == 2: x["grant"]["C"] = c + short(dc)
        elif k == 3: x["grant"] = {"W": w + dw, "C": c + short(dc)}
        elif k == 4: x["grant"] = {"W": w + short(dw), "C": c + r.randrange(dc + 2)}
        else: x["context"]["schedule"] = {"selection": [*site[:2], site[2] + (r.random() < .1)], "after": ["before-quote", "hold", "commit"][k % 3], "cause": r.choice(["timer", "", "Störung 3", "日"])}
        yield x
def tree(top, parameters=("q0",), /, **sites): return {"parameters": list(parameters), "root": top, "sites": sites}
def by_hand():
    """Forms that chance meets rarely. All values are small, so that the prices can be followed by hand."""
    L, P = lambda x: ["literal", x], ["local", "d.q0"]; pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "zero": 0, "one": 1, "two": 2, "many": 70, "wide": ["natural", 65, "1" + "0" * 63 + "1"], "huge": ["natural", 128, "1" * 128], "t": ["tuple", ["two", "one"]]}
    def doc(name, d, offered="two", grant=None, profile="a3b-pair", **more): return name, base(name, {"entry": "d", "definitions": {"d": d, **more}}, dict(pool), offered, [["c", 2]], ["e", "none"], profile, grant)
    out = lambda s, kid: {s: ["case_of", kid, "c", [[0, s + "x"], [1, s + "y"]], None], s + "x": L("one"), s + "y": L("two")}
    count = tree("root", ("m0",), root=["case_of", "test", "order", [[1, "done"]], "next"], test=["prim", "compare", ["n", "z"]], n=["local", "f.m0"], z=L("zero"), done=L("one"), next=["call", "f", ["less"]], less=["prim", "sub", ["m", "o"]], m=["local", "f.m0"], o=L("one"))
    yield doc("none-field", tree("t", t=["tuple", ["a", "b"]], **out("a", "p"), p=P, b=L("one")))
    yield doc("none-payload", tree("k", k=["case", "c", 1, "a"], **out("a", "p"), p=P))
    yield doc("none-argument", tree("k", k=["call", "g", ["a", "q"]], **out("a", "p"), p=P, q=L("one")), g=tree("r", ("x", "y"), r=["local", "g.x"]))
    yield doc("none-subject", tree("k", k=["case_of", "a", "option", [[0, "in"]], "q"], **out("a", "p"), p=P, **{"in": ["local", "d.k.b0"]}, q=L("one")))
    yield doc("none-let", tree("k", k=["let", "a", "r"], **out("a", "p"), p=P, r=["local", "d.k"]))
    yield doc("none-result", tree("a", **out("a", "p"), p=P))
    yield doc("else-outside", tree("a", a=["case_of", "p", "order", [], "x"], p=P, x=L("one")))
    yield doc("three-open", tree("a", **out("a", "b"), **out("b", "c"), **out("c", "k"), k=["case", "c", 1, "p"], p=P))
    yield doc("loop-70", tree("k", k=["call", "f", ["q"]], q=L("many")), f=count)
    yield doc("result-hit", tree("s", s=["prim", "add", ["p", "z"]], p=P, z=L("zero")))
    yield doc("wide-payload", tree("k", k=["case", "c", 0, "w"], w=L("wide")))
    yield doc("index-wrong", tree("g", g=["get", "p", "i"], p=P, i=L("e")), "t")
    yield doc("empty-selection-a3a", tree("e1", e1=["tuple", []]), "zero", profile="a3a-pair")
    yield doc("deficit-set", tree("s", s=["prim", "sub", ["w", "q"]], w=L("wide"), q=L("two")), grant={"W": 40, "C": 64})
    yield doc("deficit-set-short", tree("s", s=["prim", "sub", ["w", "q"]], w=L("wide"), q=L("two")), grant={"W": 40, "C": 3})
    yield doc("deficit-set-sufficient", tree("s", s=["prim", "sub", ["w", "q"]], w=L("wide"), q=L("two")), grant={"W": 40, "C": 65})
    yield doc("subject-let", tree("k", k=["case_of", "l", "c", [[1, "y"]], "z"], l=["let", "o", "b"], o=L("one"), b=["case", "c", 1, "v"], v=["local", "d.l"], y=["local", "d.k.b0"], z=L("zero")))
    yield doc("round-and-round", tree("k", k=["call", "f", ["p"]], p=P), grant={"W": 60, "C": 0}, f=tree("k", ("m0",), k=["call", "f", ["n"]], n=["local", "f.m0"]))
    yield doc("round-below-lets", tree("k", k=["call", "f", ["p"]], p=P), grant={"W": 900, "C": 90}, f=tree("l", ("m0",), l=["let", "s", "j"], s=["prim", "add", ["n", "n"]], n=["local", "f.m0"], j=["let", "o", "k"], o=L("one"), k=["call", "f", ["v"]], v=["local", "f.l"]))
    yield doc("wide-sum", tree("s", s=["prim", "add", ["u", "w"]], u=["prim", "add", ["w1", "w2"]], w1=L("huge"), w2=L("huge"), w=L("wide")))
    yield doc("entry-cut", tree("e1", e1=L("one")), grant={"W": 0, "C": 0})
    x = doc("grant-missing", tree("e1", e1=L("one")))[1]; del x["grant"]["W"]; yield "grant-missing", x
    x = doc("undeclared", tree("k", k=["case", "q", 0, "p"], p=P))[1]; yield "undeclared", x
    x = doc("unknown-selection", tree("e1", e1=L("one")))[1]; x["selection"] = ["d", "nowhere", 1]; yield "unknown-selection", x

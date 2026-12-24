"""draw.py: draws programs of a4-pair in which 2 to 6 definitions call each other in last place. Written without a look at the two generators that
were there. Each definition has a counter c; every call in last place and every waiting call of a member lowers it, so each run ends.
make(seed) gives a start. traits(doc) says by the text alone what the program has."""
import random
OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
OLD = ("add", "sub", "compare")
SORTS = dict(option=2, truth=2, order=3, hue=4)
POOL = dict(e=["tuple", []], none=["case", "option", 2, 0, "e"], zero=0, one=1, two=2, five=5, huge=2**90 + 77, duo=["tuple", ["two", "five"]],
            nest=["tuple", ["duo", "one", "duo"]], h2=["case", "hue", 4, 2, "duo"], s5=["case", "option", 2, 1, "five"], yes=["case", "truth", 2, 1, "e"])


class Body:
    def __init__(self, r, name, all_):
        self.r, self.name, self.all, self.sites = r, name, all_, {}

    def site(self, *item, at=None):
        at = at or self.free()
        self.sites[at] = list(item)
        return at

    def free(self):
        at = "q%d" % len(self.sites)
        self.sites[at] = None
        return at

    def var(self, x):
        return self.site("local", x)

    def atom(self, env):
        return self.var(self.r.choice(env)) if env and self.r.random() < .75 else self.site("literal", self.r.choice([k for k in POOL if k != "huge" or self.r.random() < .3]))

    def term(self, env, deep, fuel=None, under=False):
        """A term that isn't in last place. under: it is an operand, where no analysis may stand."""
        r = self.r
        if deep < 1:
            return self.atom(env)
        what = r.choices(["atom", "new", "old", "tuple", "holds", "case", "get", "length", "let", "choose", "wait"], [3, 5, 2, 1, 2, 2, 1, .5, 1, 0 if under else 1.2, 1.5 if fuel and self.all["waits"] else 0])[0]
        go = lambda e=env, u=False: self.term(e, deep - 1, fuel, u)
        if what in ("new", "old"):
            op = r.choice(OPS if what == "new" else OLD)
            a = self.site("literal", r.choice(["one", "two", "five"])) if op in ("shl",) else None
            one = go(u=True)
            return self.site("prim", op, [one, a or (one if r.random() < .2 else go(u=True))])
        if what == "tuple":
            return self.site("tuple", [go() for _ in range(r.randrange(4))])
        if what == "holds" and env:                       # values of the caller, one of them twice
            x = r.choice(env)
            return self.site("tuple", [self.var(x), self.var(r.choice(env)), self.var(x)])
        if what == "case":
            s = r.choice(list(SORTS))
            return self.site("case", s, r.randrange(SORTS[s]), go())
        if what == "get":
            return self.site("get", go(u=True), self.site("literal", r.choice(["zero", "one", "two"])))
        if what == "length":
            return self.site("length", go(u=True))
        if what == "let":
            at = self.free()
            return self.site("let", go(u=under), go(env + [self.name + "." + at], under), at=at)
        if what == "choose":
            return self.choose(env, lambda e: self.term(e, deep - 1, fuel))
        if what == "wait":
            return self.call(r.choice(list(self.all["arity"])), env, fuel, 0)
        return self.atom(env)

    def choose(self, env, body):
        r, at, s = self.r, self.free(), self.r.choice(list(SORTS))
        subject = self.site("prim", "compare", [self.atom(env), self.atom(env)]) if s == "order" else self.site("case", s, r.randrange(SORTS[s]), self.atom(env)) if r.random() < .7 else self.atom(env)
        tags = sorted(r.sample(range(SORTS[s]), r.randint(1, SORTS[s])), key=lambda _: r.random())
        arms = [[t, body(env + ["%s.%s.b%d" % (self.name, at, k)])] for k, t in enumerate(tags)]
        return self.site("case_of", subject, s, arms, body(env) if len(tags) < SORTS[s] else None, at=at)

    def call(self, g, env, fuel, deep):
        r, args, twice = self.r, [], self.r.choice(env) if env else None
        for i in range(self.all["arity"][g]):
            if i == self.all["place"][g]:
                args.append(self.site("prim", "sub", [self.var(fuel), self.site("literal", "one")]))
            elif twice and r.random() < .35:
                args.append(self.var(twice))
            else:
                args.append(self.term(env, r.choice([0, 1, deep]), fuel if deep else None))
        return self.site("call", g, args)

    def last(self, env, fuel, deep):
        r = self.r
        if deep and r.random() < .3:
            at = self.free()
            return self.site("let", self.term(env, 2, fuel), self.last(env + [self.name + "." + at], fuel, deep - 1), at=at)
        if deep and r.random() < .35:
            return self.choose(env, lambda e: self.last(e, fuel, deep - 1))
        members = list(self.all["arity"])
        others = [g for g in members if g != self.name]
        return self.call(r.choice(others if r.random() < .85 else members), env, fuel, 2)

    def whole(self, env, fuel):
        """At 0 a value, else on in last place."""
        at = self.free()
        test = self.site("prim", "compare", [self.var(fuel), self.site("literal", "zero")])
        return self.site("case_of", test, "order", [[2, self.last(env, fuel, 2)]], self.term(env, 2), at=at)


def make(seed):
    r = random.Random("last-place-final/%d" % seed)
    k = 2 + seed % 5
    names = r.sample(["ab", "b", "go", "k", "on", "u", "w", "z9"], k)
    waits = r.random() < .35
    arity = {g: r.choice([1, 2, 2, 3, 3, 4, 5, 7, 9]) for g in names}
    inside = r.random() < .3
    if inside:
        arity["main"] = 1
    all_ = dict(arity=arity, waits=waits, place={g: r.randrange(a) for g, a in arity.items()})
    out = {}
    for g in [*names, "main"]:
        b = Body(r, g, all_)
        if g == "main":
            ps = ["c"]
            if inside:
                out[g] = dict(parameters=ps, root=b.whole(["main.c"], "main.c"), sites=b.sites)
            else:
                root = b.call(r.choice(names), ["main.c"], "main.c", 1)
                out[g] = dict(parameters=ps, root=root if r.random() < .5 else b.site("tuple", [root, b.var("main.c")]), sites=b.sites)
            continue
        ps = ["x%d" % i for i in range(arity[g])]
        ps[all_["place"][g]] = "c"
        if r.random() < .35:
            rules, n = [], r.randint(1, 3)
            for q in range(n):
                env, pats = [], []
                for i, p in enumerate(ps):
                    pat = ["var", p]
                    if p != "c" and q < n - 1 and r.random() < .5:
                        s = r.choice(list(SORTS))
                        pat = ["con", s, r.randrange(SORTS[s]), [pat] if r.random() < .7 else []]
                    if pat[0] == "var" or pat[3]:
                        env.append("%s.r%d.%s" % (g, q, p))
                    pats.append(pat)
                rules.append(dict(patterns=pats, body=b.whole(env, "%s.r%d.c" % (g, q))))
            out[g] = dict(parameters=ps, rules=rules, sites=b.sites)
        else:
            env = [g + "." + p for p in ps]
            out[g] = dict(parameters=ps, root=b.whole(env, g + ".c"), sites=b.sites)
    turns = r.choice([1, 2, 3, 4, 5]) if waits else r.choice([2, 5, 9, 20, 70, 130])
    order = list(out); r.shuffle(order)
    pool = dict(POOL)
    at = next((x for x, v in pool.items() if v == turns), "in")
    pool.setdefault(at, turns)
    return dict(admissions={"h": at}, batch="LP", builtin_pool=["e", "none"], context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"),
                export="b", program="P%d" % seed, schedule="no-external-interruption", scope="serial-root"), declarations=[["hue", 4]], grant=dict(W=30000, C=30000), offered=["h"], pool=pool,
                program=dict(definitions={g: out[g] for g in order}, entry="main"), selection=["main", "entry", 1], start="d%d" % seed)


def children(x):
    return {"let": lambda: x[1:3], "case_of": lambda: [x[1], *(b for _, b in x[3]), *([x[4]] if x[4] else [])], "tuple": lambda: x[1], "call": lambda: x[2], "prim": lambda: x[2],
            "case": lambda: [x[3]], "get": lambda: x[1:3], "length": lambda: x[1:2]}.get(x[0], lambda: [])()


def last_places(doc):
    """The sites (definition, site) of calls of another definition in last place, those of the entry left out: from the page's words, with no look at the compiler."""
    found = set()
    for f, d in doc["program"]["definitions"].items():
        left = [d["root"]] if "root" in d else [q["body"] for q in d["rules"]]
        while left:
            s = left.pop(); x = d["sites"][s]
            if x[0] in ("let", "case_of"):
                left += children(x)[1:]
            elif x[0] == "call" and x[1] != f and f != doc["program"]["entry"]:
                found.add((f, s))
    return found


def traits(doc):
    ds, t = doc["program"]["definitions"], set()
    for f, d in ds.items():
        t |= {"rules"} if "rules" in d else set()
        for s, x in d["sites"].items():
            if x[0] == "prim" and x[1] in OPS:
                t.add("the seven"); t.add(x[1])
            if x[0] == "case_of" and x[2] != "order":
                t.add("choices")
            if x[0] == "call":
                held = [tuple(d["sites"][a]) for a in x[2]]
                names = [h for h in held if h[0] == "local"]
                t |= {"a value twice"} if len(set(names)) < len(names) else set()
                t |= {"a tuple of the caller's values"} if any(h[0] == "tuple" and any(d["sites"][c][0] == "local" for c in h[1]) for h in held) else set()
    lasts = last_places(doc)
    t |= {"different numbers of parameters"} if len({len(ds[ds[f]["sites"][s][1]]["parameters"]) for f, s in lasts}) > 1 else set()
    if any(x[0] == "call" and x[1] != "main" and (f, s) not in lasts and f != "main" and x[1] != f for f, d in ds.items() for s, x in d["sites"].items()):
        t.add("waits inside")
    return t | {"group of %d" % (len(ds) - 1)}

"""Drawn starts of edition 3, by the reviewer. draw(seed) gives a start whose calls go down with a counter, so that most runs end by themselves:
several definitions that call themselves and each other in every kind of place (argument, operand, field, payload, subject, let, body, last place),
by rules or by an analysis. Profile a3a-pair has neither analysis nor rules: its programs run on until the grant or the limit stops them."""
import random


class Draw:
    def __init__(self, seed):
        r = self.r = random.Random(seed)
        self.a3a = r.random() < .15
        self.pool, self.known = {"z": 0, "one": 1}, {0: "z", 1: "one"}
        for v in (2, 7, 2**r.randrange(20, 200) + r.randrange(99)):
            self.pool["k%d" % v if v < 9 else "big"] = v
        self.pool.update(e=["tuple", []], t=["tuple", ["one", "k7"]], some=["case", "ch", 2, 1, "k2"], no=["case", "ch", 2, 0, "e"])
        self.values = [k for k in self.pool]
        self.sig = {"d%d" % i: r.randrange(0, 3) for i in range(r.randrange(1, 4))}  # definitions with a counter and so many more parameters
        if r.random() < .3:
            long = "d" + "x" * r.choice((5, 40, 300)); self.sig = {(long if k == "d0" else k): v for k, v in self.sig.items()}
        self.wide = r.choice((1, 1, 2, 3))   # how many calls a body may have

    def leaf(self, names):
        r = self.r
        return self.put(["local", r.choice(names)] if names and r.random() < .65 else ["literal", r.choice(self.values)])

    def put(self, row):
        self.count += 1
        o = "n%d" % self.count
        self.sites[o] = row
        return o

    def call(self, names, depth):
        r = self.r
        self.left -= 1
        f = r.choice(list(self.sig))
        down = self.put(["prim", "sub", [self.put(["local", self.counter]), self.put(["literal", "one"])]])
        return self.put(["call", f, [down] + [self.expr(names, depth - 1, 1) for _ in range(self.sig[f])]])

    def expr(self, names, depth, place):
        """place 0: a primitive's operand, where no analysis may stand"""
        r = self.r
        if self.left > 0 and r.random() < .5:
            return self.call(names, depth)
        if depth <= 0:
            return self.leaf(names)
        kind = r.choice(["leaf", "prim", "prim", "tuple", "get", "length", "case", "let", "of"])
        if kind == "let" and place:
            v = self.expr(names, depth - 1, 1)
            o = self.put(None)
            self.sites[o] = ["let", v, self.expr(names + [self.f + "." + o], depth - 1, 1)]
            return o
        if kind == "of" and place and not self.a3a:
            o = self.put(None)
            s = self.expr(names, depth - 1, 1)
            choice, n = r.choice((("ch", 2), ("order", 3), ("option", 2), ("truth", 2)))
            alts = r.sample(range(n), r.randrange(0, n + 1))
            arms = [[a, self.expr(names + ["%s.%s.b%d" % (self.f, o, k)], depth - 1, 1)] for k, a in enumerate(alts)]
            self.sites[o] = ["case_of", s, choice, arms, None if len(alts) == n else self.expr(names, depth - 1, 1)]
            return o
        if kind == "tuple":
            return self.put(["tuple", [self.expr(names, depth - 1, 0) for _ in range(r.randrange(0, 4))]])
        if kind == "get":
            return self.put(["get", self.expr(names, depth - 1, 0), self.expr(names, depth - 1, 0)])
        if kind == "length":
            return self.put(["length", self.expr(names, depth - 1, 0)])
        if kind == "case":
            return self.put(["case", "ch", r.randrange(2), self.expr(names, depth - 1, 0)])
        if kind == "prim":
            return self.put(["prim", r.choice(("add", "sub", "compare")), [self.expr(names, depth - 1, 0), self.expr(names, depth - 1, 0)]])
        return self.leaf(names)

    def body(self, f, extra):
        r = self.r
        self.f, self.sites, self.count, self.left = f, {}, 0, 0
        ps = ["n"] + ["p%d" % i for i in range(extra)]
        self.counter = f + ".n"
        if not self.a3a and r.random() < .3:  # by rules: the last head takes everything. The compiler wants heads of variables only
            names = [f + ".r0." + p for p in ps]
            self.counter = names[0]
            root = self.counted(names)
            return dict(parameters=ps, sites=self.sites, rules=[dict(body=root, patterns=[["var", p] for p in ps])])
        names = [f + "." + p for p in ps]
        root = self.expr(names, 3, 1) if self.a3a and not self.more() else self.counted(names)
        return dict(parameters=ps, sites=self.sites, root=root)

    def more(self):
        self.left = self.wide
        return False

    def counted(self, names):
        o = self.put(None)
        s = self.put(["prim", "compare", [self.put(["local", self.counter]), self.put(["literal", "z"])]])
        stop = self.expr(names, 1, 1)
        self.left = self.wide
        kept = dict(self.sites)
        go = self.expr(names, 3, 1)
        if self.left == self.wide:
            self.sites = kept
            go = self.call(names, 2)
            if self.r.random() < .5:
                go = self.put(["tuple", [go, self.leaf(names)]])
        self.sites[o] = ["case_of", s, "order", [[1, stop]], go]
        return o


def draw(seed, most=30, work=1500):
    m = Draw(seed); r = m.r
    n = r.randrange(1, most)
    m.pool["n"] = n if n not in (1, 2, 7) else n + 8
    f = list(m.sig)[0]
    defs = {k: m.body(k, v) for k, v in m.sig.items()}
    m.f, m.sites, m.count, m.left, m.counter = "main", {}, 0, 0, "main.x"
    c = m.put(["call", f, [m.put(["local", "main.x"])] + [m.leaf(["main.x"]) for _ in range(m.sig[f])]])
    root = r.choice((c, None)) or m.put(["tuple", [c, m.leaf(["main.x"])]])
    defs["main"] = dict(parameters=["x"], root=root, sites=m.sites)
    return dict(admissions=dict(h="n"), batch="RV", builtin_pool=["e"], context=dict(admission="A0", admission_map="M", build="B0",
                descriptors=dict(canonical="K0", hash="H0", profile="a3a-pair" if m.a3a else "a3b-pair"), export="b", program="P%d" % seed,
                schedule="no-external-interruption", scope="serial-root"), declarations=[["ch", 2]], grant=dict(C=work, W=work), offered=["h"], pool=m.pool,
                program=dict(definitions=defs, entry="main"), selection=["main", root, 1], start="s%d" % seed)

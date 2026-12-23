"""Draws program documents of profile a4-live. The reviewer's own generator."""
import random
from runner import envelope
CHOICES = {"option": 2, "order": 3, "truth": 2, "k": 3, "u": 1}
class Draw:
    def __init__(self, seed):
        self.r = random.Random(seed); r = self.r
        self.names = ["main"] + ["f", "g", "q"][:r.randint(0, 3)]
        self.arity = {n: (1 if n == "main" else r.randint(1, 3)) for n in self.names}
        self.ruled = {n: n != "main" and r.random() < .55 for n in self.names}
        self.pool = {"z": 0, "one": 1, "two": 2, "n": r.choice([3, 5, 12, 255, 256, 2**40 + 1])}
        self.pool["t"] = ["tuple", ["one", "n"]]; self.pool["e"] = ["tuple", []]
        self.pool["s"] = ["case", "option", 2, 1, "n"]; self.pool["ss"] = ["case", "option", 2, 1, "s"]
        self.pool["none"] = ["case", "option", 2, 0, "e"]; self.pool["k2"] = ["case", "k", 3, 2, "t"]
        self.pool["big"] = ["natural", 90, "".join(r.choice("01") for _ in range(89)) + "1"]
        self.input = r.choice(["n", "one", "two", "t", "s", "ss", "n", "two"])
        self.defs = {}
        for n in self.names: self.definition(n)
        self.document = dict(pool=self.pool, declarations=[["k", 3], ["u", 1]], admissions={"h": self.input}, offered=["h"],
                             program=dict(entry="main", definitions=self.defs))
    def definition(self, n):
        r = self.r; self.d = n; self.sites = {}; self.count = 0; ps = ["p%d" % i for i in range(self.arity[n])]
        if self.ruled[n]:
            rules = []
            for j in range(r.randint(1, 3)):
                self.vs = []; pats = [self.pattern(0 if j < 2 else 2) for _ in ps]
                rules.append(dict(patterns=pats, body=self.site([("%s.r%d.%s" % (n, j, v), "?") for v in self.vs], r.randint(1, 4), True)))
            if r.random() < .4:
                self.vs = []; pats = [self.pattern(9) for _ in ps]; j = len(rules)
                rules.append(dict(patterns=pats, body=self.site([("%s.r%d.%s" % (n, j, v), "?") for v in self.vs], r.randint(1, 4), True)))
            self.defs[n] = dict(parameters=ps, rules=rules, sites=self.sites)
        else:
            root = self.site([(n + "." + p, "?") for p in ps], r.randint(1, 5), True)
            self.defs[n] = dict(parameters=ps, root=root, sites=self.sites)
    def pattern(self, depth):
        r = self.r
        if depth > 1 or r.random() < .4:
            v = "v%d" % len(self.vs); self.vs.append(v); return ["var", v]
        c = r.choice(["option", "option", "order", "k"]); j = r.randrange(CHOICES[c])
        return ["con", c, j, [] if (c == "option" and j == 0) or r.random() < .2 else [self.pattern(depth + 1)]]
    def new(self):
        self.count += 1; return "x%d" % self.count
    def site(self, env, depth, whole=False):
        r = self.r; o = self.new(); d = self.d
        def sub(e=env, w=False, dd=None): return self.site(e, depth - 1 if dd is None else dd, w)
        x = r.random()
        if depth <= 0 or x < .08:
            if env and r.random() < .7: f = ["local", r.choice(env)[0]]
            else: f = ["literal", r.choice(list(self.pool))]
        elif x < .26:
            i = sub(); f = ["let", i, self.site(env + [(d + "." + o, "?")], depth - 1, whole)]
        elif x < .44:
            c = r.choice(["option", "option", "order", "k", "u", "truth"]); s = sub(); n = CHOICES[c]
            js = list(range(n)); r.shuffle(js); full = r.random() < .5
            if not full: js = js[:r.randint(0, n)]
            bs = [[j, self.site(env + [("%s.%s.b%d" % (d, o, i), "?")], depth - 1, whole)] for i, j in enumerate(js)]
            f = ["case_of", s, c, bs, sub(w=whole) if len(js) < n or r.random() < .2 else None]
        elif x < (.64 if whole else .56):
            g = d if whole and r.random() < .5 else r.choice(self.names); f = ["call", g, [sub(dd=min(depth - 1, 2)) for _ in range(self.arity[g])]]
        elif x < .70: f = ["tuple", [sub() for _ in range(r.randint(0, 3))]]
        elif x < .77: c = r.choice(list(CHOICES)); f = ["case", c, r.randrange(CHOICES[c]), sub()]
        elif x < .91:
            a = sub(); f = ["prim", r.choice(["add", "sub", "compare"]), [a, a if r.random() < .15 else sub()]]
        elif x < .95: f = ["length", sub()]
        else:
            a = sub(); f = ["get", a, a if r.random() < .1 else sub()]
        self.sites[o] = f; return o
def document(body, grant, schedule=None, selection=None, start="S", profile="a4-live"):
    d = dict(body, grant=grant)
    if schedule: d["context"] = {"schedule": schedule}
    if selection: d["selection"] = list(selection)
    return envelope(d, profile=profile, start=start)

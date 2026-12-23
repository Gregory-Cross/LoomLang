"""draw.py: my own drawn programs of a4-pair. They mix the seven with calls, tuples, choices (case, case_of), rules and lets.
Terms are drawn by sort, so that few end in a wrong kind; one in twenty-five is drawn of any sort on purpose."""
import random

SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
OPS = SEVEN + ("add", "sub")


def number(rng, top):
    """Digits: many small ones, the borders of 32-digit words, long runs of ones and zeros, and now and then the full length."""
    kind = rng.random()
    n = rng.choice([1, 2, 3, 5, 8]) if kind < .25 else rng.choice([31, 32, 33, 63, 64, 65, 95, 96, 97, 128, 129]) if kind < .55 else rng.randint(1, max(2, top))
    shape = rng.randrange(6)
    if shape == 0: return 2 ** (n - 1)
    if shape == 1: return 2 ** n - 1
    if shape == 2: return 2 ** n - rng.choice([1, 2, 3]) if n > 2 else n
    if shape == 3:  # long runs, where an estimated digit of a quotient must be corrected
        v = 0
        while v.bit_length() < n: k = rng.choice([1, 31, 32, 33, 64]); v = v << k | (2 ** k - 1) * rng.randrange(2) if v else 1
        return v
    if shape == 4 and n > 40: return (rng.getrandbits(32) | 2 ** 31) << (n - 32) | rng.choice([0, 1, 2 ** 31])
    return rng.getrandbits(n)


class Program:
    def __init__(self, rng, top):
        self.rng, self.top, self.pool, self.values = rng, top, {}, {}
        self.definitions, self.n = {}, 0

    def literal(self, v):
        if v not in self.values:
            self.values[v] = "k%d" % len(self.values); self.pool[self.values[v]] = v
        return self.values[v]

    def site(self, item):
        self.n += 1; o = "s%d" % self.n; self.sites[o] = item; return o

    def lit(self, v): return self.site(["literal", self.literal(v)])

    def nat(self, scope, d):
        r = self.rng
        if r.random() < .04: return self.any(scope, d)
        have = [n for n, s in scope if s == "nat"]
        if d <= 0 or r.random() < .12:
            return self.site(["local", r.choice(have)]) if have and r.random() < .6 else self.lit(number(r, self.top))
        k = r.random()
        if k < .55:
            op = r.choice(OPS)
            if op == "divmod": return self.site(["get", self.pair(scope, d), self.lit(r.randrange(2))])
            if op == "shl": right = self.lit(r.choice([0, 1, 2, 5, 31, 32, 33, 64, 100, r.randrange(300)]))
            elif op == "shr": right = self.lit(r.choice([0, 1, 31, 32, 33, 64, r.randrange(400), r.randrange(2 * self.top), 2 ** 70]))
            else: right = None
            left = self.nat(scope, d - 1)
            if right is None:
                right = left if r.random() < .1 and self.sites[left][0] in ("local", "literal", "prim") else self.nat(scope, d - 1)
            return self.site(["prim", op, [left, right]])
        if k < .65: return self.let(scope, d, self.nat)
        if k < .78 and self.callable: return self.call(scope, d)
        if k < .9: return self.let(scope, d, self.nat) if self.inside else self.analysis(scope, d)
        return self.site(["length", self.site(["tuple", [self.nat(scope, d - 2) for _ in range(r.randint(0, 3))]])])

    def pair(self, scope, d):
        r = self.rng
        x = self.nat(scope, d - 1)
        y = self.lit(0) if r.random() < .1 else x if r.random() < .05 and self.sites[x][0] in ("local", "literal", "prim") else self.nat(scope, d - 1)
        return self.site(["prim", "divmod", [x, y]])

    def let(self, scope, d, body):
        first = self.nat(scope, d - 1); o = self.site(None); self.sites[o] = ["let", first, body([*scope, (self.name + "." + o, "nat")], d - 1)]; return o

    def call(self, scope, d):
        name, kinds = self.rng.choice(self.callable)
        return self.site(["call", name, [self.term(k, scope, d - 1) for k in kinds]])

    def option(self, scope, d):
        have = [n for n, s in scope if s == "option"]
        if have and self.rng.random() < .3: return self.site(["local", self.rng.choice(have)])
        some = self.rng.random() < .7
        return self.site(["case", "option", int(some), self.nat(scope, d - 1) if some else self.site(["tuple", []])])

    def analysis(self, scope, d):
        """A case_of over compare or over an option. Not below a primitive: a let or a definition holds it there."""
        r = self.rng; inside = self.inside
        if r.random() < .5:
            choice, n, subject = "order", 3, self.site(["prim", "compare", [self.nat(scope, d - 2), self.nat(scope, d - 2)]])
        else: choice, n, subject = "option", 2, self.option(scope, d - 1)
        o = self.site(None); numbers = r.sample(range(n), r.randint(1, n)); arms = []
        for k, j in enumerate(numbers):
            sort = "nat" if (choice, j) == ("option", 1) else "tuple"
            arms.append([j, self.nat([*scope, ("%s.%s.b%d" % (self.name, o, k), sort)], d - 1)])
        self.sites[o] = ["case_of", subject, choice, arms, self.nat(scope, d - 1) if len(numbers) < n or r.random() < .3 else None]
        return o

    def any(self, scope, d): return self.term(self.rng.choice(["nat", "option", "pair", "unit"]), scope, d - 1)
    def term(self, sort, scope, d):
        if sort == "unit": return self.site(["tuple", []])
        return dict(nat=self.nat, option=self.option, pair=self.pair)[sort](scope, d)

    def define(self, name, kinds, callable, depth, ruled=False):
        self.sites, self.name, self.callable, self.n = {}, name, callable, 0
        ps = ["p%d" % i for i in range(len(kinds))]
        d = dict(parameters=ps)
        if ruled:  # an option taken apart by its rules, and a last head of variables
            rules = []
            for k, head in enumerate(([["con", "option", 1, [["var", "x"]]], ["var", "y"]], [["con", "option", 0, [["var", "z"]]], ["var", "y"]], [["var", "z"], ["var", "y"]])):
                if k < 2 and self.rng.random() < .3: continue
                scope = [("%s.r%d.y" % (name, len(rules)), "nat")] + ([("%s.r%d.x" % (name, len(rules)), "nat")] if k == 0 else [])
                self.inside = False; rules.append(dict(patterns=head, body=self.nat(scope, depth)))
            d["rules"] = rules
        else:
            self.inside = False; d["root"] = self.body([(name + "." + p, k) for p, k in zip(ps, kinds)], depth)
        used = set(); d["sites"] = self.sites; self.definitions[name] = d

    def body(self, scope, d):
        r = self.rng.random()
        if r < .3: return self.site(["tuple", [self.nat(scope, d - 1) for _ in range(self.rng.randint(1, 3))]])
        return self.pair(scope, d) if r < .45 else self.nat(scope, d)


def lift(p):
    """An analysis can't be an operand (B14). So each one below a primitive, get or length goes into a definition's place: here it is put behind a call of `id`."""
    for name, d in p.definitions.items():
        sites = d["sites"]
        def ends(o):
            while sites[o][0] == "let": o = sites[o][2]
            return sites[o][0] == "case_of"
        for o, item in list(sites.items()):
            at = [(item[2], 0), (item[2], 1)] if item[0] == "prim" else [(item, 1), (item, 2)] if item[0] == "get" else [(item, 1)] if item[0] == "length" else []
            for where, k in at:
                if ends(where[k]): sites["w%d_%s" % (k, o)] = ["call", "id", [where[k]]]; where[k] = "w%d_%s" % (k, o)


def loop(p, rng):
    """w(n, a): halves n until it is 0 and mixes a. A jump in last place, or a call that waits under a sum."""
    step = rng.choice(["mul", "xor", "add", "or", "shl"]); wait = rng.random() < .5
    s = dict(o=["prim", "compare", ["n", "z"]], n=["local", "w.pn"], z=["literal", p.literal(0)], r=["case_of", "o", "order", [[1, "a"]], "c"], a=["local", "w.pa"],
             n2=["local", "w.pn"], one=["literal", p.literal(1)], h=["prim", "shr", ["n2", "one"]], a2=["local", "w.pa"], m=["literal", p.literal(rng.choice([1, 3, 7, 2 ** 31]) if step != "shl" else 3)], b=["prim", step, ["a2", "m"]])
    if wait: s.update(c=["call", "id", ["e"]], e=["prim", "xor", ["g", "t"]], g=["call", "w", ["h", "b"]], t=["literal", p.literal(5)])
    else: s.update(c=["call", "w", ["h", "b"]])
    p.definitions["w"] = dict(parameters=["pn", "pa"], root="r", sites=s)


def document(seed, top=20000, depth=4):
    rng = random.Random(seed); p = Program(rng, rng.choice([64, 200, 700, 700, 3000, 3000, top]))
    p.define("id", ["nat"], [], 0); p.definitions["id"] = dict(parameters=["p0"], root="l", sites=dict(l=["local", "id.p0"]))
    loop(p, rng)
    p.define("f", ["nat", "nat"], [("id", ["nat"])], 3)
    p.define("g", ["option", "nat"], [("id", ["nat"]), ("f", ["nat", "nat"])], 2, ruled=True)
    p.define("d", ["nat"], [("f", ["nat", "nat"]), ("g", ["option", "nat"]), ("g", ["option", "nat"])], depth)
    d = p.definitions["d"]
    if rng.random() < .4:  # and the loop
        d["sites"].update(q0=["tuple", [d["root"], "q1"]], q1=["call", "w", ["q2", "q3"]], q2=["literal", p.literal(rng.randrange(1, 2 ** rng.choice([2, 5, 9, 40])))], q3=["local", "d.p0"]); d["root"] = "q0"
    lift(p)
    x = p.literal(number(rng, p.top))
    items = list(p.definitions.items()); rng.shuffle(items)
    decl = []
    doc = dict(batch="RV", start="v%d" % seed, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P",
               schedule="no-external-interruption", scope="serial-root"), pool=p.pool, builtin_pool=[], admissions=dict(h=x), offered=["h"], grant=dict(W=10 ** 12, C=10 ** 12), declarations=decl,
               selection=["d", "entry", 1], program=dict(entry="d", definitions=dict(items)))
    return doc

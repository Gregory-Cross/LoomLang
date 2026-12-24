"""gen.py: programs with groups of 2 to 6 definitions that call each other in last place. Written by the reader before opening the author's generator.
make(seed) gives a start document of a3b-pair. facts(document) says what it has, by the text alone."""
import os, random
PROFILE = os.environ.get("PROFILE", "a3b-pair")
PRIMS = ["add", "sub", "compare"] + ["mul", "divmod", "shl", "shr", "and", "or", "xor"] * (PROFILE == "a4-pair")


class Def:
    """Builds the sites of one definition."""
    def __init__(self, r, name):
        self.r, self.name, self.sites, self.n = r, name, {}, 0

    def new(self):
        self.n += 1
        return "s%d" % self.n

    def put(self, item, at=None):
        at = at or self.new()
        self.sites[at] = item
        return at


POOL = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "0": 0, "1": 1, "2": 2, "3": 3, "9": 9, "big": 2**70 + 5,
        "pair": ["tuple", ["2", "9"]], "deep": ["tuple", ["pair", "pair", "1"]], "a0": ["case", "alt", 2, 0, "e"], "a1": ["case", "alt", 2, 1, "pair"],
        "c2": ["case", "col", 3, 2, "a1"], "yes": ["case", "truth", 2, 1, "e"], "some": ["case", "option", 2, 1, "3"]}
CHOICES = {"alt": 2, "col": 3, "option": 2, "truth": 2, "order": 3}


def make(seed, only=None):
    r = random.Random("reader-%s" % seed)
    k = r.choice([2, 2, 3, 3, 4, 5, 6])
    letters = r.sample("bcdfghkqtvxz", k)
    entry = r.choice(["a", "m", "zz"])
    names = letters
    waits = r.random() < .4                       # calls that wait into the group
    entry_in = r.random() < .3                    # the program's entry is a member too
    arity = {x: r.choice([1, 2, 2, 3, 3, 4, 5, 6]) for x in names}
    place = {x: r.randrange(arity[x]) for x in names}   # where the count stands
    ruled = {x: r.random() < .3 for x in names}
    arity[entry], place[entry], ruled[entry] = 1, 0, False
    members = names + [entry] * entry_in

    def leaf(d, scope):
        if scope and r.random() < .7:
            return d.put(["local", r.choice(scope)])
        return d.put(["literal", r.choice([x for x in POOL if x != "big" or r.random() < .2])])

    def value(d, scope, depth, count=None, operand=False):
        """An expression that isn't in last place. `operand`: directly under a primitive, where an analysis would be a ground."""
        x = r.random()
        if depth <= 0 or x < .35:
            return leaf(d, scope)
        if x < .5:
            return d.put(["tuple", [value(d, scope, depth - 1, count) for _ in range(r.randrange(4))]])
        if x < .62:
            c = r.choice(list(CHOICES))
            return d.put(["case", c, r.randrange(CHOICES[c]), value(d, scope, depth - 1, count)])
        if x < (.74 if len(PRIMS) == 3 else .8):
            op = r.choice(PRIMS)
            if r.random() < .25:                  # one child in both places
                a = value(d, scope, depth - 1, count, True)
                return d.put(["prim", op, [a, a]])
            return d.put(["prim", op, [value(d, scope, depth - 1, count, True), value(d, scope, depth - 1, count, True)]])
        if x < .82:
            return d.put(["get", value(d, scope, depth - 1, count, True), d.put(["literal", r.choice(["0", "1", "2"])])]) if r.random() < .8 else d.put(["length", value(d, scope, depth - 1, count, True)])
        if x < .88:
            at = d.new()
            a = value(d, scope, depth - 1, count, operand)
            return d.put(["let", a, value(d, scope + [d.name + "." + at], depth - 1, count, operand)], at)
        if x < .94 and not operand:
            return analysis(d, scope, depth, lambda s: value(d, s, depth - 1, count))
        if waits and count:
            g = r.choice(members)
            return call(d, g, scope, count, depth - 1, down=True)
        return leaf(d, scope)

    def analysis(d, scope, depth, body, miss=.15):
        at = d.new()
        c = r.choice(list(CHOICES))
        if r.random() < miss:                     # often another choice or no case at all: the analysis gives none by itself
            subject = value(d, scope, max(depth - 1, 0))
        elif r.random() < .3:
            c, subject = "order", d.put(["prim", "compare", [leaf(d, scope), leaf(d, scope)]])
        else:
            subject = d.put(["case", c, r.randrange(CHOICES[c]), leaf(d, scope)])
        arms = r.sample(range(CHOICES[c]), r.randint(0, CHOICES[c]))
        out = []
        for i, j in enumerate(arms):
            out.append([j, body(scope + ["%s.%s.b%d" % (d.name, at, i)])])
        other = body(scope) if len(arms) < CHOICES[c] or r.random() < .0 else None
        return d.put(["case_of", subject, c, out, other], at)

    def call(d, g, scope, count, depth, down):
        args = []
        for i in range(arity[g]):
            if i == place[g]:
                a = d.put(["local", count])
                args.append(d.put(["prim", "sub", [a, d.put(["literal", "1"])]]) if down or r.random() < .93 else a)
            elif r.random() < .75:
                args.append(value(d, scope, r.choice([0, 0, 1, 2]) if depth > 0 else 0, count if depth > 0 else None))
            else:                                 # one more owner of a value which stands in another place too
                args.append(d.put(["local", r.choice(scope)]) if scope else leaf(d, scope))
        return d.put(["call", g, args])

    def last(d, scope, count, depth):
        """An expression in last place, on the way where the count isn't over."""
        x = r.random()
        if depth > 0 and x < .3:
            at = d.new()
            a = value(d, scope, 2, count)
            return d.put(["let", a, last(d, scope + [d.name + "." + at], count, depth - 1)], at)
        if depth > 0 and x < .55:
            return analysis(d, scope, 1, lambda s: last(d, s, count, depth - 1), .02)
        if x < .985:
            others = [m for m in members if m != d.name]
            return call(d, r.choice(others) if others and r.random() < .88 else d.name if d.name in arity else r.choice(others), scope, count, 1, down=r.random() < .9)
        return value(d, scope, 2, count)

    def body(d, scope, count):
        """Ends at 0, else goes on in last place. Sometimes a let stands around the test, or the end is itself a call out of the group."""
        at = d.new()
        test = d.put(["prim", "compare", [d.put(["local", count]), d.put(["literal", "0"])]])
        bare = r.random() < .02
        whole = d.put(["case_of", test, "order", [[2, last(d, scope, count, 3)]], value(d, scope, 2)] if not bare else ["case_of", test, "truth", [[0, last(d, scope, count, 1)]], last(d, scope, count, 1)], at)
        if r.random() < .25:
            out = d.new()
            return d.put(["let", value(d, [s for s in scope if s != count] or scope, 1), whole], out)
        return whole

    definitions = {}
    for x in [entry, *names]:
        d = Def(r, x)
        params = ["p%d" % i for i in range(arity[x])]
        params[place[x]] = "n"
        if ruled[x]:
            rules = []
            total = r.randint(1, 3)
            for q in range(total):
                patterns, scope = [], []
                for i in range(arity[x]):
                    var = "n" if i == place[x] else "v%d" % i

                    def pattern(depth):
                        if i == place[x] or q == total - 1 or r.random() < .4 or depth == 0:
                            scope.append("%s.r%d.%s" % (x, q, var))
                            return ["var", var]
                        c = r.choice(list(CHOICES)); j = r.randrange(CHOICES[c])
                        if r.random() < .3:
                            return ["con", c, j, []]
                        return ["con", c, j, [pattern(depth - 1)]]
                    patterns.append(pattern(2))
                rules.append(dict(patterns=patterns, body=body(d, scope, "%s.r%d.n" % (x, q))))
            definitions[x] = dict(parameters=params, rules=rules, sites=d.sites)
        else:
            scope = [x + "." + p for p in params]
            count = x + ".n"
            if x == entry and not entry_in:
                g = r.choice(names)
                root = call(d, g, scope, count, 1, down=False)
                if r.random() < .5:
                    root = d.put(["tuple", [root, d.put(["local", count])]])
            else:
                root = body(d, scope, count)
            definitions[x] = dict(parameters=params, root=root, sites=d.sites)
    n = r.choice([1, 2, 3, 5, 6, 8]) if waits else r.choice([1, 3, 5, 12, 40, 90, 150, 400])
    priced = [(f, s) for f, d in definitions.items() for s, item in d["sites"].items() if item[0] not in ("let", "case_of")] + [(entry, "entry")]
    f, s = r.choice(priced)
    grant = dict(W=10**6, C=10**6) if r.random() < .8 else dict(W=r.choice([5, 40, 200, 1000, 4000]), C=r.choice([3, 20, 200, 4000]))
    if waits:
        grant["W"] = min(grant["W"], 20000)
    schedule = "no-external-interruption"
    if r.random() < .1:
        q, o = r.choice(priced)
        schedule = dict(selection=[q, o, r.choice([1, 1, 2, 5])], after=r.choice(["before-quote", "hold", "commit"]), cause="clock")
    offered = next((k for k, v in POOL.items() if v == n), "in")            # the reader wants each natural once
    pool = dict(POOL) if offered != "in" else dict(POOL, **{"in": n})
    order = list(definitions); r.shuffle(order)
    return dict(admissions={"h": offered}, batch="R", builtin_pool=["e", "none"],
                context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=PROFILE),
                             export="b", program="P%s" % seed, schedule=schedule, scope="serial-root"),
                declarations=[["alt", 2], ["col", 3]], grant=grant, offered=["h"], pool=pool,
                program=dict(definitions={x: definitions[x] for x in order}, entry=entry), selection=[f, s, r.choice([1, 1, 2, 3, 7])], start="r%s" % seed)


def ways(document):
    """(caller, site, callee, in last place?, inside an analysis inside a let?) of each written call."""
    out = []
    for f, d in document["program"]["definitions"].items():
        kids = lambda x: [x[1], x[2]] if x[0] == "let" else [x[1], *(b for _, b in x[3]), *([x[4]] if x[4] else [])] if x[0] == "case_of" else x[1] if x[0] == "tuple" else x[2] if x[0] in ("call", "prim") else [x[3]] if x[0] == "case" else x[1:] if x[0] in ("get", "length") else []
        left = [(d["root"], True, ())] if "root" in d else [(q["body"], True, ()) for q in d["rules"]]
        while left:
            s, end, way = left.pop()
            x = d["sites"][s]
            if x[0] == "call":
                out.append((f, s, x[1], end, "let" in way and "case_of" in way[way.index("let"):]))
            for i, c in enumerate(kids(x)):
                left.append((c, end and x[0] in ("let", "case_of") and i > 0, way + (x[0],)))
    return out

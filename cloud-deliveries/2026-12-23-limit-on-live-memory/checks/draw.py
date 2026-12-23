"""Draws admissible start documents of a4-live. draw(seed) gives one document without grant; the same seed gives the same bytes.

Drawn are: an entry, one or two plain definitions and one by rules; jumps and ordinary self calls that count a number down,
also under lets and analyses; calls from last place to another definition; every form of the edition; values of the document
of every kind; now and then a scheduled interruption."""
import json, random

CHOICES = {"option": 2, "order": 3, "truth": 2, "list": 2}


class Drawer:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.pool, self.keys = {}, {}
        for n in {0, 1, 2, self.r.randrange(3, 40), self.r.getrandbits(self.r.choice([6, 20, 70])) + 3}:
            self.label(n)
        self.empty = self.label(["tuple", []])
        self.none = self.label(["case", "option", 2, 0, self.empty])
        for _ in range(4):
            xs = [self.r.choice(list(self.pool)) for _ in range(self.r.randrange(1, 4))]
            name = self.r.choice(list(CHOICES))
            self.label(["tuple", xs] if self.r.random() < .5 else ["case", name, CHOICES[name], self.r.randrange(CHOICES[name]), xs[0]])
        self.arity = {"d": 1, "f": self.r.choice([1, 2, 3]), "g": 2}
        if self.r.random() < .5:
            self.arity["h"] = self.r.choice([1, 2])

    def label(self, entry):
        key = json.dumps(entry)
        if key not in self.keys:
            self.keys[key] = f"v{len(self.keys)}"
            self.pool[self.keys[key]] = entry
        return self.keys[key]

    def add(self, node):
        name = f"n{len(self.sites)}"
        self.sites[name] = node
        return name

    def reserve(self):
        return self.add(None)

    def leaf(self, scope):
        if scope and self.r.random() < .75:
            return self.add(["local", self.r.choice(scope[-4:] if self.r.random() < .6 else scope)])
        return self.add(["literal", self.r.choice(list(self.pool))])

    def natural(self, scope, depth):
        """A site that is likely to give a natural."""
        if depth > 0 and self.r.random() < .6:
            op = self.r.choice(["add", "add", "sub"])
            return self.add(["prim", op, [self.natural(scope, depth - 1), self.natural(scope, depth - 1)]])
        if scope and self.r.random() < .5:
            return self.add(["local", self.r.choice(scope)])
        return self.add(["literal", self.r.choice([k for k, v in self.pool.items() if isinstance(v, int)])])

    def site(self, scope, depth, whole, bare=True):
        """bare: an analysis may stand here (not as an operand of a primitive)."""
        r = self.r
        if depth <= 0:
            return self.leaf(scope)
        form = r.choice(["leaf", "let", "let", "let", "tuple", "tuple", "case", "case_of", "case_of", "prim", "prim", "compare", "get", "length", "call", "call"])
        if form == "case_of" and not bare:
            form = "tuple"
        sub = lambda bare=True: self.site(scope, depth - 1, False, bare)
        if form == "leaf":
            return self.leaf(scope)
        if form == "let":
            me = self.reserve()
            first = self.site(scope, depth - 1, False)
            self.sites[me] = ["let", first, self.site(scope + [f"{self.name}.{me}"], depth - 1, whole, bare)]
            return me
        if form == "tuple":
            return self.add(["tuple", [sub() for _ in range(r.choice([0, 1, 2, 2, 3]))]])
        if form == "case":
            name = r.choice(list(CHOICES))
            return self.add(["case", name, r.randrange(CHOICES[name]), sub()])
        if form == "prim":
            return self.natural(scope, 2) if r.random() < .6 else self.add(["prim", r.choice(["add", "sub"]), [sub(False), sub(False)]])
        if form == "compare":
            if r.random() < .2:
                one = self.natural(scope, 1)
                return self.add(["prim", "compare", [one, one]])
            return self.add(["prim", "compare", [self.natural(scope, 1), self.natural(scope, 1)] if r.random() < .7 else [sub(False), sub(False)]])
        if form == "length":
            return self.add(["length", sub(False)])
        if form == "get":
            t = self.add(["tuple", [sub() for _ in range(r.choice([1, 2, 3]))]]) if r.random() < .6 else sub(False)
            return self.add(["get", t, self.natural(scope, 0)])
        if form == "case_of":
            me = self.reserve()
            name = r.choice(list(CHOICES))
            subject = self.add(["prim", "compare", [self.natural(scope, 0), self.natural(scope, 0)]]) if name == "order" else \
                self.add(["case", name, r.randrange(CHOICES[name]), sub()]) if r.random() < .5 else sub()
            numbers = list(range(CHOICES[name]))
            r.shuffle(numbers)
            other = None
            if r.random() < .4:
                numbers = numbers[:r.randrange(len(numbers) + 1)]
                other = True
            arms = [[j, self.site(scope + [f"{self.name}.{me}.b{n}"], depth - 1, whole)] for n, j in enumerate(numbers)]
            self.sites[me] = ["case_of", subject, name, arms, self.site(scope, depth - 1, whole) if other else None]
            return me
        callee = r.choice([n for n in self.arity if n != "d" and n != self.name] or ["g"])
        return self.call(callee, scope, depth)

    def call(self, callee, scope, depth):
        return self.add(["call", callee, [self.site(scope, depth - 1, False) for _ in range(self.arity[callee])]])

    def counted(self, scope, depth, first):
        """A body that counts `first` down and calls itself, as a jump or as an ordinary call, perhaps below lets."""
        r = self.r
        me = self.reserve()
        subject = self.add(["prim", "compare", [self.add(["local", first]), self.add(["literal", self.label(r.choice([0, 1, 2]))])]])
        inner = scope + [f"{self.name}.{me}.b0"]
        opened = []
        for _ in range(r.choice([0, 1, 1, 2])):
            at = self.reserve()
            opened.append((at, self.site(inner, 2, False)))
            inner = inner + [f"{self.name}.{at}"]
        less = self.add(["prim", "sub", [self.add(["local", first]), self.add(["literal", self.label(1)])]])
        again = self.add(["call", self.name, [less] + [self.site(inner, 2, False) for _ in range(self.arity[self.name] - 1)]])
        kind = r.random()
        body = again if kind < .55 else self.add(["tuple", [again]]) if kind < .75 else self.add(["prim", "add", [again, self.natural(inner, 0)]])
        for at, start in reversed(opened):
            self.sites[at] = ["let", start, body]
            body = at
        self.sites[me] = ["case_of", subject, "order", [[2, body]], self.site(scope, depth, True)]
        return me

    def pattern(self, depth, names):
        r = self.r
        if depth == 0 or r.random() < .45:
            names.append(f"x{len(names)}")
            return ["var", names[-1]]
        name = r.choice(list(CHOICES))
        return ["con", name, r.randrange(CHOICES[name]), [] if r.random() < .3 else [self.pattern(depth - 1, names)]]

    def document(self, seed):
        r, defs = self.r, {}
        for name, k in self.arity.items():
            self.name, self.sites = name, {}
            names = [f"p{i}" for i in range(k)]
            if name == "g":
                rules = []
                for n in range(r.choice([1, 2, 3])):
                    xs = []
                    heads = [self.pattern(2, xs) for _ in names]
                    rules.append({"patterns": heads, "body": self.site([f"g.r{n}.{x}" for x in xs], 3, True)})
                if r.random() < .75:
                    rules.append({"patterns": [["var", "x0"], ["var", "x1"]], "body": self.site([f"g.r{len(rules)}.x0", f"g.r{len(rules)}.x1"], 3, True)})
                defs[name] = {"parameters": names, "sites": self.sites, "rules": rules}
            else:
                scope = [f"{name}.{p}" for p in names]
                root = self.counted(scope, 2, scope[0]) if name in "fh" and r.random() < .75 else self.site(scope, 5 if name == "d" else 3, True)
                defs[name] = {"parameters": names, "sites": self.sites, "root": root}
        # calls only from d to all, from f and h to g and each other: bound by the work
        schedule = "no-external-interruption"
        priced = [(d, s) for d, x in defs.items() for s, n in x["sites"].items() if n[0] not in ("let", "case_of")]
        if r.random() < .06:
            d, s = r.choice(priced)
            schedule = {"selection": [d, s, r.choice([1, 1, 2])], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "timer"}
        return {"batch": "live", "start": str(seed),
                "context": {"admission": "A", "admission_map": "M", "build": "B",
                            "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-live"},
                            "export": "b", "program": "P", "schedule": schedule, "scope": "serial-root"},
                "pool": self.pool, "admissions": {"h": r.choice(list(self.pool))}, "offered": ["h"], "grant": {},
                "declarations": [["list", 2]], "program": {"entry": "d", "definitions": defs},
                "selection": ["d", "entry", 1], "builtin_pool": []}


def draw(seed):
    return Drawer(seed).document(seed)

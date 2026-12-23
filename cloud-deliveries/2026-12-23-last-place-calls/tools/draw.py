"""Random terminating programs of a3b-pair with a group of 2 to 5 definitions that call each other in last place.

make(seed) -> the start document (a dict; lab.raw gives its bytes). features(start) -> counts read off the document itself.
python3 draw.py SEED prints the document, python3 draw.py SEED features its features. No environment needed.
Why the runs end: a member that `tests` calls the group only where its fuel is positive, with less fuel. A member that does not test calls
only members that do. Calls that wait take at least 5 off or start at zero. Formations have one operand of unknown size, so values stay small.

A body is a nested tuple: ("v", name) ("lit", label) ("call", f, args) ("let", name, a, body) ("tuple", parts) ("case", choice, number, a)
("of", subject, choice, [(number, name, body)], else or None) ("get", t, i) ("length", t) ("add"|"sub"|"compare", a, b)."""
import json, random, sys

CHOICES = {"a": 2, "b": 1, "option": 2, "order": 3, "truth": 2}
POOL = {"z0": 0, "z1": 1, "z2": 2, "z5": 5, "z7": 7, "big": 1000003, "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "yes": ["case", "truth", 2, 1, "e"],
        "gt": ["case", "order", 3, 2, "e"], "ca": ["case", "a", 2, 1, "z7"], "cc": ["case", "a", 2, 0, "ca"], "cb": ["case", "b", 1, 0, "pair"],
        "pair": ["tuple", ["z1", "ca"]], "trip": ["tuple", ["z2", "z2", "none"]]}
LITERALS = {"n": ["z0", "z1", "z2", "z5", "z7", "big"], "c": ["none", "yes", "gt", "ca", "cc", "cb"], "t": ["e", "pair", "trip"]}
V, L = lambda x: ("v", x), lambda x: ("lit", x)


def define(name, parameters, body=None, rules=None):
    """One definition of the document from a body, or from rules [(patterns, body)]."""
    sites = {}

    def put(e, names):
        me = "n%d" % len(sites)
        sites[me] = None
        k, go = e[0], lambda x: put(x, names)
        if k == "v":
            s = ["local", names[e[1]]]
        elif k == "lit":
            s = ["literal", e[1]]
        elif k == "call":
            s = ["call", e[1], [go(a) for a in e[2]]]
        elif k == "let":
            s = ["let", go(e[2]), put(e[3], {**names, e[1]: name + "." + me})]
        elif k == "tuple":
            s = ["tuple", [go(a) for a in e[1]]]
        elif k == "case":
            s = ["case", e[1], e[2], go(e[3])]
        elif k == "of":
            s = ["case_of", go(e[1]), e[2], [[n, put(b, {**names, x: "%s.%s.b%d" % (name, me, i)})] for i, (n, x, b) in enumerate(e[3])], e[4] and go(e[4])]
        elif k in ("get", "length"):
            s = [k, *map(go, e[1:])]
        else:
            one = go(e[1])
            s = ["prim", k, [one, one if e[2] is e[1] else go(e[2])]]
        sites[me] = s
        return me

    def variables(p):
        return [p[1]] if p[0] == "var" else [x for q in p[3] for x in variables(q)]
    if rules is None:
        return dict(parameters=parameters, root=put(body, {p: name + "." + p for p in parameters}), sites=sites)
    return dict(parameters=parameters, sites=sites, rules=[
        dict(patterns=ps, body=put(b, {x: "%s.r%d.%s" % (name, i, x) for p in ps for x in variables(p)})) for i, (ps, b) in enumerate(rules)])


class Draw:
    def __init__(self, seed):
        self.r = r = random.Random("draw-%d" % seed)
        self.k = 0
        self.big = r.random() < .1
        self.turns = r.randint(70, 150) if self.big else r.randint(0, 12)
        self.budget = r.choice([0, 1, 1, 2, 2])                          # waiting calls into the group
        size, self.inside = r.randint(2, 5), r.random() < .35            # inside: the entry is in the group
        self.group = (["d"] if self.inside else ["f"]) + list("ghij")[:size - 1]
        self.sort, self.fuel, self.tests = {}, {}, {}
        for i, f in enumerate(self.group):
            n = 1 if f == "d" else r.choice([1, 2, 2, 3, 3, 4])
            self.fuel[f] = r.randrange(n)
            self.sort[f] = [r.choice("nncct") for _ in range(n)]
            self.tests[f] = f == "d" or r.random() < .75
        for i, f in enumerate(self.group):                               # the next one of a member without a test has one
            if not self.tests[f]:
                self.tests[self.group[(i + 1) % size]] = True
        self.helper = r.random() < .55
        if self.helper:
            self.sort["u"] = [r.choice("nct") for _ in range(r.randint(1, 3))]

    def new(self):
        self.k += 1
        return "x%d" % self.k

    def p(self, x):
        return self.r.random() < x

    def pick(self, env, kind="x"):
        """A variable of the kind, or a literal. env: name -> kind; `fuel` and `next` count as numbers."""
        names = [x for x, k in env.items() if kind in ("x", k) or kind == "n" and k in ("fuel", "next")]
        return V(self.r.choice(names)) if names and self.p(.85) else L(self.r.choice(LITERALS[self.r.choice("nct") if kind == "x" else kind]))

    def value(self, kind, env, depth, where="none", operand=False):
        """where: step (fuel is positive), free (a member without a test), none (no call into the group), helper (nor of u). operand: no analysis at the end."""
        r = self.r
        if where in ("step", "free") and self.budget and depth >= 0 and self.p(.3):
            self.budget -= 1
            return self.waiting(env, where)
        if depth <= 0 or self.p(.25):
            return self.pick(env, kind)
        go = lambda k, e=env, o=False: self.value(k, e, depth - 1, where, o)
        if self.helper and where != "helper" and self.p(.15):
            return ("call", "u", [go(k) for k in self.sort["u"]])
        if self.p(.1):
            x, k = self.new(), r.choice("nct")
            return ("let", x, go(k), go(kind, {**env, x: k}, operand))
        if not operand and self.p(.12):
            return self.analysis(env, go, lambda e: go(kind, e))
        kind = r.choice("nct") if kind == "x" else kind
        if kind == "n":
            k = r.choice(["add", "add", "sub", "get", "length"])
            if k == "length":
                return (k, go("t", env, True))
            a = go("t" if k == "get" else "n", env, True)
            return (k, a, L(r.choice(["z0", "z1", "z5"]))) if k == "get" else (k, a, a if self.p(.15) else go("n", env, True))
        if kind == "c":
            if self.p(.4):
                return ("compare", go("n", env, True), go("n", env, True))
            c = r.choice(["a", "a", "b", "option", "truth"])
            return ("case", c, r.randrange(CHOICES[c]), go("x"))
        parts = [go("x")] + [r.choice([L(r.choice(LITERALS["n"]))] + [V(x) for x, k in env.items() if k == "fuel"]) for _ in range(r.randint(0, 2))]
        r.shuffle(parts)
        return ("tuple", parts)

    def analysis(self, env, subject, arm):
        r = self.r
        fuel = [x for x, k in env.items() if k == "fuel"]
        if self.big and fuel or self.p(.5):
            c, s = "order", ("compare", V(fuel[0]) if fuel else self.pick(env, "n"), L(r.choice(["z2", "z5", "z7"])) if self.big else self.pick(env, "n"))
        else:
            c, s = r.choice(["a", "a", "option", "truth", "order", "b"]), subject("c")
        numbers = r.sample(range(CHOICES[c]), r.randint(1, CHOICES[c]))
        arms = [(n, x, arm({**env, x: "x"})) for n in numbers for x in [self.new()]]
        return ("of", s, c, arms, arm(env) if len(numbers) < CHOICES[c] or self.p(.2) else None)

    def waiting(self, env, where):
        g = "d" if self.inside and self.p(.4) else self.r.choice([f for f in self.group if where == "step" or self.tests[f]])
        fuel = [V(x) for x, k in env.items() if k == "fuel"]
        less = ("sub", fuel[0], L(self.r.choice(["z5", "z7"]))) if where == "step" and fuel and not self.big and self.p(.5) else L("z0")
        return self.call(g, env, less, "none")

    def call(self, g, env, less, where):
        r, sorts = self.r, self.sort[g]
        names = [x for x, k in env.items() if k not in ("fuel", "next")]
        style, n = r.random(), len(sorts)
        if names and style < .3:
            args = [V(x) for x in r.sample(names, min(n, len(names)))]
            args += [self.pick(env, sorts[i]) for i in range(len(args), n)]
        elif names and style < .42:
            args = [V(r.choice(names))] * n                              # one variable for all
        else:
            args = [self.value(k, env, r.randint(0, 2), where) for k in sorts]
        args[self.fuel[g]] = less
        return ("call", g, args)

    def less(self, env, where):
        r = self.r
        ready = [V(x) for x, k in env.items() if k == "next"]
        if ready and self.p(.8):
            return ready[-1]
        fuel = next(V(x) for x, k in env.items() if k == "fuel")
        return fuel if where == "free" and self.p(.6) else ("sub", fuel, L("z1" if self.p(.9) else "z2"))

    def tail(self, me, env, depth, where, must):
        r = self.r
        if depth and self.p(.3):
            x = self.new()
            if self.p(.35):
                return ("let", x, self.less(env, "step"), self.tail(me, {**env, x: "next"}, depth - 1, where, must))
            k = r.choice("nct")
            return ("let", x, self.value(k, env, 1, where), self.tail(me, {**env, x: k}, depth - 1, where, must))
        if depth and self.p(.35):
            left = [must]

            def arm(e):
                m = left.pop() if left else self.p(.5)
                return self.tail(me, e, depth - 1, where, m)
            return self.analysis(env, lambda k: self.value(k, env, 1, where), arm)
        roll, others = r.random(), [g for g in self.group if g != me and (where == "step" or self.tests[g])]
        if must or roll < .5 or self.big and (roll < .8 or where == "free"):
            g = self.group[(self.group.index(me) + 1) % len(self.group)] if must or not others else r.choice(others)
            return self.call(g, env, self.less(env, where), where)
        if where == "step" and (self.big or roll < .75):
            return self.call(me, env, self.less(env, where), where)
        return self.base(env)

    def base(self, env):
        roll = self.r.random()
        if roll < .15:
            return ("get", self.pick(env, "t"), L("z7"))                  # none, paid
        if roll < .35:                                                   # a bare none: a number is no case
            return ("of", self.pick(env, "n"), "option", [(0, self.new(), L("z1"))], L("z2"))
        if self.helper and roll < .5:
            return ("call", "u", [self.value(k, env, 1) for k in self.sort["u"]])
        return self.value("x", env, 2)

    def body(self, me, env):
        r = self.r
        if not self.tests[me]:
            return self.tail(me, env, r.choice([0, 0, 1, 2]), "free", True)
        fuel = next(V(x) for x, k in env.items() if k == "fuel")
        if self.p(.2):                                                   # a let around the test
            x, k = self.new(), r.choice("nct")
            return ("let", x, self.value(k, env, 1), self.test(me, {**env, x: k}, fuel))
        return self.test(me, env, fuel)

    def test(self, me, env, fuel):
        r, s, x, y = self.r, ("compare", fuel, L("z0")), self.new(), self.new()
        step, base = self.tail(me, env, r.randint(0, 3), "step", True), self.base(env)
        form = r.randrange(4)
        if form == 0:
            return ("of", s, "order", [(1, x, base)], step)
        if form == 1:
            return ("of", s, "order", [(1, x, base), (2, y, step)], L("none"))
        if form == 2:
            return ("let", y, s, ("of", V(y), "order", [(2, x, step)], base))
        return ("of", s, "order", [(2, x, step)], base)

    def pattern(self, env, deep=0):
        r = self.r
        if deep and self.p(.6):
            x = self.new()
            env[x] = "x"
            return ["var", x]
        c = r.choice(["a", "a", "order", "b", "truth"] if deep < 2 else ["a"])
        return ["con", c, r.randrange(CHOICES[c]), [self.pattern(env, deep + 1)] if deep < 2 and self.p(.8) else []]

    def member(self, f, sorts, fuel, body, ruled):
        ps = ["p%d" % i for i in range(len(sorts))]
        kind = lambda i: "fuel" if i == fuel else sorts[i]
        if not ruled:
            return define(f, ps, body(dict(zip(ps, map(kind, range(len(ps)))))))
        rules, free = [], [i for i in range(len(ps)) if i != fuel]
        for last in [False] * self.r.randint(1, 2) + [True]:
            env, heads = {}, []
            split = set() if last or not free else {self.r.choice([i for i in free if sorts[i] == "c"] or free)}
            if last or not split:
                last = True
            for i in range(len(ps)):
                if i in split or not last and i in free and self.p(.2):
                    heads.append(self.pattern(env))
                else:
                    x = self.new()
                    env[x] = kind(i)
                    heads.append(["var", x])
            rules.append((heads, body(env)))
            if last:
                break
        return define(f, ps, rules=rules)

    def entry(self):
        r, env = self.r, {"p0": "n"}
        f = r.choice(self.group)
        call = self.call(f, env, V("p0"), "none")
        if self.p(.35):
            return call
        k, x = r.randrange(6), self.new()
        if k == 0:
            return ("tuple", [call, V("p0")])
        if k == 1:
            return ("add", V("p0"), call)
        if k == 2:
            return ("let", x, call, ("tuple", [V(x), L("z1")]))
        if k == 3:
            return ("of", call, r.choice(["a", "option", "order"]), [(0, x, V(x))], ("tuple", [V("p0")]))
        if k == 4 and self.helper:
            return ("call", "u", [call] + [self.pick(env, s) for s in self.sort["u"][1:]])
        return ("case", "a", 1, call)


def make(seed):
    s = Draw(seed)
    r, definitions = s.r, {}
    if not s.inside:
        definitions["d"] = define("d", ["p0"], s.entry())
    for f in s.group:
        definitions[f] = s.member(f, s.sort[f], s.fuel[f], lambda env: s.body(f, env), f != "d" and len(s.sort[f]) > 1 and s.p(.5))
    if s.helper:
        definitions["u"] = s.member("u", s.sort["u"], None, lambda env: s.value("x", env, 2, "helper"), s.p(.4))
    pool = dict(POOL)
    label = next((k for k, v in pool.items() if v == s.turns), "in")
    pool[label] = s.turns
    priced = [["d", "entry"]] + [[f, n] for f, x in definitions.items() for n, e in x["sites"].items() if e[0] not in ("let", "case_of")]
    any_site = lambda: r.choice(priced) + [r.randint(1, 3)]
    selection, schedule, grant = any_site(), "no-external-interruption", dict(W=10**7, C=10**6)
    if selection[1] == "entry":
        selection[2] = 1
    if s.p(.15):
        schedule = dict(selection=any_site(), after=r.choice(["before-quote", "hold", "commit"]), cause="timer")
    elif s.p(.2):
        short = r.choice("WC")
        grant[short] = int(2 ** r.uniform(0, 10 if short == "W" else 6)) - (short == "C")
    return dict(batch="T", start="S%d" % seed, pool=pool, builtin_pool=r.choice([[], ["none"], ["e", "pair"]]), admissions={"h": label}, offered=["h"], grant=grant,
                declarations=[["a", 2], ["b", 1]], program=dict(entry="d", definitions=definitions), selection=selection,
                context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P",
                             schedule=schedule, scope="serial-root"))


def calls(start):
    """Every written call: dict(caller, site, target, last, path, ruled, args). path: how the site is reached (root, let, arm, else, ...)."""
    out = []
    for f, d in start["program"]["definitions"].items():
        sites = d["sites"]

        def walk(n, last, path):
            s = sites[n]
            k = s[0]
            if k == "call":
                out.append(dict(caller=f, site=n, target=s[1], last=last, path=path, ruled="rules" in d, args=[sites[a] for a in s[2]]))
                parts = [(a, "argument") for a in s[2]]
            elif k == "let":
                parts = [(s[1], "initializer")]
                walk(s[2], last, path + ("let",))
            elif k == "case_of":
                parts = [(s[1], "subject")]
                for _, b in s[3]:
                    walk(b, last, path + ("arm",))
                if s[4]:
                    walk(s[4], last, path + ("else",))
            else:
                parts = [(a, "operand") for a in s[2]] if k == "prim" else [(a, "operand") for a in s[1:]] if k in ("get", "length") else \
                    [(a, "field") for a in s[1]] if k == "tuple" else [(s[3], "field")] if k == "case" else []
            for a, place in dict(parts).items():
                walk(a, False, (place,))
        for b in [d["root"]] if "root" in d else [x["body"] for x in d["rules"]]:
            walk(b, True, ())
    return out


def group(start, cs=None):
    """The largest set of definitions that reach each other by calls in last place."""
    go = {f: {c["target"] for c in cs or calls(start) if c["last"] and c["caller"] == f} for f in start["program"]["definitions"]}

    def reach(f):
        seen, work = set(), [f]
        while work:
            for g in go[work.pop()] - seen:
                seen.add(g); work.append(g)
        return seen
    far = {f: reach(f) for f in go}
    return max(({g for g in go if g in far[f] and f in far[g]} for f in go), key=len)


def features(start):
    cs, defs = calls(start), start["program"]["definitions"]
    g = group(start, cs)
    between = [c for c in cs if c["last"] and c["caller"] in g and c["target"] in g and c["caller"] != c["target"]]
    wait = [c for c in cs if not c["last"] and c["target"] in g]
    kind = lambda c, x: (("parameter" if x[1].count(".") == 1 and x[1].split(".")[1] in defs[c["caller"]]["parameters"] else "let" if x[1].count(".") == 1 else
                          "head" if x[1].split(".")[1][0] == "r" else "arm") if x[0] == "local" else x[1] if x[0] == "prim" else x[0])
    n = lambda f: sum(map(bool, map(f, between)))

    def swap(c):
        at = [defs[c["caller"]]["parameters"].index(a[1].split(".")[1]) if a[0] == "local" and kind(c, a) == "parameter" else None for a in c["args"]]
        if c["ruled"]:                                                   # a head's variables count in the order of the head
            at = [int(a[1].split(".")[2][1:]) if a[0] == "local" and kind(c, a) == "head" else None for a in c["args"]]
        at = [x for x in at if x is not None]
        return any(x > y for x, y in zip(at, at[1:]))
    ordered = lambda p, *w: all(any(x == y for y in it) for it in [iter(p)] for x in w)
    out = dict(group=len(g), arities=len({len(defs[f]["parameters"]) for f in g}), between=len(between), root=n(lambda c: not c["path"]), in_arm=n(lambda c: "arm" in c["path"]),
               in_else=n(lambda c: "else" in c["path"]), in_let=n(lambda c: "let" in c["path"]), let_in_let=n(lambda c: ordered(c["path"], "let", "let")),
               let_arm_let=n(lambda c: ordered(c["path"], "let", "arm", "let")), in_rules=n(lambda c: c["ruled"]), ruled_members=sum("rules" in defs[f] for f in g),
               plain_members=sum("root" in defs[f] for f in g), swap=n(swap), repeat=n(lambda c: len({x[1] for x in c["args"] if x[0] == "local"}) < sum(x[0] == "local" for x in c["args"])))
    for k in ("let", "arm", "head", "tuple", "case", "add", "sub", "compare", "call"):
        out["gives_" + k] = n(lambda c: any(kind(c, x) == k for x in c["args"]))
    out["gives_waiting_member"] = n(lambda c: any(x[0] == "call" and x[1] in g for x in c["args"]))
    out["self_last"] = sum(c["last"] and c["caller"] == c["target"] for c in cs)
    out["waiting"] = len(wait)
    out["waiting_from_group"] = sum(c["caller"] in g for c in wait)
    for k in ("operand", "argument", "initializer", "subject", "field"):
        out["waiting_" + k] = sum(k in c["path"][:1] for c in wait)
    entry = start["program"]["entry"]
    out.update(entry_in_group=int(entry in g), entry_last=sum(c["target"] == entry and c["last"] for c in cs), entry_waiting=sum(c["target"] == entry and not c["last"] for c in cs),
               one_way=sum(c["last"] and c["caller"] in g and c["target"] not in g for c in cs), helper=int("u" in defs), long=int(start["pool"][start["admissions"]["h"]] >= 70),
               short_grant=int(start["grant"] != dict(W=10**7, C=10**6)), stop=int(start["context"]["schedule"] != "no-external-interruption"))
    return out


if __name__ == "__main__":
    d = make(int(sys.argv[1]))
    print(json.dumps(features(d) if sys.argv[2:] else d))

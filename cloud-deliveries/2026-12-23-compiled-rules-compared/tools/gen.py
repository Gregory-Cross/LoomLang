"""Programs of edition 3 that lean on rules.  python3 gen.py SEED   prints one start.

The draw is typed, so that calls mostly pass values that some head really fits, and it leaves the types on purpose now and then. A head is made from
a value: tags are taken off outside to inside and at some depth a variable stands for the rest. So heads overlap, and near misses (one tag changed)
stand before the ones that fit. Each function has one argument, the fuel, from which a self-call takes at least one constructor; so most runs end.
`theme` moves the weights towards one worry of WORRIES.md; themes() names them."""
import json, random, sys

E = ("t", ())
FAMILIES = [["x", "X", "x_", "_x", "x0", "x00", "x1", "x-1", "x 1", "0x", "xx"], ["b0", "b1", "b00", "r0", "r1", "b", "r", "B0", "b_0"],
            ["int", "goto", "NULL", "root", "body", "stop", "frame", "f", "r", "run", "b", "main"], ["\u00e9", "e\u0301", "e", "\uff45", "\u0435", "\u00e8"],
            ["%s", "%d", "??/", "??=", "/*", "*/", "//", "'", "$", "#", "\u2028", "%n"], ["n0", "n1", "n2", "n01", "n10", "N0", "n 0", "n0 ", " n0"],
            ["rules", "rules_", "rule", "cell", "match", "else", "none", "null", "0", "1", "00"]]
WIDE = [2**31 - 1, 2**31, 2**32 - 1, 2**32, 2**32 + 1, 2**63 - 1, 2**63, 2**64 - 2, 2**64 - 1]
THEMES = ("plain", "plain", "deep", "many", "again", "wait", "shared", "names", "big", "wide", "zero", "operands", "subjects", "pair", "miss", "none", "arity", "middle", "again", "none", "deep", "many", "miss", "wait")


# Drawn afterwards, because the first 3,600 programs had too little of them; only by name, so that a seed keeps its program:
EDGE = [2**53, 2**53 + 1, 2**63 - 1, 2**63, 2**63 + 1, 2**32 + 1, 1, 2**64 - 2, 2**64 - 3]  # "edge": wide case numbers close together. "thin": little grant


def themes():
    return (*dict.fromkeys(THEMES), "edge", "thin")


class Gen:
    def __init__(self, seed, theme=None):
        self.r = random.Random(f"compiled-rules {seed} {theme or ''}")
        self.theme = theme or THEMES[seed % len(THEMES)]
        self.seed, self.pool, self.labels = seed, {}, {}
        self.defs, self.sigs = {}, []

    def p(self, x):
        return self.r.random() < x

    # names
    def names(self, n, avoid=()):
        r, out = self.r, []
        family = r.choice(FAMILIES) if self.theme == "names" or self.p(.25) else None
        while len(out) < n:
            x = r.choice(family) if family and self.p(.8) else r.choice("xyzuvwabcs") + r.choice(["", "", str(r.randrange(12))])
            if x not in out and x not in avoid and x != "entry":
                out.append(x)
            elif family and self.p(.3):
                x = r.choice("pqkm") + str(len(out)) + str(r.randrange(99))
                if x not in out and x not in avoid:
                    out.append(x)
        return out

    # types: "N", "E", "T", ("c", name), "O"
    def setup(self):
        r = self.r
        k = r.randrange(2, 5)
        self.fuel = None
        self.choices = {}
        names = self.names(k, ("option", "order", "truth"))
        for i, n in enumerate(names):
            count = r.randrange(2, 5) if i == 0 else r.choice([1, 2, 2, 3, 3, 4, 6])
            if self.theme == "edge" and i:
                count = 2**65
            if self.theme == "wide" and i:
                count = r.choice([2**32 + 5, 2**63 + 1, 2**64, 2**64 + 7, 2**70])
            self.choices[n] = [count, {}]
        self.fuel = names[0]
        self.kinds = ["N", "N", "E", "T", "O"] + [("c", n) for n in names]
        for i, n in enumerate(names):
            count, pay = self.choices[n]
            for j in self.numbers(n):
                pay[j] = r.choice([t for t in self.kinds if t == ("c", self.fuel) or type(t) is str or names.index(t[1]) > i or self.p(.4)])
            if i == 0:
                pay[0] = r.choice(["E", "E", "N", "T"])
                for j in range(1, count):
                    pay[j] = ("c", n)
        self.declared = [[n, self.choices[n][0]] for n in names]
        r.shuffle(self.declared)
        if self.theme == "edge":  # calls get mostly these
            self.kinds = [("c", n) for n in names[1:]] * 3 + ["N", "E", "T"]

    def numbers(self, n):
        count = self.choices[n][0]
        if count == 2**65:
            return EDGE
        return list(range(min(count, 6))) + [w for w in WIDE if 6 <= w < count]

    def natural(self):
        r = self.r
        if self.theme == "big" or self.p(.08):
            return r.choice([2**64 - 1, 2**64, 2**64 + 1, 2**65 - 1, 2**127, 2**128 - 1, 2**128, r.getrandbits(200), 10**19, 10**18, 10**27 - 1, r.getrandbits(90)])
        return r.choice([0, 0, 1, 1, 2, 3, 5, 7, 8, 63, 64, 255, 256, 2**31, 2**32, 2**63])

    def value(self, t, d=0):
        r = self.r
        if self.p(.04):
            t = r.choice(self.kinds)
        if t == "N":
            return ("n", self.natural())
        if t == "E":
            return E
        if t == "T":
            return ("t", tuple(self.value(r.choice(self.kinds) if d < 3 else "N", d + 1) for _ in range(r.choice([0, 1, 1, 2, 2, 3]))))
        if t == "O":
            return ("c", "option", 0, E) if self.p(.5 if self.theme != "none" else .8) or d > 4 else ("c", "option", 1, self.value(r.choice(self.kinds), d + 1))
        n = t[1]
        pay = self.choices[n][1]
        if n == self.fuel:
            v = ("c", n, 0, self.value(pay[0], d + 3))
            long = self.theme in ("again", "wait") and d < 1 and self.p(.3)
            for _ in range(r.randrange(12, 45) if long else r.choice([0, 1, 2, 3, 3, 4, 5, 7] if d < 1 else [0, 1, 2])):
                v = ("c", n, r.randrange(1, self.choices[n][0]), v)
            return v
        j = r.choice(list(pay))
        return ("c", n, j, self.value(pay[j] if d < 5 else "E", d + 1))

    def count(self, n):
        return {"option": 2, "order": 3, "truth": 2}.get(n) or self.choices[n][0]

    def label(self, v):
        if v in self.labels:
            return self.labels[v]
        entry = v[1] if v[0] == "n" else ["tuple", [self.label(x) for x in v[1]]] if v[0] == "t" else ["case", v[1], self.count(v[1]), v[2], self.label(v[3])]
        name = {E: "e", ("c", "option", 0, E): "none"}.get(v, "v%d" % len(self.pool))
        if (self.theme == "names" or self.p(.1)) and v[0] == "n":
            x = self.names(1)[0]
            name = x if x not in self.pool else name
        while name in self.pool:
            name += "'"
        self.pool[name], self.labels[v] = entry, name
        return name

    # heads
    def pattern(self, v, vars_, deep, fuel=False):
        """A pattern that fits v; `vars_` collects (depth, type of the rest)."""
        tags = []
        while v[0] == "c" and (len(tags) < fuel or self.p(deep)):
            tags.append([v[1], v[2]])
            v = v[3]
        if tags and (v == E and self.p(.6) or self.p(.4 if self.theme == "miss" else .04)):
            end = None  # asks for the empty tuple, also where the value has another payload
        else:
            end = v
            vars_.append(None)
        return tags, end

    def spoil(self, tags):
        r = self.r
        if not tags or self.p(.2):
            n = r.choice([*self.choices, "option", "order"])
            tags = tags + [[n, r.choice(self.numbers(n)) if n in self.choices else 0]]
            return tags
        i = len(tags) - 1 if self.p(.5) else r.randrange(len(tags))
        n, j = tags[i]
        mine = lambda n: self.numbers(n) if n in self.choices else list(range(self.count(n)))
        if self.p(.5) and len(mine(n)) > 1:
            j = r.choice([x for x in mine(n) if x != j])
        else:
            n2 = r.choice([x for x in [*self.choices, "option", "order", "truth"] if x != n])
            n, j = n2, (j if j < self.count(n2) else r.choice(mine(n2)))
        return tags[:i] + [[n, j]] + tags[i + 1:]

    def kind_of(self, v):
        return "N" if v[0] == "n" else "E" if v == E else "T" if v[0] == "t" else "O" if v[1] == "option" else ("c", v[1]) if v[1] in self.choices else "O"

    # expressions: every call returns a site name of the definition under work
    def site(self, item):
        name = next(self.fresh)
        self.sites[name] = item
        return name

    def expr(self, t, env, d, tail=None, operand=False):
        """env: [(written name, type)]. tail: a function that writes the self-call, only in tail position."""
        r = self.r
        if self.p(.05):
            t = r.choice(self.kinds)
        if tail and (d <= 0 or self.p(.55 if self.theme != "again" else .75)):
            return tail(env)
        if self.p(.16 if d > 0 else 0):
            t1 = r.choice(self.kinds)
            a = self.expr(t1, env, d - 2)
            name = next(self.fresh)
            self.sites[name] = None
            b = self.expr(t, env + [(f"{self.now}.{name}", t1)] * 2, d - 1, tail, operand)
            self.sites[name] = ["let", a, b]
            return name
        if not operand and self.p(.2 if d > 0 else 0):
            return self.analysis(t, env, d, tail)
        if tail:
            return tail(env)
        near = [n for n, u in env if u == t]
        if near and self.p(.62 if d > 0 else .85):
            return self.site(["local", r.choice(near)])
        if d <= 0 or self.p(.12):
            return self.site(["local", r.choice(env)[0]] if env and self.p(.25) else ["literal", self.label(self.value(t))])
        low = [s for s in self.sigs if s["ret"] == t or self.p(.15)]
        if low and self.p(.3):
            return self.call(r.choice(low), env, d)
        if t == "N":
            op = r.choice(["add", "add", "sub", "sub", "length", "get"])
            a = self.expr("T" if op in ("length", "get") else "N", env, d - 1, operand=self.p(.99))
            if op == "length":
                return self.site(["length", a])
            if op != "get" and self.p(.12):
                return self.site(["prim", op, [a, a]])
            b = self.expr("N", env, d - 1, operand=self.p(.99))
            return self.site(["get", a, b] if op == "get" else ["prim", op, [a, b]])
        if t in ("E", "T"):
            return self.site(["tuple", [self.expr(r.choice(self.kinds), env, d - 1) for _ in range(0 if t == "E" else r.choice([0, 1, 2, 2, 3]))]])
        if t == "O":
            return self.site(["case", "option", 1, self.expr(r.choice(self.kinds), env, d - 1)]) if self.p(.7) else self.site(["case", "option", 0, self.expr("E", env, d - 1)])
        n = t[1]
        j = r.choice(list(self.choices[n][1]))
        return self.site(["case", n, j, self.expr(self.choices[n][1][j], env, d - 1)])

    def analysis(self, t, env, d, tail):
        r = self.r
        n = r.choice([*self.choices, "option", "order"])
        if n == "order":
            a, b = self.expr("N", env, d - 1, operand=True), self.expr("N", env, d - 1, operand=True)
            s, pays = self.site(["prim", "compare", [a, b]]), {0: "E", 1: "E", 2: "E"}
        elif n == "option":
            s, pays = self.expr("O", env, d - 1), {0: "E", 1: r.choice(self.kinds)}
        else:
            s, pays = self.expr(("c", n), env, d - 1), self.choices[n][1]
        js = list(pays)
        r.shuffle(js)
        total = len(js) == self.count(n) and self.p(.5)
        js = js if total else js[:r.randrange(0, len(js) + 1)]
        name = next(self.fresh)
        self.sites[name] = None
        arms = [[j, self.expr(t, env + [(f"{self.now}.{name}.b{k}", pays[j])] * 2, d - 1, tail if self.p(.7) else None)] for k, j in enumerate(js)]
        self.sites[name] = ["case_of", s, n, arms, None if total else self.expr(t, env, d - 1, tail if self.p(.5) else None)]
        return name

    def call(self, sig, env, d, fuel=None):
        """fuel: the name of a variable that holds what is left of it."""
        args, same = [], None
        for k, t in enumerate(sig["types"]):
            if k == sig["at"] and fuel:
                args.append(self.site(["local", fuel]))
            elif k and self.theme == "shared" and self.p(.6) and env:
                same = same or self.r.choice(env)[0]
                args.append(self.site(["local", same]))
            elif self.p(.6 if self.theme == "none" else .03):
                args.append(self.bare(env))
            else:
                args.append(self.expr(t, env, d - 1))
        return self.site(["call", sig["name"], args])

    def bare(self, env):
        """A none that no event paid for: an analysis whose subject is of another choice."""
        n = self.r.choice(list(self.choices))
        s = self.site(["local", self.r.choice(env)[0]] if env and self.p(.5) else ["literal", self.label(self.value(self.r.choice(["N", "T", "O"])))])
        return self.site(["case_of", s, n, [], self.site(["literal", self.label(E)])])

    def define(self, name, last):
        r = self.r
        self.now, self.sites = name, {}
        n = 0 if self.theme == "zero" and last == 0 else r.choice([1, 2, 2, 3, 3, 4]) if self.theme != "arity" else r.randrange(4, 9)
        formals = self.names(n)
        self.fresh = self.occurrences(formals)
        types = [r.choice(self.kinds) if self.theme != "none" or self.p(.3) else "O" for _ in range(n)]
        at = r.randrange(n) if n else None
        if n:
            types[at] = ("c", self.fuel)
        sig = dict(name=name, types=types, at=at, ret=r.choice(self.kinds))
        if n and self.p(.12):  # one body
            body = self.expr(sig["ret"], [(f"{name}.{x}", t) for x, t in zip(formals, types)], 3)
            self.defs[name] = dict(parameters=formals, root=body, sites=self.sites)
            self.sigs.append(sig)
            return
        deep = .85 if self.theme == "deep" else .5
        count = r.choice([1, 2, 3, 3, 4, 5, 6]) if self.theme != "many" else r.choice([8, 12, 20, 33, 40])
        if n and self.theme == "again":
            count = max(count, 3)
        heads = []
        for _ in range(count):
            head = []
            for k, t in enumerate(types):
                v, got = self.value(t), []
                tags, end = self.pattern(v, got, deep if k != at else dict(deep=.8, again=.6).get(self.theme, .45), 1 if k == at and self.p(.7) else 0)
                if self.p(dict(miss=.4, many=.6, deep=.35, wide=.35).get(self.theme, .18)):
                    tags, end = self.spoil(tags), ("n", 0) if self.p(.7) else None
                if self.p(.25) and self.theme != "deep" and k != at:
                    tags, end = [], v
                head.append((tags, end))
            heads.append(head)
        place = r.randrange(count) if self.theme == "middle" else count - 1 if self.p(.93) else r.randrange(count)
        heads[place] = [([], self.value(t)) for t in types]
        if place == count - 1 and n and self.p(.5):  # the last but one takes fuel only, so that loops go on when nothing else fits
            v = ("c", self.fuel, r.randrange(1, self.choices[self.fuel][0]), ("c", self.fuel, 0, E))
            heads.insert(place, [([[self.fuel, v[2]]], v[3]) if k == at else ([], self.value(t)) for k, t in enumerate(types)])
        rules, words = [], self.names(max(n, 1) + 2)
        for i, head in enumerate(heads):
            vs = r.sample(words, n)
            env = [(f"{name}.r{i}.{x}", types[k] if not tags else self.kind_of(end)) for k, ((tags, end), x) in enumerate(zip(head, vs)) if end is not None]
            left = f"{name}.r{i}.{vs[at]}" if n and head[at][0] and head[at][1] is not None else None
            tail = None
            if left and self.p(.85 if self.theme != "again" else 1):
                tail = lambda env, left=left: self.call(sig, env, 2, left)
            if left and (self.theme == "wait" or self.p(.2)):
                body = self.waits(sig, env, left, tail)
            else:
                body = self.expr(sig["ret"], env or [], 3 if self.theme != "many" else 1, tail)
            rules.append(dict(patterns=[self.written(tags, None if end is None else x) for (tags, end), x in zip(head, vs)], body=body))
        self.defs[name] = dict(parameters=formals, rules=rules, sites=self.kept([x["body"] for x in rules]))
        if n:
            self.sigs.append(sig)

    def waits(self, sig, env, left, tail):
        """A body in which a self-call isn't last: as an operand, a field, a payload, a subject, a let's value or an argument of the next turn."""
        r = self.r
        inner = self.call(sig, env, 2, left)
        way = r.choice(["operand", "field", "payload", "subject", "let", "argument", "both"])
        if way == "operand":
            other = self.expr("N", env, 1, operand=True)
            out = self.site(["prim", r.choice(["add", "sub", "compare"]), r.sample([inner, other], 2)])
        elif way == "field":
            out = self.site(["tuple", r.sample([inner, self.expr(r.choice(self.kinds), env, 1)], 2)])
        elif way == "payload":
            out = self.site(["case", "option", 1, inner])
        elif way == "subject":
            name = next(self.fresh); self.sites[name] = None
            out = name
            b = self.expr(sig["ret"], env + [(f"{self.now}.{name}.b0", r.choice(self.kinds))] * 2, 1)
            self.sites[name] = ["case_of", inner, "option", [[1, b]], self.expr(sig["ret"], env, 1, tail)]
        elif way == "let":
            name = next(self.fresh); self.sites[name] = None
            b = self.expr(sig["ret"], env + [(f"{self.now}.{name}", sig["ret"])] * 2, 2, tail)
            self.sites[name], out = ["let", inner, b], name
        elif way == "both":
            out = self.site(["tuple", [inner, self.call(sig, env, 1, left)]])
        else:
            args = [inner if k == (sig["at"] + 1) % len(sig["types"]) and len(sig["types"]) > 1 else self.site(["local", left]) if k == sig["at"] else self.expr(t, env, 1)
                    for k, t in enumerate(sig["types"])]
            out = self.site(["call", sig["name"], args]) if inner in args else inner
        return out

    def kept(self, roots):
        """Only the sites that a body reaches; the draw drops some arguments."""
        found, waiting = set(), list(roots)
        while waiting:
            x = waiting.pop()
            if x not in found:
                found.add(x)
                item = self.sites[x]
                waiting += {"local": lambda: [], "literal": lambda: [], "let": lambda: item[1:], "call": lambda: item[2], "tuple": lambda: item[1], "length": lambda: item[1:],
                            "get": lambda: item[1:], "case": lambda: item[3:], "prim": lambda: item[2],
                            "case_of": lambda: [item[1], *(b for _, b in item[3]), *([item[4]] if item[4] is not None else [])]}[item[0]]()
        return {k: v for k, v in self.sites.items() if k in found}

    def written(self, tags, x):
        p = [] if x is None else [["var", x]]
        for n, j in reversed(tags):
            p = [["con", n, j, p]]
        return p[0] if p else ["var", x]

    def occurrences(self, formals):
        odd = self.theme == "names" or self.p(.15)
        pot = [x for f in self.r.sample(FAMILIES, 3) for x in f if x not in formals] if odd else []
        self.r.shuffle(pot)
        for x in dict.fromkeys(pot[:12]):
            yield x
        k = 0
        while True:
            if f"n{k}" not in formals and f"n{k}" not in pot[:12]:
                yield f"n{k}"
            k += 1

    def start(self):
        r = self.r
        self.setup()
        names = self.names(r.choice([2, 3, 3, 4]) + (self.theme == "zero")) if self.theme == "names" or self.p(.2) else ["d", "f", "g", "h", "k"][:r.choice([2, 3, 3, 4]) + (self.theme == "zero")]
        for i, name in enumerate(names[1:]):
            self.define(name, i)
        if self.theme == "pair":
            self.mutual()
        self.now, self.sites = names[0], {}
        formal = self.names(1)
        self.fresh = self.occurrences(formal)
        t = r.choice(self.kinds)
        env = [(f"{names[0]}.{formal[0]}", t)]
        body = self.expr(r.choice(self.kinds), env, 2)
        # the entry calls every function at least once, by way of lets
        for sig in self.sigs[::-1]:
            if self.p(.9):
                name = next(self.fresh); self.sites[name] = None
                self.sites[name] = ["let", self.call(sig, env, r.choice([1, 1, 2, 3])), body]
                body = name
        self.defs[names[0]] = dict(parameters=formal, root=body, sites=self.sites)
        order = list(self.defs)
        r.shuffle(order)
        offered = self.label(self.value(t))
        e, none = self.label(E), self.label(("c", "option", 0, E))
        d, f = names[0], self.defs[names[0]]
        where = r.choice(list(self.defs))
        occ = r.choice(list(self.defs[where]["sites"]))
        if where == d and self.p(.1):
            occ = "entry"
        if self.defs[where]["sites"].get(occ, ["x"])[0] in ("let", "case_of"):
            where, occ = d, "entry"
        declared = self.declared if self.p(.7) else dict(self.declared)
        return dict(batch="CR", start=f"{self.theme}-{self.seed}", context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"),
                    export="b", program="P0", schedule="no-external-interruption", scope="serial-root"), pool=self.pool, admissions=dict(h=offered), offered=["h"],
                    grant=dict(W=r.randrange(4, 60), C=3000) if self.theme == "thin" else dict(W=3000, C=3000) if self.p(.9) else dict(W=r.randrange(0, 80), C=r.randrange(0, 30)), declarations=declared,
                    program=dict(entry=d, definitions={n: self.defs[n] for n in order}), selection=[where, occ, r.choice([1, 1, 1, 2, 3])], builtin_pool=r.choice([[e, none], [none, e], [e], [], [none, none]]))

    def mutual(self):
        """Two functions by rules that call each other in last position; that is no jump."""
        r, a, b = self.r, "even", "odd"
        fuel = self.fuel
        for me, you in ((a, b), (b, a)):
            j = r.randrange(1, self.choices[fuel][0])
            rules = [dict(patterns=[["con", fuel, j, [["var", "m"]]], ["var", "k"]], body="n0"),
                     dict(patterns=[["con", fuel, 0, [["var", "k"]]], ["var", "m"]], body="n5"), dict(patterns=[["var", "m"], ["var", "k"]], body="n6")]
            sites = dict(n0=["call", r.choice([you, you, me]), ["n1", "n2"]], n1=["local", f"{me}.r0.m"], n2=["tuple", ["n3", "n4"]], n3=["local", f"{me}.r0.k"],
                         n4=["literal", self.label(("n", r.randrange(5)))], n5=["local", f"{me}.r1.m"], n6=["local", f"{me}.r2.{r.choice('mk')}"])
            self.defs[me] = dict(parameters=["m", "k"], rules=rules, sites=sites)
        self.sigs.append(dict(name=r.choice([a, b]), types=[("c", fuel), "T"], at=0, ret="T"))


def start(seed, theme=None):
    return Gen(seed, theme).start()


if __name__ == "__main__":
    print(json.dumps(start(int(sys.argv[1]), *sys.argv[2:]), ensure_ascii=False, indent=1))

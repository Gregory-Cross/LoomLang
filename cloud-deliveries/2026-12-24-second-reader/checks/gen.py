"""gen.py: my own start documents in which a call may meet no rule. make(k) is always the same one. Written from the pages, without looking at draw.py's body.
Kinds, k % 4: 0 pure values, 1 numbers before the call (all twelve operations), 2 chains and loops in last place, 3 deep nesting. Unlike a test that aims at one place,
the expressions are drawn without regard for the kinds of their values, so wrong kinds and bare nones reach the heads too."""
import random
DECL = [["a", 2], ["b", 1], ["c", 3]]
ALL = {"a": 2, "b": 1, "c": 3, "option": 2, "truth": 2}
OPS = ["add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor"]
POOL = dict(z=0, one=1, s=7, w=2**40 + 9, e=["tuple", []], none=["case", "option", 2, 0, "e"], a0=["case", "a", 2, 0, "s"], a1=["case", "a", 2, 1, "a0"], b0=["case", "b", 1, 0, "e"],
            c2=["case", "c", 3, 2, "b0"], t=["tuple", ["s", "a1", "s"]])


class Drawer:
    def __init__(self, seed, kind):
        self.r, self.kind, self.n, self.defs, self.arity = random.Random(seed), kind, 0, {}, {}

    def put(self, d, item):
        self.n += 1; name = f"s{self.n}"; self.defs[d]["sites"][name] = item; return name

    def leaf(self, d, scope):
        return self.put(d, ["local", self.r.choice(scope)] if scope and self.r.random() < .75 else ["literal", self.r.choice(list(POOL))])

    def expr(self, d, scope, depth, operand=False, tail=False):
        r = self.r
        if depth <= 0: return self.leaf(d, scope)
        go = lambda sc=scope, op=False, t=False: self.expr(d, sc, depth - 1 - (r.random() < .3), op, t)
        kinds = ["leaf", "tuple", "case", "case", "call", "call", "let", "get", "length"] + ["prim"] * (4 if self.kind == 1 else 1) + ([] if operand else ["of"] * 2)
        if tail and self.kind == 2: kinds += ["call"] * 6
        k = r.choice(kinds)
        if k == "leaf": return self.leaf(d, scope)
        if k == "tuple": return self.put(d, ["tuple", [go() for _ in range(r.randint(0, 3))]])
        if k == "case": c = r.choice(list(ALL)); return self.put(d, ["case", c, r.randrange(ALL[c]), go()])
        if k == "call":
            names = list(self.arity); at = names.index(d)
            f = r.choice([d] + names[at + 1:]) if tail and d != "d" else r.choice(names[at + 1:]) if at + 1 < len(names) else None
            return self.leaf(d, scope) if f is None else self.put(d, ["call", f, [go() if r.random() < .5 else self.put(d, ["case", "a", r.randrange(2), go()]) for _ in range(self.arity[f])]])
        if k == "let":
            a = go(); name = self.put(d, None); self.defs[d]["sites"][name] = ["let", a, go([*scope, f"{d}.{name}"] * 1 + [f"{d}.{name}"], operand, tail)]; return name
        if k == "get": return self.put(d, ["get", go(op=True), go(op=True)])
        if k == "length": return self.put(d, ["length", go(op=True)])
        if k == "prim":
            op = r.choice(OPS); x = go(op=True)
            y = self.put(d, ["literal", r.choice(["z", "one", "s"])]) if op in ("shl", "shr") else x if r.random() < .15 else go(op=True)
            return self.put(d, ["prim", op, [x, y]])
        c = r.choice(list(ALL)); subject = go(); name = self.put(d, None); nums = [j for j in range(ALL[c]) if r.random() < .6]
        r.shuffle(nums)
        arms = [[j, go([*scope, f"{d}.{name}.b{i}"], False, tail)] for i, j in enumerate(nums)]
        self.defs[d]["sites"][name] = ["case_of", subject, c, arms, go(t=tail)]
        return name

    def pattern(self, depth, var):
        if depth == 0: return ["var", var]
        c = self.r.choice(["a", "a", "a", "b", "c", "option"])
        return ["con", c, self.r.randrange(ALL[c]), [] if depth == 1 and self.r.random() < .3 else [self.pattern(depth - 1, var)]]


def under(sites, top):
    """All sites at and below this one."""
    found, todo = set(), [top]
    while todo:
        x = todo.pop()
        if isinstance(x, list): todo += x
        elif isinstance(x, str) and x in sites and x not in found: found.add(x); item = sites[x]; todo += item[1:] if item[0] not in ("local", "literal") else []
    return found


def bound(p):
    while p and p[0] == "con": p = p[3][0] if p[3] else None
    return p and p[1]


def make(k, cover=False):
    w = Drawer(f"second-reader/{k}", k % 4); r = w.r
    w.arity = {"d": 1, **{f: r.choice([1, 1, 2, 2, 3, 5]) for f in "fgh"[:r.randint(1, 3)]}}
    for d, n in w.arity.items():
        w.defs[d] = dict(parameters=[f"p{j}" for j in range(n)], sites={}); depth = 4 if k % 4 == 3 else 3
        if d != "d" and (d == "f" or r.random() < .75):
            rules = []
            for i in range(r.randint(1, 4)):
                heads = [w.pattern(r.choice([0, 1, 1, 2]), f"v{j}") for j in range(n)]
                if all(p[0] == "var" for p in heads): heads[r.randrange(n)] = w.pattern(1, "v9")
                names = [bound(p) for p in heads if bound(p)]
                rules.append((heads, [f"{d}.r{i}.{x}" for x in names]))
            if cover or d != [*w.arity][-1] and r.random() < .6: rules.append(([["var", f"v{j}"] for j in range(n)], [f"{d}.r{len(rules)}.v{j}" for j in range(n)]))
            w.defs[d]["rules"] = [dict(patterns=h, body=w.expr(d, sc, depth - 1, tail=True)) for h, sc in rules]
        else: w.defs[d]["root"] = w.expr(d, [f"{d}.p{j}" for j in range(n)], depth, tail=True)
        if d == "d":    # the entry surely calls f, somewhere inside
            c = w.put("d", ["call", "f", [w.expr("d", ["d.p0"], 2) for _ in range(w.arity["f"])]])
            shape = r.randrange(4)
            if not shape: w.defs["d"]["sites"] = {s: x for s, x in w.defs["d"]["sites"].items() if s in under(w.defs["d"]["sites"], c)}
            w.defs[d]["root"] = [lambda: c, lambda: w.put("d", ["tuple", [w.leaf("d", ["d.p0"]), c, w.defs[d]["root"]]]), lambda: w.put("d", ["case_of", c, "a", [], w.defs[d]["root"]]), lambda: w.put("d", ["let", c, w.defs[d]["root"]])][shape]()
    profile = "a4-pair" if k % 4 == 1 or r.random() < .5 or any(x[0] == "prim" and x[1] not in ("add", "sub", "compare") for v in w.defs.values() for x in v["sites"].values()) else "a3b-pair"
    sites = [(d, s) for d, v in w.defs.items() for s, x in v["sites"].items() if x[0] not in ("let", "case_of")]
    return dict(batch="SR", start=f"p{k}", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile), export="b", program="P",
                schedule="no-external-interruption", scope="serial-root"), pool=POOL, admissions=dict(g=r.choice(["s", "a0", "a1", "t", "c2", "z", "none"])), offered=["g"], builtin_pool=["e", "none"],
                grant=dict(W=4000, C=4000), declarations=DECL, selection=[*r.choice(sites), 1], program=dict(entry="d", definitions=w.defs))

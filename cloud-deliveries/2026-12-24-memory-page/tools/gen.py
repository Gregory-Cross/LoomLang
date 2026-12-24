"""My own drawn starts for the live limit. Start i depends on i alone.

Programs of typed-loosely expressions over all operations of a4-pair, with helpers of
eight shapes: plain, last-place call of another definition, jumps by rules and by a
branch, two definitions that call each other in last place, a recursion that waits,
rules that may not fit. Grants and stops are chosen from a first run without L.
"""
import random

OPS = ["add", "sub", "mul", "divmod", "shl", "shr", "and", "or", "xor", "compare"]

class Doc:
    def __init__(self, r):
        self.r, self.pool, self.seen, self.defs = r, {}, {}, {}
        self.helpers = []                       # (name, arity)
    def value(self, v):
        """int, ("t", ...), ("c", name, count, j, v)"""
        e = v if isinstance(v, int) else ["tuple", [self.value(x) for x in v[1:]]] if v[0] == "t" \
            else ["case", v[1], v[2], v[3], self.value(v[4])]
        k = repr(e)
        if k not in self.seen:
            self.seen[k] = "p%d" % len(self.pool); self.pool[self.seen[k]] = e
        return self.seen[k]

class Def:
    def __init__(self, doc, name): self.d, self.n, self.sites = doc, name, {}
    def put(self, node, name=None):
        s = name or "s%d" % len(self.sites)
        if s in self.sites: s = "t%d" % len(self.sites)
        self.sites[s] = node; return s
    def fresh(self):
        s = "s%d" % len(self.sites); self.sites[s] = None; return s
    def lit(self, v): return self.put(["literal", self.d.value(v)])
    def expr(self, env, depth, ana=True, calls=True):
        """env: list of binder paths. Returns a site. ana: may the value come from an analysis?"""
        r = self.d.r
        if depth <= 0 or r.random() < .12:
            if env and r.random() < .72: return self.put(["local", r.choice(env)])
            return self.lit(r.choice([0, 1, 2, 3, 5, r.randrange(300), r.randrange(300)]))
        k = r.choices(["tuple", "case", "let", "of", "get", "length", "prim", "call"],
                      [5, 2, 5, 3 if ana else 0, 3, 1, 9, 4 if calls and self.d.helpers else 0])[0]
        sub = lambda ana=True: self.expr(env, depth - 1, ana, calls)
        if k == "tuple": return self.put(["tuple", [sub() for _ in range(r.choice([0, 1, 2, 2, 2, 3]))]])
        if k == "case": return self.put(["case", *r.choice([("option", 0), ("option", 1), ("option", 1), ("truth", 1)]), sub()])
        if k == "length": return self.put(["length", sub(False)])
        if k == "get":
            u = r.random()
            t = sub(False) if u < .3 else self.put(["prim", "divmod", [sub(False), sub(False)]]) if u < .6 else self.put(["tuple", [sub(), sub()]])
            return self.put(["get", t, self.lit(r.choice([0, 0, 1, 1, 2]))])
        if k == "prim":
            op = r.choice(OPS); a = sub(False)
            if r.random() < .12: return self.put(["prim", op, [a, a]])
            b = sub(False)
            if op == "divmod" and r.random() < .4: b = self.lit(0)
            if op in ("shl", "shr") and r.random() < .7: b = self.lit(r.choice([0, 1, 2, 4, 9, 40, 2 ** 70]))
            return self.put(["prim", op, [a, b]])
        if k == "call":
            n, arity = r.choice(self.d.helpers); return self.put(["call", n, [sub() for _ in range(arity)]])
        if k == "let":
            s = self.fresh(); i = sub(); b = self.expr(env + [self.n + "." + s], depth - 1, ana, calls)
            self.sites[s] = ["let", i, b]; return s
        s = self.fresh(); q = sub(); arms = []
        name, tags = r.choice([("option", [1]), ("option", [0, 1]), ("order", [0, 2]), ("truth", [1])])
        r.shuffle(tags)
        for j, t in enumerate(tags):
            arms.append([t, self.expr(env + ["%s.%s.b%d" % (self.n, s, j)], depth - 1, True, calls)])
        full = len(tags) == {"option": 2, "order": 3, "truth": 2}[name]
        self.sites[s] = ["case_of", q, name, arms, None if full and r.random() < .5 else sub()]
        return s
    def last(self, env, target, args_of):
        """A let or two, or a branch, then a call in last place."""
        r = self.d.r; names = []
        for _ in range(r.choice([0, 0, 1, 2])):
            s = self.fresh(); names.append((s, self.expr(env, 1, True, False))); env = env + [self.n + "." + s]
        b = self.put(["call", target, args_of(env)])
        for s, i in reversed(names): self.sites[s] = ["let", i, b]; b = s
        return b

def con(v): return ["con", "option", 1, [["var", v]]]

def helper(d, k):
    r, n = d.r, "f%d" % k; kind = r.choice(["plain", "plain", "last", "rules", "branch", "pair", "wait", "misfit"])
    D = Def(d, n)
    if kind == "plain" or kind == "last" and not d.helpers:
        ps = ["a", "b"][:r.choice([1, 2])]; root = D.expr([n + "." + p for p in ps], 2)
        d.defs[n] = dict(parameters=ps, root=root, sites=D.sites); d.helpers.append((n, len(ps)))
    elif kind == "last":
        t, arity = r.choice(d.helpers)
        root = D.last([n + ".a", n + ".b"], t, lambda env: [D.expr(env, 1) for _ in range(arity)])
        d.defs[n] = dict(parameters=["a", "b"], root=root, sites=D.sites); d.helpers.append((n, 2))
    elif kind == "branch":                                 # counts down, jumps from a branch or the else
        s = D.fresh(); flip = r.random() < .5
        q = D.put(["prim", "compare", [D.put(["local", n + ".i"]), D.lit(0)]])
        env = [n + ".i", n + ".acc"]
        jump = D.last(env, n, lambda env: [D.put(["prim", "shr", [D.put(["local", n + ".i"]), D.lit(1)]]), D.expr(env, 1, True, False)])
        out = D.expr(env, 1)
        D.sites[s] = ["case_of", q, "order", [[1, out]], jump] if flip else ["case_of", q, "order", [[2, jump]], out]
        d.defs[n] = dict(parameters=["i", "acc"], root=s, sites=D.sites); d.helpers.append((n, 2))
    else:
        other = n + "x" if kind == "pair" else n
        for me, to in ([(n, other), (other, n)] if kind == "pair" else [(n, n)]):
            D = Def(d, me); env = ["%s.r0.v" % me, "%s.r0.w" % me]
            # a jump hands on v, which is smaller; the second argument is free
            args = lambda env: [D.put(["local", me + ".r0.v"]), D.expr(env, 1, True, False)]
            body = D.last(env, to, args)
            if kind == "wait":
                body = D.put(r.choice([["tuple", [body, D.put(["local", env[1]])]], ["tuple", [D.put(["tuple", [D.put(["local", env[0]])]]), body]]]))
            rules = [dict(patterns=[con("v"), ["var", "w"]], body=body)]
            if kind != "misfit": rules.append(dict(patterns=[["var", "a"], ["var", "z"]], body=D.expr([me + ".r1.a", me + ".r1.z"], 1)))
            elif r.random() < .5: rules.append(dict(patterns=[["con", "option", 0, []], ["var", "z"]], body=D.expr([me + ".r1.z"], 1)))
            d.defs[me] = dict(parameters=["p", "q"], rules=rules, sites=D.sites)
        d.helpers.append((n, 2))

def draw(i, seed=112000000):
    r = random.Random(seed + i); d = Doc(r)
    for k in range(r.choice([0, 1, 2, 2, 3])): helper(d, k)
    x = r.choice([0, 1, 7, r.randrange(5000), r.randrange(5000), ("t", 3, ("t", 5, 5))])
    for _ in range(r.choice([0, 0, 1, 3, 5])): x = ("c", "option", 2, 1, x)
    D = Def(d, "main"); depth = r.choice([2, 3, 3, 4])
    if d.helpers and r.random() < .5:
        t, arity = r.choice(d.helpers); s = D.fresh()
        a = D.expr(["main.x"], 1); first = D.put(["local", "main.x"])
        call = D.put(["call", t, [first] + [D.expr(["main.x", "main." + s], 1) for _ in range(arity - 1)]]); D.sites[s] = ["let", a, call]
        root = D.put(["tuple", [s, D.expr(["main.x"], depth - 1)]]) if r.random() < .5 else s
    else: root = D.expr(["main.x"], depth)
    d.defs["main"] = dict(parameters=["x"], root=root, sites=D.sites)
    prune(d)
    # no value of an analysis may be an operand (E3-d); expr keeps to it
    doc = dict(batch="M", start=str(i), context=dict(admission="A", admission_map="M", build="B",
        descriptors=dict(canonical="K0", hash="H0", profile="a4-live"), export="b", program="P",
        schedule="no-external-interruption", scope="serial-root"), pool=d.pool, admissions={"h": d.value(x)}, offered=["h"],
        builtin_pool=[], grant=dict(W=10 ** 6, C=10 ** 5, L=10 ** 9), declarations=[],
        program=dict(entry="main", definitions=d.defs), selection=["main", "entry", 1])
    return doc, r

def prune(d):
    """Take away what the draw wrote and then didn't use: every site must be reachable (E4-a)."""
    for x in d.defs.values():
        keep, todo = set(), [r["body"] for r in x["rules"]] if "rules" in x else [x["root"]]
        while todo:
            s = todo.pop(); keep.add(s); a = x["sites"][s]; op = a[0]
            todo += [] if op in ("local", "literal") else [a[1], a[2]] if op == "let" else a[1:] if op in ("get", "length") else a[1] if op == "tuple" \
                else a[2] if op in ("prim", "call") else a[3:] if op == "case" else [a[1]] + [b for _, b in a[3]] + ([a[4]] if a[4] else [])
        x["sites"] = {s: a for s, a in x["sites"].items() if s in keep}

def grants(doc, r, trial):
    """trial(doc) -> (peak, paid, events) of the run without a limit."""
    peak, paid, events = trial(doc); g = doc["grant"]
    g["L"] = r.choice([peak, peak, max(0, peak - 1), max(0, peak - 1), r.randrange(peak + 1), r.randrange(peak + 1), 0 if r.random() < .1 else peak + 1])
    u = r.random()
    if u < .08: g["W"] = max(0, paid[0] - r.choice([1, r.randrange(paid[0] + 1)]))
    elif u < .16: g["C"] = max(0, paid[1] - r.choice([1, r.randrange(paid[1] + 1)]))
    if r.random() < .15:
        site, visit = r.choice(events)
        doc["context"]["schedule"] = dict(selection=[*site.split(".", 1), visit], after=r.choice(["before-quote", "hold", "hold", "commit"]), cause="s")
        if r.random() < .6: g["L"] = peak
    return doc

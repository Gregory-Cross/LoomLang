"""draw.py : my own programs for the meeting of rules and edition 4. program(k) is the k-th start document, always the same one.
Five kinds, by k % 5:
  0 a division by zero (written, computed or by a formed zero) inside an argument of a call that may meet no rule
  1 a shift before such a call; the grant is later set around its price, so that some shifts are refused, some of them certified
  2 a definition that ends by calling another one in last place, down a chain, and the last one may have no rule that fits
  3 heads whose first places fit and a later one doesn't, or whose pattern fits only down to some depth
  4 a free mixture: loops by rules that end only where no rule fits, open tuples, analyses, lets and operations around the failing call
The grant and the schedule are chosen by run.py, which knows what a run costs."""
import random

SEED = "no-rule-fits-2026-12-24"
OPS = ["add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor"]
CHOICES = [["a", 3], ["b", 2], ["c", 1]]
BUILT = [["option", 2], ["order", 3], ["truth", 2]]


class Writer:
    def __init__(self, r):
        self.r, self.n, self.defs, self.used = r, 0, {}, set()

    def site(self, d, item):
        self.n += 1
        name = f"n{self.n}"
        self.defs[d]["sites"][name] = item
        return name


def pattern(r, depth, var):
    """A pattern: nested constructors, then a variable or nothing."""
    if depth == 0:
        return ["var", var]
    c, n = r.choice(CHOICES + BUILT[:2])
    inner = [] if depth == 1 and r.random() < .35 else [pattern(r, depth - 1, var)]
    return ["con", c, r.randrange(n), inner]


def fitting(w, d, p, leaf, r, spoil):
    """An expression whose value fits the pattern p, or, if spoil, differs somewhere inside."""
    if p[0] == "var":
        return leaf()
    _, c, j, inner = p
    count = dict(map(tuple, CHOICES + BUILT))[c]
    if spoil and r.random() < .5:
        k = r.randrange(4)
        if k == 0 and count > 1:
            return w.site(d, ["case", c, (j + 1) % count, fitting(w, d, inner[0], leaf, r, False) if inner else w.site(d, ["tuple", []])])
        if k == 1:
            return leaf()
        if k == 2 and not inner:
            return w.site(d, ["case", c, j, leaf()])
        spoil = True
    child = fitting(w, d, inner[0], leaf, r, spoil) if inner else (leaf() if spoil else w.site(d, ["tuple", []]))
    return w.site(d, ["case", c, j, child])


def program(k):
    r = random.Random(f"{SEED}/{k}")
    kind, w = k % 5, Writer(r)
    pool = {"x": r.choice([0, 1, 2, 5, 7, 13, 255, 2**31, 2**32 + 1, 2**64 + 3]), "z": 0, "y": r.choice([3, 4, 6, 9, 2**33]), "t": ["tuple", ["x", "z"]],
            "k": ["case", "a", 3, r.randrange(3), "x"], "kk": ["case", "b", 2, 1, "k"], "e": ["tuple", []], "u": ["case", "c", 1, 0, "e"]}
    pool = {l: v for i, (l, v) in enumerate(pool.items()) if l != "z" or pool["x"] != 0}
    if pool["x"] == 0:
        pool["t"] = ["tuple", ["x", "x"]]
        pool["y"] = pool["y"]
    zero = "x" if pool["x"] == 0 else "z"
    if pool["x"] in (1, 2) and pool["y"] == pool["x"]:
        del pool["y"]
    labels = list(pool)
    offered = r.choice(["x", "x", "k", "kk", "u", "t"])
    d = "d"
    w.defs[d] = dict(parameters=["p"], sites={})
    lit = lambda f=d, l=None: w.site(f, ["literal", l or r.choice(labels)])
    num = lambda f=d: w.site(f, ["literal", r.choice([l for l in ("x", "y", zero) if l in pool])])
    read = lambda f=d, v="d.p": w.site(f, ["local", v])

    def prim(op, a, b, f=d):
        """Mostly a shift to the left goes by a small number: else most runs would end there."""
        if op == "shl" and r.random() < .85:
            small = [l for l in ("x", "y", zero) if type(pool.get(l)) is int and pool[l] < 300]
            b = w.site(f, ["literal", r.choice(small)]) if small else b
        return w.site(f, ["prim", op, [a, b]])
    call = lambda f, args, at=d: w.site(at, ["call", f, args])

    def leaf(f=d, v="d.p"):
        x = r.random()
        if x < .3: return read(f, v)
        if x < .6: return lit(f)
        if x < .7: return w.site(f, ["tuple", [read(f, v), num(f)][:r.randint(0, 2)]])
        if x < .8: return w.site(f, ["length", read(f, v)])
        return prim(r.choice(OPS), num(f), num(f), f) if r.random() < .8 else prim(r.choice(OPS), read(f, v), num(f), f)

    def zero_division(f=d, v="d.p"):
        by = r.randrange(4)
        left = r.choice([lambda: num(f), lambda: read(f, v)])()
        right = lit(f, zero) if by == 0 else prim("sub", num(f), lit(f, "y" if "y" in pool else zero), f) if by == 1 else prim("shr", num(f), lit(f, "x"), f) if by == 2 \
            else w.site(f, ["length", w.site(f, ["tuple", []])])
        q = prim("divmod", left, right, f)
        return q if r.random() < .45 else w.site(f, ["get", q, lit(f, zero) if r.random() < .6 else w.site(f, ["length", w.site(f, ["tuple", [num(f)]])])])

    def ruled(name, arity, heads, body, extra=None):
        """heads: list of pattern lists; body(r) writes the body of rule r."""
        w.defs[name] = dict(parameters=[f"q{j}" for j in range(arity)], sites={}, rules=[])
        for i, head in enumerate(heads):
            w.defs[name]["rules"].append(dict(patterns=head, body=body(i, head)))

    def variables(head):
        out = []
        for p in head:
            while p[0] == "con" and p[3]:
                p = p[3][0]
            if p[0] == "var":
                out.append(p[1])
        return out

    def simple(name):
        def body(i, head):
            vs = variables(head)
            if vs and r.random() < .7:
                v = w.site(name, ["local", f"{name}.r{i}.{r.choice(vs)}"])
                return v if r.random() < .5 else w.site(name, ["tuple", [v]]) if r.random() < .5 else prim(r.choice(OPS), v, num(name), name)
            return lit(name)
        return body

    def heads_for(arity, rules, depths=(0, 1, 1, 2)):
        """Heads without one of variables only."""
        out = []
        for _ in range(rules):
            ds = [r.choice(depths) for _ in range(arity)]
            if not any(ds): ds[r.randrange(arity)] = 1
            out.append([pattern(r, x, f"v{j}") for j, x in enumerate(ds)])
        return out

    def around(x, f=d, v="d.p"):
        """What stands around the failing call: nothing, or open frames of any kind."""
        for _ in range(r.choice([0, 0, 1, 1, 2, 3])):
            k2 = r.randrange(9)
            if k2 == 0: x = w.site(f, ["tuple", [leaf(f, v), x, leaf(f, v)][:r.randint(2, 3)]])
            elif k2 == 1: x = w.site(f, ["case", "a", r.randrange(3), x])
            elif k2 == 2: x = prim(r.choice(OPS), *((num(f), x) if r.random() < .6 else (x, num(f))), f)
            elif k2 == 3: x = w.site(f, ["length", x])
            elif k2 == 4: x = w.site(f, ["get", w.site(f, ["tuple", [num(f), num(f)]]), x])
            elif k2 == 5:
                n = w.site(f, None); b = w.site(f, ["local", f"{f}.{n}"])
                w.defs[f]["sites"][n] = ["let", x, b] if r.random() < .5 else ["let", leaf(f, v), x]
                if w.defs[f]["sites"][n][2] == x: del w.defs[f]["sites"][b]
                x = n
            elif k2 == 6: # as the subject of an analysis: open when the call fails
                n = w.site(f, None); b = w.site(f, ["local", f"{f}.{n}.b0"])
                w.defs[f]["sites"][n] = ["case_of", x, "a", [[r.randrange(3), b]], lit(f)]
                x = n if not operand_next() else w.site(f, ["tuple", [n]])
            elif k2 == 7: # inside a branch that runs, or doesn't
                n = w.site(f, None); s = read(f, v)
                other = lit(f)
                w.defs[f]["sites"][n] = ["case_of", s, "a", [[r.randrange(3), other]], x]
                x = w.site(f, ["tuple", [n]])
            else:
                if "id" not in w.defs:
                    w.defs["id"] = dict(parameters=["i", "j"], sites={}); w.defs["id"]["root"] = w.site("id", ["local", "id.j"])
                x = w.site(f, ["call", "id", [num(f), x]])
        return x

    def operand_next():
        return True  # an analysis is wrapped at once, so none becomes an operand (the screen of E4-d)

    if kind == 0:
        n = r.randint(1, 3)
        heads = heads_for(n, r.randint(1, 3))
        at = r.randrange(n)
        args = [zero_division() if j == at else fitting(w, d, heads[0][j], leaf, r, r.random() < .5) for j in range(n)]
        if r.random() < .3: args[at] = w.site(d, ["case", "a", r.randrange(3), args[at]])
        ruled("f", n, heads, simple("f"))
        w.defs[d]["root"] = around(call("f", args))
    elif kind == 1:
        n = r.randint(1, 2)
        heads = heads_for(n, r.randint(1, 2))
        amount = r.choice([lambda: num(), lambda: prim("add", num(), num()), lambda: prim("shr", num(), num()), lambda: w.site(d, ["length", w.site(d, ["tuple", [num() for _ in range(r.randint(0, 5))]])])])
        shift = prim(r.choice(["shl", "shl", "shr"]), num(), amount())
        if r.random() < .5:
            args = [shift if j == 0 else fitting(w, d, heads[0][j], leaf, r, r.random() < .5) for j in range(n)]
            w.defs[d]["root"] = around(call("f", args))
        else:  # before the call, in a let or an earlier field
            args = [fitting(w, d, heads[0][j], leaf, r, r.random() < .6) for j in range(n)]
            x = around(call("f", args))
            w.defs[d]["root"] = w.site(d, ["let", shift, x]) if r.random() < .5 else w.site(d, ["tuple", [shift, x]])
        ruled("f", n, heads, simple("f"))
    elif kind == 2:
        chain, n = r.randint(1, 4), r.randint(1, 3)
        names = [f"g{i}" for i in range(chain)] + ["f"]
        # each link hands its arguments on, changed or permuted, by its own root, a let's body, a branch, or a rule's body
        for i in range(chain):
            g, to = names[i], names[i + 1]
            byrules = r.random() < .5
            m = n
            if byrules:
                hs = [[["var", f"v{j}"] for j in range(m)]]
                if r.random() < .6: hs.insert(0, heads_for(m, 1)[0])
                w.defs[g] = dict(parameters=[f"q{j}" for j in range(m)], sites={}, rules=[])
                for q, h in enumerate(hs):
                    vs = [f"{g}.r{q}.{v}" for v in variables(h)] or None
                    val = lambda: w.site(g, ["local", r.choice(vs)]) if vs and r.random() < .75 else num(g) if r.random() < .5 else lit(g)
                    b = w.site(g, ["call", to if r.random() < .8 else g if q == 0 and len(hs) > 1 else to, [val() for _ in range(n)]])
                    w.defs[g]["rules"].append(dict(patterns=h, body=b))
            else:
                w.defs[g] = dict(parameters=[f"q{j}" for j in range(m)], sites={})
                ps = [f"{g}.q{j}" for j in range(m)]
                val = lambda: w.site(g, ["local", r.choice(ps)]) if r.random() < .75 else zero_division(g, ps[0]) if r.random() < .3 else lit(g)
                b = w.site(g, ["call", to, [val() for _ in range(n)]])
                x = r.random()
                if x < .3:
                    l = w.site(g, None); w.defs[g]["sites"][l] = ["let", val(), b]; b = l
                elif x < .6:
                    c = w.site(g, None); o = w.site(g, ["call", to, [val() for _ in range(n)]])
                    w.defs[g]["sites"][c] = ["case_of", w.site(g, ["local", r.choice(ps)]), "a", [[r.randrange(3), b]], o]; b = c
                w.defs[g]["root"] = b
        heads = heads_for(n, r.randint(1, 3))
        ruled("f", n, heads, simple("f"))
        w.defs[d]["root"] = around(call(names[0], [fitting(w, d, heads[0][j], leaf, r, r.random() < .4) for j in range(n)]))
    elif kind == 3:
        n = r.randint(2, 4)
        first = [pattern(r, r.choice([0, 1, 2, 3]), f"v{j}") for j in range(n)]
        bad = r.randrange(1, n)
        if first[bad][0] == "var": first[bad] = pattern(r, r.randint(1, 3), f"v{bad}")
        heads = [first]
        for _ in range(r.randint(0, 2)):  # the same head up to some place, then another one
            cut = r.randrange(1, n)
            h = first[:cut] + [pattern(r, r.choice([0, 1, 2]), f"v{j}") for j in range(cut, n)]
            if all(p[0] == "var" for p in h): h[-1] = pattern(r, 1, f"v{n-1}")
            heads.append(h)
        ruled("f", n, heads, simple("f"))
        args = [fitting(w, d, first[j], leaf, r, j == bad and r.random() < .7) for j in range(n)]
        w.defs[d]["root"] = around(call("f", args))
    else:
        # a loop by rules: a number of layers comes off, one each turn, and the end has a rule or not
        layers, end = r.randint(0, 6), r.random() < .35
        v = lambda i, x: ["local", f"f.r{i}.{x}"]
        w.defs["f"] = dict(parameters=["l", "s"], sites={}, rules=[])
        more = r.choice([lambda: w.site("f", v(0, "s")), lambda: w.site("f", ["tuple", [w.site("f", v(0, "s"))]]),
                         lambda: prim(r.choice(OPS), w.site("f", v(0, "s")), num("f"), "f"), lambda: zero_division("f", "f.r0.s")])()
        again = ["call", "f", [w.site("f", v(0, "m")), more]]
        x = w.site("f", again)
        if r.random() < .25: x = w.site("f", ["tuple", [x, w.site("f", v(0, "s"))]])  # not in last place: frames pile up
        w.defs["f"]["rules"].append(dict(patterns=[["con", "a", 1, [["var", "m"]]], ["var", "s"]], body=x))
        if end: w.defs["f"]["rules"].append(dict(patterns=[["con", "b", 0, []], ["var", "s"]], body=w.site("f", v(1, "s"))))
        a = w.site(d, ["case", "b", 0, w.site(d, ["tuple", []])]) if r.random() < .6 else leaf()
        for _ in range(layers): a = w.site(d, ["case", "a", 1, a])
        w.defs[d]["root"] = around(call("f", [a, num()]))
        if r.random() < .3:  # and an uncovered definition that nobody calls
            ruled("h", 1, heads_for(1, 1), simple("h"))
    for definition in w.defs.values():  # what was written and then not used goes out
        roots, seen, sites = [definition["root"]] if "root" in definition else [x["body"] for x in definition["rules"]], set(), definition["sites"]
        while roots:
            i = roots.pop(); seen.add(i); x = sites[i]
            roots += {"call": lambda: x[2], "tuple": lambda: x[1], "prim": lambda: x[2], "let": lambda: x[1:], "length": lambda: x[1:], "get": lambda: x[1:], "case": lambda: x[3:],
                      "case_of": lambda: [x[1], *(b for _, b in x[3]), *([x[4]] if x[4] else [])]}.get(x[0], lambda: [])()
        definition["sites"] = {i: x for i, x in sites.items() if i in seen}
    pre = [l for l in (["e"] if r.random() < .3 else [])]
    return dict(batch="NRF", start=f"s{k}", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"),
                export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions={"h": offered}, offered=["h"], builtin_pool=pre,
                grant=dict(W=10**6, C=10**5), declarations=CHOICES, program=dict(entry=d, definitions=w.defs), selection=[d, w.defs[d]["root"], 1])

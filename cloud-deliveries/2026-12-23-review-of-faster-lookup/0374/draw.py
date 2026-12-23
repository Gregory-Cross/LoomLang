"""Own drawn a3b-pair documents, rules among them (nested patterns, nested analyses, lets, shared primitive positions, self-calls, uncalled definitions, unused pool entries).
draw.document(i, names): names "plain" (always readable by the evaluator), "odd" (strange but without quote, backslash, control bytes), "any" (everything JSON can hold; graph only)."""
import random
ODD = ["a b", " ", "é", "e\u0301", "\u212b", "\u00c5", "0", "007", "-", "->", "x=y", "a,b", "(", ")", ":", "#c", "[0]", "read", "else", "root", "rules", "end", "rule", "def", "entry2", "import", "const", "var", "con", "<end>",
       "\u202eabc", "\u200b", "\ufeff", "\u0430", "\U0001d53d", "\x7f", "null", "w" * 300, "-1", "a-", "a->b", "option", "again", "literal", "call", "nan"]
BREAK = ["\u2028", "x\u2029y", "\u0085"]
ANY = ['"', "\\", "\n", "\t", "\x00", "a\rb", "\x0b", "\x1c", '\\"', "\\u0041", "\\n"]
def document(i, names="plain", seed=374, breaks=False, pairs=False):
    # pairs: one analysis in three is the whole order branch over a comparison (what comparebranch writes)
    r = random.Random("%s-%d-%s" % (seed, i, names)); used = {}
    base = {"plain": [], "odd": ODD, "any": ODD + ANY}[names] + (BREAK if breaks else [])
    def nm(kind, taken):
        # a fresh name of this kind; the same strange word may serve several kinds
        for _ in range(9):
            n = r.choice(base) if base and r.random() < .5 else r.choice("abcxyzpq") + str(len(taken))
            if n not in taken: taken.add(n); return n
        n = "n%d" % len(taken); taken.add(n); return n
    pool, content, plabels = {}, {}, set()
    def entry(v):
        k = repr(v)
        if k not in content: content[k] = nm("pool", plabels); pool[content[k]] = v
        return content[k]
    e = entry(["tuple", []]); none = entry(["case", "option", 2, 0, e])
    nats = [entry(v) for v in r.sample([0, 1, 2, 3, 7, 8, 255, 256, 2**32, 2**64 + 1, 10**20, 3**400], r.randint(3, 6))]
    own, count = nm("choice", {"option", "order", "truth"} | set()), r.randint(1, 4)
    if own in ("option", "order", "truth") or any(c in own for c in ".(),"): own = "own"
    choices = [(own, count), ("option", 2), ("order", 3), ("truth", 2)]
    vals = nats * 2 + [e, none]
    for _ in range(r.randint(1, 4)):
        c, m = r.choice(choices); vals.append(entry(["case", c, m, r.randrange(m), r.choice(vals)]))
        if r.random() < .5: vals.append(entry(["tuple", [r.choice(vals) for _ in range(r.randint(1, 3))]]))
    dn = set(); defs = {}; made = []
    order = []
    def define(name, arity, ruled, selfcall):
        taken = {"entry"}; params = [nm("p", taken) for _ in range(arity)]; sites = {}
        def put(v): s = nm("s", taken); sites[s] = v; return s
        def leaf(sc): return put(["local", r.choice(sc)]) if sc and r.random() < .55 else put(["literal", r.choice(vals)])
        def tail(s):
            while sites[s][0] == "let": s = sites[s][2]
            return sites[s][0]
        def operand(d, sc):
            s = gen(d, sc)
            if tail(s) != "case_of": return s
            return put(["let", s, None]) if False else wrap(s)
        def wrap(s):  # an analysis may not be a live operand: put it in a tuple instead
            return put(["tuple", [s]])
        def gen(d, sc):
            if d <= 0: return leaf(sc)
            k = r.choice("let let prim prim prim2 tuple get length case call call case_of case_of leaf".split())
            if k == "leaf" or k == "call" and not made: return leaf(sc)
            if k == "let":
                s = nm("s", taken); sites[s] = None; a = gen(d - 1, sc); sites[s] = ["let", a, gen(d - 1, sc + [name + "." + s])]; return s
            if k == "prim": return put(["prim", r.choice(["add", "sub", "compare"]), [operand(d - 1, sc), operand(d - 1, sc)]])
            if k == "prim2": a = operand(d - 1, sc); return put(["prim", r.choice(["add", "sub", "compare"]), [a, a]])
            if k == "tuple": return put(["tuple", [gen(d - 1, sc) for _ in range(r.randint(0, 3))]])
            if k == "get": return put(["get", operand(d - 1, sc), operand(d - 2, sc)])
            if k == "length": return put(["length", operand(d - 1, sc)])
            if k == "case": c, m = r.choice(choices); return put(["case", c, r.randrange(m), gen(d - 1, sc)])
            if k == "call": f, ar = r.choice(made); return put(["call", f, [gen(d - 1, sc) for _ in range(ar)]])
            if pairs and r.random() < .34:
                s = nm("s", taken); sites[s] = None; q = put(["prim", "compare", [operand(d - 2, sc), operand(d - 2, sc)]])
                sites[s] = ["case_of", q, "order", [[j, gen(d - 1, sc + ["%s.%s.b%d" % (name, s, j)])] for j in range(3)], None]; return s
            c, m = r.choice(choices); s = nm("s", taken); sites[s] = None; q = gen(d - 1, sc); some = r.sample(range(m), r.randint(1, m))
            arms = [[j, gen(d - 1, sc + ["%s.%s.b%d" % (name, s, x)])] for x, j in enumerate(some)]
            sites[s] = ["case_of", q, c, arms, None if len(some) == m and r.random() < .7 else gen(d - 1, sc)]; return s
        if not ruled:
            root = gen(r.randint(1, 4) if name == entryname else r.randint(1, 2), [name + "." + p for p in params]); d = dict(parameters=params, root=root, sites=sites)
        else:
            rules = []
            for x in range(r.randint(1, 4)):
                vs = []; vt = set()
                def pat(depth):
                    if depth == 0 or r.random() < .4: v = nm("v", vt); vs.append(v); return ["var", v]
                    c, m = r.choice(choices); return ["con", c, r.randrange(m), [] if r.random() < .3 else [pat(depth - 1)]]
                ps = [pat(r.randint(0, 3)) for _ in params]
                if x == 3: vs.clear(); vt.clear(); ps = [["var", vs.append(v) or v] for v in (nm("v", vt) for _ in params)]
                sc = ["%s.r%d.%s" % (name, x, v) for v in vs]
                body = put(["call", name, [leaf(sc) for _ in params]]) if selfcall and r.random() < .5 else gen(r.randint(0, 2), sc)
                rules.append(dict(patterns=ps, body=body))
            d = dict(parameters=params, rules=rules, sites=sites)
        items = list(sites.items()); r.random() < .5 and r.shuffle(items); d["sites"] = dict(items); defs[name] = d; made.append((name, len(params)))
    entryname = nm("def", dn)
    for _ in range(r.randint(1, 3)): define(nm("def", dn), r.randint(1, 3), r.random() < .65, r.random() < .2)
    define(entryname, 1, False, False)
    items = list(defs.items()); r.random() < .5 and r.shuffle(items); defs = dict(items)
    grant = dict(W=r.randint(0, 60), C=r.randint(0, 15)) if r.random() < .25 else dict(W=20000, C=20000)
    ev = [(d, s) for d in defs for s, n in defs[d]["sites"].items() if n[0] not in ("let", "case_of")]
    sel = [*r.choice([x for x in ev if x[0] == entryname] or ev), 1] if r.random() < .6 and ev else [entryname, "entry", 1]
    return dict(batch="REV", start="T%d" % i, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P",
        schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions={"h": r.choice(vals)}, offered=["h"], grant=grant, declarations=[[own, count]],
        program=dict(entry=entryname, definitions=defs), selection=sel, builtin_pool=[e, none])

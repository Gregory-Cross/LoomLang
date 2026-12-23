"""Own drawn programs whose definitions call each other, mostly in last position. cyc(i) -> edition 3 document (a3b-pair).
2 to 4 definitions besides the entry (sometimes the entry is in the cycle), 1 to 4 parameters each (unequal), roots and rules, swapped,
doubled and unread arguments, calls also in subjects, arguments, initializers, fields and operands, few and many grants, stops."""
import random
def cyc(i, seed=380):
    r = random.Random("%d/%d" % (seed, i)); nd = r.randint(2, 4); names = ["f%d" % j for j in range(nd)]
    ar = {n: r.randint(1, 4) for n in names}; ar["main"] = 1; ruled = {n: r.random() < .3 for n in names}; ruled["main"] = False
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "z": 0, "one": 1, "two": 2, "n": r.randint(3, 40), "t": ["tuple", ["one", "two"]], "less": ["case", "order", 3, 0, "e"], "c1": ["case", "ch", 3, 1, "two"]}
    lits = ["z", "one", "two", "n", "t", "e", "none", "c1", "less"]; defs = {}
    for me in names + ["main"]:
        S, cnt = {}, [0]
        def new(v): cnt[0] += 1; s = "s%d" % cnt[0]; S[s] = v; return s
        def leaf(sc): return new(["local", r.choice(sc)]) if sc and r.random() < .75 else new(["literal", r.choice(lits)])
        def call(sc, d, only=None):
            t = only or (names[(names.index(me) + 1) % nd] if me in ar and me != "main" and r.random() < .6 else r.choice(names + (["main"] if r.random() < .1 else [])))
            return new(["call", t, [val(sc, d - 1) if r.random() < .35 else leaf(sc) for _ in range(ar[t])]])
        def val(sc, d):
            if d <= 0: return leaf(sc)
            k = r.choice(["leaf", "leaf", "tuple", "case", "prim", "prim", "get", "length", "let", "call", "case_of"])
            if k == "leaf": return leaf(sc)
            if k == "tuple": return new([k, [val(sc, d - 1) for _ in range(r.randint(0, 3))]])
            if k == "case": c, m = r.choice([("ch", 3), ("option", 2), ("order", 3)]); return new([k, c, r.randrange(m), val(sc, d - 1)])
            if k == "prim":
                x = op(sc, d - 1); return new([k, r.choice(["add", "sub", "sub", "compare"]), [x, x if r.random() < .2 else op(sc, d - 1)]])
            if k == "get": return new([k, op(sc, d - 1), op(sc, d - 2)])
            if k == "length": return new([k, op(sc, d - 1)])
            if k == "let": x = new(None); a = val(sc, d - 1); S[x] = [k, a, val(sc + [me + "." + x], d - 1)]; return x
            if k == "call": return call(sc, d) if r.random() < .5 else leaf(sc)
            return choose(sc, d, val)
        def op(sc, d):
            while True:
                keep, c0 = dict(S), cnt[0]; x = val(sc, d); y = x
                while S[y][0] == "let": y = S[y][2]
                if S[y][0] != "case_of": return x
                S.clear(); S.update(keep); cnt[0] = c0
        def choose(sc, d, f):
            x = new(None); c, m = r.choice([("order", 3), ("order", 3), ("ch", 3), ("option", 2)])
            q = new(["prim", "compare", [leaf(sc), leaf(sc)]]) if c == "order" and r.random() < .8 else val(sc, d - 1)
            some = r.sample(range(m), r.randint(1, m)); arms = [[j, f(sc + ["%s.%s.b%d" % (me, x, y)], d - 1)] for y, j in enumerate(some)]
            S[x] = ["case_of", q, c, arms, None if len(some) == m else f(sc, d - 1)]; return x
        def tail(sc, d):
            k = r.random()
            if d > 0 and k < .3: x = new(None); a = val(sc, 1); S[x] = ["let", a, tail(sc + [me + "." + x], d - 1)]; return x
            if d > 0 and k < .6: return choose(sc, d, tail)
            return call(sc, 2) if k < .93 else val(sc, 2)
        if ruled[me]:
            rules = []
            for j in range(r.randint(1, 3)):
                vs, ps = [], []
                def pat(q):
                    if r.random() < .75 or q > 1: vs.append("x%d" % len(vs)); return ["var", vs[-1]]
                    c, m = r.choice([("ch", 3), ("order", 3), ("option", 2)]); return ["con", c, r.randrange(m), [] if r.random() < .4 else [pat(q + 1)]]
                ps = [pat(0) for _ in range(ar[me])]; rules.append(dict(patterns=ps, body=tail(["%s.r%d.%s" % (me, j, v) for v in vs], 2)))
            defs[me] = dict(parameters=["p%d" % j for j in range(ar[me])], rules=rules, sites=S)
        else:
            root = tail([me + ".p%d" % j for j in range(ar[me])], 3); defs[me] = dict(parameters=["p%d" % j for j in range(ar[me])], root=root, sites=S)
    allsites = [(n, s) for n in defs for s, v in defs[n]["sites"].items() if v[0] not in ("let", "case_of")]; calls = [x for x in allsites if defs[x[0]]["sites"][x[1]][0] == "call"]
    pick = lambda: [*r.choice(calls if r.random() < .7 else allsites), r.choice([1, 1, 2, 3, 5])]
    stop = dict(selection=pick(), after=r.choice(["before-quote", "hold", "commit", "commit"]), cause="why") if r.random() < .3 else "no-external-interruption"
    return dict(batch="T", start="c%d" % i, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=stop, scope="serial-root"),
        pool=pool, admissions=dict(h=r.choice(["n", "two", "z", "c1"])), offered=["h"], grant=dict(W=r.choice([15, 60, 300, 1500]), C=r.choice([3, 30, 2000])), declarations=[["ch", 3]], program=dict(entry="main", definitions=defs), selection=["main", "entry", 1], builtin_pool=["e", "none"])

"""My own drawn a3b-pair programs with rules, nested patterns, nested analyses, shadowed written names, shared primitive operands, recursion and strange names. document(i)."""
import random
KEYWORDS = "end rule rules root def entry else orphan var con read lit literal tuple make choose call again get length let add sub compare u0 u1 u2 b0 r0 option order truth".split()
ODD = ["0", "12", "-", "->", "a b", " ", "  x ", "%", "%61", "a%", "&a", "@a", "!", "~", ":", "a:b", "a,b", "(", ")", "#", "# c", "'", "/", "é", "e\u0301", "\u2028", "a\u2028b", "\u2029", "\u0085", "\u00a0", "\u200b", "\ufeff", "\x7f", "\U0001d53d", "\u0660", "[1]", "{", "=", "x-", "x--", "_", "A", "a_1-2", "w" * 1500, "é" * 400, "null", "true"]
def document(i, seed=379, plain=False):
    r = random.Random("%d/%d" % (seed, i)); strange = 0 if plain else r.choice([0, .3, 1])
    def names(forbidden=()):
        used = set(forbidden)
        def fresh(base):
            for t in range(10**6):
                n = r.choice(KEYWORDS + ODD) if t < 20 and r.random() < strange else base + str(r.randrange(400))
                if n not in used and n != "entry" and n and "." not in n: used.add(n); return n
        return fresh
    lab = names(); pool = {}; seen = {}
    def entry(v):
        k = repr(v)
        if k not in seen: seen[k] = lab("k"); pool[seen[k]] = v
        return seen[k]
    e = entry(["tuple", []]); none = entry(["case", "option", 2, 0, e])
    nat = [entry(v) for v in r.sample([0, 1, 2, 3, 7, 8, 255, 256, 2**64, 10**30, 2**300 - 1], 5)]
    chn = names([*".(),⟨⟩", "option", "order", "truth"]); choices = {"option": 2, "order": 3, "truth": 2}; decl = []
    for _ in range(r.randint(0, 2)):
        while True:
            c = chn("ch")
            if c not in choices and not any(m in c for m in ".(),⟨⟩"): break
        n = r.randint(1, 12); choices[c] = n; decl.append([c, n])
    cl = list(choices.items())
    def case(p): c, n = r.choice(cl); return entry(["case", c, n, r.randrange(n), p])
    comp = [case(r.choice(nat + [e])) for _ in range(3)]; comp += [case(r.choice(comp)), entry(["tuple", [r.choice(nat + comp) for _ in range(r.randint(1, 3))]])]
    anyl = nat + comp + comp + [e, none]
    dn = names(); made = []; defs = {}; stat = dict(rules=0, deep=0, analysis=0, shared=0, calls=0)
    def pat(vs, d):
        if d == 0 or r.random() < .35: v = vs(); return ["var", v]
        c, n = r.choice(cl); stat["deep"] = max(stat["deep"], 4 - d)
        return ["con", c, r.randrange(n), [] if r.random() < .3 else [pat(vs, d - 1)]]
    def define(ruled, arity, depth, last):
        D = dn("f"); st = names(); par = []
        ps = [st("p") for _ in range(arity)]; sites = {}
        def new(): return st("s")
        def gen(d, sc, prim=False):
            s = new(); x = r.random()
            if d <= 0 or x < .12:
                sites[s] = ["local", r.choice(sc)] if sc and r.random() < .6 else ["literal", r.choice(nat if prim else anyl)]; return s
            sites[s] = None; k = r.choice(["let", "prim", "tuple", "get", "length", "case", "call", "call", "case_of", "case_of"])
            if prim and k == "case_of": k = "prim"      # B14 refuses an analysis as a primitive's operand
            if prim and k == "let": k = "tuple"
            if k == "call" and not made: k = "case"
            if k == "let": a = gen(d - 1, sc); v = [k, a, gen(d - 1, sc + [D + "." + s])]
            elif k == "prim":
                a = gen(d - 1, sc, True)
                if r.random() < .3: b = a; stat["shared"] += 1
                else: b = gen(d - 1, sc, True)
                v = [k, r.choice(["add", "sub", "compare"]), [a, b]]
            elif k == "tuple": v = [k, [gen(d - 1, sc) for _ in range(r.randint(0, 4))]]
            elif k == "get": v = [k, gen(d - 1, sc, True), gen(0, sc, True)]
            elif k == "length": v = [k, gen(d - 1, sc, True)]
            elif k == "case": c, n = r.choice(cl); v = [k, c, r.randrange(n), gen(d - 1, sc)]
            elif k == "call": f, m = r.choice(made); stat["calls"] += 1; v = [k, f, [gen(d - 1, sc) for _ in range(m)]]
            else:
                stat["analysis"] += 1
                c, n = r.choice(cl); q = gen(d - 1, sc); js = r.sample(range(n), r.randint(0 if r.random() < .1 else 1, min(n, 4)))
                arms = [[j, gen(d - 1, sc + ["%s.%s.b%d" % (D, s, x)])] for x, j in enumerate(js)]
                v = [k, q, c, arms, None if len(js) == n and r.random() < .6 else gen(d - 1, sc)]
            sites[s] = v; return s
        if ruled:
            stat["rules"] += 1; rules = []; m = r.randint(1, 4)
            for q in range(m):
                vn = names(); out = []
                def vs():
                    while True:
                        v = vn("v")
                        if "%s.r%d.%s" % (D, q, v) not in out: out.append("%s.r%d.%s" % (D, q, v)); return v
                pp = [["var", vs()] for _ in ps] if q == m - 1 and r.random() < .8 else [pat(vs, 3) for _ in ps]
                rules.append(dict(patterns=pp, body=gen(depth, out)))
            defs[D] = dict(parameters=ps, rules=rules, sites=sites)
        else: defs[D] = dict(parameters=ps, root=gen(depth, [D + "." + p for p in ps]), sites=sites)
        made.append((D, arity)); return D
    for _ in range(r.randint(1, 3)): define(r.random() < .7, r.randint(1, 3), r.randint(1, 2), False)
    if r.random() < .5:  # self call under a rule: f(.0(x)) -> f(x); f(y) -> y
        D = dn("g"); c, n = r.choice(cl); j = r.randrange(n)
        defs[D] = dict(parameters=["p"], rules=[dict(patterns=[["con", c, j, [["var", "x"]]]], body="a"), dict(patterns=[["var", "x"]], body="c")], sites=dict(c=["local", D + ".r1.x"], a=["call", D, ["b"]], b=["local", D + ".r0.x"])); made.append((D, 1)); stat["rules"] += 1
    D = define(False, 1, r.randint(2, 4), True)
    it = list(defs.items()); r.shuffle(it); defs = dict(it)    # order of definitions
    for d in defs.values(): it = list(d["sites"].items()); r.shuffle(it); d["sites"] = dict(it)
    grant = dict(W=10**6, C=10**5) if r.random() < .7 else dict(W=r.randint(0, 90), C=r.randint(0, 14))
    s = r.choice([(d, x) for d in defs for x in defs[d]["sites"] if defs[d]["sites"][x][0] not in ("let", "case_of")])
    sel = [*s, r.choice([1, 1, 2])]
    stop = "no-external-interruption" if r.random() < .8 else dict(selection=sel, after=r.choice(["before-quote", "hold", "commit"]), cause="why")
    doc = dict(batch="R379", start="D%d" % i, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=stop, scope="serial-root"),
        pool=pool, admissions={"h": r.choice(anyl)}, offered=["h"], grant=grant, declarations=decl, program=dict(entry=D, definitions=defs), selection=sel, builtin_pool=[e, none])
    return doc, stat

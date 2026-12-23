"""Own drawn programs of edition 3: random trees of every operation but rules, with random pools, names, grants, stops and selections. draw.document(i)."""
import random
STYLES = [lambda n: n, lambda n: n, lambda n: n, lambda n: n + "\u00e9\u2028", lambda n: n + "\x7f/'", lambda n: n + "\U0001d53d" * 3, lambda n: n + "w" * 300, lambda n: n + " " * 254]
def document(i, seed=23):
    r = random.Random("%d-%d" % (seed, i)); st = r.choice(STYLES); nm = lambda s: st(s)
    profile = "a3a-pair" if r.random() < .25 else "a3b-pair"
    # pool: distinct contents only
    pool, content = {}, {}
    def entry(label, v):
        k = repr(v)
        if k in content: return content[k]
        content[k] = label; pool[label] = v; return label
    e = entry(nm("e"), ["tuple", []]); none = entry(nm("none"), ["case", "option", 2, 0, e])
    nats = [entry(nm("k%d" % j), v) for j, v in enumerate(r.sample([0, 1, 2, 3, 5, 7, 8, 100, 255, 256, 2**31, 2**32, 2**32 - 1, 2**64 + 1, 10**20, 3**60, 2**200 - 1], r.randint(3, 6)))]
    tups = [entry(nm("t%d" % j), ["tuple", [r.choice(nats + [e]) for _ in range(r.randint(1, 4))]]) for j in range(r.randint(0, 3))]
    own = nm("ch"); count = r.randint(1, 4)
    cases = [entry(nm("c%d" % j), ["case", own, count, r.randrange(count), r.choice(nats + [e] + tups)]) for j in range(r.randint(0, 3))]
    anyl = nats * 3 + tups * 2 + cases * 2 + [e, none]
    decl = [[own, count]]; defs = {}; made = []; sites_all = []
    choices = [(own, count), ("option", 2), ("order", 3), ("truth", 2)]
    def define(name, params, depth):
        sites = {}; n = [0]
        def new(): n[0] += 1; return nm("s%d" % n[0])
        def nat(d, scope): return gen(d, scope) if r.random() < .5 else lit(nats)
        def lit(ls): s = new(); sites[s] = ["literal", r.choice(ls)]; return s
        def leaf(scope):
            if scope and r.random() < .55: s = new(); sites[s] = ["local", r.choice(scope)]; return s
            return lit(anyl)
        def gen(d, scope):
            if d <= 0: return leaf(scope)
            k = r.choice(["let", "let", "prim", "prim", "prim", "tuple", "tuple", "get", "length", "case", "call", "call", "case_of", "case_of", "leaf"])
            if k == "call" and not made or k == "leaf": return leaf(scope)
            if k == "case_of" and profile == "a3a-pair" and r.random() < .97: k = "prim"
            s = new(); sites[s] = None
            if k == "let": a = gen(d - 1, scope); v = [k, a, gen(d - 1, scope + [name + "." + s])]
            elif k == "prim": v = [k, r.choice(["add", "sub", "compare"]), [nat(d - 1, scope), nat(d - 1, scope)]]
            elif k == "tuple": v = [k, [gen(d - 1, scope) for _ in range(r.randint(0, 4))]]
            elif k == "get":
                x = gen(d - 1, scope); v = [k, x, nat(d - 2, scope)]
            elif k == "length": v = [k, gen(d - 1, scope)]
            elif k == "case": c, m = r.choice(choices); v = [k, c, r.randrange(m) if r.random() < .995 else m, gen(d - 1, scope)]
            elif k == "call": f, ar = r.choice(made); v = [k, f, [gen(d - 1, scope) for _ in range(ar)]]
            else:
                c, m = r.choice(choices); q = gen(d - 1, scope); some = r.sample(range(m), r.randint(1, m)); full = len(some) == m
                arms = [[j, gen(d - 1, scope + ["%s.%s.b%d" % (name, s, x)])] for x, j in enumerate(some)]
                v = [k, q, c, arms, None if full and r.random() < .7 else gen(d - 1, scope)]
            sites[s] = v; return s
        root = gen(depth, [name + "." + p for p in params])
        defs[name] = dict(parameters=params, root=root, sites=sites); sites_all.extend((name, s) for s in sites)
    for j in range(r.randint(0, 2)):
        ps = [nm("p%d" % q) for q in range(r.randint(1, 3))]; define(nm("f%d" % j), ps, r.randint(1, 2)); made.append((nm("f%d" % j), len(ps)))
    define(nm("d"), [nm("p")], r.randint(2, 4))
    dn = nm("d"); small = r.random() < .3
    pick = lambda: [*r.choice([x for x in sites_all if x[0] == dn] if r.random() < .8 else sites_all), r.choice([1, 1, 1, 1, 2])]
    stop = dict(selection=pick(), after=r.choice(["before-quote", "hold", "commit"]), cause=nm("why")) if r.random() < .3 else "no-external-interruption"
    grant = dict(W=r.randint(0, 40), C=r.randint(0, 12)) if small else dict(W=10**6, C=10**5) if r.random() < .8 else dict(W=300, C=r.randint(0, 9))
    if r.random() < .02: grant.pop("C")
    adm = {nm("h"): r.choice(anyl)} if r.random() < .98 else {}
    return dict(batch="REV", start="D%d" % i, context=dict(admission=nm("A"), admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile), export="b",
        program=nm("P"), schedule=stop, scope="serial-root"), pool=pool, admissions=adm, offered=[nm("h")], grant=grant, declarations=decl,
        program=dict(entry=dn, definitions=defs), selection=[dn, "entry", 1] if r.random() < .5 else pick(), builtin_pool=[e, none])

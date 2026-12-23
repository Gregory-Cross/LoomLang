"""Own random programs over every form of the edition. make(seed) -> start document (admitted in most cases; the evaluator decides)."""
from common import *
CH = {"q": 3, "pair": 1}; ALL = {"q": 3, "pair": 1, "option": 2, "order": 3, "truth": 2}
E0 = ("t", ())
class G:
    def __init__(s, seed):
        s.r = random.Random("price-%d" % seed); s.p = Prog(CH); s.fs = {}; r = s.r
        nf = r.randrange(0, 4)
        for k in range(nf):                                  # f_k may call f_j, j<k, and itself on a smaller piece
            name = "f%d" % k; ar = r.randrange(1, 4); s.p.d(name, ["a%d" % i for i in range(ar)])
            if r.random() < .45: s.p.defs[name]["root"] = s.ex(name, [(name + ".a%d" % i, "?") for i in range(ar)], r.randrange(1, 4), "?")
            else: s.rules(name, ar)
            s.fs[name] = ar
        s.p.d("main", ["i"]); s.p.defs["main"]["root"] = s.ex("main", [("main.i", "?")], r.randrange(2, 6), "?")
    def val(s, d=2):
        r = s.r; u = r.random()
        if d == 0 or u < .5:
            w = r.choice((1, 1, 1, 2, 2, 3, 4, 6, 9, 33)); return r.choice((0, 1, 2, 3, 4, 7, 8)) if r.random() < .6 else r.randrange(1 << w - 1, 1 << w)
        if u < .72: return ("t", tuple(s.val(d - 1) for _ in range(r.randrange(0, 4))))
        c = r.choice(("q", "q", "q", "option", "order", "truth", "pair")); return ("c", c, ALL[c], r.randrange(ALL[c]), E0 if r.random() < .4 else s.val(d - 1))
    def chain(s, n):
        v = ("c", "q", 3, 0, E0)
        for _ in range(n): v = ("c", "q", 3, 1, v)
        return v
    def pat(s, d, names):
        r = s.r
        if d == 0 or r.random() < .35: n = "x%d" % len(names); names.append(n); return ["var", n]
        c = r.choice(("q", "q", "q", "order", "option")); return ["con", c, r.randrange(ALL[c]), [] if r.random() < .4 else [s.pat(d - 1, names)]]
    def rules(s, name, ar):
        r = s.r; rs = []
        if r.random() < .5:                                  # recursion on a chain
            t = [s.p.loc(name, name + ".r0.y")] + [s.ex(name, [(name + ".r0.y", "?"), (name + ".r0.z", "?")], 1, "?", False) for _ in range(ar - 1)]
            c = s.p.at(name, ["call", name, t])
            if r.random() < .7:
                k = r.randrange(5); y = name + ".r0.y"
                c = s.p.at(name, ["prim", ("add", "sub", "compare")[k], [c, s.ex(name, [(y, "?")], 1, "n", False)]] if k < 3 else ["case", "q", 1, c] if k == 3 else ["tuple", [c, s.p.loc(name, y)]])
            rs.append({"patterns": [["con", "q", 1, [["var", "y"]]]] + [["var", "z" if i == 0 else "w%d" % i] for i in range(ar - 1)], "body": c})
        for _ in range(r.randrange(1, 4)):
            names = []; ps = [s.pat(2, names) for _ in range(ar)]; i = len(rs)
            rs.append({"patterns": ps, "body": s.ex(name, [("%s.r%d.%s" % (name, i, n), "?") for n in names], r.randrange(0, 3), "?")})
        if r.random() < .5: i = len(rs); rs.append({"patterns": [["var", "u%d" % j] for j in range(ar)], "body": s.ex(name, [("%s.r%d.u0" % (name, i), "?")], 1, "?")})
        s.p.defs[name]["rules"] = rs
    def ex(s, d, env, n, want, ana=True):
        """want n(atural), t(uple), c(ase) or ?; wrong kinds are taken now and then. ana False: no analysis at the end of let bodies"""
        r = s.r; p = s.p
        if want == "?": want = r.choice("nntc")
        if r.random() < .06: want = r.choice("ntc")
        if n == 0 or r.random() < .12:
            if env and r.random() < .6: return p.loc(d, r.choice(env)[0])
            v = s.val()
            for _ in range(4):
                k = "n" if type(v) is int else v[0]
                if k == want: break
                v = s.val()
            return p.lit(d, v)
        S = lambda w="?", a=True, e=env: s.ex(d, e, n - 1, w, a)
        u = r.random()
        if u < .16: k = p.new(); i = S(); return p.at(d, ["let", i, s.ex(d, env + [(d + "." + k, "?")], n - 1, want, ana)], k)
        if u < .34 and ana:
            c = r.choice(("order", "order", "q", "q", "option", "truth")); k = p.new()
            x = p.at(d, ["prim", "compare", [S("n", False), S("n", False)]]) if c == "order" and r.random() < .8 else S("c")
            js = list(range(ALL[c])); r.shuffle(js); el = None
            if r.random() < .4: js = js[:r.randrange(0, len(js))]; el = 1
            arms = [[j, s.ex(d, env + [("%s.%s.b%d" % (d, k, i), "?")], n - 1, want)] for i, j in enumerate(js)]
            return p.at(d, ["case_of", x, c, arms, S(want) if el else None], k)
        if u < .48 and s.fs: f = r.choice(sorted(s.fs)); return p.at(d, ["call", f, [p.lit(d, s.chain(r.randrange(4))) if r.random() < .25 else S() for _ in range(s.fs[f])]])
        if want == "n":
            if u < .56: return p.at(d, ["length", S("t", False)])
            if u < .7: return p.at(d, ["get", S("t", False), S("n", False)])
            a = S("n", False); return p.at(d, ["prim", r.choice(("add", "sub")), [a, a if r.random() < .2 else S("n", False)]])
        if want == "t": return p.at(d, ["tuple", [S() for _ in range(r.randrange(0, 4))]]) if u < .8 else p.at(d, ["get", S("t", False), S("n", False)])
        if u < .75: return p.at(d, ["prim", "compare", [S("n", False), S("n", False)]])
        c = r.choice(("q", "q", "option", "order")); return p.at(d, ["case", c, r.randrange(ALL[c]), S()])
def other(v, r):
    """a value of the same form and widths with other digits"""
    if type(v) is int: return r.randrange(0, 2) if v < 2 else r.randrange(1 << bits(v) - 1, 1 << bits(v))
    return ("t", tuple(other(x, r) for x in v[1])) if v[0] == "t" else v[:4] + (other(v[4], r),)
def make(seed, variant=0):
    g = G(seed); r = g.r; inp = g.chain(r.randrange(5)) if r.random() < .2 else g.val()
    if variant: inp = other(inp, random.Random("other-%d-%d" % (seed, variant)))
    W = C = 10**6; sch = "no-external-interruption"
    u = r.random()
    if u < .2: W = r.randrange(0, 120)
    elif u < .3: C = r.randrange(0, 12)
    elif u < .35: W = r.randrange(0, 3); C = r.randrange(0, 2)
    elif u < .42:
        priced = [(d, o) for d in sorted(g.p.defs) for o in sorted(g.p.defs[d]["sites"]) if g.p.defs[d]["sites"][o][0] not in ("let", "case_of")] + [("main", "entry")]
        d, o = r.choice(priced); sch = {"selection": [d, o, r.randrange(1, 3)], "after": r.choice(("before-quote", "hold", "commit")), "cause": "stop"}
    return g.p.doc(inp, W, C, "s%d" % seed, sch)

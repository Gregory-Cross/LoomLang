"""Draws starts for the review of the evaluator's next change. Import: draw(rng, profile) -> document; older(rng, bank) -> document; faulty(rng, doc) -> text.
Sort-directed: every expression is made for a wanted sort, so most programs run to their end. Aimed at the four steps: loops and many payments (1), odd letters
and numbers at the ends of a limb (2), equal and nearly equal names of sites in several definitions, rules, branches (3), faults and slips of a profile (4)."""
import copy, json, random
N, ORD = "N", ("C", "order")
E = ("T", ())
# pairs with one Hashtbl.hash are searched for by w/coll.ml; these are pieces that differ late, by case, or by a letter outside ASCII
BASE = ["a", "b", "A", "B", "ab", "ba", "n014912", "n034610", "abcdefgh", "abcdefgH", "abcdefgh1", "abcdefgh2", "k" * 33, "k" * 32 + "K", "\u007f", "\u0080", "\u00e9", "e\u0301", "\u2028", "\ufeff", "\uffff", "\U0010ffff", "\U0001d7d9",
        "~", "~0", "~1", "/", "//", "(", ")", ",", "'", "`", "%s", "%d", "%", "$x", "\u27e8\u27e9", " ", "  ", "nat:1", "null", "true", "1", "01", "-1", "main", "root", "sites", "option", "r0", "b0", "b1", "x" * 255, "x" * 256, "x" * 257, "x" * 256 + "y"]
EDGE = [0, 1, 2, 3, 9, 10, 99, 2**29, 2**30 - 1, 2**30, 2**30 + 1, 2**31, 999999999, 10**9, 10**9 + 1, 2**59, 2**60 - 1, 2**60, 2**60 + 1, 2**61, 2**62 - 1, 2**62, 2**63, 2**64, 2**90 - 1, 2**90, 10**18, 10**18 - 1, 10**27, 10**27 + 10**9]
A3, A4 = ["add", "sub"], ["mul", "shl", "shr", "and", "or", "xor", "divmod"]

class P:
    def __init__(s, R, profile):
        s.R, s.profile, s.pool, s.by, s.defs, s.sig = R, profile, {"e": ["tuple", []]}, {(): "e"}, {}, {}
        s.names = R.sample(BASE, 14) + ["s%d" % j for j in range(6)]; s.pool["none"] = ["case", "option", 2, 0, "e"]; s.by[("option", 0, ())] = "none"
        s.small = [s.val(N, j) for j in range(10)]
        s.ds = [d for d in R.sample(BASE, 5)]
        for i, d in enumerate(reversed(s.ds)): s.define(d, i == 4)
    def put(s, v, form):
        if v not in s.by:
            k = "p%d" % len(s.pool); s.by[v] = k; s.pool[k] = form
        return s.by[v]
    def val(s, t, v=None):
        R = s.R
        if t == N:
            if v is None: v = R.choice([R.randrange(8), R.randrange(300), max(0, R.choice(EDGE) + R.randrange(-1, 2)), R.getrandbits(R.randrange(1, 130))])
            return s.put(v, v)
        inv = {k: x for x, k in s.by.items()}
        if t[0] == "T":
            ks = [s.val(x) for x in t[1]]; return s.put(tuple(inv2(s, k) for k in ks), ["tuple", ks])
        c, n, alts = choice(t); a = R.randrange(n); k = s.val(alts[a]); return s.put((c, a, inv2(s, k)), ["case", c, n, a, k])
    def sort(s, d=2):
        R = s.R; r = R.random()
        if d == 0 or r < .5: return N
        if r < .7: return ("T", tuple(s.sort(d - 1) for _ in range(R.choice([0, 1, 2, 3, 7, 8]) if d > 1 else R.choice([1, 2]))))
        if r < .85: return ("O", s.sort(d - 1))
        if r < .95: return ("H", s.sort(d - 1))
        return ORD
    def site(s, form=None):
        while True:
            k = s.R.choice(s.names) if s.R.random() < .6 else s.R.choice(s.names) + str(len(s.sites))
            if k not in s.used and k != "entry": break
        s.used.add(k); s.sites[k] = form; return k
    def define(s, d, entry):
        R = s.R; s.d, s.sites, s.used, s.left = d, {}, set(), R.choice([5, 15, 30, 60])
        if not entry and R.random() < .45: return s.ruled(d)
        if not entry and R.random() < .5: return s.loop(d)
        ps = [s.pname() for _ in range(1 if entry else R.randrange(1, 4))]; ts = [s.sort() for _ in ps]; out = s.sort()
        root = s.ex(out, [(d + "." + p, t) for p, t in zip(ps, ts)], 5); s.sig[d] = (ts, out)
        s.defs[d] = dict(parameters=ps, root=root, sites=s.mix())
    def mix(s):
        i = list(s.sites.items()); s.R.shuffle(i); return dict(i)
    def pname(s):
        while (k := s.R.choice(s.names) + s.R.choice(["", "p"])) in s.used: pass
        s.used.add(k); return k
    def ruled(s, d):
        R = s.R; ts = [R.choice([("O", s.sort(1)), ("H", s.sort(1)), s.sort(), ORD]) for _ in range(R.randrange(1, 3))]; out = s.sort(); rules = []; ps = [s.pname() for _ in ts]
        for j in range(R.randrange(1, 5)):
            pats, sc = [], []
            for q, t in enumerate(ts):
                v = "v%d" % q; x = t
                if t != N and t[0] in "OHC" and R.random() < .75:
                    c, n, alts = choice(t); a = R.randrange(n); x = alts[a]; pats.append(["con", c, a, [["var", v]]])
                else: pats.append(["var", v])
                sc.append(("%s.r%d.%s" % (d, j, v), x))
            rules.append(dict(patterns=pats, body=s.ex(out, sc, 3)))
        s.sig[d] = (ts, out); s.defs[d] = dict(parameters=ps, rules=rules, sites=s.mix())
    def loop(s, d):
        R = s.R; i, a = s.pname(), s.pname(); t = s.sort(); I, A = (d + "." + i, N), (d + "." + a, t); lit = lambda n: s.site(["literal", s.small[n]]); loc = lambda x: s.site(["local", x[0]])
        test = s.site(["prim", "compare", [loc(I), lit(0)]]); less = s.site(["prim", "sub", [loc(I), lit(1)]]); s.left = min(s.left, 12)
        again = s.site(["call", d, [less, s.ex(t, [I, A], 2)]]); done = loc(A); root = s.site(["case_of", test, "order", [[1, done]], again])
        s.sig[d] = ([("L",), t], t); s.defs[d] = dict(parameters=[i, a], root=root, sites=s.mix())
    def ex(s, t, sc, k, op=False):
        """a site whose value has sort t; op: it stands under prim, get or length, where no analysis may stand"""
        R = s.R; s.left -= 1
        if t == ("L",): return s.site(["literal", s.small[R.randrange(7)]])
        here = [p for p, x in sc if x == t]
        if here and R.random() < (.75 if k <= 0 or s.left <= 0 else .25): return s.site(["local", R.choice(here)])
        if k <= 0 or s.left <= 0: return s.site(["literal", s.val(t)])
        sub = lambda x, o=False, c=sc: s.ex(x, c, k - 1, o); r = R.random()
        if r < .15:
            me = s.site(); x = s.sort(1); s.sites[me] = ["let", sub(x), s.ex(t, sc + [(s.d + "." + me, x)], k - 1, op)]; return me
        if r < .30 and not op:
            u = R.choice([("O", s.sort(1)), ("H", s.sort(1)), ORD]); c, n, alts = choice(u); me = s.site(); some = R.sample(range(n), R.randrange(1, n + 1)); q = sub(u)
            br = [[a, s.ex(t, sc + [("%s.%s.b%d" % (s.d, me, a), alts[a])], k - 1)] for a in some]
            s.sites[me] = ["case_of", q, c, br, sub(t) if len(some) < n and R.random() < .97 else None]; return me
        f = [d for d, (_, o) in s.sig.items() if o == t]
        if f and r < .55: d = R.choice(f); return s.site(["call", d, [sub(x) for x in s.sig[d][0]]])
        if r < .63:
            j = R.randrange(9); w = tuple(t if q == j else N for q in range(R.randrange(j + 1, 10))); i = s.site(["literal", s.small[j]]); return s.site(["get", sub(("T", w), True), i])
        if r < .66: return s.site(["get", s.site(["literal", s.val(("T", (N, N)))]), s.site(["literal", s.small[2]])]) if t == ("O", N) else sub(t, op)
        if t == N:
            r = R.random()
            if r < .2: return s.site(["length", sub(("T", (N,) * R.randrange(9)), True)])
            if s.profile == "a4-pair" and r < .75:
                o = R.choice(A4)
                if o in ("shl", "shr"): return s.site(["prim", o, [sub(N, True), s.site(["literal", s.small[R.randrange(10)]])]])
                me = s.site(["prim", o, [sub(N, True), sub(N, True)]]); return me if o != "divmod" else s.site(["get", me, s.site(["literal", s.small[R.randrange(2)]])])
            if r > .97: x = sub(N, True); return s.site(["prim", R.choice(A3), [x, x]])
            if r > .94: return s.site(["prim", R.choice(A3), [sub(E, True), sub(N, True)]])
            return s.site(["prim", R.choice(A3), [sub(N, True), sub(N, True)]])
        if t == ORD and R.random() < .8: return s.site(["prim", "compare", [sub(N, True), sub(N, True)]])
        if t[0] == "T": return s.site(["tuple", [sub(x) for x in t[1]]])
        c, n, alts = choice(t); a = R.randrange(n); return s.site(["case", c, a, sub(alts[a])])
    def doc(s):
        R = s.R; m = s.ds[0]; t = s.sig[m][0][0]; k = s.val(t); d = R.choice(list(s.defs)); its = list(s.pool.items()); R.shuffle(its)
        return dict(batch=R.choice(BASE), start=R.choice(BASE), context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=s.profile), export="b", program=R.choice(BASE), schedule="no-external-interruption", scope="serial-root"),
            pool=dict(its), admissions={"h": k}, offered=["h"], grant=dict(W=10**60, C=10**30), declarations=[["ch", 3]], program=dict(entry=m, definitions=dict(R.sample(list(s.defs.items()), len(s.defs)))),
            selection=[d, R.choice([*s.defs[d]["sites"]]), R.choice([1, 1, 1, 2, 3])], builtin_pool=R.choice([[], ["none"], ["none", "e"], ["e", "e"]]))
def inv2(s, k):
    f = s.pool[k]
    if isinstance(f, int): return f
    return tuple(inv2(s, x) for x in f[1]) if f[0] == "tuple" else (f[1], f[3], inv2(s, f[4]))
def choice(t):
    return ("order", 3, [E, E, E]) if t == ORD else ("option", 2, [E, t[1]]) if t[0] == "O" else ("ch", 3, [t[1], E, N])
def draw(R, profile):
    while True:
        try: p = P(R, profile); break
        except (IndexError, RecursionError): pass
    if profile == "a3a-pair":
        pass
    return p.doc()
def spots(d):
    out = []
    def w(x):
        for k in list(x) if isinstance(x, dict) else range(len(x)):
            out.append((x, k)); isinstance(x[k], (dict, list)) and w(x[k])
    w(d); return out
def faulty(R, d):
    """one or two faults; returns the text, since a repeated member can't be written with json"""
    d = copy.deepcopy(d)
    for _ in range(R.choice([1, 1, 2])):
        r = R.random()
        if r < .2 and isinstance(d.get("context"), dict): 
            q = d["context"].get("descriptors")
            if isinstance(q, dict): q["profile"] = R.choice(["a3b-pari", "a3b_pair", "", "A3B-pair", "\u00e9", "b14-pair", "%s", "a3a-pair", "a2-pair", "b4-pair", "b2-pair", "a4-pair", 3, None]); continue
        s = spots(d); x, k = R.choice(s); v = x[k]; r = R.random()
        if r < .12: del x[k]
        elif r < .24 and isinstance(x, dict): x[R.choice(BASE)] = copy.deepcopy(v)
        elif r < .34 and isinstance(x, dict): x[R.choice(BASE)] = x.pop(k)
        elif r < .5: y, j = R.choice(s); x[k] = copy.deepcopy(y[j]) if j in (y if isinstance(y, dict) else range(len(y))) else 0
        elif isinstance(v, str): x[k] = R.choice(BASE)
        elif isinstance(v, int): x[k] = R.choice([v + 1, max(0, v - 1), R.choice(EDGE)])
        else: x[k] = R.choice([[], {}, None, 0, "", [v]])
    t = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    if R.random() < .1:
        i = [j for j in range(len(t)) if t[j] == "{" and t[j + 1] == '"']; j = R.choice(i); e = t.index(":", j); t = t[:j + 1] + t[j + 1:e] + ":0," + t[j + 1:]
    elif R.random() < .05: j = R.randrange(len(t)); t = t[:j] + R.choice(['"', "\\", "\x01", "[", "}", "1", ""]) + t[j + 1:]
    return t

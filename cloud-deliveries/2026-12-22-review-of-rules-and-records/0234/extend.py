"""More starts: smaller grants (small), host stops (host), seeded random programs (random). Called by compare.py."""
import collections, copy, json, random
import admit, deval
HOOKS = ("before-quote", "hold", "commit"); OBS = ("ordinary", "linked-exact")
def events(doc):
    a = admit.admit(json.dumps(doc, ensure_ascii=False).encode(), "ordinary")
    if a[0] != "start": return None
    try: r = deval.run(a[1])
    except deval.TooBig: return "capped"
    return [x for x in r["rows"] if x["kind"] == "event"], r["end"]
def with_(doc, W=None, C=None, sched=None, sel=None):
    d = dict(doc); 
    if W is not None: d["grant"] = {"W": W, "C": C}
    if sched: d["context"] = dict(d["context"], schedule=sched)
    if sel: d["selection"] = sel
    return d
def edges(ev, end):
    """grants at the edges: one below the need of an event on either axis, and exactly the need"""
    out = []; w = c = 0
    for e in ev:
        q = e["debit"]
        out += [(w + q[0] - 1, 10**6), (w + q[0], c + q[1])] + ([(10**6, c + q[1] - 1), (w + q[0] - 1, c + q[1] - 1), (w + q[0] - 1, c)] if q[1] else [(w + q[0] - 1, c)])
        w += q[0]; c += q[1]
    return out
def small(a, D, T, rnd):
    n = m = 0
    for p, d in D:
        x = events(d)
        if not x or x[1]["end"] != "return" or d["context"]["schedule"] != "no-external-interruption": continue
        ev, end = x; n += 1; g = edges(ev, end); W, C = end["paid"]
        g = rnd.sample(g, min(len(g), 6 if len(ev) < 400 else 2)) + ([(rnd.randint(0, W), rnd.randint(0, C)) for _ in range(3)] if len(ev) < 400 else [])
        for i, (w, c) in enumerate(g):
            e = rnd.choice(ev); T.check(a.exe, with_(d, w, c, sel=list(e["loc"][:3])), OBS[i % 5 != 0], a.fault, "%s:%s@%d,%d" % (p, d["start"], w, c)); m += 1
    print("returning starts", n, "grant trials", m)
    # full rectangles on the smallest returning programs
    cand = []
    for p, d in D:
        x = events(d)
        if x and x[1]["end"] == "return" and (x[1]["paid"][0] + 2) * (x[1]["paid"][1] + 2) <= 250 and x[1]["paid"][1] > 0: cand.append((p, d, x[1]["paid"]))
    pick = rnd.sample(cand, min(12, len(cand))); k = 0
    for p, d, (W, C) in pick:
        for w in range(W + 2):
            for c in range(C + 2): T.check(a.exe, with_(d, w, c), "linked-exact", a.fault, "%s:%s@%d,%d" % (p, d["start"], w, c)); k += 1
    print("rectangles", len(pick), "grid points", k)
def host(a, D, T, rnd):
    n = 0
    for p, d in D:
        x = events(d)
        if not x or d["context"]["schedule"] != "no-external-interruption": continue
        ev, end = x
        for h in HOOKS:
            e = rnd.choice(ev); s = rnd.choice(ev)
            T.check(a.exe, with_(d, sched={"selection": list(e["loc"][:3]), "after": h, "cause": "power"}, sel=list(s["loc"][:3])), "linked-exact", a.fault, "%s:%s host %s %s" % (p, d["start"], h, e["loc"])); n += 1
    print("host trials", n)
# ---- random programs
class Gen:
    def __init__(s, r):
        s.r = r; s.pool = {}; s.decl = [["a", r.randint(1, 3)], ["b", r.randint(1, 2)], ["Z", 1]][:r.randint(1, 3)]
        s.ch = {"option": 2, "order": 3, "truth": 2, **dict(s.decl)}; ids = {}
        def add(e, key):
            if key in ids: return ids[key]
            l = "q%d" % len(ids); ids[key] = l; s.pool[l] = e; return l
        s.empty = add(["tuple", []], ("t",)); s.none = add(["case", "option", 2, 0, s.empty], ("c", "option", 0, s.empty)) if r.random() < .7 else None
        nums = r.sample([1, 2, 3, 4, 5, 7, 8, 15, 16, 31, 33, 255, 2**40, 2**64 - 1, 2**70 + 3], r.randint(2, 6)) + ([0] if r.random() < .5 else [])
        for x in nums: add(x if x < 2**60 and r.random() < .7 else ["natural", max(1, x.bit_length()), (bin(x)[2:])[::-1]], ("n", x))
        for _ in range(r.randint(1, 8)):
            ls = list(s.pool)
            if r.random() < .4: k = [r.choice(ls) for _ in range(r.randint(1, 3))]; add(["tuple", k], ("t", *k))
            else: c = r.choice(list(s.ch)); j = r.randrange(s.ch[c]); k = r.choice(ls); add(["case", c, s.ch[c], j, k], ("c", c, j, k))
        s.arity = {"d": 1}; 
        for f in ["f", "g", "h"][:r.randint(1, 3)]: s.arity[f] = r.randint(1, 3)
        s.ruled = {f for f in s.arity if f != "d" and r.random() < .6}
    def pattern(s, dep, vs):
        r = s.r
        if r.random() < (.4 if dep == 0 else .55): v = "x%d" % len(vs); vs.append(v); return ["var", v]
        c = r.choice(list(s.ch)); j = r.randrange(s.ch[c])
        return ["con", c, j, []] if r.random() < .35 else ["con", c, j, [s.pattern(dep + 1, vs)]]
    def expr(s, sc, dep, operand=False):
        r = s.r; site = "s%d" % s.n; s.n += 1; k = r.random()
        def put(n): s.S[site] = n; return site
        if dep <= 0 or k < .12: return put(["local", r.choice(sc)]) if r.random() < .65 else put(["literal", r.choice(list(s.pool))])
        sub = lambda o=False: s.expr(sc, dep - 1, o)
        if k < .22:
            i = sub(); return put(["let", i, s.expr(sc + ["%s.%s" % (s.d, site)], dep - 1, operand)])
        if k < .34: return put(["tuple", [sub() for _ in range(r.choice([0, 1, 2, 2, 3]))]])
        if k < .46: c = r.choice(list(s.ch)); return put(["case", c, r.randrange(s.ch[c]), sub()])
        if k < .62 and not operand:
            c = r.choice(list(s.ch)); js = r.sample(range(s.ch[c]), r.randint(0, s.ch[c])); w = sub()
            bs = [[j, s.expr(sc + ["%s.%s.b%d" % (s.d, site, i)], dep - 1)] for i, j in enumerate(js)]
            return put(["case_of", w, c, bs, sub() if len(js) < s.ch[c] or r.random() < .3 else None])
        if k < .80:
            f = r.choice([x for x in s.arity if x != "d" or r.random() < .3]); return put(["call", f, [sub() for _ in range(s.arity[f])]])
        if k < .92:
            x = sub(True); return put(["prim", r.choice(["add", "sub", "compare"]), [x, x if r.random() < .2 else sub(True)]])
        if k < .95: return put(["length", sub(True)])
        return put(["get", sub(True), sub(True)])
    def doc(s, i):
        r = s.r; defs = {}
        for d, k in s.arity.items():
            s.d, s.S, s.n = d, {}, 0; P = ["p%d" % j for j in range(k)]
            if d in s.ruled:
                rules = []
                for q in range(r.randint(1, 4)):
                    vs = []; ps = [s.pattern(0, vs) for _ in P]
                    rules.append({"patterns": ps, "body": s.expr(["%s.r%d.%s" % (d, q, v) for v in vs], r.randint(0, 3)) if vs else s.lit()})
                defs[d] = {"parameters": P, "rules": rules, "sites": s.S}
            else: root = s.expr(["%s.%s" % (d, p) for p in P], r.randint(1, 4)); defs[d] = {"parameters": P, "root": root, "sites": s.S}
        ls = list(s.pool)
        return {"batch": "RND", "start": "R%d" % i, "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
                "pool": s.pool, "admissions": {"h0": r.choice(ls)}, "offered": ["h0"], "grant": {"W": 260, "C": 90}, "declarations": s.decl, "builtin_pool": r.sample(ls, r.randint(0, 2)), "program": {"entry": "d", "definitions": defs}, "selection": ["d", "entry", 1]}
    def lit(s): x = "s%d" % s.n; s.n += 1; s.S[x] = ["literal", s.r.choice(list(s.pool))]; return x
def rand(a, D, T, rnd):
    kinds = collections.Counter()
    for i in range(a.count):
        d = Gen(random.Random("%d/%d" % (a.seed, i))).doc(i); x = events(d); nm = "random %d/%d" % (a.seed, i)
        if x == "capped": kinds["CAPPED (projection too large)"] += 1; continue
        if x is None: T.check(a.exe, d, "ordinary", a.fault, nm); kinds["refused before entry"] += 1; continue
        ev, end = x; kinds[end["end"]] += 1; e = rnd.choice(ev); T.check(a.exe, with_(d, sel=list(e["loc"][:3])), "linked-exact", a.fault, nm)
        g = edges(ev, end)
        for w, c in rnd.sample(g, min(len(g), 3)): e = rnd.choice(ev); T.check(a.exe, with_(d, w, c, sel=list(e["loc"][:3])), "linked-exact", a.fault, nm + "@%d,%d" % (w, c))
        e = rnd.choice(ev); T.check(a.exe, with_(d, sched={"selection": list(e["loc"][:3]), "after": rnd.choice(HOOKS), "cause": "power"}), "ordinary", a.fault, nm + " host")
    print("random programs", a.count, "seed", a.seed, "ends at W=260 C=90", dict(kinds))
def widths(a, D, T, rnd):
    """every pair of a small number set under add, sub, compare; full pay, one work short at several C, each construction short"""
    base = Gen(random.Random("w")).doc(0); xs = [0, 1, 2, 3, 4, 7, 8, 15, 16, 31]; n = 0
    for op in ("add", "sub", "compare"):
        for x in xs:
            for y in xs:
                pool = {"e": ["tuple", []], "x": x}; pool.update({} if x == y else {"y": y}); ly = "x" if x == y else "y"
                d = dict(base, pool=pool, admissions={"h0": "x"}, declarations=[], builtin_pool=[], selection=["d", "r", 1], grant={"W": 1000, "C": 100},
                         program={"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["prim", op, ["i", "j"]], "i": ["local", "d.p"], "j": ["literal", ly]}}}})
                ev, end = events(d); w, c = end["paid"]
                for g in [(w, c), (w, c - 1), (w - 1, 0), (w - 1, 1), (w - 1, c), (w - 1, 100), (3, 0)]: T.check(a.exe, with_(d, *g), "linked-exact", a.fault, "%s %d %d @%s" % (op, x, y, g)); n += 1
    print("width grid trials", n)
def grants(a, D, T, rnd):
    """sufficient-grant claim of PROOFS.md on the reference: exact grant against a larger one, same names, debits, results; pairs shifted"""
    import normal; from run_start import run; n = bad = 0
    for p, d in D:
        x = events(d)
        if not x or x[1]["end"] not in ("return", "failure") or len(x[0]) > 400 or d["context"]["schedule"] != "no-external-interruption": continue
        W, C = x[1]["paid"]; o = []
        for w, c in ((W, C), (W + 11, C + 9003)): r, e = normal.reference(run(a.exe, with_(d, w, c), "linked-exact")[1], "linked-exact"); o.append((r, e, w, c))
        (r1, e1, w1, c1), (r2, e2, w2, c2) = o
        if "result" not in e1: continue                                      # the linked observer refuses this selection before entry
        def shift(r, w, c): return [{**q, "pre": (w - q["pre"][0], c - q["pre"][1]), "post": (w - q["post"][0], c - q["post"][1])} if q["kind"] == "event" else q for q in r]
        ok = shift(r1, w1, c1) == shift(r2, w2, c2) and e1["result"] == e2["result"] and e1["failure"] == e2["failure"] and e1["end"] == e2["end"] and e1["selected"][0] == e2["selected"][0] and (e2["selected"][1][0] - e1["selected"][1][0], e2["selected"][1][1] - e1["selected"][1][1]) == (11, 9003)
        n += 1; bad += not ok
        if not ok: T.bad.append((p, d["start"], "grant pair differs"))
    print("grant pairs on the reference", n, "different", bad)
def go(a, D, T):
    rnd = random.Random(a.seed); {"small": small, "host": host, "random": rand, "widths": widths, "grants": grants}[a.mode](a, D, T, rnd); T.report(a.mode + str(a.fault))

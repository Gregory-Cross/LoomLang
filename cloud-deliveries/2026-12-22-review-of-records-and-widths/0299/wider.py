"""PROPOSED: a small recursive maker for the forms that 0299's maker hardly reaches. Deterministic by seed.

usage: python3 -B wider.py TOOLS EVALUATOR OUT.jsonl FIRST COUNT [--rules] [--get] [--variants N]
Every expression place may hold every form (except a direct analysis under a primitive, which B14 refuses). Widths come from the
machine-word boundaries. Calls may recurse, jump, or never end: the grant ends them. For each program the funded run on the
evaluator gives the events; the variants then cut, stop and sample at a random event, late visits preferred."""
import json, random, sys
import forms
WIDTHS = (1, 1, 2, 3, 4, 7, 8, 15, 16, 30, 31, 32, 33, 34, 62, 63, 64, 65, 66, 96, 127, 128, 129)
CHOICES = {"option": 2, "order": 3, "truth": 2, "c": 2, "w": 12, "é": 1, "": 3}
class Make:
    def __init__(s, seed, rules, get=False):
        s.r = random.Random("0299 wider %d" % seed); s.pool = {}; s.content = {}; s.last = 5; s.n = 0; s.rules = rules; s.get = get; s.defs = {}
        s.put(["tuple", []], "empty"); s.put(["case", "option", 2, 0, "empty"], "none")
        r = s.r; names = ["main"] + ["f%d" % i for i in range(r.choice((0, 1, 1, 2, 3)))]
        s.shape = {n: ["p%d" % i for i in range(1 if n == "main" else r.choice((1, 1, 2, 3, 5)))] for n in names}
        s.ruled = {n for n in names[1:] if rules and r.random() < .7}
        s.heads = {}
        for n in sorted(s.ruled):
            s.heads[n] = []
            for i in range(r.choice((1, 2, 2, 3, 4))): xs = []; s.heads[n].append(([s.pattern(xs, 0) for _ in s.shape[n]], xs))
        for n in names: s.define(n)
        s.input = s.value(r.choice((0, 4, 4)))
    def put(s, v, name=None):
        k = json.dumps(["natural", int(v[2][::-1], 2)] if isinstance(v, list) and v[0] == "natural" else v if isinstance(v, list) else ["natural", v])
        if k not in s.content: s.content[k] = name or "v%d" % len(s.pool); s.pool[s.content[k]] = v
        return s.content[k]
    def natural(s):
        r = s.r
        if r.random() < .3: n = max(0, s.last + r.choice((-1, 0, 1, 1 << max(0, s.last.bit_length() - 2))))
        else:
            w = r.choice(WIDTHS); n = r.choice(((1 << w) - 1, 1 << (w - 1), r.getrandbits(w) | 1 << (w - 1), 0 if w == 1 else 1))
        s.last = n; return s.put(["natural", n.bit_length(), bin(n)[2:][::-1]] if n and r.random() < .3 else n)
    def value(s, depth):
        r = s.r; k = r.random()
        if depth == 0 or k < .4: return s.natural()
        if k < .6: return s.put(["tuple", [s.value(depth - 1) for _ in range(r.choice((0, 1, 2, 3, 4)))]])
        c = r.choice(("option", "option", "c", "order", "w", "")); return s.put(["case", c, CHOICES[c], r.randrange(CHOICES[c]), s.value(depth - 1)])
    def site(s, d, node): s.n += 1; k = "s%d" % s.n; s.sites[k] = node; return k
    def pattern(s, names, depth):
        r = s.r
        if r.random() < (.45 if depth else .3) or depth > 2: names.append("x%d" % len(names)); return ["var", names[-1]]
        c = r.choice(("option", "option", "c", "order")); return ["con", c, r.randrange(CHOICES[c]), [] if r.random() < .25 else [s.pattern(names, depth + 1)]]
    def fit(s, d, p, e):
        """An argument that the pattern p takes."""
        return e() if p[0] == "var" else s.site(d, ["case", p[1], p[2], s.fit(d, p[3][0], e) if p[3] else s.site(d, ["tuple", [e()] if s.r.random() < .4 else []])])
    def define(s, d):
        s.sites = {}; r = s.r; out = {"parameters": s.shape[d], "sites": s.sites}
        if d in s.ruled:
            out["rules"] = []
            for i, (ps, xs) in enumerate(s.heads[d]): out["rules"].append({"patterns": ps, "body": s.expr(d, ["%s.r%d.%s" % (d, i, x) for x in xs], r.choice((1, 2, 3)), False, True)})
        else: out["root"] = s.expr(d, ["%s.%s" % (d, p) for p in s.shape[d]], r.choice((2, 3, 3, 4)), False, True)
        s.defs[d] = out
    def expr(s, d, scope, depth, bare, tail):
        """bare: under a primitive, where no analysis may stand, also not through let bodies. tail: in whole-result place."""
        r = s.r; e = lambda b=False, t=False, sc=scope: s.expr(d, sc, depth - 1, b, t)
        if bare and depth > 0 and r.random() < .55:                    # numbers under a primitive, or wrong kinds win everywhere
            if depth == 1 or r.random() < .4: return s.site(d, ["literal", s.natural()])
            a = e(True); return s.site(d, ["prim", r.choice(("add", "add", "sub")), [a, a if r.random() < .1 else e(True)]])
        if depth <= 0 or r.random() < .08: return s.site(d, ["local", r.choice(scope)] if scope and r.random() < .6 else ["literal", s.natural() if r.random() < .6 else s.value(2)])
        k = r.choices(("let", "tuple", "case", "case_of", "prim", "length", "get", "call"), (2, 3, 2.5, 0 if bare else 4 if tail else 2.5, 4, 1, 1.5, 3))[0]
        if k == "let":
            a = e(); s.n += 1; l = "s%d" % s.n; s.sites[l] = None; b = s.expr(d, scope + [d + "." + l], depth - 1, bare, tail); s.sites[l] = ["let", a, b]; return l
        if k == "tuple": return s.site(d, ["tuple", [e() for _ in range(r.choice((0, 1, 2, 2, 3, 4, 6)))]])
        if k == "case": c = r.choice(("option", "option", "c", "order", "w", "é", "")); return s.site(d, ["case", c, r.randrange(CHOICES[c]), e()])
        if k == "prim": a = e(True); return s.site(d, ["prim", r.choice(("add", "sub", "compare", "compare")), [a, a if r.random() < .1 else e(True)]])
        if k == "length": return s.site(d, ["length", e(True)])
        if k == "get" and s.get and r.random() < .8:                     # a position that is there, or just not
            m = r.choice((1, 2, 3, 4, 5, 9)); return s.site(d, ["get", s.site(d, ["tuple", [e() if m < 5 else s.site(d, ["literal", s.natural()]) for _ in range(m)]]), s.site(d, ["literal", s.put(r.randrange(m + 1))])])
        if k == "get": return s.site(d, ["get", e(True), e(True)])
        if k == "call":
            far = [n for n in s.shape if n > d and n != "main"] if d != "main" else [n for n in s.shape if n != "main"]
            t = d if (tail and r.random() < .5) or not far or r.random() < .1 else r.choice(far)
            if t == d and not tail and r.random() < .7: return e(bare, False)
            if r.random() < .03: t = r.choice(sorted(s.shape))
            if t in s.ruled and r.random() < .8: return s.site(d, ["call", t, [s.fit(d, p, e) for p in r.choice(s.heads[t])[0]]])
            return s.site(d, ["call", t, [e() for _ in s.shape[t]]])
        s.n += 1; l = "s%d" % s.n; s.sites[l] = None; c = r.choice(("option", "option", "option", "order", "c", "truth", "w", "")); m = CHOICES[c]
        a = e(); js = r.sample(range(m), r.randrange(0, min(m, 3) + 1)); arms = [[j, s.expr(d, scope + ["%s.%s.b%d" % (d, l, i)], depth - 1, False, tail)] for i, j in enumerate(js)]
        s.sites[l] = ["case_of", a, c, arms, None if len(js) == m and r.random() < .7 else e(False, tail)]; return l
    def document(s, seed, profile):
        pool = dict(s.pool)
        return {"batch": "wider", "start": "w%d" % seed, "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P%d" % seed, "schedule": "no-external-interruption", "scope": "serial-root"},
            "pool": pool, "admissions": {"h": s.input}, "offered": ["h"], "grant": {"W": 700, "C": 600}, "declarations": [[c, n] for c, n in CHOICES.items() if c not in ("option", "order", "truth")],
            "program": {"entry": "main", "definitions": s.defs}, "selection": ["main", "entry", 1], "builtin_pool": ["none", "empty"][:s.r.randrange(3)]}
def variants(d, events, r, count):
    """events: ([definition, occurrence], visit, row, W, C, status) of the funded run."""
    out = []; late = [e for e in events if e[1] > 1]; pick = lambda: r.choice(late if late and r.random() < .5 else events)
    before = {}; w = c = 0
    for e in events:
        before[(tuple(e[0]), e[1])] = (w, c)
        if e[5] == "commit": w += e[3]; c += e[4]
    for i in range(count):
        x = json.loads(json.dumps(d)); x["start"] += "v%d" % i; e = pick(); W, C = before[(tuple(e[0]), e[1])]; k = i % 6; ask = (e[3] or 0, e[4] or 0)
        if k == 0: x["grant"] = {"W": w, "C": c}
        elif k == 1: x["grant"] = {"W": max(0, W + ask[0] - r.choice((1, 1, 2, 5))), "C": C + ask[1]}
        elif k == 2: x["grant"] = {"W": W + ask[0] + r.choice((0, 7)), "C": max(0, C + ask[1] - r.choice((1, 1, 2)))}
        elif k == 3: x["grant"] = {"W": max(0, W + ask[0] - 1), "C": max(0, C + ask[1] - r.choice((1, 2, 40)))}
        else: x["context"]["schedule"] = {"selection": [*e[0], e[1] if k == 4 or r.random() < .7 else e[1] + 99], "after": r.choice(("before-quote", "hold", "commit")), "cause": "host é"}
        s = pick(); x["selection"] = [*s[0], s[1] if r.random() < .9 else s[1] + 1]; out.append(x)
    return out
def deep(d, rec, bound):
    """The committed work before the first event in a frame deeper than bound, or None. A self tail call keeps the depth."""
    defs = d["program"]["definitions"]; tail = {n: forms.tails(v) for n, v in defs.items()}; depth = {1: 1}
    for x in rec:
        if x["kind"] != "private-event" or x["occurrence"] == "entry": continue
        if depth[x["activation"]] > bound: return x["initial"][0] - x["balances_before"][0]
        n = defs[x["definition"]]["sites"][x["occurrence"]]
        if n[0] == "call" and "commit" in x["terminal"]:
            depth[[z for z in x["fragments"] if z["phase"] == "Stage"][0]["activation"]] = depth[x["activation"]] + (0 if n[1] == x["definition"] and x["occurrence"] in tail[n[1]] else 1)
def funded(run, exe, d, bound=50):
    """The run with the largest grant that keeps the frames within bound: the image stops at 64, the evaluator does not."""
    for w in (150, 600, 2500, 9000):
        d["grant"] = {"W": w, "C": 100000}; code, rec, err, _ = run(exe, d, "ordinary")
        if code or len(rec) < 2: return code, rec, err
        cut = deep(d, rec, bound)
        if cut is not None: d["grant"]["W"] = cut; return run(exe, d, "ordinary")[:3]
        if "work" not in json.dumps(rec[-1]["projection"].get("stop")) or len(rec) > 350: return code, rec, err
    return code, rec, err
if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1]); from run_start import run
    first, count = int(sys.argv[4]), int(sys.argv[5]); n = int(sys.argv[sys.argv.index("--variants") + 1]) if "--variants" in sys.argv else 6; codes = {}
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        for seed in range(first, first + count):
            m = Make(seed, "--rules" in sys.argv, "--get" in sys.argv); d = m.document(seed, "a3b-pair" if any("rules" in v for v in m.defs.values()) or "case_of" in json.dumps(m.defs) else m.r.choice(("a3a-pair", "a3b-pair")))
            code, rec, err = funded(run, sys.argv[2], d); codes[code, err[:90] if code else ""] = codes.get((code, err[:90] if code else ""), 0) + 1; docs = [d]
            if code == 0 and len(rec) > 1: docs += variants(d, forms.rows(rec), m.r, n)
            for x in docs: f.write(json.dumps({"text": json.dumps(x, ensure_ascii=False, separators=(",", ":")), "status": "?"}, ensure_ascii=False) + "\n")
    print(count, "programs;", "exits of the funded run:", codes)

"""drawn.py OLD NEW a3b-pair|a4-pair FIRST LAST : draws starts FIRST..LAST-1 and compares two evaluators, record, exit and message, byte for byte.
Each start runs with ample budget under both observers; then, from its own payments, with three budgets that end inside the run; then once stopped from outside
or with a planted slip in the document."""
import collections, concurrent.futures as cf, json, os, random, subprocess, sys
OLD, NEW, KIND, A, B = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
OBS = ("ordinary", "linked-exact"); SEVEN = ["mul", "divmod", "shl", "shr", "and", "or", "xor"]
ODD = ["a", "A", "\u00e9", "e\u0301", "~", "/", "~1", " ", "\x7f", "\u6570", "\U0001d54a", "0", "x" * 70]
class Draw:
    def __init__(s, seed):
        s.r = random.Random("%s/%d/reader" % (KIND, seed)); s.pool = {"k0": 0, "k1": 1}; s.have = {0: "k0", 1: "k1"}; s.odd = s.r.random() < .4; s.n = 0; s.width = s.r.choice([3, 3, 9, 33, 64, 130])
    def name(s):
        s.n += 1; return ("".join(s.r.choice(ODD) for _ in range(s.r.randrange(1, 5))) if s.odd else "n") + str(s.n)
    def number(s):
        r = s.r; v = r.choice([r.randrange(4), r.getrandbits(s.width), max(0, (1 << r.choice([29, 30, 31, 59, 60, 61, 62, 63, 64, 90])) + r.randrange(-2, 3)), max(0, 10 ** r.choice([1, 9, 18, 27]) + r.randrange(-1, 2))])
        if v not in s.have: s.have[v] = "v%d" % len(s.have); s.pool[s.have[v]] = v if v < 2 ** 53 and r.random() < .7 else ["natural", v.bit_length() or 1, bin(v)[:1:-1]]
        return s.have[v]
    def expr(s, sites, env, depth, own, small=False):
        """Puts an expression into sites and gives its name. env: what can be read here."""
        r, me = s.r, s.name(); sites[me] = None; sub = lambda **k: s.expr(sites, env, depth - 1, own, **k)
        k = r.random()
        if depth <= 0 or k < .16:
            sites[me] = ["local", r.choice(env)] if env and r.random() < .6 else ["literal", ("k%d" % r.randrange(2)) if small else s.number() if r.random() < .93 else r.choice(["unit", "none"])]
        elif k < .50:
            op = r.choice(["add", "sub", "compare"] + (SEVEN * 2 if KIND == "a4-pair" else []))
            sites[me] = ["prim", op, [sub(), s.lit(sites, r.randrange(9)) if op == "shl" else sub()]]
        elif k < .60: sites[me] = ["tuple", [sub() for _ in range(r.randrange(1, 5))]]
        elif k < .68: sites[me] = ["get", sub(), s.lit(sites, r.randrange(3))]
        elif k < .72: sites[me] = ["length", sub()]
        elif k < .84:
            i = sub(); b = s.expr(sites, env + [own + "." + me], depth - 1, own); sites[me] = ["let", i, b]
        elif k < .90: sites[me] = ["case", *r.choice([("ch", 0), ("ch", 1), ("ch", 2), ("Ch", 1)]), sub()]
        elif k < .97:
            c = s.name(); sites[c] = ["prim", "compare", [sub(), sub()]]
            sites[me] = ["case_of", c, "order", [[j, sub()] for j in r.sample(range(3), r.randrange(1, 4))], sub()]
        else: sites[me] = ["call", "help", [sub(), sub()]]
        return me
    def lit(s, sites, v):
        me = s.name(); 
        if v not in s.have: s.have[v] = "v%d" % len(s.have); s.pool[s.have[v]] = v
        sites[me] = ["literal", s.have[v]]; return me
    def start(s):
        r = s.r; defs = {}
        sites = {}; root = s.expr(sites, ["main.p"], r.randrange(2, 6), "main"); defs["main"] = dict(parameters=["p"], root=root, sites=sites)
        sites = {}; none = s.expr
        defs["help"] = None; root = s.leafy(sites); defs["help"] = dict(parameters=["q", "w"], root=root, sites=sites)
        if r.random() < .35:       # a counted loop before the rest
            m = r.randrange(0, 40); w = defs["loop"] = dict(parameters=["i", "s"], root="look", sites={"look": ["case_of", "t", "order", [[1, "done"]], "again"], "t": ["prim", "compare", ["i1", "z"]], "i1": ["local", "loop.i"], "z": ["literal", "k0"], "done": ["local", "loop.s"],
                "again": ["call", "loop", ["less", "more"]], "less": ["prim", "sub", ["i2", "o"]], "i2": ["local", "loop.i"], "o": ["literal", "k1"], "more": ["prim", r.choice(["add"] + (["mul", "xor", "or"] if KIND == "a4-pair" else [])), ["s1", "i3"]], "s1": ["local", "loop.s"], "i3": ["local", "loop.i"]})
            x = defs["main"]["sites"]; x["L0"] = ["tuple", ["L1", defs["main"]["root"]]]; x["L1"] = ["call", "loop", [s.lit(x, m), "L2"]]; x["L2"] = ["literal", "k1"]; defs["main"]["root"] = "L0"
        if r.random() < .35:       # a function given by rules, sometimes without a rule that fits
            f = defs["rule"] = dict(parameters=["q"], rules=[dict(patterns=[["con", "ch", 0, [["var", "x"]]]], body="a")] + ([dict(patterns=[["con", "ch", 1, [["var", "y"]]]], body="b")] if r.random() < .8 else []), sites={"a": ["local", "rule.r0.x"]})
            if len(f["rules"]) > 1: f["sites"]["b"] = ["local", "rule.r1.y"]
            x = defs["main"]["sites"]; x["R0"] = ["tuple", ["R1", defs["main"]["root"]]]; x["R1"] = ["call", "rule", ["R2"]]; x["R2"] = ["case", "ch", r.randrange(2), s.lit(x, 1)]; defs["main"]["root"] = "R0"
        s.pool.update(unit=["tuple", []], none=["case", "option", 2, 0, "unit"])
        given = r.choice([s.number(), "none", "unit"]) if r.random() < .2 else s.number(); used = json.dumps(defs)
        return dict(batch="r", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=KIND), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
            pool=s.pool, admissions={"h": given}, offered=["h"], grant=dict(W=10**7, C=10**6), declarations=[["ch", 3], ["Ch", 2]], program=dict(entry="main", definitions=defs), selection=["main", defs["main"]["root"], 1], builtin_pool=["unit", "none"])
    def leafy(s, sites):
        a, b, c, d = (s.name() for _ in range(4)); op = s.r.choice(["add", "sub", "compare"] + (SEVEN if KIND == "a4-pair" else [])); 
        if op == "shl": op = "shr"
        sites[a] = ["prim", op, [b, c]]; sites[b] = ["local", "help.q"]; sites[c] = ["local", "help.w"]; return a
def ask(image, d, o):
    raw = d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False).encode()
    try: p = subprocess.run([image, "r/s", o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=20); return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: return "slow", b"", b""
def one(j):
    D = Draw(j); r = D.r; d = D.start(); tally = collections.Counter(starts=1); bad = []
    def both(doc, o, what):
        x, y = ask(OLD, doc, o), ask(NEW, doc, o); tally["pairs"] += 1; end = x[0]
        if end == "slow" or y[0] == "slow": tally["SLOW"] += 1; return x
        if end == 0:
            last = json.loads(x[1].splitlines()[-1]); p = last.get("projection") or {}
            end = "pre-entry" if last["kind"] == "pre-entry" else "returned" if "result" in p else "failed" if "failure" in p else "stopped"
        tally["%s: %s" % (what, end)] += 1
        if x[:2] != y[:2]: bad.append((j, o, what, x[0], y[0]))
        elif x[2] != y[2]: tally["other words on standard error"] += 1; bad.append((j, o, what, x[2][-200:], y[2][-200:]))
        return x
    whole = [both(d, o, "ample") for o in OBS][0]
    paid = []
    if whole[0] == 0:
        for l in whole[1].splitlines():
            e = json.loads(l)
            if isinstance(e.get("committed_pair"), list) and e.get("site"): paid.append(e)
    if paid:
        tally["events"] += len(paid)
        for n in range(3):
            w, c = map(int, r.choice(paid)["committed_pair"]); e = json.loads(json.dumps(d)); q = r.choice(paid); e["selection"] = [q["definition"], q["occurrence"], q.get("visit", 1)]; e["grant"] = dict(W=max(0, w - r.randrange(2)), C=c + r.randrange(2)); both(e, OBS[n % 2], "short budget")
        e = json.loads(json.dumps(d)); x = r.choice(paid)
        if r.random() < .6: e["context"]["schedule"] = dict(after=r.choice(["before-quote", "hold", "commit"]), cause="t\u00e9~/", selection=[x["definition"], x["occurrence"], x.get("visit", 1)]); both(e, r.choice(OBS), "outside stop")
        else:
            f = r.choice(list(e["program"]["definitions"].values())); k = r.choice(list(f["sites"])); y = f["sites"]
            slip = r.randrange(4)
            if slip == 0: del y[k]
            elif slip == 1: y[k] = ["local", "main.nobody"]
            elif slip == 2: y[k] = ["prim", "plus", ["a", "b"]]
            else: y[k] = y[k][:-1]
            both(e, r.choice(OBS), "slip")
    return tally, bad
total, faults = collections.Counter(), []
with cf.ThreadPoolExecutor(2) as pool:
    for t, b in pool.map(one, range(A, B)): total += t; faults += b
print(KIND, A, B, json.dumps(total, sort_keys=True)); print("DIFFER", len(faults), faults[:3])

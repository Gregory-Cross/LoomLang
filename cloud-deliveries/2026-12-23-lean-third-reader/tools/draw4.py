#!/usr/bin/env python3
"""draw.py SEED COUNT > FILE : start documents of edition 3, one per line, drawn at random.

Most are right; about one in six gets one fault of the document or a ground against entry. Written for this review from
PROGRAM-INPUT.md and the edition's page, without the contributor's generator."""
import json, random, sys
R = random.Random(int(sys.argv[1]))
NEW = ["and", "or", "xor", "shl", "shr"]
CH = {"option": 2, "order": 3, "truth": 2}

class Pool:
    def __init__(s): s.of, s.entries = {}, {}
    def put(s, e):
        k = json.dumps(e)
        if k not in s.of:
            s.of[k] = R.choice(["v", "w", "é", "数"]) + str(len(s.of)); s.entries[s.of[k]] = e
        return s.of[k]
    def value(s, ch, depth, want=None):
        """a label; `want` is "nat", "tuple", a choice, or None"""
        if want == "tuple": return s.put(["tuple", [s.value(ch, max(0, depth - 1), "nat" if R.random() < .7 else None) for _ in range(R.randrange(5))]])
        if want in ch: return s.put(["case", want, ch[want], R.randrange(ch[want]), s.value(ch, max(0, depth - 1), R.choice(["nat", None]))])
        if want == "nat": depth = 0
        c = R.random()
        if depth == 0 or c < .55:
            n = R.choice([0, 1, 2, 3, R.randrange(20), R.randrange(300), R.getrandbits(R.choice([30, 64, 200]))])
            if R.random() < .2:
                b = bin(n)[2:][::-1]
                e = ["natural", len(b), b]
                if json.dumps(n) in s.of: return s.of[json.dumps(n)]
                s.of[json.dumps(n)] = l = "b" + str(len(s.of)); s.entries[l] = e
                return l
            return s.put(n)
        if c < .8: return s.put(["tuple", [s.value(ch, depth - 1) for _ in range(R.randrange(4))]])
        n = R.choice(list(ch)); return s.put(["case", n, ch[n], R.randrange(ch[n]), s.value(ch, depth - 1)])

class Def:
    def __init__(s, g, name, arity):
        s.g, s.name, s.sites, s.count = g, name, {}, 0
        s.params = [f"p{i}" for i in range(arity)]
    def site(s): s.count += 1; return f"s{s.count}"
    def expr(s, scope, d, operand=False, want=None):
        """the site of a new expression; as an operand of a primitive never an analysis. `want` is only aimed at, most of the time"""
        if R.random() < .12: want = None
        o, g = s.site(), s.g
        kinds = ["local"] * 3 + ["literal"] * 2
        if d > 0: kinds = ["local", "literal", "add", "add", "sub", "compare", "length", "get", "tuple", "case", "let", "call", "call", "case_of", "case_of"]
        fit = [x for x, t in scope if t == want]
        if want == "nat": kinds = ["literal"] + ["local"] * 3 * bool(fit) + (["add", "add", "sub", "length", "get", "let", "case_of", "call"] if d > 0 else [])
        elif want == "tuple": kinds = ["literal"] + ["local"] * 3 * bool(fit) + (["tuple"] * 3 + ["let", "case_of"] if d > 0 else [])
        elif want: kinds = ["literal"] + ["local"] * bool(fit) + (["compare"] * 3 if want == "order" and d > 0 else ["case"] * 3 if d > 0 else [])
        if operand: kinds = [k for k in kinds if k != "case_of"]
        k = R.choice(kinds)
        if k == "local" and not scope: k = "literal"
        e = lambda want=None, op=False: s.expr(scope, d - 1, op, want)
        if k == "local": n = ["local", R.choice(fit if want and fit else [x for x, _ in scope])]
        elif k == "literal": n = ["literal", g.pool.value(g.ch, 2, want)]
        elif k in ("add", "sub", "compare"):
            a = e("nat", True); n = ["prim", R.choice(NEW) if R.random() < .75 else k, [a, a if R.random() < .1 else e("nat", True)]]
        elif k == "length": n = ["length", e("tuple", True)]
        elif k == "get": n = ["get", e("tuple", True), s.small(e)]
        elif k == "tuple": n = ["tuple", [e() for _ in range(R.randrange(4))]]
        elif k == "case":
            c = want if want in g.ch else R.choice(list(g.ch)); n = ["case", c, R.randrange(g.ch[c]), e()]
        elif k == "let":
            t = R.choice(["nat", "tuple", None]); a = e(t); n = ["let", a, s.expr([(f"{s.name}.{o}", t)] + scope, d - 1, operand, want)]
        elif k == "call":
            f = R.randrange(len(g.ar)); m = g.ar[f]
            if m == 0: n = ["literal", g.pool.value(g.ch, 2)]
            else: n = ["call", g.names[f], [e(t) for t in g.sorts[g.names[f]]]]
        else:
            c = R.choice(list(g.ch) + ["order", "option"]); js = list(range(g.ch[c])); R.shuffle(js)
            cut = R.randrange(len(js) + 1); arms = js[:cut]
            els = None if cut == len(js) and R.random() < .7 else True
            sub = s.expr(scope, d - 1, False, c)
            arms = [[j, s.expr([(f"{s.name}.{o}.b{i}", None)] + scope, d - 1, False, want)] for i, j in enumerate(arms)]
            n = ["case_of", sub, c, arms, e(want) if els else None]
        s.sites[o] = n; return o
    def small(s, e):
        if R.random() < .4: return e("nat", True)
        o = s.site(); s.sites[o] = ["literal", s.g.pool.put(R.randrange(4))]; return o
    def pattern(s, xs, d):
        if d == 0 or R.random() < .5:
            x = f"x{len(xs)}"; xs.append(x); return ["var", x]
        c = R.choice(list(s.g.ch)); return ["con", c, R.randrange(s.g.ch[c]), [s.pattern(xs, d - 1)] if R.random() < .7 else []]

class Gen: pass
def draw(i):
    g = Gen(); g.pool, g.ch = Pool(), dict(CH)
    g.decl = {n: R.randrange(1, 5) for n in R.sample(["list", "tree", "farbe", "ß"], R.randrange(3))}
    g.ch.update(g.decl)
    g.names = R.sample(["main", "go", "f", "g", "hé"], R.randrange(1, 4)); g.ar = [1] + [R.choice([0, 1, 1, 2, 3]) for _ in g.names[1:]]
    g.sorts = {n: [R.choice(["nat", "nat", "tuple", "option", None]) for _ in range(a)] for n, a in zip(g.names, g.ar)}
    defs = {}
    for name, ar in zip(g.names, g.ar):
        d = Def(g, name, ar)
        if defs and R.random() < .45:
            rules = []
            for r in range(R.randrange(1, 4)):
                xs = []; ps = [d.pattern(xs, 2) for _ in range(ar)]
                rules.append({"patterns": ps, "body": d.expr([(f"{name}.r{r}.{x}", None) for x in xs], 2)})
            defs[name] = {"parameters": d.params, "sites": d.sites, "rules": rules}
        else:
            root = d.expr([(f"{name}.{p}", t) for p, t in zip(d.params, g.sorts[name])], R.choice([1, 2, 3, 4]))
            defs[name] = {"parameters": d.params, "sites": d.sites, "root": root}
        if R.random() < .5: d.sites = defs[name]["sites"] = dict(R.sample(list(d.sites.items()), len(d.sites)))
    inp = g.pool.value(g.ch, 3, g.sorts[g.names[0]][0])
    if R.random() < .3: g.pool.value(g.ch, 2)
    ana = any(n[0] == "case_of" for d in defs.values() for n in d["sites"].values()) or any("rules" in d for d in defs.values())
    place = lambda: (lambda n: [n, R.choice([o for o, s in defs[n]["sites"].items() if s[0] not in ("let", "case_of")] + (["entry"] if n == g.names[0] else [])  or ["entry"]), R.choice([1, 1, 1, 2, 3])])(R.choice(g.names))
    sched = "no-external-interruption"
    if R.random() < .25:
        sched = {"selection": place(), "after": R.choice(["before-quote", "hold", "commit"]), "cause": R.choice(["stop", "Strom weg", "停"])}
    big = R.random() < .6
    grant = {"W": R.choice([250, 120]) if big else R.randrange(120), "C": 3000 if big else R.randrange(40)}
    reserved = R.sample(list(g.pool.entries), min(len(g.pool.entries), R.randrange(3)))
    doc = {"batch": "D", "start": f"d{i}", "context": {"admission": "A", "admission_map": "M", "build": R.choice(["B", "ü\U0001F600"]),
           "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b",
           "program": "P", "schedule": sched, "scope": "serial-root"}, "pool": g.pool.entries, "admissions": {"h": inp}, "offered": ["h"],
           "grant": grant, "declarations": g.decl if R.random() < .5 else [[n, k] for n, k in g.decl.items()],
           "program": {"entry": g.names[0], "definitions": defs}, "selection": place(), "builtin_pool": reserved}
    if R.random() < .16: fault(doc, g, defs)
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":"))

def fault(doc, g, defs):
    d = defs[R.choice(g.names)]; sites = d["sites"]; o = R.choice(list(sites)); k = R.randrange(14)
    if k == 0: del doc[R.choice(list(doc))]
    elif k == 1: doc["more"] = 1
    elif k == 2: sites["unreached"] = ["literal", next(iter(doc["pool"]))]
    elif k == 3: sites[o] = ["local", "nobody.x"]
    elif k == 4: sites[o] = ["case_of", R.choice(list(sites)), "order", [[0, o], [0, o]], None]
    elif k == 5: doc["declarations"] = [["option", 2], ["list", 1], ["list", 2]]
    elif k == 6: doc["pool"]["again"] = 1; doc["pool"]["once"] = 1
    elif k == 7: doc["pool"]["bad"] = ["case", "nochoice", 2, 5, next(iter(doc["pool"]))]; doc["builtin_pool"] = ["bad"]
    elif k == 8: del doc["grant"][R.choice("WC")]
    elif k == 9: doc["selection"] = R.choice([["main", "entry", 0], ["x", "y", 1], [g.names[0], "nosite", 0]])
    elif k == 10: doc["context"]["descriptors"][R.choice(["canonical", "hash", "profile"])] = "K1"
    elif k == 11: doc["offered"] = ["other"]
    elif k == 12:
        l = [s for s in sites.values() if s[0] == "case"]
        if l: R.choice(l)[2] = 9
        else: doc["grant"]["W"] = "9"
    else:
        l = [s for s in sites.values() if s[0] == "case_of"]
        if l: s = R.choice(l); s[2] = "nochoice"
        else: doc["pool"]["loop"] = ["tuple", ["loop"]]

for i in range(int(sys.argv[2])): print(draw(i))

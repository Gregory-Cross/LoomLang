"""python3 drawn.py EVALUATOR [HOW_MANY] [SEED]: programs drawn at random, half for edition 3 and half for 4; each once as it is and once with new names of definitions,
sites, parameters, variables and choices (also in the input), its definitions in another order and one to three more. Compared: the end, the value but for the names of
choices, and for each event its kind, visit, price and balance, for both observers. Then the same with one condition broken, to see that the comparison can fail."""
import collections, copy, json, random, re, subprocess, sys
EV = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 200; rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 160)
OPS = {3: ["add", "sub", "compare"], 4: ["add", "sub", "compare", "mul", "divmod", "shr", "and", "or", "xor"]}
BUILT = {"option": 2, "order": 3, "truth": 2}
class Draw:
    def __init__(self, edition):
        self.ops = OPS[edition]; self.choices = {**BUILT, "leaf": 1, "shape": 3}; self.pool = {"empty": ["tuple", []]}; self.values = {"⟨⟩": "empty"}; self.defs = {}
        self.names = ["main"] + ["f%d" % i for i in range(rng.randint(1, 3))]; self.arity = {n: 1 if n == "main" else rng.randint(1, 3) for n in self.names}
        self.ruled = {n for n in self.names[1:] if rng.random() < .35}
        for n in self.names: self.defs[n] = self.definition(n)
    def value(self, depth=0):
        """A name of the pool for a drawn value; equal values share one name."""
        k = rng.random()
        if depth > 2 or k < .5: n = rng.choice([0, 1, 2, 3, 5, 9, 255, 10**12]); key, body = str(n), n
        elif k < .7: parts = [self.value(depth + 1) for _ in range(rng.randint(0, 3))]; key, body = "⟨" + ",".join(parts) + "⟩", ["tuple", parts]
        else: c = rng.choice(list(self.choices)); j = rng.randrange(self.choices[c]); p = self.value(depth + 1) if rng.random() < .6 else "empty"; key, body = f"{c}.{j}({p})", ["case", c, self.choices[c], j, p]
        if key == "⟨⟩": return "empty"
        if key not in self.values: self.values[key] = "v%d" % len(self.pool); self.pool[self.values[key]] = body
        return self.values[key]
    def pattern(self, d, r, env, depth=0):
        if depth > 1 or rng.random() < .4: v = "p%d" % len(env); env.append(f"{d}.r{r}.{v}"); return ["var", v]
        c = rng.choice(list(self.choices)); return ["con", c, rng.randrange(self.choices[c]), [self.pattern(d, r, env, depth + 1)] if rng.random() < .7 else []]
    def definition(self, d, only=None):
        sites = {}; self.count = 0; params = ["x%d" % i for i in range(self.arity[d])]; callable_ = self.names if only is None else only
        def new(e): s = "s%d" % self.count; self.count += 1; sites[s] = e; return s
        def expr(env, depth, operand=False):
            k = rng.random()
            if depth <= 0 or k < .2: return new(["local", rng.choice(env)] if env and rng.random() < .7 else ["literal", self.value()])
            go = lambda o=False: expr(env, depth - 1, o)
            if k < .45: a = go(True); return new(["prim", rng.choice(self.ops), [a, a if rng.random() < .05 else go(True)]])
            if k < .55: return new(["tuple", [go() for _ in range(rng.randint(0, 3))]])
            if k < .65: c = rng.choice(list(self.choices)); return new(["case", c, rng.randrange(self.choices[c]), go()])
            if k < .72: return new(["length", go(True)])
            if k < .8: return new(["get", go(True), go(True)])
            if k < .9:
                f = rng.choice(callable_) if callable_ else None
                if f is None: return new(["literal", self.value()])
                if f == "main" and rng.random() < .8 and len(callable_) > 1: f = rng.choice(callable_[1:])
                return new(["call", f, [go() for _ in range(self.arity[f])]])
            if operand: return new(["literal", self.value()])
            me = new(None)
            if k < .94: a = go(); sites[me] = ["let", a, expr(env + [f"{d}.{me}"], depth - 1)]; return me
            c = rng.choice(["order", *self.choices]); tags = rng.sample(range(self.choices[c]), rng.randint(1, self.choices[c])); subject = new(["prim", "compare", [go(True), go(True)]]) if c == "order" else go(True)
            arms = [[j, expr(env + [f"{d}.{me}.b{i}"], depth - 1)] for i, j in enumerate(tags)]
            sites[me] = ["case_of", subject, c, arms, None if len(tags) == self.choices[c] and rng.random() < .5 else go()]; return me
        if d in self.ruled:
            rules = []
            for r in range(rng.randint(1, 3)):
                env = []; heads = [self.pattern(d, r, env) for _ in params]; rules.append({"patterns": heads, "body": expr(env, 2)})
            return {"parameters": params, "rules": rules, "sites": sites}
        root = expr([f"{d}.{p}" for p in params], 4 if d == "main" else 3); return {"parameters": params, "root": root, "sites": sites}
    def document(self, edition):
        x = self.value(); s = [(d, o) for d in self.defs for o in self.defs[d]["sites"]]; at = rng.choice(s)
        schedule = "no-external-interruption" if rng.random() < .75 else {"selection": [*rng.choice([p for p in s if self.defs[p[0]]["sites"][p[1]][0] not in ("let", "case_of")]), rng.randint(1, 2)], "after": rng.choice(["before-quote", "hold", "commit"]), "cause": "enough"}
        w, c = rng.choice([(700, 300)] * 3 + [(rng.randint(1, 150), 300), (700, rng.randint(0, 9))])
        return {"batch": "drawn", "start": "one", "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair" if edition == 3 else "a4-pair"},
            "export": "b", "program": "P0", "schedule": schedule, "scope": "serial-root"}, "pool": self.pool, "admissions": {"input": x}, "offered": ["input"], "grant": {"W": w, "C": c},
            "declarations": [[n, k] for n, k in self.choices.items() if n not in BUILT], "program": {"entry": "main", "definitions": self.defs}, "selection": [*at, 1], "builtin_pool": []}
def other_names(old, taken=()):
    """New names, one to one: some are the old ones exchanged, some short, some long."""
    old = list(old)
    if rng.random() < .3 and len(old) > 1: new = old[:]; rng.shuffle(new); return dict(zip(old, new))
    made = set(taken); out = {}
    for o in old:
        while (n := rng.choice(["q", "zz", "name", "a" * 50, "b0", "r0", "sum"]) + str(rng.randint(0, 999))) in made: pass
        made.add(n); out[o] = n
    return out
def renamed(doc, broken=None):
    q = copy.deepcopy(doc); defs = q["program"]["definitions"]; D = other_names(defs); C = {**{b: b for b in BUILT}, **other_names([c for c, _ in q["declarations"]])}; S, P, V = {}, {}, {}
    for d, body in defs.items(): both = other_names([*body["sites"], *body["parameters"]]); S[d] = {s: both[s] for s in body["sites"]}; P[d] = {p: both[p] for p in body["parameters"]}
    def pat(d, r, p):
        if p[0] == "var": V.setdefault((d, r), {}); V[d, r][p[1]] = "w%d-%s" % (len(V[d, r]), rng.choice(["a", "x0", "s1"])); return ["var", V[d, r][p[1]]]
        return ["con", C[p[1]], p[2], [pat(d, r, x) for x in p[3]]]
    def loc(name):
        d, rest = name.split(".", 1)
        if "rules" in defs[d] and (m := re.fullmatch(r"r(\d+)\.(p\d+)", rest)): return f"{D[d]}.r{m[1]}.{V[d, int(m[1])][m[2]]}"
        head, _, arm = rest.partition("."); return f"{D[d]}.{(P[d] if head in P[d] and not arm else S[d])[head]}" + ("." + arm if arm else "")
    out = {}
    for d, body in defs.items():
        t = S[d]; new = {"parameters": [P[d][p] for p in body["parameters"]]}
        if "rules" in body: new["rules"] = [{"patterns": [pat(d, r, p) for p in a["patterns"]], "body": t[a["body"]]} for r, a in enumerate(body["rules"])]
        else: new["root"] = t[body["root"]]
        def ex(e):
            k = e[0]
            if k == "local": return [k, loc(e[1])]
            if k == "literal": return e
            if k in ("let", "get"): return [k, t[e[1]], t[e[2]]]
            if k == "call": return [k, D[e[1]], [t[a] for a in e[2]]]
            if k == "tuple": return [k, [t[a] for a in e[1]]]
            if k == "case": return [k, C[e[1]], e[2], t[e[3]]]
            if k == "case_of": return [k, t[e[1]], C[e[2]], [[j, t[b]] for j, b in e[3]], e[4] and t[e[4]]]
            if k == "prim": return [k, e[1], [t[a] for a in e[2]]]
            return [k, t[e[1]]]
        rows = [(t[s], ex(e)) for s, e in body["sites"].items()]; rng.shuffle(rows); new["sites"] = dict(rows); out[D[d]] = new
    for v in q["pool"].values():
        if type(v) is list and v[0] == "case" and broken != "input": v[1] = C[v[1]]
    more = Draw(3); more.choices = {**BUILT, **{C[c]: n for c, n in q["declarations"]}}; more.pool, more.values = {}, {}
    q["declarations"] = [[C[c], n] for c, n in q["declarations"]]
    for i in range(rng.randint(1, 3)):                        # they call one another or an old one; their values must not repeat one of the pool, so they have none but numbers
        n = "extra%d" % i; more.arity = {n: 2, **{D[d]: len(defs[d]["parameters"]) for d in defs}}; more.ruled = set(); more.value = lambda depth=0: next(iter(q["pool"])); out[n] = more.definition(n, [n, *[D[d] for d in defs]])
    rows = list(out.items()); rng.shuffle(rows); q["program"] = {"entry": D[doc["program"]["entry"]], "definitions": dict(rows)}
    d, s, v = q["selection"]; q["selection"] = [D[d], S[d][s], v]
    if type(q["context"]["schedule"]) is dict and broken != "schedule": d, s, v = q["context"]["schedule"]["selection"]; q["context"]["schedule"]["selection"] = [D[d], S[d][s], v]
    if broken == "literal":
        for k, v in q["pool"].items():
            if type(v) is int: q["pool"][k] = v + 7777; break
    return q, C
def run(doc, observer):
    raw = json.dumps(doc, ensure_ascii=False).encode(); p = subprocess.run([EV, "drawn/one", observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return p.returncode, [json.loads(x) for x in p.stdout.splitlines()], p.stderr.decode()
def seen(rows, C):
    """What must stay: the events with their prices, and the end. Names of choices are put in place; names of sites and pool entries don't count."""
    text = lambda s: re.sub(r"([\w-]+)\.(\d+)\(", lambda m: C.get(m[1], m[1]) + "." + m[2] + "(", s)
    steps = [tuple(json.dumps(r.get(k)) for k in ("event", "balances_before", "attempted_debit", "event_debit", "deficits", "committed_pair")) + (next((f["paid_event"]["visit"] for f in r.get("fragments", []) if "paid_event" in f), None),) for r in rows]
    end = rows[-1].get("projection", {}) if rows else {}; kind = next((k for k in ("result", "failure", "stop") if k in end), rows[-1].get("kind") if rows else "nothing")
    what = text(end["result"]) if type(end.get("result")) is str else [text(a) if type(a) is str else a for a in end["failure"].get("arguments", [])] if kind == "failure" else {k: v for k, v in end["stop"].items() if k in ("axis", "after", "cause")} if kind == "stop" else None
    return kind, what, steps
def main():
    kinds = collections.Counter(); differ = []; refused = collections.Counter(); events = 0; made = 0
    while made < N:
        edition = 3 + made % 2; doc = Draw(edition).document(edition); code, rows, err = run(doc, "ordinary")
        if code or rows[-1].get("kind") == "pre-entry": refused[(err or json.dumps(rows[-1])).split(":")[0][:40]] += 1; continue
        made += 1; q, C = renamed(doc)
        for observer in ("ordinary", "linked-exact"):
            c1, r1, e1 = run(doc, observer); c2, r2, e2 = run(q, observer); a, b = (c1, seen(r1, C)), (c2, seen(r2, {}))
            if a != b: differ.append((made, observer, a[0], b[0], e1[:200], e2[:200], a[1][:2] if r1 else None, b[1][:2] if r2 else None, doc, q))
        kinds["edition %d %s" % (edition, a[1][0])] += 1; events += len(r1)
    print(N, "programs that the evaluator lets in;", sum(refused.values()), "drawn and refused:", dict(refused)); print(dict(kinds), "|", events, "lines of records"); print("changed by the renaming:", len(differ))
    for d in differ[:3]: print(*d[:8]); json.dump(d[8:], open("/dev/stderr", "w"), ensure_ascii=False)
    for broken in ("input", "schedule", "literal"):
        hit = tried = 0
        while tried < 60:
            doc = Draw(3).document(3); code, rows, _ = run(doc, "ordinary")
            if code or rows[-1].get("kind") == "pre-entry" or broken == "schedule" and type(doc["context"]["schedule"]) is str: continue
            q, C = renamed(doc, broken); c1, r1, _ = run(doc, "ordinary"); c2, r2, _ = run(q, "ordinary"); tried += 1; hit += (c1, seen(r1, C)) != (c2, seen(r2, {}))
        print("condition broken,", broken + ":", hit, "of", tried, "differ")
    sys.exit(bool(differ))
if __name__ == "__main__": main()

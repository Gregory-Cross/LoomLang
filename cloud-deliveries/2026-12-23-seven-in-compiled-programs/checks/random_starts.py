"""Random starts of the E3 grammar: reads, lets, calls, rules, tuples, cases, analyses, get, length and binary operations.

make(seed, operations, profile) gives one document. Grants run from too little to plenty, a third of the starts have a scheduled stop.
"""
import random

CHOICES = {"a": 2, "b": 1, "option": 2, "order": 3, "truth": 2}


def make(seed, operations, profile, batch="E3", big=False):
    r = random.Random(seed)
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v1": 1, "v2": 2, "v5": 5, "v7": 7, "v12": 12}
    if r.random() < .7:
        pool["v0"] = 0
    if big:
        v = r.getrandbits(r.choice([33, 40, 70])) | 1 << 32
        pool["w"] = ["natural", v.bit_length(), bin(v)[:1:-1]]
    pool["x"] = ["case", "a", 2, 1, r.choice(["v1", "none"])]
    pool["t"] = ["tuple", [r.choice(list(pool)) for _ in range(r.randint(1, 3))]]
    if r.random() < .3:                                # neither constant is there: they are installed
        pool = {k: v for k, v in pool.items() if k not in ("e", "none")}
        pool.pop("t")
        pool["x"] = ["case", "a", 2, 1, "v1"]
        built = []
    else:
        built = ["e", "none"]
    labels = list(pool)
    definitions, order = {}, ["d", "f", "g"]

    def body(name, env, sites, depth, callees):
        """Adds sites and gives the site of a fresh expression."""
        n = "n%d" % len(sites)
        sites[n] = None
        go = lambda e=env: body(name, e, sites, depth - 1, callees)
        kind = r.choice(["literal", "local"] if depth <= 0 else ["prim"] * 5 + ["tuple", "case", "let", "get", "length", "case_of", "call", "call", "literal", "local"])

        def plain():                                   # an operand of a primitive is no bare analysis
            k = go()
            m = k
            while sites[m][0] == "let":
                m = sites[m][2]
            if sites[m][0] == "case_of":
                sites[m] = ["literal", r.choice(labels)]
            return k
        if kind == "case_of" and profile == "a3a-pair" or kind == "call" and not callees:
            kind = "prim"
        if kind == "literal":
            s = ["literal", r.choice(labels)]
        elif kind == "local":
            s = ["local", r.choice(env)] if env else ["literal", r.choice(labels)]
        elif kind == "prim":
            left = plain()
            s = ["prim", r.choice(operations), [left, left if r.random() < .15 else plain()]]
        elif kind == "tuple":
            s = ["tuple", [go() for _ in range(r.randint(0, 3))]]
        elif kind == "case":
            c = r.choice(list(CHOICES))
            s = ["case", c, r.randrange(CHOICES[c]), go()]
        elif kind == "let":
            first = go()
            s = ["let", first, go(env + [name + "." + n])]
        elif kind == "get":
            s = ["get", plain(), plain()]
        elif kind == "length":
            s = ["length", plain()]
        elif kind == "case_of":
            subject, c = go(), r.choice(list(CHOICES))
            numbers = r.sample(range(CHOICES[c]), r.randint(0, CHOICES[c]))
            branches = [[j, go(env + ["%s.%s.b%d" % (name, n, k)])] for k, j in enumerate(numbers)]
            s = ["case_of", subject, c, branches, go() if len(numbers) < CHOICES[c] or r.random() < .3 else None]
        else:
            f = r.choice(callees)
            s = ["call", f, [go() for _ in definitions[f]["parameters"]]]
        sites[n] = s
        return n

    def pattern(names, depth=0):
        if r.random() < .5 or depth > 1:
            names.append("x%d" % len(names))
            return ["var", names[-1]]
        c = r.choice(list(CHOICES))
        return ["con", c, r.randrange(CHOICES[c]), [pattern(names, depth + 1)] if r.random() < .7 else []]
    for name in reversed(order):
        callees = [k for k in order if k in definitions]
        parameters = ["p"] if name == "d" else ["p", "q"][:r.randint(1, 2)]
        sites = {}
        if name != "d" and profile != "a3a-pair" and r.random() < .5:
            rules = []
            for i in range(r.randint(1, 3)):
                names = []
                patterns = [pattern(names) for _ in parameters]
                rules.append({"patterns": patterns, "body": body(name, ["%s.r%d.%s" % (name, i, x) for x in names], sites, 1, callees)})
            definitions[name] = {"parameters": parameters, "sites": sites, "rules": rules}
        else:
            root = body(name, [name + "." + p for p in parameters], sites, 3 if name == "d" else 2, callees)
            definitions[name] = {"parameters": parameters, "root": root, "sites": sites}
    for f in definitions.values():                     # sites that a replaced operand left behind
        reached, work = set(), [f["root"]] if "root" in f else [x["body"] for x in f["rules"]]
        while work:
            n = work.pop()
            reached.add(n)
            s = f["sites"][n]
            work += {"let": s[1:], "call": s[2:] and s[2], "tuple": s[1:] and s[1], "case": s[3:], "prim": s[2:] and s[2], "length": s[1:], "get": s[1:]}.get(s[0], [])
            if s[0] == "case_of":
                work += [s[1]] + [k for _, k in s[3]] + ([s[4]] if s[4] else [])
        f["sites"] = {n: s for n, s in f["sites"].items() if n in reached}
    priced = [["d", "entry", 1]] + [[d, n, r.randint(1, 2)] for d in order for n, s in definitions[d]["sites"].items() if s[0] not in ("let", "case_of")]
    schedule = "no-external-interruption"
    if r.random() < .33:
        schedule = {"selection": r.choice(priced), "after": r.choice(["before-quote", "hold", "commit"]), "cause": "timer"}
    top = r.choice([5, 40, 200, 1000, 100000])
    return {"batch": batch, "start": "R%d" % seed, "pool": pool, "builtin_pool": built, "admissions": {"h0": r.choice(labels)}, "offered": ["h0"],
            "grant": {"W": r.randint(1, top), "C": r.randint(0, max(4, top // 8))}, "declarations": [["a", 2], ["b", 1]],
            "program": {"entry": "d", "definitions": definitions}, "selection": r.choice(priced),
            "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P",
                        "schedule": schedule, "scope": "serial-root"}}

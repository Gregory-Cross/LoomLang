"""Draws starts of edition 3 without rules: reads, literals, lets, calls, calls of itself in last place, tuples, cases, all primitives, analyses,
shared operands, definitions that nothing calls, long names. make(seed) gives the start document. python3 plain.py SEED prints it.
Runs end: a definition calls only later ones freely, and itself or an earlier one only below a positive fuel, its first parameter, with less of it."""
import json, random, sys

CHOICES = {"a": 2, "b": 1, "option": 2, "order": 3, "truth": 2}


def make(seed, analyses=None):
    r = random.Random(seed)
    analyses = r.random() < .6 if analyses is None else analyses
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 0, "v1": 1, "v2": 2, "v7": 7, "v12": 12}
    if r.random() < .4:
        v = r.getrandbits(r.choice([33, 40, 70])) | 1 << 32
        pool["w"] = ["natural", v.bit_length(), bin(v)[:1:-1]]
    pool["x"] = ["case", "a", 2, 1, r.choice(["v1", "none"])]
    pool["y?"] = ["case", "a", 2, 0, "x"]
    pool["t"] = ["tuple", [r.choice(list(pool)) for _ in range(r.randint(1, 3))]]
    labels, fuels = list(pool), ["v0", "v1", "v2", "v7"]
    order = ["d", "f", "g", "h h"][:r.randint(1, 4)]
    arity = {n: 1 if n == "d" else r.randint(1, 3) for n in order}
    definitions = {}

    def body(name, params):
        sites = {}
        def put(s):
            n = r.choice(["n%d", "s-%d", "é%d"]) % len(sites)
            sites[n] = s
            return n
        def held(n):                                    # does an analysis give this value?
            while sites[n][0] == "let": n = sites[n][2]
            return sites[n][0] == "case_of"
        def operand(env, depth):
            n = go(env, depth)
            return n if not held(n) else put(["literal", r.choice(labels)])   # what it replaces is dropped at the end
        def bound(n, env, make_body):
            return make_body(env + [n])
        def call(env, depth, f, less):
            first = put(["prim", "sub", [put(["local", params[0]]), put(["literal", "v1"])]]) if less else put(["literal", r.choice(fuels)]) if f != "d" else go(env, 0)
            return [first] + [go(env, depth) for _ in range(arity[f] - 1)]
        def go(env, depth, last=False):
            later = order[order.index(name) + 1:]
            kinds = ["local", "literal"] if depth <= 0 else ["prim"] * 4 + ["tuple", "case", "get", "length", "literal", "local"] + ["let"] * 3 + ["call"] * 2 * bool(later) + ["case_of"] * 3 * analyses
            k = r.choice(kinds)
            if k == "local": return put(["local", r.choice(env)])
            if k == "literal": return put(["literal", r.choice(labels)])
            if k == "prim":
                a = operand(env, depth - 1)
                return put(["prim", r.choice(["add", "sub", "compare"]), [a, a if r.random() < .2 else operand(env, depth - 1)]])
            if k == "tuple": return put(["tuple", [go(env, depth - 1) for _ in range(r.randint(0, 3))]])
            if k == "get": return put(["get", operand(env, depth - 1), operand(env, depth - 1)])
            if k == "length": return put(["length", operand(env, depth - 1)])
            if k == "case":
                c = r.choice(list(CHOICES)); return put(["case", c, r.randrange(CHOICES[c]), go(env, depth - 1)])
            if k == "call":
                f = r.choice(later); return put(["call", f, call(env, depth - 1, f, False)])
            if k == "let":
                a = go(env, depth - 1); n = put(None)
                sites[n] = ["let", a, go(env + [f"{name}.{n}"], depth - 1, last)]
                return n
            s, c = go(env, depth - 1), r.choice(list(CHOICES))
            j = r.sample(range(CHOICES[c]), r.randint(0, CHOICES[c])); n = put(None)
            arms = [[x, go(env + [f"{name}.{n}.b{i}"], depth - 1, last)] for i, x in enumerate(j)]
            sites[n] = ["case_of", s, c, arms, go(env, depth - 1, last) if len(j) < CHOICES[c] or r.random() < .3 else None]
            return n
        env = [f"{name}.{p}" for p in params]
        params = env
        if analyses and name != "d" and r.random() < .7:   # a loop: compare the fuel with zero, stop or go on, in last place or waiting
            subject = put(["prim", "compare", [put(["local", params[0]]), put(["literal", "v0"])]])
            root = put(None)
            again = put(["call", name, call(env, 1, name, True)])
            if r.random() < .5:
                a = go(env, 1); n = put(None); sites[n] = ["let", a, again]; again = n
            if r.random() < .3:
                other = put(["prim", "compare", [put(["local", params[0]]), put(["literal", "v2"])]])
                n = put(None); sites[n] = ["case_of", other, "order", [[1, go(env, 1)]], again]; again = n
            if r.random() < .3: again = put(["tuple", [go(env, 1), again]])
            sites[root] = ["case_of", subject, "order", [[2, again]], go(env, 1)]
        else: root = go(env, 3 if name == "d" else 2, True)
        seen, todo = set(), [root]
        while todo:
            n = todo.pop(); seen.add(n); s = sites[n]
            todo += {"local": [], "literal": [], "tuple": s[1], "call": s[-1], "prim": s[-1], "case": s[3:]}.get(s[0], s[1:]) if s[0] != "case_of" else [s[1], *(b for _, b in s[3]), *([s[4]] if s[4] else [])]
        keep = sorted(seen); r.shuffle(keep)
        return dict(parameters=[p.split(".")[-1] for p in params], root=root, sites={n: sites[n] for n in keep})
    for name in order: definitions[name] = body(name, ["p", "q", "s"][:arity[name]])
    if r.random() < .2: definitions["dead"] = dict(parameters=[], root="n0", sites={"n0": ["literal", "v1"]})
    names = list(definitions); r.shuffle(names); definitions = {n: definitions[n] for n in names}
    priced = [["d", "entry", 1]] + [[f, n, r.randint(1, 3)] for f in definitions for n, s in definitions[f]["sites"].items() if s[0] not in ("let", "case_of")]
    schedule = "no-external-interruption"
    if r.random() < .33: schedule = {"selection": r.choice(priced), "after": r.choice(["before-quote", "hold", "commit"]), "cause": "timer"}
    top = r.choice([20, 100, 400, 100000, 100000])
    return {"batch": "T", "start": "P%d" % seed, "pool": pool, "builtin_pool": ["e", "none"], "admissions": {"h0": r.choice(labels)}, "offered": ["h0"],
            "grant": {"W": r.randint(top // 2, top), "C": r.randint(top // 8, top)}, "declarations": [["b", 1], ["a", 2]], "program": {"entry": "d", "definitions": definitions},
            "selection": r.choice(priced), "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0",
            "profile": "a3b-pair" if analyses or r.random() < .5 else "a3a-pair"}, "export": "b", "program": "P", "schedule": schedule, "scope": "serial-root"}}


if __name__ == "__main__": print(json.dumps(make(int(sys.argv[1])), ensure_ascii=False))

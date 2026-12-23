"""My starts: seven operations on the slots of an offered tuple, hand-written programs, and drawn programs whose expressions have the kind that is wanted
(so that most operations meet two numbers). cuts() makes the other starts of a program out of the record of one long run."""
import json, random
OPS = "mul divmod shl shr and or xor".split()
E = [2**e + i for e in (31, 32, 63, 64, 96, 128) for i in (-1, 0, 1)]
PLENTY = {"W": 3 * 10**6, "C": 3 * 10**5}


def start(name, pool, sites, offered="t", others=None, grant=PLENTY, root="r"):
    return {"batch": "RV", "start": name, "pool": pool, "builtin_pool": [], "admissions": {"h": offered}, "offered": ["h"], "grant": dict(grant), "declarations": [],
            "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": root, "sites": sites}, **(others or {})}}, "selection": ["d", sites[root][1] if sites[root][0] == "let" else root, 1],
            "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
                        "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}}


def numbers(values):
    """A pool with each value once; the offered tuple t names them in order. A str is one of the other kinds."""
    pool, slots, at = {"i0": 0, "i1": 1, "i2": 2}, [], {0: "i0", 1: "i1", 2: "i2"}
    kinds = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "some": ["case", "option", 2, 1, "i1"], "pair": ["tuple", ["i1", "i2"]]}
    for v in values:
        if isinstance(v, str):
            if v == "none": pool["e"] = kinds["e"]
            pool[v] = kinds[v]; slots.append(v)
        else:
            if v not in at: at[v] = f"n{len(at)}"; pool[at[v]] = v
            slots.append(at[v])
    pool["t"] = ["tuple", slots]
    return pool


def slot(k): return {f"g{k}": ["get", f"l{k}", f"c{k}"], f"l{k}": ["local", "d.p"], f"c{k}": ["literal", f"i{k}"]}


def grid(r):
    for op in OPS:
        plain = [(0, 0), (0, 1), (1, 0), (1, 1), (45, 6), (6, 45), (7, 7), (7, 2), (12, 5)]
        if op in ("shl", "shr"): edge = [(r.choice(E), r.choice([0, 1, 31, 32, 33, 63, 64, 65, 96])) for _ in range(8)] + [(45, 5), (45, 6), (45, 7), (45, 2**64), (0, 2**70), (1, 9), (3, 2**20)]
        else: edge = [(r.choice(E), r.choice(E)) for _ in range(10)] + [(2**256 - 1, 2**128 + 1), (256811940123195797558, 68719476760), (2**96, 2**64 - 1), (2**64 - 1, 2**64 - 1), (2**100, 1), (1, 2**100)]
        kinds = [(5, "pair"), ("e", 5), ("none", "some"), ("none", 0), ("pair", "pair")]
        for x, y in plain + edge + kinds:
            yield start(f"{op}-{x if isinstance(x, str) else x % 10**9}-{y if isinstance(y, str) else y % 10**9}", numbers([x, y]), {"r": ["prim", op, ["g0", "g1"]], **slot(0), **slot(1)})


def hand():
    lit = lambda n: ["literal", n]
    order = lambda s, a, b, less, other: {s: ["case_of", s + "c", "order", [[0, less]], other], s + "c": ["prim", "compare", [a, b]]}
    P = lambda *v: numbers(list(v))
    # Euclid: the pair of each division dies, its remainder lives on as an argument of a jump
    gcd = {"g": {"parameters": ["s", "t"], "root": "k", "sites": {**order("k", "t1", "o", "end", "go"), "t1": ["local", "g.t"], "o": lit("i1"), "end": ["local", "g.s"],
           "go": ["call", "g", ["t2", "m"]], "t2": ["local", "g.t"], "m": ["get", "q", "o2"], "o2": lit("i1"), "q": ["prim", "divmod", ["s3", "t3"]], "s3": ["local", "g.s"], "t3": ["local", "g.t"]}}}
    call = {"r": ["call", "g", ["g0", "g1"]], **slot(0), **slot(1)}
    for x, y in ((48, 36), (2**90 * 21, 2**64 * 33), (0, 5), (7, 0), (2**128 - 1, 2**64 + 1)): yield start(f"euclid-{x % 997}-{y % 997}", P(x, y), call, others=gcd)
    # power by squaring: x^n with shr, and, mul
    power = {"g": {"parameters": ["x", "n", "a"], "root": "k", "sites": {**order("k", "n1", "o", "end", "go"), "n1": ["local", "g.n"], "o": lit("i1"), "end": ["local", "g.a"],
             "go": ["call", "g", ["sq", "half", "next"]], "sq": ["prim", "mul", ["x1", "x1"]], "x1": ["local", "g.x"], "half": ["prim", "shr", ["n2", "o2"]], "n2": ["local", "g.n"], "o2": lit("i1"),
             **order("next", "b", "o3", "same", "times"), "b": ["prim", "and", ["n3", "o4"]], "n3": ["local", "g.n"], "o3": lit("i1"), "o4": lit("i1"), "same": ["local", "g.a"],
             "times": ["prim", "mul", ["a2", "x2"]], "a2": ["local", "g.a"], "x2": ["local", "g.x"]}}}
    for x, n in ((3, 13), (2**33 - 1, 7), (0, 3), (2, 100)): yield start(f"power-{x % 997}-{n}", P(x, n), {"r": ["call", "g", ["g0", "g1", "one"]], "one": lit("i1"), **slot(0), **slot(1)}, others=power)
    # the dividend lives in the pair of a division by a computed zero, also when its own cell is gone; then the pair itself is divided (a wrong kind)
    for x in (0, 9, 2**65):
        zero = {"z": ["prim", "xor", ["u", "u"]], "u": ["get", "u1", "u2"], "u1": ["local", "d.p"], "u2": lit("i0")}
        yield start(f"zero-{x % 997}", P(x, 5), {"r": ["let", "v", "body"], "v": ["prim", "divmod", ["w", "z"]], "w": ["prim", "add", ["g0", "g0"]], **slot(0), **zero, "body": ["tuple", ["q", "m", "dd", "s"]],
                    "q": ["get", "a1", "k0"], "m": ["get", "a2", "k1"], "a1": ["local", "d.r"], "a2": ["local", "d.r"], "k0": lit("i0"), "k1": lit("i1"),
                    "dd": ["prim", "divmod", ["m2", "k2"]], "m2": ["get", "a3", "k3"], "a3": ["local", "d.r"], "k3": lit("i1"), "k2": lit("i2"), "s": ["prim", "or", ["a4", "k4"]], "a4": ["local", "d.r"], "k4": lit("i1")})
        # without any zero in the pool the image makes the standing zero itself
        pool = {"i1": 1, "n": x + 3, "t": ["tuple", ["n"]]}
        yield start(f"bare-{x % 997}", pool, {"r": ["tuple", ["v", "v2"]], "v": ["prim", "divmod", ["n1", "z"]], "v2": ["prim", "divmod", ["z2", "z3"]], "n1": lit("n"), "z": ["prim", "sub", ["o", "n2"]], "z2": ["prim", "sub", ["o3", "n4"]],
                    "z3": ["prim", "sub", ["o5", "n6"]], "o": lit("i1"), "n2": lit("n"), "o3": lit("i1"), "n4": lit("n"), "o5": lit("i1"), "n6": lit("n")})
    # one child in both places: a formation gives two names
    for op in OPS: yield start(f"twice-{op}", P(11, 3), {"r": ["prim", op, ["m", "m"]], "m": ["prim", "divmod" if op == "or" else "xor", ["g0", "g1"]], **slot(0), **slot(1)})


def drawn(seed):
    r = random.Random(f"review {seed}")
    pick = lambda: r.choice([r.choice(E), r.randrange(9), r.randrange(9), r.getrandbits(r.choice([5, 33, 64, 90, 200])), r.choice([31, 32, 33, 64])])
    vals = [pick() for _ in range(3)]; pool = numbers(vals); literals = [k for k in pool if k[0] in "in" and k != "none"]
    if r.random() < .3: pool.pop("i0"); literals = [k for k in literals if k != "i0"]; pool["t"][1] = [k if k != "i0" else "i1" for k in pool["t"][1]]
    defs = {}

    def grow(name, params, callees, depth):
        sites = {}
        def put(s): n = f"s{len(sites)}"; sites[n] = s; return n
        def num(env, k):
            """a site that gives a number (or none, where a position is out of range)"""
            ways = ["op"] * 6 + ["part"] * 2 + ["old", "let", "case", "len", "local", "lit"] + (["call"] * 3 if callees else [])
            w = r.choice(ways) if k > 0 else r.choice(["local", "lit"])
            here = [n for n, s in env if s == "n"]
            if w == "local" and here: return put(["local", r.choice(here)])
            if w in ("local", "lit"): return put(["literal", r.choice(literals)])
            if w == "op":
                op = r.choice(["mul", "shl", "shr", "and", "or", "xor"]); a = num(env, k - 1)
                b = small(env) if op == "shl" else a if r.random() < .12 else num(env, k - 1)
                return put(["prim", op, [a, b]])
            if w == "part": return put(["get", pair(env, k - 1), put(["literal", r.choice([x for x in ("i0", "i1", "i1") if x in pool])])])
            if w == "old": return put(["prim", r.choice(["add", "sub"]), [num(env, k - 1), num(env, k - 1)]])
            if w == "len": return put(["length", pair(env, k - 1)])
            if w == "call": f = r.choice(callees); return put(["call", f, [num(env, k - 1) for _ in defs[f]["parameters"]]])
            if w == "case":
                c = put(["prim", "compare", [num(env, k - 1), num(env, k - 1)]])
                s = put(["case_of", c, "order", [[j, num(env, k - 1)] for j in r.sample(range(3), 2)], num(env, k - 1)])
                return let(env, s, "n", k)
            b, s = (num(env, k - 1), "n") if r.random() < .5 else (pair(env, k - 1), "p")
            return let(env, b, s, k)
        def let(env, b, s, k):
            n = put(None); inner = env + [(f"{name}.{n}", s)]
            body = put(["local", f"{name}.{n}"]) if r.random() < .3 and s == "n" else num(inner, k - 1)
            sites[n] = ["let", b, body]; return n
        def small(env): return put(["prim", "and", [num(env, 0), put(["literal", "i2"])]]) if r.random() < .5 else put(["literal", r.choice([x for x in literals if pool[x] < 200])])
        def pair(env, k):
            here = [n for n, s in env if s == "p"]
            if here and r.random() < .4: return put(["local", r.choice(here)])
            if r.random() < .75: return put(["prim", "divmod", [num(env, k - 1), num(env, k - 1)]])
            return put(["tuple", [num(env, k - 1) for _ in range(r.randint(1, 3))]])
        root = num(params, depth)
        # an analysis is no operand: such a one stands in a let above. Take away the sites that nothing reaches
        reach, todo = set(), [root]
        while todo:
            n = todo.pop(); reach.add(n); s = sites[n]
            todo += s[2] if s[0] in ("prim", "call") else s[1] if s[0] == "tuple" else s[1:] if s[0] in ("get", "let", "length") else [s[1], s[4]] + [b for _, b in s[3]] if s[0] == "case_of" else []
        return root, {n: s for n, s in sites.items() if n in reach}
    for f, below in (("g", []), ("f", ["g"])):
        ps = ["a", "b"][:r.randint(1, 2)]; root, sites = grow(f, [(f"{f}.{x}", "n") for x in ps], below, 2); defs[f] = {"parameters": ps, "root": root, "sites": sites}
    root, sites = grow("d", [("d.p", "p")], ["f", "g"], 4)
    d = start(f"drawn-{seed}", pool, sites, others=defs, root=root)
    return d


def cuts(r, d, record, most):
    """Other starts of the program of d. record: the lines of its run with PLENTY. The grants stand one unit around what an event pays; the stops at its three places."""
    ev = [x for x in map(json.loads, record.splitlines()) if x.get("kind") == "private-event"]
    if not ev: return
    seven = [x for x in ev if x["event"] in OPS] or ev
    made = []
    for x in r.sample(seven, min(len(seven), 3)) + r.sample(ev, 1):
        w, c = PLENTY["W"] - x["balances_before"][0], PLENTY["C"] - x["balances_before"][1]; dw, dc = x["event_debit"]; at = [x["definition"], x["occurrence"], x["visit"]]
        g = lambda W, C: {"grant": {"W": max(0, W), "C": max(0, C)}, "selection": at}
        made += [("pays", g(w + dw, c + dc)), ("w-1", g(w + dw - 1, c + dc)), ("w-1,c-1", g(w + dw - 1, c + dc - 1)), ("none", g(w, c)), ("w0", g(w, c + r.randrange(dc + 2)))]
        if dc: made += [("c-1", g(w + dw, c + dc - 1)), ("c0", g(w + dw + 1, c))]
        for after in ("before-quote", "hold", "commit"):
            stop = {"selection": at, "after": after, "cause": "timer"}
            made += [(after, dict(g(w + dw, c + dc), stop=stop))]
            if after != "before-quote": made += [(after + ",w-1", dict(g(w + dw - 1, c + dc), stop=stop)), (after + ",c-1", dict(g(w + dw, c + dc - 1), stop=stop))]
    seen = set()
    for how, v in r.sample(made, min(most, len(made))):
        stop = v.pop("stop", None); key = json.dumps([v, stop])
        if key in seen: continue
        seen.add(key); yield how, {**d, **v, "context": {**d["context"], **({"schedule": stop} if stop else {})}}


def borders():
    """The certified stop with C one unit around each end of S; amounts and widths where p and S change; divisions by a computed zero while the pool has one."""
    for x, y in ((3, 16), (1, 16), (0, 40), (2**32, 2**33), (1, 4), (6, 2**70)):
        a, b = max(1, x.bit_length()), y.bit_length()
        for C in sorted({0, 1, 2, *(e + i for e in (a + 2**(b - 1), a + 2**b - 1) if e < 2**64 for i in (-1, 0, 1)), 2**64 - 1, 2**64, 2**b + a + 1, 10**20}):
            for W in (7, 6 + 2**max(0, min(b, 60) - 2)):
                yield start(f"border-{x % 997}-{b}-{C}-{W}", numbers([x, y]), {"r": ["prim", "shl", ["g0", "g1"]], **slot(0), **slot(1)}, grant={"W": W, "C": C})
    for op, x, y in (("shl", 1, 1), ("shl", 3, 1), ("shl", 31, 1), ("shr", 45, 5), ("shr", 45, 3), ("shr", 1, 0), ("shr", 0, 0), ("and", 45, 6), ("divmod", 45, 44), ("divmod", 5, 9)):
        for W in (7, 9, 40):
            for C in (0, 1, 2, 3, 5, 9): yield start(f"border-{op}-{x}-{y}-{W}-{C}", numbers([x, y]), {"r": ["prim", op, ["g0", "g1"]], **slot(0), **slot(1)}, grant={"W": W, "C": C})
    for x in (9, 0):
        yield start(f"other-zero-{x}", numbers([x, 5]), {"r": ["prim", "divmod", ["g0", "z"]], "z": ["prim", "xor", ["g1", "g1"]], **slot(0), **slot(1)})
    # C is used up before a shift of a computed 1: the point 1 of S is then short by one
    for C in (1, 2):
        for W in (40, 44): yield start(f"point-{C}-{W}", numbers([1, 9]), {"r": ["prim", "shl", ["m", "g1"]], "m": ["prim", "or", ["g0", "o"]], "o": ["literal", "i0"], **slot(0), **slot(1)}, grant={"W": W, "C": C})

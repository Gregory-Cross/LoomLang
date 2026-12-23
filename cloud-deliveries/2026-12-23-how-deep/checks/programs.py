"""A small writer of starts for editions 3 and 4, and the programs that the checks use.
An expression: a name, a natural, or a tuple (operation, operands ..). A definition: (parameters, body). The entry is `main` and has one parameter."""


def start(defs, value, name, profile="a3b-pair", work=10**9, construction=10**9, select=None):
    pool, known, out = {}, {}, {}

    def put(v):
        if type(v) is list:
            v = tuple(v)
        if v not in known:
            row = v if type(v) is int else ["tuple", [put(w) for w in v]]
            known[v] = "v%d" % len(pool)
            pool[known[v]] = row
        return known[v]
    offered = put(value)
    for f, (parameters, body) in defs.items():
        sites = {}

        def site(e, names):
            i = "n%d" % len(sites)
            sites[i] = None
            if type(e) is str:
                row = ["local", names[e]]
            elif type(e) is int:
                row = ["literal", put(e)]
            elif e[0] in ("add", "sub", "compare", "mul", "divmod", "and", "or", "xor", "shl", "shr"):
                row = ["prim", e[0], [site(x, names) for x in e[1:]]]
            elif e[0] == "tuple":
                row = ["tuple", [site(x, names) for x in e[1:]]]
            elif e[0] == "get":
                row = ["get", site(e[1], names), site(e[2], names)]
            elif e[0] == "length":
                row = ["length", site(e[1], names)]
            elif e[0] == "let":  # let name value body
                row = ["let", site(e[2], names), None]
                row[2] = site(e[3], {**names, e[1]: f + "." + i})
            elif e[0] == "if":   # if left right {order's alternative: body} else
                row = ["case_of", site(("compare", e[1], e[2]), names), "order", [[k, site(x, names)] for k, x in sorted(e[3].items())], site(e[4], names)]
            else:                # a call
                row = ["call", e[0], [site(x, names) for x in e[1:]]]
            sites[i] = row
            return i
        root = site(body, {p: f + "." + p for p in parameters})
        out[f] = dict(parameters=list(parameters), sites=sites, root=root)
    return dict(admissions=dict(h0=offered), batch="HD", builtin_pool=[], declarations=[], grant=dict(W=work, C=construction), offered=["h0"], pool=pool,
                context=dict(admission="A0", admission_map="M" + name, build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile), export="b",
                             program="P" + name, schedule="no-external-interruption", scope="serial-root"),
                program=dict(definitions=out, entry="main"), selection=select or ["main", out["main"]["root"], 1], start=name)


LESS, EQUAL, GREATER = 0, 1, 2


def chain(n, **more):
    """go(n) = 1+go(n-1), go(0) = 0: n+2 frames, the root's among them."""
    return start(dict(main=(["x"], ("go", "x")), go=(["x"], ("if", "x", 0, {EQUAL: 0}, ("add", ("go", ("sub", "x", 1)), 1)))), n, "chain%d" % n, **more)


def pairs(n, **more):
    """Builds the list n .. 1 as nested pairs, then adds it up. Neither call is in last place."""
    return start(dict(main=(["x"], ("total", ("build", "x"))),
                      build=(["x"], ("if", "x", 0, {EQUAL: ("tuple",)}, ("tuple", "x", ("build", ("sub", "x", 1))))),
                      total=(["l"], ("if", ("length", "l"), 0, {EQUAL: 0}, ("add", ("get", "l", 0), ("total", ("get", "l", 1)))))), n, "pairs%d" % n, **more)


def both(n, **more):
    """Two definitions that call each other, under a let and in an operand."""
    return start(dict(main=(["x"], ("even", "x")),
                      even=(["x"], ("if", "x", 0, {EQUAL: 1}, ("let", "r", ("odd", ("sub", "x", 1), 7), ("add", "r", 1)))),
                      odd=(["x", "y"], ("if", "x", 0, {EQUAL: 0}, ("add", "y", ("even", ("sub", "x", 1)))))), n, "both%d" % n, **more)


def tree(n, **more):
    """2^n leaves by two calls: many calls, few open."""
    return start(dict(main=(["x"], ("leaves", "x")), leaves=(["x"], ("if", "x", 0, {EQUAL: 1}, ("add", ("leaves", ("sub", "x", 1)), ("leaves", ("sub", "x", 1)))))), n, "tree%d" % n, **more)


def loop(n, **more):
    """n self tail calls, then a chain of 20."""
    return start(dict(main=(["x"], ("turn", "x", 0)), turn=(["x", "a"], ("if", "x", 0, {EQUAL: ("down", 20)}, ("turn", ("sub", "x", 1), ("add", "a", "x")))),
                      down=(["x"], ("if", "x", 0, {EQUAL: 0}, ("add", ("down", ("sub", "x", 1)), 1)))), n, "loop%d" % n, **more)


def subject(n, **more):
    """The call is inside the subject of an analysis, so every open call has an open subject too."""
    return start(dict(main=(["x"], ("deep", "x")), deep=(["x"], ("if", "x", 0, {EQUAL: 0}, ("if", ("deep", ("sub", "x", 1)), 5, {LESS: 1, EQUAL: 2}, 3)))), n, "subject%d" % n, **more)


def nothing(n, **more):
    """A call kept open by a let alone: the smallest frame that recursion can have."""
    return start(dict(main=(["x"], ("go", "x")), go=(["x"], ("let", "r", ("go", "x"), "r"))), n, "nothing%d" % n, **more)


FAMILIES = dict(chain=chain, pairs=pairs, both=both, subject=subject)

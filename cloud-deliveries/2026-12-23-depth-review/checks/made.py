"""Made programs of edition 3, one family for each thing that makes a frame larger or puts the waiting call in another place.
start(definitions, value): an expression is a name, a natural, or a tuple: (call F ..), (let N value body), (if0 N then else), (add ..), (tuple ..), (get ..).
`tails` gives the calls of the own definition in last place: they are jumps and open no frame."""


def start(defs, value, name="M", work=10**12):
    pool, known, out, tails = {}, {}, {}, set()

    def lit(v):
        if v not in known:
            known[v] = "v%d" % len(known)
            pool[known[v]] = v
        return known[v]
    lit(0); lit(1)
    for f, (ps, body, *rules) in defs.items():
        sites = {}

        def put(e, env, last):
            o = "n%d" % len(sites)
            sites[o] = None
            if type(e) is str:
                row = ["local", env[e]]
            elif type(e) is int:
                row = ["literal", lit(e)]
            elif e[0] == "let":
                row = ["let", put(e[2], env, False), None]
                row[2] = put(e[3], {**env, e[1]: f + "." + o}, last)
            elif e[0] == "if0":
                s = put(("compare", e[1], 0), env, False)
                row = ["case_of", s, "order", [[1, put(e[2], env, last)]], put(e[3], env, last)]
            elif e[0] == "of":   # subject, body with the payload as `it`, else
                s = put(e[1], env, False)
                row = ["case_of", s, "ch", [[1, put(e[2], {**env, "it": "%s.%s.b0" % (f, o)}, last)]], put(e[3], env, last)]
            elif e[0] == "wrap":
                row = ["case", "ch", 1, put(e[1], env, False)]
            elif e[0] in ("add", "sub", "compare"):
                row = ["prim", e[0], [put(x, env, False) for x in e[1:]]]
            elif e[0] == "tuple":
                row = ["tuple", [put(x, env, False) for x in e[1:]]]
            elif e[0] == "get":
                row = ["get", put(e[1], env, False), put(e[2], env, False)]
            else:
                if last and e[0] == f:
                    tails.add((f, o))
                row = ["call", e[0], [put(x, env, False) for x in e[1:]]]
            sites[o] = row
            return o
        if rules:
            root = put(body, {p: "%s.r0.%s" % (f, p) for p in ps}, True)
            out[f] = dict(parameters=list(ps), sites=sites, rules=[dict(body=root, patterns=[["var", p] for p in ps])])
        else:
            root = put(body, {p: f + "." + p for p in ps}, True)
            out[f] = dict(parameters=list(ps), sites=sites, root=root)
    pool["n"] = value if value > 1 else 2
    if value in known:
        pool[known[value]] = value; pool.pop("n"); offered = known[value]
    else:
        offered = "n"
    return dict(admissions=dict(h=offered), batch="RL", builtin_pool=[], context=dict(admission="A0", admission_map="M", build="B0",
                descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program=name, schedule="no-external-interruption",
                scope="serial-root"), declarations=[["ch", 2]], grant=dict(C=work, W=work), offered=["h"], pool=pool,
                program=dict(definitions=out, entry="main"), selection=["main", next(o for o, x in out["main"]["sites"].items() if x[0] not in ("let", "case_of")), 1], start="s"), tails


MAIN = lambda f, k=1: (["x"], (f, "x", *["x"] * (k - 1)))
DOWN = ("sub", "x", 1)


def params(k, rules=False):
    ps = ["x"] + ["p%d" % i for i in range(k - 1)]
    return dict(main=MAIN("go", k), go=(ps, ("if0", "x", 0, ("let", "r", ("go", DOWN, *ps[1:]), "r")), *[1] * rules))


def lets(k):
    body = ("let", "r", ("go", DOWN), "r")
    for i in range(k):
        body = ("let", "a%d" % i, "x", body)
    return dict(main=MAIN("go"), go=(["x"], ("if0", "x", 0, body)))


def cycle(*sizes):
    d = dict(main=MAIN("g0", sizes[0]))
    for i, k in enumerate(sizes):
        j = (i + 1) % len(sizes)
        ps = ["x"] + ["p%d" % n for n in range(k - 1)]
        d["g%d" % i] = (ps, ("if0", "x", 0, ("let", "r", ("g%d" % j, DOWN, *["x"] * (sizes[j] - 1)), "r")))
    return d


def subject(k):
    ps = ["x"] + ["p%d" % i for i in range(k - 1)]
    return dict(main=MAIN("go", k), go=(ps, ("if0", "x", 0, ("if0", ("go", DOWN, *ps[1:]), 0, 1))))


def jumps(k):
    """k turns of a loop in each frame, then a call that waits."""
    return dict(main=(["x"], ("go", "x", 0)), go=(["x", "k"], ("if0", "x", 0, ("if0", ("sub", k, "k"), ("let", "r", ("go", DOWN, 0), "r"), ("go", "x", ("add", "k", 1))))))


def arm(k):
    body = ("let", "r", ("go", DOWN), "r")
    for i in range(k):
        body = ("of", ("wrap", "x"), body, 0)
    return dict(main=MAIN("go"), go=(["x"], ("if0", "x", 0, body)))


def paths(k):
    """The call that waits stands in the last of k branches, behind calls that are over at once."""
    body = ("let", "r", ("go", DOWN), "r")
    for i in range(k):
        body = ("let", "q%d" % i, ("leaf", "x"), body)
    return dict(main=MAIN("go"), leaf=(["x"], "x"), go=(["x"], ("if0", "x", 0, body)))


def entry():
    """The entry itself is in the cycle, so it is printed twice."""
    return dict(main=(["x"], ("if0", "x", 0, ("let", "r", ("main", DOWN), "r"))))


def waits(k):
    """The call waits in an operand: every record names it, so records grow with the depth."""
    body = ("add", ("go", DOWN), 1)
    for i in range(k):
        body = ("let", "a%d" % i, "x", body)
    return dict(main=MAIN("go"), go=(["x"], ("if0", "x", 0, body)))


FAMILIES = {**{"params-%d" % k: params(k) for k in (1, 2, 3, 4, 6, 9, 13, 18, 25, 32, 40)}, **{"lets-%d" % k: lets(k) for k in (1, 3, 7, 15, 30, 60, 74)},
            **{"rules-%d" % k: params(k, True) for k in (1, 4, 10, 20)}, "cycle-1-12": cycle(1, 12), "cycle-2-30": cycle(2, 30), "cycle-3-1-9": cycle(3, 1, 9),
            "subject-1": subject(1), "subject-5": subject(5), "jumps-1": jumps(1), "jumps-3": jumps(3), "arm-1": arm(1), "arm-4": arm(4), "paths-1": paths(1), "paths-6": paths(6),
            "entry": entry(), "waits-60": waits(60)}

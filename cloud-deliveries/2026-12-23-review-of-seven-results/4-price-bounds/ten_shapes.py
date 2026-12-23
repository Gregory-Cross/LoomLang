"""Own reconstruction of the 10,000 programs (they are delivered only as a Python constructor, not as documents). doc(i) -> exact bytes.
The digest of every document is compared with the one in the delivered rows, so the graph is the delivered one."""
import random, json
E = ("t",); NONE = ("c", "option", 0, E); CNT = {"c": 2, "option": 2, "order": 3}
nb = lambda x: max(1, x.bit_length())
class D:
    def __init__(s): s.pool = {}; s.lab = {}; s.k = 0; s.df = {"main": {"parameters": ["p"], "sites": {}}}; s.v(E); s.v(NONE)
    def v(s, x):
        if x in s.lab: return s.lab[x]
        y = x if type(x) is int else ["tuple", [s.v(a) for a in x[1:]]] if x[0] == "t" else ["case", x[1], CNT[x[1]], x[2], s.v(x[3])]
        s.lab[x] = l = "v%d" % len(s.pool); s.pool[l] = y; return l
    def at(s, node, d="main"): s.k += 1; o = "s%d" % s.k; s.df[d]["sites"][o] = node; return o
    def L(s, x, d="main"): return s.at(["literal", s.v(x)], d)
    def p(s): return s.at(["local", "main.p"])
def doc(i):
    f, j = i % 10, i // 10; r = random.Random(331000 + i); b = D()
    p = r.randrange(0, 1 << r.randrange(1, 13)); k = r.randrange(0, 1 << r.randrange(1, 12)); inp = p
    op = lambda o, x, y: b.at(["prim", o, [x, y]])
    if f == 0 or f == 1:
        x = b.p(); rep = j % 3 if f == 0 else j % 2; root = op("add" if f == 0 else "sub", x, x if rep else b.L(k))
    elif f == 2:
        x = b.p(); a = op("sub", x, b.L(k % max(1, p + 1))); b.k += 1; root = "s%d" % b.k
        u = b.at(["local", "main." + root]); t = op("compare", u, b.L(r.randrange(0, 64))); b.df["main"]["sites"][root] = ["let", a, t]
    elif f == 3:
        inp = j % 10; row = ("t",) + tuple(r.randrange(0, 1 << r.randrange(1, 12)) for _ in range(1 + j % 9)); l = b.L(row); root = b.at(["get", l, b.p()])
    elif f == 4:
        x = b.p(); y = [b.L(k), b.p()] if j % 2 else [b.L(("t", k, p)), b.L(("c", "c", 0, k))]; root = b.at(["tuple", [x] + y])
    elif f == 5:
        small = j % 4 < 2; inp = j % 2 if small else p; x = b.p(); a = op("compare", x, b.L(1 if small else k))
        z = b.L(0); x = b.p(); y = op("add", x, b.L(k)); w = b.L(k + 1); root = b.at(["case_of", a, "order", [[0, z], [1, y], [2, w]], None])
    elif f == 6:
        b.df["f"] = {"parameters": ["q"], "sites": {}}; x = b.p(); a = op("compare", x, b.L(k if j % 2 else 1))
        vals = [k, 0] + ([p] if j % 3 else [])
        b.df["f"]["rules"] = [{"patterns": [["con", "order", n, []]], "body": b.L(v, "f")} for n, v in enumerate(vals)]; root = b.at(["call", "f", [a]])
    elif f == 7:
        inp = [p, ("t", p, k), ("c", "c", 0, p), ("c", "c", 1, k), ("c", "c", 0, E)][j % 5]; x = b.p(); y = b.L(k); z = b.L(p + 1); root = b.at(["case_of", x, "c", [[0, y]], z])
    elif f == 8:
        inp = ("c", "c", 0, E)
        for _ in range(j % 4): inp = ("c", "c", 1, inp)
        b.df["f"] = {"parameters": ["q"], "sites": {}}; z = b.L(0, "f"); u = b.at(["local", "f.r1.x"], "f"); t = b.at(["call", "f", [u]], "f"); y = b.at(["prim", "add", [t, b.L(1, "f")]], "f")
        b.df["f"]["rules"] = [{"patterns": [["con", "c", 0, []]], "body": z}, {"patterns": [["con", "c", 1, [["var", "x"]]]], "body": y}]; root = b.at(["call", "f", [b.p()]])
    else: x = b.p(); root = op("add", x, b.L(k))
    s = b.L(100000 + i); root = b.at(["let", s, root]); b.df["main"]["root"] = root
    g = {"W": 10000000, "C": 10000000}
    if f == 9: g = {"W": 1 + j % 35, "C": j % 3} if j % 2 else {"W": 1000, "C": j % 3}
    h = b.v(inp)
    d = {"batch": "DOT-0331", "start": "p%05d" % i, "context": {"admission": "candidate", "admission_map": "candidate-map", "build": "paper-not-installed", "descriptors": {"canonical": "E3", "hash": "e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e", "profile": "a3b-pair"}, "export": "b", "program": "p%05d" % i, "schedule": "no-external-interruption", "scope": "serial-root"},
         "pool": b.pool, "admissions": {"h": h}, "offered": ["h"], "grant": g, "declarations": {"c": 2}, "program": {"entry": "main", "definitions": b.df}, "selection": ["main", "entry", 1], "builtin_pool": [b.lab[E], b.lab[NONE]]}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode() + b"\n"

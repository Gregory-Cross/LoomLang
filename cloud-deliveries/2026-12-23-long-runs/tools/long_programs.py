"""The four long programs of edition 3, and a small writer for them.

A body is a nested Python tuple; `define` gives each part a site of its own, so no operand is ever shared by both sides, and there are no rules:
    ("p", name)               a parameter or the name of a `let`
    ("lit", label)            a pool entry
    ("call", f, a, ...)  ("add"|"sub"|"compare", a, b)  ("get", t, i)  ("length", t)  ("tuple", a, ...)
    ("let", name, a, body)    ("of", subject, choice, {number: body}, otherwise [, name of the content in the arms])
"""
import json
import random
import sys

sys.set_int_max_str_digits(0)
sys.setrecursionlimit(100000)
GRANT = 10**15


def define(name, parameters, body):
    sites, count = {}, [0]

    def put(e, names):
        count[0] += 1
        me = "s%d" % count[0]
        sites[me] = None
        k = e[0]
        if k == "p":
            x = ["local", names.get(e[1], name + "." + e[1])]
        elif k == "lit":
            x = ["literal", e[1]]
        elif k == "call":
            x = ["call", e[1], [put(a, names) for a in e[2:]]]
        elif k in ("add", "sub", "compare"):
            x = ["prim", k, [put(e[1], names), put(e[2], names)]]
        elif k == "get":
            x = ["get", put(e[1], names), put(e[2], names)]
        elif k == "length":
            x = ["length", put(e[1], names)]
        elif k == "tuple":
            x = ["tuple", [put(a, names) for a in e[1:]]]
        elif k == "let":
            a = put(e[2], names)
            x = ["let", a, put(e[3], dict(names, **{e[1]: name + "." + me}))]
        elif k == "of":
            s = put(e[1], names)
            arms = [[n, put(b, dict(names, **{e[5]: "%s.%s.b%d" % (name, me, i)}) if len(e) > 5 else names)] for i, (n, b) in enumerate(e[3].items())]
            x = ["case_of", s, e[2], arms, None if e[4] is None else put(e[4], names)]
        else:
            raise ValueError(k)
        sites[me] = x
        return me
    root = put(body, {})
    return {name: {"parameters": list(parameters), "root": root, "sites": sites}}


class Pool:
    def __init__(self):
        self.entries, self.by = {}, {}

    def put(self, value):
        """A number, a tuple (a Python tuple) or ("case", choice, count, number, value). The label of its entry."""
        if isinstance(value, int):
            key = value
        elif value and value[0] == "case":
            key = ("case",) + tuple(value[1:4]) + (self.put(value[4]),)
        else:
            key = ("t",) + tuple(self.put(v) for v in value)
        if key not in self.by:
            label = "v%d" % len(self.by)
            self.by[key] = label
            self.entries[label] = key if isinstance(key, int) else list(key) if key[0] == "case" else ["tuple", list(key[1:])]
        return self.by[key]

    def name(self, label, value):
        """The entry gets this label (the entry must be new)."""
        old = self.put(value)
        self.entries = {label if k == old else k: ([label if x == old else x for x in v] if isinstance(v, list) and v[0] == "case" else
                        ["tuple", [label if x == old else x for x in v[1]]] if isinstance(v, list) else v) for k, v in self.entries.items()}
        self.by = {k: label if v == old else v for k, v in self.by.items()}


def start(title, definitions, value, *, grant=GRANT, selection=None):
    pool = Pool()
    for label, x in (("zero", 0), ("one", 1), ("two", 2)):
        pool.by[x] = label
        pool.entries[label] = x
    pool.by[("t",)] = "empty"; pool.entries["empty"] = ["tuple", []]
    for label, n in (("no", 0), ("yes", 1)):
        pool.by[("case", "truth", 2, n, "empty")] = label
        pool.entries[label] = ["case", "truth", 2, n, "empty"]
    entry = pool.put(value)
    program = {}
    for d in definitions:
        program.update(d)
    return dict(batch="long", start=title,
                context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"),
                             export="b", program="P0", schedule="no-external-interruption", scope="serial-root"),
                pool=pool.entries, admissions={"input": entry}, offered=["input"], grant=dict(W=grant, C=grant), declarations=[],
                program=dict(entry="main", definitions=program), selection=selection or ["main", "s1", 1], builtin_pool=[])


def raw(d):
    return (json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


P = lambda x: ("p", x)
L = lambda x: ("lit", x)
SAME = lambda a, b, yes, no: ("of", ("compare", a, b), "order", {1: yes}, no)
NEXT = lambda x: ("add", P(x), L("one"))

# 1. The sum of a list. The input is <list, claimed sum>.
SUM = [define("main", ["x"], ("call", "walk", ("get", P("x"), L("zero")), ("length", ("get", P("x"), L("zero"))), ("get", P("x"), L("one")), L("zero"), L("zero"))),
       define("walk", ["t", "n", "w", "i", "s"],
              SAME(P("i"), P("n"),
                   SAME(P("s"), P("w"), L("yes"), L("no")),
                   ("call", "walk", P("t"), P("n"), P("w"), NEXT("i"), ("add", P("s"), ("get", P("t"), P("i"))))))]

# 2. Are all entries of a list different? The input is the list. Both loops are calls of themselves in last place, and the inner one's answer is
# the subject of the outer one's choice. (With the inner loop calling the outer one, both would be "in last place" too; see `pairs_mutual`.)
PAIRS = [define("main", ["x"], ("call", "outer", P("x"), ("length", P("x")), L("zero"))),
         define("outer", ["t", "n", "i"],
                SAME(P("i"), P("n"), L("yes"),
                     ("of", ("call", "inner", P("t"), P("n"), ("get", P("t"), P("i")), NEXT("i")), "truth",
                      {1: ("call", "outer", P("t"), P("n"), NEXT("i"))}, L("no")))),
         define("inner", ["t", "n", "a", "j"],
                SAME(P("j"), P("n"), L("yes"),
                     SAME(P("a"), ("get", P("t"), P("j")), L("no"),
                          ("call", "inner", P("t"), P("n"), P("a"), NEXT("j")))))]
# The same with each loop's last call going to the other loop.
MUTUAL = [define("main", ["x"], ("call", "outer", P("x"), ("length", P("x")), L("zero"))),
          define("outer", ["t", "n", "i"],
                 SAME(P("i"), P("n"), L("yes"), ("call", "inner", P("t"), P("n"), P("i"), ("get", P("t"), P("i")), NEXT("i")))),
          define("inner", ["t", "n", "i", "a", "j"],
                 SAME(P("j"), P("n"), ("call", "outer", P("t"), P("n"), NEXT("i")),
                      SAME(P("a"), ("get", P("t"), P("j")), L("no"),
                           ("call", "inner", P("t"), P("n"), P("i"), P("a"), NEXT("j")))))]

# 3. n indices looked up in a table of m numbers. The input is <table, indices, claimed values>.
LOOKUP = [define("main", ["x"], ("call", "look", ("get", P("x"), L("zero")), ("get", P("x"), L("one")), ("get", P("x"), L("two")),
                                ("length", ("get", P("x"), L("one"))), L("zero"))),
          define("look", ["t", "q", "v", "n", "k"],
                 SAME(P("k"), P("n"), L("yes"),
                      SAME(("get", P("t"), ("get", P("q"), P("k"))), ("get", P("v"), P("k")),
                           ("call", "look", P("t"), P("q"), P("v"), P("n"), NEXT("k")), L("no"))))]

# 4. The points of a complete graph have colours; an edge counts plus its distance between two colours and minus it within one. The input is
# <rows of distances, colours, claimed flag, claimed size>. The running sum is <flag, size>, flag `no` for minus. Zero may carry either flag.
EDGES = [define("main", ["x"], ("call", "outer", ("get", P("x"), L("zero")), ("get", P("x"), L("one")), ("length", ("get", P("x"), L("one"))), L("zero"),
                               ("tuple", L("yes"), L("zero")), ("get", P("x"), L("two")))),
         define("outer", ["r", "c", "n", "i", "sum", "w"],
                SAME(P("i"), P("n"),
                     SAME(("get", P("sum"), L("one")), ("get", P("w"), L("one")),
                          ("of", ("get", P("sum"), L("zero")), "truth",
                           {1: ("get", P("w"), L("zero"))}, ("of", ("get", P("w"), L("zero")), "truth", {1: L("no")}, L("yes"))), L("no")),
                     ("call", "outer", P("r"), P("c"), P("n"), NEXT("i"),
                      ("call", "inner", ("get", P("r"), P("i")), P("c"), P("n"), ("get", P("c"), P("i")), NEXT("i"), P("sum")), P("w")))),
         define("inner", ["d", "c", "n", "a", "j", "sum"],
                SAME(P("j"), P("n"), P("sum"),
                     ("call", "inner", P("d"), P("c"), P("n"), P("a"), NEXT("j"),
                      SAME(P("a"), ("get", P("c"), P("j")),
                           ("call", "minus", ("get", P("sum"), L("zero")), ("get", P("sum"), L("one")), ("get", P("d"), P("j"))),
                           ("call", "plus", ("get", P("sum"), L("zero")), ("get", P("sum"), L("one")), ("get", P("d"), P("j"))))))),
         define("plus", ["f", "s", "d"], ("of", P("f"), "truth", {1: ("tuple", L("yes"), ("add", P("s"), P("d")))},
                ("of", ("compare", P("s"), P("d")), "order", {2: ("tuple", L("no"), ("sub", P("s"), P("d")))}, ("tuple", L("yes"), ("sub", P("d"), P("s")))))),
         define("minus", ["f", "s", "d"], ("of", P("f"), "truth",
                {1: ("of", ("compare", P("s"), P("d")), "order", {0: ("tuple", L("no"), ("sub", P("d"), P("s")))}, ("tuple", L("yes"), ("sub", P("s"), P("d"))))},
                ("tuple", L("no"), ("add", P("s"), P("d")))))]


def total_of(rows, colours):
    n = len(colours)
    return sum((1 if colours[i] != colours[j] else -1) * rows[i][j] for i in range(n) for j in range(i + 1, n))


def make(kind, n, *, right=True, bits=10, seed=1, **k):
    """A start of size n: entries, entries, lookups, points. `right=False` spoils the claim, so that the answer is no after the whole run."""
    rng = random.Random("%s-%d-%d" % (kind, n, seed))
    top = 1 << bits
    title = "%s-%d%s" % (kind, n, "" if right else "-no")
    if kind == "sum":
        t = tuple(rng.randrange(top) for _ in range(n))
        return start(title, SUM, (t, sum(t) + (not right)), **k)
    if kind in ("pairs", "mutual"):
        t = rng.sample(range(max(top, 2 * n)), n)
        if not right:
            t[-1] = t[-2]
        return start(title, PAIRS if kind == "pairs" else MUTUAL, tuple(t), **k)
    if kind == "lookup":
        m = 100
        t = tuple(rng.randrange(top) for _ in range(m))
        q = tuple(rng.randrange(m) for _ in range(n))
        v = [t[i] for i in q]
        if not right:
            v[-1] += 1
        return start(title, LOOKUP, (t, q, tuple(v)), **k)
    if kind == "edges":
        rows = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i):
                rows[i][j] = rows[j][i] = rng.randrange(1, top)
        colours = tuple(rng.randrange(2) for _ in range(n))
        s = total_of(rows, colours)
        flag = ("case", "truth", 2, int((s >= 0) == right), ())
        return start(title, EDGES, (tuple(map(tuple, rows)), colours, (flag, abs(s))), **k)
    raise ValueError(kind)


FOUR = ("sum", "pairs", "lookup", "edges")
if __name__ == "__main__":
    sys.stdout.buffer.write(raw(make(sys.argv[1], int(sys.argv[2]), right="no" not in sys.argv[3:])))

"""Four programs where the limit matters, and small programs that break definitions. examples.py EVALUATOR prints the tables of EXAMPLES.md.

Each program is written with the few helpers below and becomes an ordinary start document."""
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "checks"))
sys.set_int_max_str_digits(0)
import evaluator

BIG = 10**12


class Body:
    """Sites of one definition. Expressions are nested lists; names in quotes are binders written by the caller."""
    def __init__(self, name): self.name, self.sites = name, {}

    def put(self, e, env):
        me = f"n{len(self.sites)}"
        self.sites[me] = None
        k, *x = e
        go = lambda y, more={}: self.put(y, {**env, **more})
        if k == "var": n = ["local", env[x[0]]]
        elif k == "lit": n = ["literal", POOL.setdefault(json.dumps(x[0]), f"v{len(POOL)}")]
        elif k == "let": n = ["let", go(x[1]), go(x[2], {x[0]: f"{self.name}.{me}"})]
        elif k == "call": n = ["call", x[0], [go(y) for y in x[1:]]]
        elif k == "tuple": n = ["tuple", [go(y) for y in x]]
        elif k == "case": n = ["case", x[0], x[1], go(x[2])]
        elif k in ("add", "sub", "compare"): n = ["prim", k, [go(x[0]), go(x[1])]]
        elif k == "get": n = ["get", go(x[0]), go(x[1])]
        elif k == "length": n = ["length", go(x[0])]
        elif k == "match": # subject, choice, [(number, name, body)…], else
            n = ["case_of", go(x[0]), x[1], [[j, go(b, {v: f"{self.name}.{me}.b{i}"})] for i, (j, v, b) in enumerate(x[2])], go(x[3]) if x[3] else None]
        self.sites[me] = n
        return me


def program(name, input_, definitions, declarations=()):
    global POOL
    POOL, defs = {json.dumps(input_): "v0"}, {}
    for d, (ps, e) in definitions.items():
        b = Body(d)
        root = b.put(e, {p: f"{d}.{p}" for p in ps})
        defs[d] = {"parameters": ps, "sites": b.sites, "root": root}
    return {"batch": "examples", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-live"}, "export": "b", "program": name,
            "schedule": "no-external-interruption", "scope": "serial-root"},
            "pool": {v: json.loads(k) for k, v in POOL.items()}, "admissions": {"h": "v0"}, "offered": ["h"], "grant": {},
            "declarations": [list(d) for d in declarations], "program": {"entry": "main", "definitions": defs},
            "selection": ["main", "entry", 1], "builtin_pool": []}


V = lambda x: ["var", x]
N = lambda n: ["lit", n]
IFPOS = lambda x, some, zero: ["match", ["compare", V(x), N(0)], "order", [(2, "_", some)], zero]


def loop(n):
    """s := s + n, n := n − 1. A jump; each turn also forms a tuple that nobody reads again."""
    return program("loop", n, {"main": (["n"], ["call", "sum", V("n"), N(0)]),
        "sum": (["n", "s"], IFPOS("n", ["let", "t", ["tuple", V("n"), V("s")],
            ["call", "sum", ["sub", V("n"), N(1)], ["add", ["get", V("t"), N(1)], V("n")]]], V("s")))})


def recursion(n):
    """n + sum(n − 1), so the calls wait."""
    return program("recursion", n, {"main": (["n"], ["call", "sum", V("n")]),
        "sum": (["n"], IFPOS("n", ["add", V("n"), ["call", "sum", ["sub", V("n"), N(1)]]], N(0)))})


def empty_recursion(n):
    """Waits n deep and forms nothing: the depth is read off a list that belongs to the document."""
    d = program("empty-recursion", 0, {"main": (["l"], ["call", "down", V("l")]),
        "down": (["l"], ["match", V("l"), "list", [(1, "t", ["call", "keep", ["call", "down", V("t")]])], N(7)]),
        "keep": (["x"], V("x"))}, [("list", 2)])
    d["pool"] = {**d["pool"], "e": ["tuple", []], "l0": ["case", "list", 2, 0, "e"], **{f"l{i}": ["case", "list", 2, 1, f"l{i-1}"] for i in range(1, n + 1)}}
    d["admissions"] = {"h": f"l{n}"}
    return d


def tree(n):
    """t := (t, t), n times: 2^n leaves, 3n digits."""
    return program("tree", n, {"main": (["n"], ["call", "grow", V("n"), ["tuple"]]),
        "grow": (["n", "t"], IFPOS("n", ["call", "grow", ["sub", V("n"), N(1)], ["tuple", V("t"), V("t")]], ["length", V("t")]))})


def copied_tree(n):
    """The same tree with every half formed anew."""
    return program("copied-tree", n, {"main": (["n"], ["length", ["call", "grow", V("n")]]),
        "grow": (["n"], IFPOS("n", ["let", "m", ["sub", V("n"), N(1)], ["tuple", ["call", "grow", V("m")], ["call", "grow", V("m")]]], ["tuple"]))})


def search(depth, target, keep=False):
    """All 2^depth numbers of that many digits, depth first, for one that equals target. keep: the misses are kept in a list."""
    last = ["match", ["compare", V("x"), N(target)], "order", [(1, "_", ["case", "option", 1, V("x")])], ["lit", ["none"]]]
    twice = ["add", V("x"), V("x")]
    d = program("search", depth, {"main": (["d"], ["call", "try", V("d"), N(0)]),
        "try": (["d", "x"], IFPOS("d", ["let", "e", ["sub", V("d"), N(1)], ["let", "y", twice,
            ["match", ["call", "try", V("e"), V("y")], "option", [(1, "found", ["case", "option", 1, V("found")])],
             ["call", "try", V("e"), ["add", V("y"), N(1)]]]]], last))})
    d["pool"] = {**{k: v for k, v in d["pool"].items() if v != ["none"]}, "e": ["tuple", []], **{k: ["case", "option", 2, 0, "e"] for k, v in d["pool"].items() if v == ["none"]}}
    return d


def dead_binding(n):
    """Each waiting call holds a tuple that is never read again."""
    return program("dead-binding", n, {"main": (["n"], ["call", "f", V("n")]),
        "f": (["n"], IFPOS("n", ["let", "t", ["tuple", *[V("n")] * 20], ["let", "m", ["sub", V("n"), N(1)],
              ["add", ["length", V("t")], ["call", "f", V("m")]]]], N(0)))})


def measure(exe, d):
    d["grant"] = {"W": BIG, "C": BIG, "L": BIG}
    a = evaluator.cut(*evaluator.run(exe, d))
    assert "end" in a, a
    w, c = (sum(e[3][i] for e in a["events"]) for i in (0, 1))
    need = a["largest"]
    ends = []
    for g in ({"W": w, "C": c, "L": need}, {"W": w, "C": c, "L": need - 1}):
        d["grant"] = g
        ends.append(evaluator.cut(*evaluator.run(exe, d))["end"])
    assert ends[0] == a["end"] and ends[1]["kind"] == "refused" and ends[1]["axis"] == "live", ends
    values = max((e[5][0] + (e[3][1] and e[5][2]) for e in a["events"] if e[5]), default=0)
    rooms = max(e[5][1] + (0 if e[3][1] else e[5][2]) for e in a["events"] if e[5])
    text = a["end"].get("result", a["end"]["kind"])
    return w, c, values, rooms, need, text if len(text) < 30 else text[:27] + "…", ends[1]["site"], ends[1]["visit"]


TABLE = [("loop", loop, [(10,), (100,), (1000,)]), ("recursion", recursion, [(10,), (100,), (200,)]),
         ("recursion that forms nothing", empty_recursion, [(10,), (50,)]), ("shared tree", tree, [(10,), (100,), (300,)]),
         ("copied tree", copied_tree, [(4,), (8,)]), ("search", search, [(4, 11), (8, 200), (8, 999)]), ("dead binding", dead_binding, [(10,), (100,)])]

def row(x):
    exe, i, args = x
    name, f, _ = TABLE[i]
    w, c, v, r, need, t, site, visit = measure(exe, f(*args))
    return f"| {name} | {', '.join(map(str, args))} | {w} | {c} | {v} | {r} | {need} | {t} | {site}, visit {visit} |"


if __name__ == "__main__":
    from multiprocessing import Pool
    print("| Program | Arguments | W | C | Largest V | Largest R | Smallest L | Result | One less is refused at |\n|---|---|---:|---:|---:|---:|---:|---|---|")
    with Pool(4) as pool:
        for line in pool.imap(row, [(sys.argv[1], i, a) for i, t in enumerate(TABLE) for a in t[2]], 1):
            print(line, flush=True)

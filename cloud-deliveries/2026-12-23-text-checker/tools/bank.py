"""The program into which faults.py plants its faults, and the starts that show them.
d(p) = let a = f(p,0) in let t = (a, p, g(a,p)) in compare(get(t,2), length(t))      f(n,s) = case compare(n,0) of 2 -> f(n-1, s+n) else s
g(x,y) = let q = a.1(x) in case_of q a [1 b -> sub(add(b,b shared), y)] else x        h(z) = z, which nothing calls"""
import copy

POOL = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "z": 0, "one": 1, "two": 2, "three": 3, "seventy": 70, "big": 2 ** 40 + 5, "pair": ["tuple", ["one", "two"]]}
D = {"parameters": ["p"], "root": "la", "sites": {
    "la": ["let", "cf", "lt"], "cf": ["call", "f", ["p1", "z1"]], "p1": ["local", "d.p"], "z1": ["literal", "z"],
    "lt": ["let", "t", "cmp"], "t": ["tuple", ["a1", "p2", "cg"]], "a1": ["local", "d.la"], "p2": ["local", "d.p"],
    "cg": ["call", "g", ["a2", "p3"]], "a2": ["local", "d.la"], "p3": ["local", "d.p"],
    "cmp": ["prim", "compare", ["ge", "le"]], "ge": ["get", "t1", "ix"], "t1": ["local", "d.lt"], "ix": ["literal", "two"], "le": ["length", "t2"], "t2": ["local", "d.lt"]}}
F = {"parameters": ["n", "s"], "root": "an", "sites": {
    "an": ["case_of", "c", "order", [[2, "again"]], "s1"], "c": ["prim", "compare", ["n1", "z"]], "n1": ["local", "f.n"], "z": ["literal", "z"],
    "again": ["call", "f", ["less", "more"]], "less": ["prim", "sub", ["n2", "o"]], "n2": ["local", "f.n"], "o": ["literal", "one"],
    "more": ["prim", "add", ["s2", "n3"]], "s2": ["local", "f.s"], "n3": ["local", "f.n"], "s1": ["local", "f.s"]}}
G = {"parameters": ["x", "y"], "root": "lq", "sites": {
    "lq": ["let", "q", "an"], "q": ["case", "a", 1, "x1"], "x1": ["local", "g.x"],
    "an": ["case_of", "q1", "a", [[1, "su"]], "x2"], "q1": ["local", "g.lq"], "su": ["prim", "sub", ["ad", "y1"]], "ad": ["prim", "add", ["b", "b"]],
    "b": ["local", "g.an.b0"], "y1": ["local", "g.y"], "x2": ["local", "g.x"]}}
H = {"parameters": ["w"], "root": "u", "sites": {"u": ["local", "h.w"]}}


def start(offered="three", W=100000, C=100000, schedule="no-external-interruption", selection=("f", "again", 2)):
    return {"batch": "B", "start": f"{offered}-{W}-{C}", "pool": POOL, "builtin_pool": ["e", "none"], "admissions": {k: k for k in ("z", "one", "three", "seventy", "big", "pair")},
            "offered": [offered], "grant": {"W": W, "C": C}, "declarations": [["a", 2]], "program": {"entry": "d", "definitions": copy.deepcopy({"d": D, "f": F, "g": G, "h": H})},
            "selection": list(selection), "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
            "export": "b", "program": "P", "schedule": schedule, "scope": "serial-root"}}


def starts():
    """Same program, so one text serves them all: inputs, exact and short grants, stops at all three boundaries."""
    out = [start(x) for x in ("three", "z", "one", "seventy", "pair")] + [start("three", W, C) for W, C in ((0, 9), (60, 99), (150, 99), (250, 99), (400, 7), (400, 12))]
    for s, v, a in (("p1", 1, "before-quote"), ("cg", 1, "commit"), ("su", 1, "hold"), ("again", 2, "hold"), ("b", 2, "commit"), ("cmp", 1, "before-quote"), ("n2", 3, "commit")):
        f = next(f for f, d in (("d", D), ("f", F), ("g", G)) if s in d["sites"])
        out.append(start(schedule={"selection": [f, s, v], "after": a, "cause": "timer"}))
    return out + [start("three", selection=("d", "cg", 1)), start("three", selection=("g", "b", 2))]


def cuts(lab):
    """The grants of work that end the run just before each of its events."""
    import json
    lines = [json.loads(x) for x in lab.reference(lab.raw(start()), "ordinary")[1].splitlines()]
    return sorted({100000 - x["balances_before"][0] for x in lines if x["kind"] == "private-event"})

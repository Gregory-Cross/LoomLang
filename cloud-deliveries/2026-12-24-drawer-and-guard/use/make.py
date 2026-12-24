"""make.py DRAWER OUT : the program of this folder three times, as documents and as Lean text.
DRAWER is the folder of package 0613. with: three of its definitions (quotient, mul, max); without: the operations written out, and the answer
for b = 0 tested by hand; plain: the same with a plain `max`, as the shelf writes `lt`.
On <a, b, c>: the least multiple of b that isn't below a, or c if that is larger; option.0(<>) if b = 0 or one is no number."""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import drawer
from native import start
OUT = Path(sys.argv[2])
E0 = ("tuple",)
NONE = ("literal", ("case", "option", 2, 0, E0))
L, N = drawer.L, drawer.N
field = lambda i: ("get", L("main.x"), N(i))
up = ("prim", "add", L("a"), ("prim", "sub", L("b"), N(1)))
some = lambda e, name, then: ("case_of", e, "option", [(1, name, then)], NONE)
cases = lambda x, y, a: ("case_of", ("prim", "compare", x, y), "order", [(i, "_", e) for i, e in enumerate(a)], None)
bind3 = lambda e: ("let", "a", field(0), ("let", "b", field(1), ("let", "c", field(2), e)))
product = ("prim", "mul", ("get", ("prim", "divmod", up, L("b")), N(0)), L("b"))
MAIN = {
    "with": bind3(some(("call", "quotient", [up, L("b")]), "q", some(("call", "mul", [L("q"), L("b")]), "m",
            some(("call", "max", [L("m"), L("c")]), "z", L("z"))))),
    "without": bind3(cases(N(0), L("b"), [("let", "m", product, cases(L("m"), L("c"), [L("c"), L("m"), L("m")])), NONE, NONE])),
    "plain": bind3(cases(N(0), L("b"), [("call", "larger", [product, L("c")]), NONE, NONE]))}
LARGER = cases(L("main.x"), L("main.y"), [L("main.y"), L("main.x"), L("main.x")])

def value(v):
    if type(v) is int: return f".nat {v}"
    if v[0] == "tuple": return ".tuple [" + ", ".join(value(x) for x in v[1:]) + "]"
    return f".case ⟨\"{v[1]}\", {v[2]}⟩ {v[3]} ({value(v[4])})"

def define(doc, name, params, tree, places):
    sites, count = {}, [0]
    def go(t, env):                                    # env: innermost first, (name in the tree, name in the document)
        s = f"s{count[0]}"; count[0] += 1; sites[s] = None; at, o = f"⟨\"{name}\", \"{s}\"⟩", t[0]
        if o == "local":
            i = next(i for i, (n, _) in enumerate(env) if n == t[1]); sites[s] = ["local", env[i][1]]; return f"(.loc {at} {i})"
        if o == "literal":
            sites[s] = ["literal", drawer.intern(doc["pool"], t[1])]; return f"(.lit {at} ({value(t[1])}))"
        if o == "prim":
            a, b = f"s{count[0]}", go(t[2], env); c, d = f"s{count[0]}", go(t[3], env)
            sites[s] = ["prim", t[1], [a, c]]; return f"(.prim {at} .{t[1]} {b} {d})"
        if o == "get":
            a, b = f"s{count[0]}", go(t[1], env); c, d = f"s{count[0]}", go(t[2], env)
            sites[s] = ["get", a, c]; return f"(.get {at} {b} {d})"
        if o == "call":
            ids, args = [], []
            for x in t[2]: ids.append(f"s{count[0]}"); args.append(go(x, env))
            sites[s] = ["call", t[1], ids]; return f"(.call {at} {places[t[1]]} [{', '.join(args)}])"
        if o == "let":
            a, b = f"s{count[0]}", go(t[2], env); c, d = f"s{count[0]}", go(t[3], [(t[1], f"{name}.{s}")] + env)
            sites[s] = ["let", a, c]; return f"(.letIn {at} {b} {d})"
        a, b = f"s{count[0]}", go(t[1], env); arms, text = [], []
        for k, (j, n, x) in enumerate(t[3]):
            arms.append([j, f"s{count[0]}"]); text.append(f"({j}, {go(x, [(n, f'{name}.{s}.b{k}')] + env)})")
        c = f"s{count[0]}" if t[4] else None; d = f"(some {go(t[4], env)})" if t[4] else "none"
        sites[s] = ["case_of", a, t[2], arms, c]
        return f"(.caseOf {at} {b} ⟨\"{t[2]}\", {2 if t[2] == 'option' else 3}⟩ [{', '.join(text)}] {d})"
    e = go(tree, [(f"main.{p}", f"{name}.{p}") for p in params])
    doc["program"]["definitions"][name] = {"parameters": params, "root": "s0", "sites": sites}
    return f"⟨\"{name}\", {len(params)}, .plain {e}⟩"

lean = ["import Meaning\n/- Written by make.py. -/\nnamespace LoomE4.Drawer613\n"]
for kind, tree in MAIN.items():
    doc = {"program": {"entry": "main", "definitions": {}}, "declarations": [], "pool": {}, "builtin_pool": []}
    names = ["quotient", "mul", "max"] if kind == "with" else ["larger"] if kind == "plain" else []
    text = [define(doc, "main", ["x"], tree, {n: i + 1 for i, n in enumerate(names)})]
    if kind == "with":
        for n in names: doc, got = drawer.install(doc, n); assert got == n
        text += [f"def_{n} \"{n}\"" for n in names]
    if kind == "plain": text.append(define(doc, "larger", ["x", "y"], LARGER, {}))
    lean.append(f"def {kind}_ : Program := ⟨[], [{', '.join(text)}], 0⟩\n")
    for i, v in enumerate(([10, 4, 3], [10, 4, 30], [8, 4, 0], [10, 0, 3], [1000003, 1021, 5], [E0, 4, 3])):
        (OUT / f"{kind}-{i}.json").write_text(json.dumps(start(doc, v), separators=(",", ":")) + "\n")
    (OUT / f"{kind}.json").write_text(json.dumps(doc) + "\n")
    print(kind, len(doc["program"]["definitions"]), "definitions,", sum(len(d["sites"]) for d in doc["program"]["definitions"].values()), "sites, of them in main", len(doc["program"]["definitions"]["main"]["sites"]))
lean.append("end LoomE4.Drawer613\n")
(OUT / "UsePrograms.lean").write_text("\n".join(lean), encoding="utf-8")

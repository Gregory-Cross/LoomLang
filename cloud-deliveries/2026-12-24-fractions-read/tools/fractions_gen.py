"""Writes docs/start/fractions.json (signed.json's ten, nine for fractions, a main) and Shelf4/Fractions/Library.lean from the words below."""
import json, sys, textwrap, pathlib
T = pathlib.Path(sys.argv[1]); doc = json.loads((T / "docs/start/signed.json").read_text(encoding="utf-8")); ten = {k: v for k, v in doc["program"]["definitions"].items() if k != "main"}
C = lambda n, *a: ["call", n, list(a)]; P = lambda o, a, b: ["prim", o, [a, b]]; G = lambda t, i: ["get", t, ("lit", "zero" if i == 0 else "one")]; V = lambda x: ("var", x); L = lambda n: ("lit", n)
is0 = lambda x, a, b: ["case_of", P("compare", x, L("zero")), "order", [[1, a]], b]
def let(x, a, b): return ["let", x, a, b]
n, d, x, y, v, g, a, b = map(V, "ndxyvgab"); top = lambda x: G(x, 0); den = lambda x: G(x, 1); cross = lambda x, y: C("multiply", top(x), C("fromNat", den(y))); some = lambda e: ["case", "option", 1, e]
NINE = {
 "gcdNat": ("ab", is0(b, a, C("gcdNat", b, G(P("divmod", a, b), 1)))),
 "normalizeFrac": ("nd", let("g", C("gcdNat", C("abs", n), d), ["tuple", [G(C("dividePositive", n, g), 0), G(P("divmod", d, g), 0)]])),
 "fromTwo": ("nd", let("a", C("abs", d), is0(a, L("no fraction"), some(C("normalizeFrac", ["case_of", d, "signed", [[0, n], [1, C("negate", n)]], None], a))))),
 "fracAdd": ("xy", C("normalizeFrac", C("add", cross(x, y), cross(y, x)), P("mul", den(x), den(y)))),
 "fracSub": ("xy", C("fracAdd", x, ["tuple", [C("negate", top(y)), den(y)]])),
 "fracMul": ("xy", C("normalizeFrac", C("multiply", top(x), top(y)), P("mul", den(x), den(y)))),
 "fracDiv": ("xy", C("fromTwo", cross(x, y), cross(y, x))),
 "fracCmp": ("xy", C("compare", cross(x, y), cross(y, x))),
 "wholeRest": ("x", let("v", C("dividePositive", top(x), den(x)), ["tuple", [G(v, 0), C("normalizeFrac", C("fromNat", G(v, 1)), den(x))]]))}
MAIN = {"parameters": ["x"], "root": "answer", "sites": {"answer": ["call", "fracAdd", ["square", "half1"]], "square": ["call", "fracMul", ["x1", "x2"]], "half1": ["literal", "half"], "x1": ["local", "main.x"], "x2": ["local", "main.x"]}}
def define(name, params, e):
    sites = {}
    def go(e, scope):
        k = f"s{len(sites)}"; sites[k] = None
        if e[0] == "var": sites[k] = ["local", scope[e[1]]]
        elif e[0] == "lit": sites[k] = ["literal", e[1]]
        elif e[0] in ("call", "prim"): sites[k] = [e[0], e[1], [go(z, scope) for z in e[2]]]
        elif e[0] == "tuple": sites[k] = ["tuple", [go(z, scope) for z in e[1]]]
        elif e[0] == "get": sites[k] = ["get", go(e[1], scope), go(e[2], scope)]
        elif e[0] == "case": sites[k] = ["case", e[1], e[2], go(e[3], scope)]
        elif e[0] == "let": i = go(e[2], scope); sites[k] = ["let", i, go(e[3], {**scope, e[1]: f"{name}.{k}"})]
        elif e[0] == "case_of": s = go(e[1], scope); sites[k] = ["case_of", s, e[2], [[j, go(z, scope)] for j, z in e[3]], None if e[4] is None else go(e[4], scope)]
        return k
    root = go(e, {p: f"{name}.{p}" for p in params}); return {"parameters": list(params), "root": root, "sites": sites}
nine = {k: define(k, *v) for k, v in NINE.items()}; defs = {"main": MAIN, **ten, **nine}
doc["start"] = "fractions"; pool = {"two": 2, "three": 3, "plus two": ["case", "signed", 2, 0, "two"], "two thirds": ["tuple", ["plus two", "three"]], "plus one": ["case", "signed", 2, 0, "one"], "half": ["tuple", ["plus one", "two"]]}
doc["pool"] = {**pool, **{k: v for k, v in doc["pool"].items() if k not in ("three", "ten")}, "no fraction": ["case", "option", 2, 0, "empty"]}
doc["admissions"] = {"input": "two thirds"}; doc["grant"] = {"W": 100000, "C": 10000}; doc["program"] = {**doc["program"], "definitions": defs}
def dump(doc):                                                       # one line for each member of the pool, and for some sites of a definition
    j = lambda v: json.dumps(v, ensure_ascii=False); out = []
    for k, v in doc.items():
        if k == "pool": out.append(' "pool": {\n' + ",\n".join(f"  {j(a)}: {j(b)}" for a, b in v.items()) + "}")
        elif k == "program":
            rows = []
            for n_, d_ in v["definitions"].items():
                lines, line = [], ""
                for s, e in d_["sites"].items():
                    t = f"{j(s)}: {j(e)}, "
                    if len(line) + len(t) > 170: lines.append(line.rstrip()); line = ""
                    line += t
                rows.append(f"  {j(n_)}: {{\"parameters\": {j(d_['parameters'])}, \"root\": {j(d_['root'])}, \"sites\": {{\n   " + "\n   ".join(lines + [line.rstrip(", ")]) + "}}")
            out.append(' "program": {' + "".join(f"{j(a)}: {j(b)}, " for a, b in v.items() if a != "definitions") + '"definitions": {\n' + ",\n".join(rows) + "}}")
        else: out.append(f" {j(k)}: {j(v)}")
    return "{\n" + ",\n".join(out) + "\n}\n"
text = dump(doc); assert json.loads(text) == doc; (T / "docs/start/fractions.json").write_text(text, encoding="utf-8")
# Lean
order = [*ten, *nine]; decl = {"signed": 2, "option": 2, "order": 3}; q = lambda s: json.dumps(s, ensure_ascii=False); ch = lambda c: f"⟨{q(c)},{decl[c]}⟩"
def val(r):
    w = doc["pool"][r]
    return f"(.nat {w})" if isinstance(w, int) else "(.tuple [" + ",".join(map(val, w[1])) + "])" if w[0] == "tuple" else f"(.case {ch(w[1])} {w[3]} {val(w[4])})"
def body(name, at):
    S = defs[name]["sites"]
    def go(s, sc):
        e = S[s]; t = f"⟨{q(name)}, {q(s)}⟩"; m = lambda xs: "[" + ",".join(go(z, sc) for z in xs) + "]"; k = e[0]
        if k == "local": return f"(.loc {t} {sc.index(e[1])})"
        if k == "literal": return f"(.lit {t} {val(e[1])})"
        if k == "prim": return f"(.prim {t} .{e[1]} {go(e[2][0], sc)} {go(e[2][1], sc)})"
        if k == "get": return f"(.get {t} {go(e[1], sc)} {go(e[2], sc)})"
        if k == "tuple": return f"(.tup {t} {m(e[1])})"
        if k == "case": return f"(.cas {t} {ch(e[1])} {e[2]} {go(e[3], sc)})"
        if k == "call": return f"(.call {t} {at(order.index(e[1]))} {m(e[2])})"
        if k == "let": return f"(.letIn {t} {go(e[1], sc)} {go(e[2], [name + '.' + s] + sc)})"
        arms = ",".join(f"({j},{go(b_, [f'{name}.{s}.b{i}'] + sc)})" for i, (j, b_) in enumerate(e[3]))
        return f"(.caseOf {t} {go(e[1], sc)} {ch(e[2])} [{arms}] " + ("none" if e[4] is None else f"(some {go(e[4], sc)})") + ")"
    return go(defs[name]["root"], [f"{name}.{p}" for p in defs[name]["parameters"]])
wrap = lambda s: "\n".join(textwrap.wrap(s, 150, subsequent_indent="  ", break_long_words=False, break_on_hyphens=False))
out = ["""import Shelf4.Signed.Proved
/-
The nine definitions for fractions of `docs/start/fractions.json`, as the audit compares them with that file. They stand on the ten for
negative numbers. `at_ i` is the place of definition i in the program that uses them, and the ten come first:

 10 gcdNat    11 normalizeFrac   12 fromTwo   13 fracAdd     14 fracSub
 15 fracMul   16 fracDiv         17 fracCmp   18 wholeRest
-/
namespace LoomE4.Fractions
"""]
for k in nine:
    out.append(wrap(f"def body_{k} (at_ : Nat → Nat) : Expr := {body(k, lambda i: f'(at_ {i})')}")); out.append(f"def def_{k} (at_ : Nat → Nat) : Def := ⟨{q(k)}, {len(nine[k]['parameters'])}, .plain (body_{k} at_)⟩\n")
out.append("/-- The nine in the order of the file. -/\ndef library (at_ : Nat → Nat) : List Def :=\n" + wrap("  [" + ", ".join(f"def_{k} at_" for k in nine) + "]") + "\n\nend LoomE4.Fractions\n")
(T / "reference/lean/E4-shelf/Shelf4/Fractions").mkdir(exist_ok=True); (T / "reference/lean/E4-shelf/Shelf4/Fractions/Library.lean").write_text("\n".join(out), encoding="utf-8")
print("main:", body("main", lambda i: str(i + 1)))

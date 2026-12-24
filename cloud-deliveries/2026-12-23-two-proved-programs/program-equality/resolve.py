#!/usr/bin/env python3
"""Resolve a shelf program from its JSON file, written from PROGRAM-INPUT.md, without Loom's own Lean reader.

    resolve.py show  PROGRAM.json                 readable text
    resolve.py lean  PROGRAM.json NAME TERM MOD   a Lean file: NAME is the resolved program, and `TERM = NAME` by rfl

A local becomes its position in the environment, innermost binder first, then parameters in written order;
a definition its position in the document, a literal its value. Every site must be used exactly once."""
import json, sys

BUILTIN = {"option": 2, "order": 3, "truth": 2}

def load(path):
    d = json.load(open(path, encoding="utf-8"))
    p = d["program"]
    return d, p, list(p["definitions"].items())

def value(pool, r):
    v = pool[r]
    if isinstance(v, int): return ("nat", v)
    if v[0] == "tuple": return ("tuple", [value(pool, x) for x in v[1]])
    return ("case", (v[1], v[2]), v[3], value(pool, v[4]))

def lv(v):
    if v[0] == "nat": return f"(.nat {v[1]})"
    if v[0] == "tuple": return "(.tuple [" + ", ".join(map(lv, v[1])) + "])"
    return f'(.case ⟨"{v[1][0]}", {v[1][1]}⟩ {v[2]} {lv(v[3])})'

def sv(v):
    if v[0] == "nat": return str(v[1])
    if v[0] == "tuple": return "⟨" + ",".join(map(sv, v[1])) + "⟩"
    return f"{v[1][0]}.{v[2]}" + ("" if v[3] == ("tuple", []) else f"({sv(v[3])})")

class Def:
    def __init__(s, doc, index, name, d):
        s.pool, s.index, s.name, s.d, s.seen = {"empty": ["tuple", []], **doc["pool"]}, index, name, d, set()
        s.counts = {**BUILTIN, **dict(doc["declarations"])}
    def pos(s, scope, x):
        assert scope.count(x) == 1, (s.name, x, scope)
        return scope.index(x)
    def choice(s, c): return f'⟨"{c}", {s.counts[c]}⟩'
    def expr(s, o, scope):
        assert o not in s.seen, (s.name, o, "used twice"); s.seen.add(o)
        e, at = s.d["sites"][o], f'⟨"{s.name}", "{o}"⟩'
        E = lambda x, sc=scope: s.expr(x, sc)
        k = e[0]
        if k == "local": return f"(.loc {at} {s.pos(scope, e[1])})", e[1].split(".", 1)[1]
        if k == "literal":
            v = value(s.pool, e[1]); return f"(.lit {at} {lv(v)})", sv(v)
        if k == "let":
            a = E(e[1]); b = E(e[2], [f"{s.name}.{o}"] + scope)
            return f"(.letIn {at} {a[0]} {b[0]})", f"let {o} = {a[1]} in\n{b[1]}"
        if k in ("call", "tuple"):
            args = e[2] if k == "call" else e[1]
            r = [E(x) for x in args]; ls = "[" + ", ".join(x[0] for x in r) + "]"; ss = ", ".join(x[1] for x in r)
            return (f"(.call {at} {s.index[e[1]]} {ls})", f"{e[1]}({ss})") if k == "call" else (f"(.tup {at} {ls})", f"⟨{ss}⟩")
        if k == "case":
            a = E(e[3]); return f"(.cas {at} {s.choice(e[1])} {e[2]} {a[0]})", f"{e[1]}.{e[2]}({a[1]})"
        if k == "case_of":
            a = E(e[1]); arms = [(j, E(b, [f"{s.name}.{o}.b{i}"] + scope)) for i, (j, b) in enumerate(e[3])]
            els = E(e[4]) if e[4] is not None else None
            ind = lambda t: t.replace("\n", "\n    ")
            return (f"(.caseOf {at} {a[0]} {s.choice(e[2])} [" + ", ".join(f"({j}, {b[0]})" for j, b in arms) + "] " +
                    (f"(some {els[0]})" if els else "none") + ")",
                    f"case {o} {a[1]} of {e[2]}" + "".join(f"\n  {j} => {ind(b[1])}" for j, b in arms) +
                    (f"\n  else => {ind(els[1])}" if els else ""))
        if k == "prim":
            a, b = map(E, e[2]); op = {"add": "+", "sub": "-", "compare": "<=>"}[e[1]]
            return f"(.prim {at} .{e[1]} {a[0]} {b[0]})", f"({a[1]} {op} {b[1]})"
        if k == "length": a = E(e[1]); return f"(.len {at} {a[0]})", f"len({a[1]})"
        if k == "get": a, b = E(e[1]), E(e[2]); return f"(.get {at} {a[0]} {b[0]})", f"{a[1]}[{b[1]}]"
        raise ValueError(k)
    def pattern(s, q, rule):
        if q[0] == "var": return ".var", [q[1]], q[1]
        _, c, j, ch = q
        if not ch: return f"(.con0 {s.choice(c)} {j})", [], f"{c}.{j}"
        t, b, r = s.pattern(ch[0], rule); return f"(.con1 {s.choice(c)} {j} {t})", b, f"{c}.{j}({r})"
    def run(s):
        ps = s.d["parameters"]
        if "root" in s.d:
            l, t = s.expr(s.d["root"], [f"{s.name}.{x}" for x in ps]); body = f"(.plain {l})"
        else:
            ls, ts = [], []
            for i, r in enumerate(s.d["rules"]):
                pats = r["patterns"] if isinstance(r, dict) else r[0]; b = r["body"] if isinstance(r, dict) else r[1]
                q = [s.pattern(p, i) for p in pats]
                e = s.expr(b, [f"{s.name}.r{i}.{x}" for z in q for x in z[1]])
                ls.append(f"⟨[{', '.join(z[0] for z in q)}], {e[0]}⟩"); ts.append(f"| {', '.join(z[2] for z in q)} => {e[1]}")
            body, t = f"(.ruled [{', '.join(ls)}])", "\n".join(ts)
        assert s.seen == set(s.d["sites"]), (s.name, "unused sites", set(s.d["sites"]) - s.seen)
        return f'⟨"{s.name}", {len(ps)}, {body}⟩', f"{s.name}({', '.join(ps)}) =\n" + "\n".join("  " + x for x in t.split("\n"))

def main():
    mode, path = sys.argv[1:3]
    doc, p, defs = load(path)
    index = {n: i for i, (n, _) in enumerate(defs)}
    out = [Def(doc, index, n, d).run() for n, d in defs]
    if mode == "show":
        print(f"entry {p['entry']}; choices {doc['declarations']}; {sum(len(d['sites']) for _, d in defs)} sites\n")
        print("\n\n".join(t for _, t in out)); return
    name, term, mod = sys.argv[3:6]
    decl = ", ".join(f'⟨"{c}", {n}⟩' for c, n in doc["declarations"])
    print(f"import {mod}\nopen LoomE3\nset_option maxRecDepth 100000\n")
    for i, (l, _) in enumerate(out): print(f"def {name}_{i} : Def :=\n  {l}")
    print(f"def {name} : Program := ⟨[{decl}],\n  [{', '.join(f'{name}_{i}' for i in range(len(out)))}], {index[p['entry']]}⟩\n")
    print(f"/-- {len(defs)} definitions, {sum(len(d['sites']) for _, d in defs)} sites, node for node. -/")
    print(f"theorem {name}_same : {term} = {name} := by rfl\n#print axioms {name}_same")
if __name__ == "__main__": main()

"""Print PROGRAM.json as text, from the data alone. python -I readable.py PROGRAM.json"""
import json, sys
D = json.load(open(sys.argv[1], encoding="utf-8"))
pool = D["pool"]
for name, f in D["program"]["definitions"].items():
    s = f["sites"]; seen = []
    def t(k, ind):
        seen.append(k); n = s[k]; op = n[0]; pad = "\n" + "  " * ind
        if op == "local": return n[1]
        if op == "literal": return "#" + n[1]
        if op == "prim": return f"{n[1]}({t(n[2][0], ind)}, {t(n[2][1], ind)})"
        if op == "call": return n[1] + "(" + ", ".join(t(x, ind) for x in n[2]) + ")"
        if op == "tuple": return "<" + ", ".join(t(x, ind) for x in n[1]) + ">"
        if op == "case": return f"{n[1]}.{n[2]}({t(n[3], ind)})"
        if op == "get": return f"get({t(n[1], ind)}, {t(n[2], ind)})"
        if op == "length": return f"length({t(n[1], ind)})"
        if op == "let": return f"{pad}{name}.{k} := {t(n[1], ind + 1)};{pad}{t(n[2], ind)}"
        if op == "case_of":
            assert n[4] is None
            return f"case {t(n[1], ind)} of {n[2]}" + "".join(f"{pad}| {i} -> {t(b, ind + 1)}" for i, b in n[3])
        raise ValueError(op)
    print(f"\n== {name}({', '.join(f['parameters'])})  [{len(s)} sites]")
    if "root" in f: print(t(f["root"], 1))
    else:
        for r in f["rules"]: print("  ", r["patterns"], "->", t(r["body"], 1))
    assert sorted(seen) == sorted(s), "a site is unused or used twice"
print("\npool", pool, D["declarations"], D["builtin_pool"])

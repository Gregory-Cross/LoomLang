"""read.py program.json : each site of each definition on a line of its own, in the order of the tree. The second reader's own."""
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); P = d["program"]
COUNT = {"option": 2, "order": 3, "truth": 2, **dict(map(tuple, d["declarations"]))}
names = list(P["definitions"])
def value(k):
    v = d["pool"][k]
    if type(v) is int: return f"{v}"
    if v[0] == "tuple": return "<" + ",".join(value(x) for x in v[1]) + ">"
    assert v[0] == "case" and COUNT[v[1]] == v[2], v
    return f"{v[1]}/{v[2]}.{v[3]}({value(v[4])})"
used = set()
def site(D, name, i, env, depth):
    s = D["sites"][i]; k = s[0]; at = f"{depth} {name}.{i} "; used.add((name, i)); go = lambda j, e=env: site(D, name, j, e, depth + 1)
    if k == "local": yield at + f"local {env.index(s[1])}"
    elif k == "literal": yield at + "literal " + value(s[1])
    elif k == "let": yield at + "let"; yield from go(s[1]); yield from go(s[2], [f"{name}.{i}"] + env)
    elif k == "call":
        yield at + f"call {names.index(s[1])} {len(s[2])}"
        for a in s[2]: yield from go(a)
    elif k == "tuple":
        yield at + f"tuple {len(s[1])}"
        for a in s[1]: yield from go(a)
    elif k == "case": yield at + f"case {s[1]}/{COUNT[s[1]]}.{s[2]}"; yield from go(s[3])
    elif k == "prim": assert len(s[2]) == 2; yield at + f"prim {s[1]}"; yield from go(s[2][0]); yield from go(s[2][1])
    elif k == "length": yield at + "length"; yield from go(s[1])
    elif k == "get": yield at + "get"; yield from go(s[1]); yield from go(s[2])
    elif k == "case_of":
        yield at + f"case_of {s[2]}/{COUNT[s[2]]} {[j for j, _ in s[3]]} {'no else' if s[4] is None else 'else'}"; yield from go(s[1])
        for j, b in s[3]: yield from go(b, [f"{name}.{i}.b{j}"] + env)
        if s[4] is not None: yield from go(s[4])
    else: raise ValueError(s)
print("declared", [f"{a}/{b}" for a, b in d["declarations"]]); print("entry", names.index(P["entry"]))
for n, D in P["definitions"].items():
    assert "rules" not in D; print("def", n, len(D["parameters"]))
    print(*site(D, n, D["root"], [f"{n}.{p}" for p in D["parameters"]], 1), sep="\n")
total = {(n, i) for n, D in P["definitions"].items() for i in D["sites"]}
print("sites", len(total), "reached", len(used), file=sys.stderr); assert total == used

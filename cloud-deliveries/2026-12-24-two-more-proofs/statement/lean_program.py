"""Writes the Lean text of a shelf program from its program.json. usage: python3 -I lean_program.py program.json namespace number comment"""
import json, sys
doc = json.load(open(sys.argv[1], encoding="utf-8"))
prog, pool, ns, number, comment = doc["program"], doc["pool"], sys.argv[2], sys.argv[3], sys.argv[4]
count = {"option": 2, "order": 3, "truth": 2, **dict(map(tuple, doc["declarations"]))}
names = list(prog["definitions"])
ch = lambda c: f'⟨"{c}",{count[c]}⟩'
def value(l):
    v = pool[l]
    if type(v) is int: return f"(.nat {v})"
    if v[0] == "tuple": return "(.tuple [" + ", ".join(map(value, v[1])) + "])"
    _, c, k, j, p = v
    assert count[c] == k
    return f"(.case {ch(c)} {j} {value(p)})"
def expr(d, S, s, env):
    x, at = S[s], f'⟨"{d}","{s}"⟩'
    e = lambda t, env=env: expr(d, S, t, env)
    kind = x[0]
    if kind == "local": return f"(.loc {at} {env.index(x[1])})"
    if kind == "literal": return f"(.lit {at} {value(x[1])})"
    if kind == "let": return f"(.letIn {at} {e(x[1])} {e(x[2], [f'{d}.{s}'] + env)})"
    if kind == "call": return f"(.call {at} {names.index(x[1])} [{', '.join(map(e, x[2]))}])"
    if kind == "tuple": return f"(.tup {at} [{', '.join(map(e, x[1]))}])"
    if kind == "case": return f"(.cas {at} {ch(x[1])} {x[2]} {e(x[3])})"
    if kind == "prim": return f"(.prim {at} .{x[1]} {e(x[2][0])} {e(x[2][1])})"
    if kind == "length": return f"(.len {at} {e(x[1])})"
    if kind == "get": return f"(.get {at} {e(x[1])} {e(x[2])})"
    if kind == "case_of":
        arms = ", ".join(f"({j},{e(b, [f'{d}.{s}.b{i}'] + env)})" for i, (j, b) in enumerate(x[3]))
        return f"(.caseOf {at} {e(x[1])} {ch(x[2])} [{arms}] {'none' if x[4] is None else '(some ' + e(x[4]) + ')'})"
    raise ValueError(x)
print(f"import LoomE3.Program\n/-\n{comment}\n-/\nnamespace LoomE3.{ns}\nset_option maxRecDepth 20000")
for d, b in prog["definitions"].items():
    print(f"def {d}Body : Expr := {expr(d, b['sites'], b['root'], [f'{d}.{p}' for p in b['parameters']])}")
    print(f'def {d}Def : Def := ⟨"{d}", {len(b["parameters"])}, .plain {d}Body⟩')
print(f"def program : Program := ⟨[{', '.join(ch(c) for c, _ in doc['declarations'])}], [{', '.join(d + 'Def' for d in names)}], {names.index(prog['entry'])}⟩")
print(f"end LoomE3.{ns}")

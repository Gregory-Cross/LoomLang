"""Write a program document as Lean text for reference/lean/E4-shelf. usage: lean_program.py program.json NAMESPACE > Program.lean
Trust nothing here: checks/Audit.lean reads the document again and compares."""
import json, sys
d = json.load(open(sys.argv[1])); D = d["program"]["definitions"]; names = list(D); pool = d["pool"]; q = json.dumps
choices = {"truth": 2, "order": 3, "option": 2, **dict(d["declarations"])}
OP = {"and": "band", "or": "bor", "xor": "bxor"}
def val(k):
    v = pool[k]
    if type(v) is int: return f"(.nat {v})"
    if v[0] == "tuple": return "(.tuple [" + ", ".join(map(val, v[1])) + "])"
    return f"(.case ⟨{q(v[1])}, {v[2]}⟩ {v[3]} {val(v[4])})"
def ex(n, s, env):
    r = D[n]["sites"][s]; a = f"⟨{q(n)}, {q(s)}⟩"; k = r[0]; f = lambda t, e=env: ex(n, t, e)
    if k == "local": return f"(.loc {a} {env.index(r[1])})"
    if k == "literal": return f"(.lit {a} {val(r[1])})"
    if k == "prim": return f"(.prim {a} .{OP.get(r[1], r[1])} {f(r[2][0])} {f(r[2][1])})"
    if k == "call": return f"(.call {a} {names.index(r[1])} [" + ", ".join(map(f, r[2])) + "])"
    if k == "get": return f"(.get {a} {f(r[1])} {f(r[2])})"
    if k == "length": return f"(.len {a} {f(r[1])})"
    if k == "tuple": return f"(.tup {a} [" + ", ".join(map(f, r[1])) + "])"
    if k == "let": return f"(.letIn {a} {f(r[1])} {f(r[2], [n + '.' + s] + env)})"
    if k == "case_of":
        arms = ", ".join(f"({i}, {f(t, [f'{n}.{s}.b{j}'] + env)})" for j, (i, t) in enumerate(r[3]))
        return f"(.caseOf {a} {f(r[1])} ⟨{q(r[2])}, {choices[r[2]]}⟩ [{arms}] " + ("none" if r[4] is None else f"(some {f(r[4])})") + ")"
    raise ValueError(r)
print(f"import Shelf4.Prim\n/- Written by a script from the document in data. The audit compares the two. -/\nnamespace LoomE4.{sys.argv[2]}\n")
for n in names:
    print(f"def body_{n} : Expr :=\n  {ex(n, D[n]['root'], [n + '.' + p for p in D[n]['parameters']])}\ndef def_{n} : Def := ⟨{q(n)}, {len(D[n]['parameters'])}, .plain body_{n}⟩\n")
print("def program : Program := ⟨[" + ", ".join(f"⟨{q(c)}, {k}⟩" for c, k in dict(d["declarations"]).items()) + "], [" + ", ".join("def_" + n for n in names) + f"], {names.index(d['program']['entry'])}⟩\n")
for i, n in enumerate(names): print(f"theorem value_{n} (vs : List Value) : program.value {i} vs = ev program.value vs body_{n} :=\n  value_plain (d := def_{n}) rfl rfl")
print(f"\nend LoomE4.{sys.argv[2]}")

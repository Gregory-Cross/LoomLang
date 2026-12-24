"""same.py PROGRAM.json LEAN-NAME IMPORT NAMESPACE [LIBRARY]: writes a Lean file that has the program as this script reads the JSON, and asks the kernel (rfl) whether it
is LEAN-NAME; with LIBRARY, whether its first definitions are all those of LEAN-NAME. Written without the resolvers of the deliveries."""
import json, sys
f, name, imp, ns = sys.argv[1:5]; doc = json.load(open(f)); defs = doc["program"]["definitions"]; order = list(defs)
decl = dict(map(tuple, doc["declarations"])); width = {"option": 2, "order": 3, "truth": 2, **decl}; q = lambda s: json.dumps(s, ensure_ascii=False)
ch = lambda c: f"⟨{q(c)}, {width[c]}⟩"
def val(r):
    v = doc["pool"][r] if r in doc["pool"] else {"none": ["case", "option", 2, 0, None], "true": ["case", "truth", 2, 1, None], "false": ["case", "truth", 2, 0, None]}[r]
    if isinstance(v, int): return f"(.nat {v})"
    if v[0] == "tuple": return "(.tuple [" + ", ".join(map(val, v[1])) + "])"
    assert v[0] == "case" and v[2] == width[v[1]]
    return f"(.case {ch(v[1])} {v[3]} {val(v[4]) if v[4] is not None else '(.tuple [])'})"
def body(d, n):
    S = defs[n]["sites"]; used = []
    def go(s, scope):                                                    # scope: names, the innermost first
        used.append(s); e = S[s]; at = f"⟨{q(n)}, {q(s)}⟩"; many = lambda xs: "[" + ", ".join(go(x, scope) for x in xs) + "]"
        match e[0]:
            case "local": return f"(.loc {at} {scope.index(e[1])})"
            case "literal": return f"(.lit {at} {val(e[1])})"
            case "prim": return f"(.prim {at} .{e[1]} {go(e[2][0], scope)} {go(e[2][1], scope)})"
            case "get": return f"(.get {at} {go(e[1], scope)} {go(e[2], scope)})"
            case "length": return f"(.len {at} {go(e[1], scope)})"
            case "tuple": return f"(.tup {at} {many(e[1])})"
            case "case": return f"(.cas {at} {ch(e[1])} {e[2]} {go(e[3], scope)})"
            case "call": return f"(.call {at} {order.index(e[1])} {many(e[2])})"
            case "let": return f"(.letIn {at} {go(e[1], scope)} {go(e[2], [f'{n}.{s}'] + scope)})"
            case "case_of":
                arms = ", ".join(f"({j}, {go(b, [f'{n}.{s}.b{i}'] + scope)})" for i, (j, b) in enumerate(e[3]))
                return f"(.caseOf {at} {go(e[1], scope)} {ch(e[2])} [{arms}] " + ("none" if e[4] is None else f"(some {go(e[4], scope)})") + ")"
        raise SystemExit(f"unknown form {e}")
    out = go(d["root"], [f"{n}.{p}" for p in d["parameters"]]); assert set(used) == set(S), n
    return out
print(f"import {imp}\nnamespace {ns}\nset_option maxRecDepth 100000\nset_option maxHeartbeats 4000000")
print("def mine : Program := ⟨[" + ", ".join(ch(c) for c in decl) + "], [" + ",\n  ".join(f"⟨{q(n)}, {len(d['parameters'])}, .plain {body(d, n)}⟩" for n, d in defs.items()) + f"], {order.index(doc['program']['entry'])}⟩")
if len(sys.argv) > 5: print(f"theorem same : mine.defs.take {name}.defs.length = {name}.defs ∧ mine.declared = {name}.declared := ⟨rfl, rfl⟩")
else: print(f"theorem same : mine = {name} := rfl")
print("#print axioms same\n#eval (mine.defs.length, mine.entry)\nend " + ns)

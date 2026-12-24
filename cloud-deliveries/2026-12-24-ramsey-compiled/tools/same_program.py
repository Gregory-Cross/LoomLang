"""Is the program of B's Lean proofs the program that was run? Own writer of the text that proof/GraphDump612.lean prints.
  python3 same_program.py START.json > a    ;  lean --run GraphDump612.lean > b  ;  cmp a b"""
import json, sys
d = json.load(open(sys.argv[1])); pool, prog = d["pool"], d["program"]; defs = prog["definitions"]; order = list(defs); out = []
size = dict(d["declarations"] + [["option", 2], ["order", 3], ["truth", 2]])
row = lambda *x: out.append("".join("%d:%s" % (len(str(a).encode()), a) for a in x) + "\n")
def value(l):
    v = pool[l]
    if type(v) is int: row("nat", v)
    elif v[0] == "tuple": row("tuple", len(v[1])); [value(x) for x in v[1]]
    else: row("case", *v[1:4]); value(v[4])
def walk(f, s, env):
    k, *a = defs[f]["sites"][s]; go = lambda x, e=env: walk(f, x, e)
    if k == "local": row(f, s, k, env.index(a[0]))
    elif k == "literal": row(f, s, k); value(a[0])
    elif k == "let": row(f, s, k); go(a[-2]); go(a[-1], ["%s.%s" % (f, s)] + env)
    elif k == "call": row(f, s, k, order.index(a[0]), len(a[1])); [go(x) for x in a[1]]
    elif k == "case_of":
        row(f, s, k, a[1], size[a[1]], len(a[2]), 0 if a[3] is None else 1); go(a[0])
        for j, b in a[2]: row("arm", j); go(b, ["%s.%s.b%d" % (f, s, j)] + env)
        if a[3] is not None: go(a[3])
    elif k == "case": row(f, s, k, a[0], size[a[0]], a[1]); go(a[2])
    elif k == "prim": row(f, s, k, a[0]); [go(x) for x in a[1]]
    elif k in ("length", "get"): row(f, s, k); [go(x) for x in (a[0] if type(a[0]) is list else a)]
    else: raise SystemExit("form " + k)
row("entry", order.index(prog["entry"]), len(d["declarations"]), len(defs))
for c in d["declarations"]: row("declared", *c)
for f in order: row("definition", f, len(defs[f]["parameters"])); row("plain"); walk(f, defs[f]["root"], ["%s.%s" % (f, p) for p in defs[f]["parameters"]])
sys.stdout.write("".join(out))

"""My own reader of examples/08-prime-proof-tree/program.json. One line per written site, in the order in which a run meets them.
usage: python3 -I read08.py program.json > json.txt
A local becomes the distance of its binder: 0 for the innermost let or branch, then outward, then the parameters in order."""
import json, sys

def once(pairs):
    d = {}
    for k, v in pairs:
        assert k not in d, k
        d[k] = v
    return d

doc = json.load(open(sys.argv[1], encoding="utf-8"), object_pairs_hook=once)
prog, pool = doc["program"], doc["pool"]
assert set(doc) == {"program", "declarations", "builtin_pool", "pool"} and set(prog) == {"entry", "definitions"}
count = {"option": 2, "order": 3, "truth": 2}
for name, k in doc["declarations"]:
    assert name not in count
    count[name] = k
names = list(prog["definitions"])

def value(label):
    v = pool[label]
    if type(v) is int:
        return str(v)
    if v[0] == "tuple":
        assert len(v) == 2
        return "<" + ",".join(map(value, v[1])) + ">"
    kind, c, k, j, p = v
    assert kind == "case" and count[c] == k and 0 <= j < k
    return f"{c}/{k}.{j}({value(p)})"

out, seen = [], 0
def walk(d, sites, used, s, env):
    assert s not in used, (d, s)
    used.add(s)
    x = sites[s]
    here = f"{d}.{s}"
    kind = x[0]
    if kind == "local":
        assert len(x) == 2
        out.append(f"{here} local {env.index(x[1])}")
    elif kind == "literal":
        assert len(x) == 2
        out.append(f"{here} literal {value(x[1])}")
    elif kind == "let":
        _, a, b = x
        out.append(f"{here} let")
        walk(d, sites, used, a, env)
        walk(d, sites, used, b, [f"{d}.{s}"] + env)
    elif kind == "case_of":
        _, e, c, arms, other = x
        out.append(f"{here} case_of {c}/{count[c]} arms {[j for j, _ in arms]} else {'yes' if other else 'no'}")
        walk(d, sites, used, e, env)
        for i, (j, b) in enumerate(arms):
            walk(d, sites, used, b, [f"{d}.{s}.b{i}"] + env)
        if other:
            walk(d, sites, used, other, env)
    else:
        if kind == "call":
            _, f, kids = x
            assert len(kids) == len(prog["definitions"][f]["parameters"])
            out.append(f"{here} call {names.index(f)} {len(kids)}")
        elif kind == "tuple":
            _, kids = x
            out.append(f"{here} tuple {len(kids)}")
        elif kind == "case":
            _, c, j, p = x
            kids = [p]
            out.append(f"{here} case {c}/{count[c]}.{j}")
        elif kind == "prim":
            _, op, kids = x
            assert len(kids) == 2 and op in ("add", "sub", "compare")
            out.append(f"{here} prim {op}")
        elif kind == "length":
            _, t = x
            kids = [t]
            out.append(f"{here} length")
        elif kind == "get":
            _, t, i = x
            kids = [t, i]
            out.append(f"{here} get")
        else:
            raise ValueError(x)
        for k in kids:
            walk(d, sites, used, k, env)

out.append(f"entry {names.index(prog['entry'])}")
# in the order of the document
for name, k in doc["declarations"]:
    out.append(f"declared {name}/{k}")
for d, body in prog["definitions"].items():
    assert set(body) == {"parameters", "root", "sites"}
    out.append(f"definition {d} {len(body['parameters'])}")
    used = set()
    walk(d, body["sites"], used, body["root"], [f"{d}.{p}" for p in body["parameters"]])
    assert used == set(body["sites"]), (d, set(body["sites"]) - used)
print("\n".join(out))

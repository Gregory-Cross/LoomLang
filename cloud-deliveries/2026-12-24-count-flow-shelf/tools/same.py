"""Do two program documents say the same, apart from definitions nobody calls and from the names of definitions, parameters, sites and labels?
usage: same.py A.json B.json ; prints the definitions that differ and those that nobody calls"""
import json, sys
def norm(f):
    d = json.load(open(f)); D = d["program"]["definitions"]; P = d["pool"]; ch = {"truth": 2, "order": 3, "option": 2, **dict(d["declarations"])}
    val = lambda k: P[k] if type(P[k]) is int else ["t", *map(val, P[k][1])] if P[k][0] == "tuple" else ["c", *P[k][1:4], val(P[k][4])]
    seen = []; out = {}
    def number(n):
        if n not in seen: seen.append(n)
        return seen.index(n)
    def ex(n, s, env):
        r = D[n]["sites"][s]; k = r[0]; f = lambda t, e=env: ex(n, t, e)
        if k == "local": return ["local", env.index(r[1])]
        if k == "literal": return ["literal", val(r[1])]
        if k == "prim": return ["prim", r[1], *map(f, r[2])]
        if k == "call": return ["call", number(r[1]), *map(f, r[2])]
        if k == "get": return ["get", f(r[1]), f(r[2])]
        if k == "length": return ["length", f(r[1])]
        if k == "tuple": return ["tuple", *map(f, r[1])]
        if k == "case": return ["case", r[1], r[2], f(r[3])]
        if k == "let": return ["let", f(r[1]), f(r[2], [f"{n}.{s}"] + env)]
        if k == "case_of": return ["of", f(r[1]), r[2], ch[r[2]], [[i, f(t, [f"{n}.{s}.b{j}"] + env)] for j, (i, t) in enumerate(r[3])], r[4] and f(r[4])]
        raise ValueError(r)
    def pat(n, i, p, env):
        if p[0] == "var": env.insert(0, f"{n}.r{i}.{p[1]}"); return ["var"]
        return [p[0], p[1], p[2], [pat(n, i, q, env) for q in p[3]]]
    number(d["program"]["entry"]); i = 0
    while i < len(seen):
        n = seen[i]; x = D[n]
        if "rules" in x:
            o = []
            for j, r in enumerate(x["rules"]): env = []; ps = [pat(n, j, p, env) for p in r["patterns"]]; o.append([ps, ex(n, r["body"], env)])
        else: o = ex(n, x["root"], [f"{n}.{p}" for p in x["parameters"]])
        out[i] = (n, len(x["parameters"]), json.dumps(o)); i += 1
    return out, [n for n in D if n not in seen]
if __name__ == "__main__":
    a, da = norm(sys.argv[1]); b, db = norm(sys.argv[2])
    diff = [(a.get(i, "-")[0], b.get(i, "-")[0]) for i in range(max(len(a), len(b))) if i not in a or i not in b or a[i][1:] != b[i][1:]]
    print("called:", len(a), len(b), "| differ:", diff or "none", "| called by nobody:", da, db)

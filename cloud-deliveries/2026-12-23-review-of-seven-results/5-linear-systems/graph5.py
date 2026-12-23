"""Reader 5's own evaluator of the program graph: answers only, no prices. Written from the forms listed in
reference/ocaml/PROGRAM-INPUT.md. Values: int; ("t",...) for a tuple; ("c",name,number,payload) for a choice."""
import sys
sys.setrecursionlimit(100000)
E = ("t",); NONE = ("c", "option", 0, E)
class Capped(Exception): pass
def value(pool, k):
    x = pool[k]
    if type(x) is int: return x
    if x[0] == "natural":
        assert len(x[2]) == x[1]; return int(x[2][::-1], 2)
    if x[0] == "tuple": return ("t",) + tuple(value(pool, y) for y in x[1])
    assert x[0] == "case" and 0 <= x[3] < x[2]; return ("c", x[1], x[3], value(pool, x[4]))
def isn(v): return type(v) is int
def ist(v): return type(v) is tuple and v[0] == "t"
def run(prog, pool, v, cap=200000):
    D = prog["definitions"]; left = [cap]; lit = {}
    def body(d, args):
        env = {d + "." + p: a for p, a in zip(D[d]["parameters"], args)}
        assert len(args) == len(D[d]["parameters"])
        return ev(d, D[d]["root"], env)
    def ev(d, s, e):
        left[0] -= 1
        if left[0] < 0: raise Capped
        x = D[d]["sites"][s]; k = x[0]
        if k == "local": return e[x[1]]
        if k == "literal":
            if x[1] not in lit: lit[x[1]] = value(pool, x[1])
            return lit[x[1]]
        if k == "call": return body(x[1], [ev(d, a, e) for a in x[2]])
        if k == "let": return ev(d, x[2], {**e, d + "." + s: ev(d, x[1], e)})
        if k == "tuple": return ("t",) + tuple(ev(d, a, e) for a in x[1])
        if k == "case": return ("c", x[1], x[2], ev(d, x[3], e))
        if k == "length":
            t = ev(d, x[1], e); return len(t) - 1 if ist(t) else NONE
        if k == "get":
            t = ev(d, x[1], e); i = ev(d, x[2], e)
            return t[i + 1] if ist(t) and isn(i) and i < len(t) - 1 else NONE
        if k == "prim":
            a, b = (ev(d, y, e) for y in x[2])
            if not (isn(a) and isn(b)): return NONE
            if x[1] == "add": return a + b
            if x[1] == "sub": return max(a - b, 0)
            assert x[1] == "compare"; return ("c", "order", (a > b) + (a >= b), E)
        assert k == "case_of"
        t = ev(d, x[1], e)
        if type(t) is not tuple or t[0] != "c" or t[1] != x[2]: return NONE
        for i, (j, b) in enumerate(x[3]):
            if j == t[2]: return ev(d, b, {**e, "%s.%s.b%d" % (d, s, i): t[3]})
        return ev(d, x[4], e)
    return body(prog["entry"], [v])
def show(v):
    if isn(v): return str(v)
    if v[0] == "t": return "⟨" + ",".join(map(show, v[1:])) + "⟩"
    return "%s.%d(%s)" % (v[1], v[2], show(v[3]))
def signed(x): return ("c", "signed", 0, x) if x >= 0 else ("c", "signed", 1, -x)
def vec(xs): return ("t",) + tuple(map(signed, xs))
def want_input(d):
    "the value that a start for the JSON input d must offer"
    A, b, c = d["A"], d["b"], d["certificate"]; n = d.get("n", len(A[0]) if A else 0)
    cert = ("c", "certificate", 1, vec(c["multipliers"])) if "multipliers" in c else ("c", "certificate", 0, ("t", c["denominator"], vec(c["numerators"])))
    return ("t", len(A), n, ("t",) + tuple(map(vec, A)), vec(b), cert)

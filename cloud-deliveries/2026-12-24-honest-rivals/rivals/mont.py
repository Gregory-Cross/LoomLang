"""b^e mod m for odd m on edition 3, numbers in and out. Montgomery's product on chains of digits to base B = 2 or 4:
(x*Y + q*M + T + c), one digit of x after another, q chosen so that the lowest digit is 0 and falls off. x, q and the carry c stand in the
name of a definition, the digits of Y, M, T are matched by rules: 7 work for each place, whatever B is.
usage: mont.py EVALUATOR SECONDS k..."""
import sys, random
from loomkit import Case, program, start, run
from rivals import call, get, less, iszero, NONE, lit
def make(B):
    assert B in (2, 4); D = "h"; END = Case(D, B, ()); E = (D, B); h = lambda k, x: (D, k, x); mk = lambda k, x: ("mk", D, k, x); d = {}
    R = range(B); todo, seen = [], set()
    def g(x, q, c):
        if (x, q, c) not in seen: seen.add((x, q, c)); todo.append((x, q, c))
        return f"g{x}{q}{c}"
    # X, Y, M, T, lowest digit first, all of n digits; n is so large that B^n >= 4m, so everything stays below 2m
    o = [([E, "Y", "M", "T"], "T")]
    for x in R:
        for y in R:
            for m in range(1, B, 2):
                for t in R:
                    q = next(q for q in R if (x*y + q*m + t) % B == 0)
                    o.append(([h(x, "X"), h(y, "Y"), h(m, "M"), h(t, "T")], ("let", "N", call(g(x, q, (x*y+q*m+t)//B), "Y", "M", "T"), call("o", "X", mk(y, "Y"), mk(m, "M"), "N"))))
    # rules can't name the whole of what they take apart, so Y and M are passed beside their opened copies
    o = [([E, "Y", "M", "Y1", "M1", "T"], "T")] + [([ps[0], "Y", "M", ps[1][:2] + ("y",), ps[2][:2] + ("m",), ps[3]], call("o", "X", "Y", "M", "Y", "M", call(body[2][1], "y", "m", "T"))) for ps, body in o[1:]]
    d["o"] = o
    while todo:
        x, q, c = todo.pop(); rows = [([E, E, E], lit(Case(D, c, END) if c < B else Case(D, c % B, Case(D, c // B, END))))]
        for y in R:
            for m in R:
                for t in R:
                    s = x*y + q*m + t + c; rows.append(([h(y, "Y"), h(m, "M"), h(t, "T")], mk(s % B, call(g(x, q, s//B), "Y", "M", "T"))))
        d[f"g{x}{q}{c}"] = rows
    # a >= m, a one digit longer or as long
    for w in "yn": d["ge"+w] = [([E, E], lit(Case("truth", int(w == "y"), ()))), ([h(0, "a"), E], call("ge"+w, "a", lit(END)))] + [([h(k, "a"), E], lit(Case("truth", 1, ()))) for k in range(1, B)] + [([h(a, "a"), h(b, "b")], call("ge" + ("y" if a > b else "n" if a < b else w), "a", "b")) for a in R for b in R]
    for c in (0, 1): d[f"s{c}"] = [([E, E], lit(END)), ([h(0, "a"), E], lit(END) if c == 0 else mk(B-1, call("s1", "a", lit(END))))] + [([h(k, "a"), E], lit(END) if k == c else mk(k-c, "a")) for k in range(1, B)] + [([h(a, "a"), h(b, "b")], mk((a-b-c) % B, call(f"s{int(a < b+c)}", "a", "b"))) for a in R for b in R]
    d["red"] = (["a", "M"], call("rr", call("gey", "a", "M"), "a", "M")); d["rr"] = [([("truth", 1), "a", "M"], call("red", call("s0", "a", "M"), "M")), (["f", "a", "M"], "a")]
    mont = lambda a, b: call("o", a, b, "M", b, "M", "Z")
    sq = lambda s: call("sq", s, "M", "Z")
    d["sq"] = (["a", "M", "Z"], mont("a", "a")); d["mu"] = (["a", "b", "M", "Z"], mont("a", "b"))
    # powers of B down from >= 4m; the digits of m and b come from the same list, those of e from their own
    d["main"] = (["p"], ("let", "m", get("p", 2), ("let", "L", call("pw", ("add", ("add", "m", "m"), ("add", "m", "m")), 1, lit(())), ("let", "M", call("ds", get("L", 0), get("L", 1), "m", lit(END)),
                 ("let", "Z", call("zz", "M"), ("let", "b", call("up", "M", call("ds", get("L", 0), get("L", 1), get("p", 0), lit(END)), "M"), call("go", call("eh", get("p", 1)), "b", "M", "Z")))))))
    d["pw"] = (["x", "q", "L"], less("q", "x", call("pw", "x", ("add", "q", "q") if B == 2 else ("let", "d", ("add", "q", "q"), ("add", "d", "d")), ("tup", "q", "L")), "L"))
    dig = lambda k: call("ds", get("l", 0), get("l", 1), "x", mk(k, "a"))
    d["ds"] = [([NONE, "l", "x", "a"], "a"), (["q", "l", "x", "a"], less("x", "q", dig(0), ("let", "x", ("sub", "x", "q"), dig(1) if B == 2 else less("x", "q", dig(1), ("let", "x", ("sub", "x", "q"), less("x", "q", dig(2), ("let", "x", ("sub", "x", "q"), dig(3))))))))]
    d["zz"] = [([E], lit(END))] + [([h(k, "a")], mk(0, call("zz", "a"))) for k in R]
    d["up"] = [([E, "b", "M"], "b")] + [([h(k, "n"), "b", "M"], call("up", "n", call("fit", call("red", mk(0, "b"), "M"), "M"), "M")) for k in R]     # b * B^n mod m
    d["fit"] = [(["a", E], lit(END)), ([E, h(0, "m")], mk(0, call("fit", lit(END), "m")))] + [([E, h(k, "m")], mk(0, call("fit", lit(END), "m"))) for k in range(1, B)] + [([h(a, "a"), h(k, "m")], mk(a, call("fit", "a", "m"))) for a in R for k in R]
    d["eh"] = (["e"], ("let", "L", call("pw", ("add", "e", 1), 1, lit(())), call("rv", call("ds", get("L", 0), get("L", 1), "e", lit(END)), lit(END))))
    d["rv"] = [([E, "a"], "a")] + [([h(k, "x"), "a"], call("rv", "x", mk(k, "a"))) for k in R]
    S = {0: lambda s, lead: sq(sq(s)) , 1: None}
    def step(k, s):
        if B == 2: s = sq(s); return call("mu", s, "b", "M", "Z") if k else s
        s = sq(s); s = call("mu", s, "b", "M", "Z") if k > 1 else s; s = sq(s); return call("mu", s, "b", "M", "Z") if k & 1 else s
    d["go"] = [([E, "b", "M", "Z"], 1)] + [([h(k, "e"), "b", "M", "Z"], call("lp", "e", {1: "b", 2: sq("b"), 3: call("mu", sq("b"), "b", "M", "Z")}[k], "b", "M", "Z")) for k in range(1, B)]
    d["lp"] = [([E, "s", "b", "M", "Z"], call("nu", call("rv", call("red", call("o", call("on", "Z"), "s", "M", "s", "M", "Z"), "M"), lit(END)), 0))] + [([h(k, "e"), "s", "b", "M", "Z"], call("lp", "e", step(k, "s"), "b", "M", "Z")) for k in R]
    d["on"] = [([h(0, "z")], mk(1, "z"))]
    dbl = lambda s: ("add", s, s)
    d["nu"] = [([E, "s"], "s")] + [([h(k, "x"), "s"], call("nu", "x", (lambda t: ("add", t, k) if k else t)(dbl("s") if B == 2 else ("add", dbl("s"), dbl("s"))))) for k in R]
    return program(d, {D: B + 1})
P2, P4 = make(2), make(4)
if __name__ == "__main__":
    import json, rivals, os
    for B, p in ((2, P2), (4, P4)): print(f"base {B}: {len(p['program']['definitions'])} definitions, {sum(len(x.get('rules', [0])) for x in p['program']['definitions'].values())} rules or bodies, {len(json.dumps(p, separators=(',', ':')))} bytes", flush=True)
    for k in map(int, sys.argv[3:]):
        r = random.Random(k); m = r.getrandbits(k) | 1 << k-1 | 1; b = r.randrange(1, m); e = r.getrandbits(k) | 1 << k-1; row = []
        for name, p, prof in (("E4", rivals.R4["powmod"][0][1], "a4-pair"), ("E3 base 2", P2, "a3b-pair"), ("E3 base 4", P4, "a3b-pair")):
            g = run(sys.argv[1], start(p, (b, e, m), prof), int(sys.argv[2])); row.append(f"{name}: {g.get('work')}/{g.get('construction')} {g.get('lines')} lines {g.get('bytes', 0)/1e6:.1f} MB {g.get('seconds')} s {'ok' if str(g['answer']) == str(pow(b, e, m)) else 'WRONG ' + str(g['answer'])[:80]}")
        print(f"k={k}", " | ".join(row), flush=True)

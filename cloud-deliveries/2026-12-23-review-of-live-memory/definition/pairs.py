"""1. the counterexample for each way back, run on the evaluator; 2. sizes; 3. random programs:
the second counter agrees with the evaluator, and the comparisons 'never more than' hold."""
from lib import *; from programs import *; import random, time
print("1. refused under the present rule with the limit that the milder rule asks for")
for name, L in [("a1 named: let a=x+1 in (a+1)+1", 133), ("b1 branch not taken: of x 1->x | else 20 fields", 1), ("b2 last-place call: main(x)=g(x), g(x)=x", 3), ("c1 (x+1)+1", 68), ("a5 map(build(20))", 211), ("b4 rare branch of 50 places in a recursion, n=100", 931)]:
    d, v = P[name]; o = official(d, "main", v, L=L); print("  L=%d" % L, name, o["out"].get("stop"), o["checks"][-1])
d, v = P["b2 last-place call: main(x)=g(x), g(x)=x"]
o = official(d, "main", v, C=0); print("  C=0", "b2 finishes:", o["out"].get("result"), "(it would not if a call paid its room in C)")
print("1b. a definition by rules keeps a parameter that nobody can read")
def rules(L=BIG):
    doc_ = document({"main": (["x"], ("call", "f", [("case", "option", 1, "x")])), "f": (["p"], ("tup", []))}, "main", 1, L=L)
    doc_["program"]["definitions"]["f"] = {"parameters": ["p"], "sites": {"s00": ["tuple", []]}, "rules": [{"patterns": [["con", "option", 1, [["var", "y"]]]], "body": "s00"}]}
    code, lines, err, raw = run(IMG, envelope(doc_)); assert code == 0, err
    return lines[-1]["largest_alive"], [(f["values"], f["rooms"], f["growth"]) for l in lines for f in l.get("fragments", []) if f["phase"] == "LiveCheck"]
print("  main(x)=f(option.1(x)), f(option.1(y))=():", rules())
print("2. sizes: scope / last read, with waiting rooms as in the text")
for n in (5, 10, 20, 40):
    print("  n=%d" % n, "map", [model(P["a5 map(build(20))"][0], "main", n, **k) for k in ({}, dict(hold="read"), dict(rooms="none"), dict(rooms="none", hold="read"))],
          "named list then revm", [model(P["a4 let l=build(20) in revm(l,nil)"][0], "main", n, **k) for k in ({}, dict(hold="read"))])
print("3. random programs"); rnd = random.Random(20261223); done = skipped = 0; t0 = time.time(); kinds = {}; strict = {}
def gen(env, depth, calls, last=False):
    c = rnd.random()
    if depth == 0 or c < .15: return rnd.choice(env) if rnd.random() < .8 else rnd.randrange(40)
    g = lambda e=env: gen(e, depth - 1, calls)
    x = "v%d" % rnd.randrange(10**6)
    if c < .38: return ("let", x, g(), gen(env + [x], depth - 1, calls, last))
    if c < .5: return ("tup", [g() for _ in range(rnd.randrange(4))])
    if c < .58: return ("case", "option", 1, g())
    if c < .72: return (rnd.choice(["add", "sub", "cmp"]), g(), g())
    if c < .76: return ("len", g())
    if c < .82: return ("get", g(), rnd.randrange(3))
    if c < .92 and calls: f = rnd.choice(calls); return ("call", f, [g() for _ in range(2)])
    y = x + "b"
    return ("of", g(), "option", [(1, x, gen(env + [x], depth - 1, calls, last))], gen(env, depth - 1, calls, last))
rulesets = {"read": dict(hold="read"), "wait": dict(hold="wait"), "names": dict(tail="names"), "all": dict(tail="all"), "none": dict(rooms="none"), "one": dict(rooms="one"),
            "site": dict(rooms="site"), "without": dict(check="without"), "read+site+without": dict(hold="read", rooms="site", check="without")}
while done < 1500 and time.time() - t0 < 150:
    h = (["a", "b"], gen(["a", "b"], 3, []))
    f = (["n", "s"], zero("n", gen(["n", "s"], 2, ["h"]), rnd.choice([("call", "f", [("sub", "n", 1), gen(["n", "s"], 2, ["h"])]),
        ("let", "q", gen(["n", "s"], 2, ["h"]), ("tup", ["s", ("call", "f", [("sub", "n", 1), "q"])])), ("let", "q", ("call", "h", ["s", "n"]), ("call", "f", [("sub", "n", 1), "q"]))])))
    main = (["x"], ("let", "k", gen(["x"], 2, ["h"]), ("call", rnd.choice(["f", "h"]), [rnd.randrange(5), gen(["x", "k"], 3, ["h"])])))
    prog = {"main": main, "f": f, "h": h}; v = rnd.choice([3, 2**20, ("tup", [1, 2**9]), ("case", "option", 1, 5)])
    try: o = official(prog, "main", v)
    except AssertionError: skipped += 1; continue
    N = model(prog, "main", v); assert N == o["largest"], (prog, v, N, o["largest"])
    k = list(o["out"])[0] if "stop" not in o["out"] else "stop"
    k = "result" if "result" in o["out"] else k; kinds[k] = kinds.get(k, 0) + 1
    m = {a: model(prog, "main", v, **b) for a, b in rulesets.items()}
    for a, b in m.items():
        assert b <= N, (a, b, N, prog, v); strict[a] = strict.get(a, 0) + (b < N)
    assert m["read"] <= m["wait"] and N <= 2 * m["without"] and m["one"] <= m["site"] , (m, prog)
    done += 1
print("  agreed:", done, "refused before entry and skipped:", skipped, "outcomes:", kinds); print("  strictly smaller than the present rule in so many:", strict)

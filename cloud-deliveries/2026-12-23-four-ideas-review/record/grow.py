"""How each part of a record of edition 3 grows. Families are named after what repeats."""
import sys, json; from loom import start, run
E = {"e": ["tuple", []]}
def show(tag, x, r, note=""):
    pr = r["kinds"].get("public-projection", [0, 0])[1]
    print(f"{tag:12} {x!s:14} start {r['start']:7} paid {r['pair']!s:14} events {r['events']:5} all {r['total']:11} longest event {r['longest']:9} last line {pr:9} exit {r['exit']}{' CAPPED' if r.get('capped') else ''} {note}", flush=True)
def nest(k):      # let x1=(p,p); x2=(x1,x1) ...: doubling paid in the run
    s, prev = {}, "p"
    for i in range(k):
        s[f"a{i}"] = ["local", prev]; s[f"b{i}"] = ["local", prev]; s[f"t{i}"] = ["tuple", [f"a{i}", f"b{i}"]]
        s[f"l{i}"] = ["let", f"t{i}", f"l{i+1}" if i + 1 < k else "z"]; prev = f"l{i}"
    s["z"] = ["local", prev]
    return {"d": {"parameters": ["p"], "root": "l0", "sites": s}}
def doubling(k): return start(nest(k), "d", {"v": 1, **E}, "v", 10**6, 10**6)
def given(k):     # the same value given in the pool, the program reads it
    pool = {"v0": 1}
    for i in range(k): pool[f"v{i+1}"] = ["tuple", [f"v{i}"] * 2]
    return start({"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["local", "p"]}}}, "d", pool, f"v{k}", 2, 0)
def width(k, form):   # a call or a tuple with k operands
    s = {f"a{i}": ["local", "p"] for i in range(k)}; s["r"] = ["call", "f", [f"a{i}" for i in range(k)]] if form == "call" else ["tuple", [f"a{i}" for i in range(k)]]
    defs = {"d": {"parameters": ["p"], "root": "r", "sites": s}}
    if form == "call": defs["f"] = {"parameters": [f"q{i}" for i in range(k)], "root": "z", "sites": {"z": ["local", "q0"]}}
    return start(defs, "d", {"v": 1}, "v", 10**6, 10**6)
def waiting(p, W, n=1):  # f(x) = (((f(x)))) with p tuples open at each level; never returns, W ends it. n: length of the name of f
    f = "f" * n; s = {f"t{i}": ["tuple", [f"t{i+1}" if i + 1 < p else "c"]] for i in range(p)}; s["c"] = ["call", f, ["x"]]; s["x"] = ["local", "p"]
    return start({f: {"parameters": ["p"], "root": "t0", "sites": s}}, f, {"v": 1}, "v", W, 0)
def rules(R, W, depth):  # f tries R heads, each fails at the bottom of the argument; the last fits and calls again
    pool = {"e": ["tuple", []], "s0": ["case", "s", 2, 0, "e"]}
    for i in range(depth): pool[f"s{i+1}"] = ["case", "s", 2, 1, f"s{i}"]
    def h(d, last): return ["con", "s", 1, [h(d - 1, last)]] if d else ["con", "s", last, [["var", "q"]] if last else []]
    rs = [{"patterns": [h(depth, 1)], "body": "u" + str(i)} for i in range(R)] + [{"patterns": [["var", "y"]], "body": "c"}]
    s = {"u" + str(i): ["literal", "e"] for i in range(R)}; s["c"] = ["call", "f", ["x"]]; s["x"] = ["local", "f.r%d.y" % R]
    return start({"d": {"parameters": ["p"], "root": "k", "sites": {"k": ["call", "f", ["g"]], "g": ["local", "p"]}},
                  "f": {"parameters": ["a"], "rules": rs, "sites": s}}, "d", pool, f"s{depth}", W, 0, decl=[("s", 2)])
def loop(W, label="v", name="c", grant=None):  # f(x)=f(x): a jump each turn; a long pool label or a long declared name
    return start({"f": {"parameters": ["p"], "root": "c", "sites": {"c": ["call", "f", ["x"]], "x": ["local", "p"]}}}, "f", {label: 1}, label, W, grant or 0, decl=[(name, 1)])
def fail(k, args):  # no rule fits: args times the same doubled value, given in the pool
    pool = {"v0": 1}
    for i in range(k): pool[f"v{i+1}"] = ["tuple", [f"v{i}"] * 2]
    s = {f"g{i}": ["local", "p"] for i in range(args)}; s["k"] = ["call", "f", list(s)]
    return start({"d": {"parameters": ["p"], "root": "k", "sites": s}, "f": {"parameters": [f"a{i}" for i in range(args)],
        "rules": [{"patterns": [["con", "option", 0, []]] + [["var", f"y{i}"] for i in range(1, args)], "body": "z"}], "sites": {"z": ["literal", "v0"]}}}, "d", pool, f"v{k}", 100, 0)
def cuts(p, W, n=1):  # as waiting, but p analyses are open at each level, and the stop closes them one by one
    f = "f" * n; s = {f"t{i}": ["case_of", f"t{i+1}" if i + 1 < p else "c", "option", [], f"z{i}"] for i in range(p)}; s.update({f"z{i}": ["literal", "v"] for i in range(p)})
    s["c"] = ["call", f, ["x"]]; s["x"] = ["local", "p"]
    return start({f: {"parameters": ["p"], "root": "t0", "sites": s}}, f, {"v": 1}, "v", W, 0)
JOBS = ([("doubling", k, doubling, (k,)) for k in (4, 8, 12, 14)] + [("given", k, given, (k,)) for k in (4, 8, 12, 14)]
    + [("fail-3-args", k, fail, (k, 3)) for k in (8, 12)] + [("call-width", k, width, (k, "call")) for k in (64, 128, 256)]
    + [("tuple-width", k, width, (k, "tuple")) for k in (64, 128, 256)]
    + [("waiting", a, waiting, a) for a in ((1, 100, 1), (1, 200, 1), (1, 400, 1), (20, 100, 1), (20, 200, 1), (40, 200, 1), (40, 50, 1000), (40, 100, 1000))]
    + [("cuts", a, cuts, a) for a in ((1, 100, 1), (1, 200, 1), (20, 100, 1), (20, 200, 1), (20, 100, 500))]
    + [("rules", a, rules, a) for a in ((1, 100, 1), (100, 100, 1), (100, 200, 1), (100, 200, 20))]
    + [("loop-200", n, loop, (200,) + a) for n, a in (("plain", ()), ("long label", ("v" * 5000,)), ("long choice", ("v", "c" * 5000)), ("long grant", ("v", "c", 10**5000)))])
def one(j): return run(j[2](*j[3]))
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:
        for j, r in zip(JOBS, ex.map(one, JOBS)): show(j[0], j[1], r, "kinds " + str(r["kinds"]) if j[0] in ("cuts", "rules") else "")

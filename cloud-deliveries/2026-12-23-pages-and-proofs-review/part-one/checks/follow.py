#!/usr/bin/env python3
"""Follow the pages against a built evaluator. usage: follow.py TREE BUILD WORKDIR [--plant]
TREE is a clone with newcomers.patch applied, BUILD the folder made by linux-quickstart.py build.
Own formulas, own slips; nothing taken from the author's checks. --plant changes one formula and one expected text."""
import copy, itertools, json, pathlib, random, re, subprocess, sys
tree, build, work = map(lambda x: pathlib.Path(x).resolve(), sys.argv[1:4]); PLANT = "--plant" in sys.argv
work.mkdir(exist_ok=True); START = tree / "docs/start"; bad = []; n = 0; kinds = {}
def load(name): return json.loads((START / name).read_text())
def raw(data, key="mine/x", obs="ordinary"):
    p = subprocess.run([str(build / "evaluator"), key, obs, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
    return p.returncode, [json.loads(x) for x in p.stdout.decode().splitlines()], p.stderr.decode().strip()
def ev(doc, obs="ordinary"): return raw(json.dumps(doc, ensure_ascii=False).encode(), doc["batch"] + "/" + doc["start"], obs)
def ok(cond, what, kind):
    global n; n += 1; kinds.setdefault(kind, [0, 0])[0 if cond else 1] += 1
    if not cond: bad.append(f"{kind}: {what}")
def paid(rows): return next(r["committed_pair"] for r in reversed(rows) if "committed_pair" in r)
def end(rows): return rows[-1].get("projection") or rows[-1]["report"]
def program(sites, root, pool, W=10**9, C=10**9, params=("x",), extra=None, inp=None, decl=()):
    d = load("first.json"); d["start"] = "x"; d["pool"] = pool; d["admissions"] = {"input": inp or next(iter(pool))}
    d["grant"] = {"W": W, "C": C}; d["declarations"] = [list(x) for x in decl]
    d["program"]["definitions"] = {"main": {"parameters": list(params), "root": root, "sites": sites}, **(extra or {})}
    return d
# --- prices of the sheet, own code ---------------------------------------------------------
bits = lambda k: max(1, k.bit_length())
class T(tuple): pass
class K(tuple): pass   # (choice, number, content)
h = lambda v: 1 if isinstance(v, (T, K)) else bits(v)
NONE = K(("option", 0, T()))
def show(v):
    if isinstance(v, T): return "⟨" + ",".join(map(show, v)) + "⟩"
    if isinstance(v, K): return f"{v[0]}.{v[1]}({show(v[2])})"
    return str(v)
def price(op, *v):
    if op in ("add", "sub", "compare"):
        x, y = v
        if not (isinstance(x, int) and isinstance(y, int)): return (h(x) + h(y) + 1, 0), NONE
        a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
        if op == "add": return (a + b + (4 if PLANT else 3) * (m + 1) + 4 * p, bits(x + y)), x + y
        if op == "sub": return (2 * a + b + 2 * (m + 1) + 4 * p, bits(max(x - y, 0))), max(x - y, 0)
        return (a + b + 4 + 4 * p + (2 * m if a == b else 0), 2), K(("order", 0 if x < y else 1 if x == y else 2, T()))
    if op == "length":
        t, = v
        return ((1 + bits(len(t)), bits(len(t))), len(t)) if isinstance(t, T) else ((h(t) + 1, 0), NONE)
    if op == "get":
        t, i = v
        if isinstance(t, T) and isinstance(i, int) and i < len(t): return (2 + bits(i), 0), t[i]
        return (h(t) + h(i) + 1, 0), NONE
    if op == "tuple": return (sum(map(h, v)) + len(v) + 1, len(v) + 1), T(v)
    if op == "case": return (h(v[0]) + 2, 2), K(("option", 1, v[0]))
def intern(pool, v):
    """names for the values, one name for each value"""
    if isinstance(v, T): form = ["tuple", [intern(pool, x) for x in v]]
    elif isinstance(v, K): form = ["case", v[0], {"option": 2, "order": 3, "truth": 2}[v[0]], v[1], intern(pool, v[2])]
    else: form = v
    for k, w in pool.items():
        if w == form and type(w) is type(form): return k
    k = f"v{len(pool)}"; pool[k] = form; return k
random.seed(20261223)
nats = [0, 1, 2, 3, 4, 5, 7, 8, 12, 255, 256, 2**64, 2**64 - 1, 10**40]
vals = nats + [T(), T((5,)), T((5, 2)), T((5, 5, 2**70, T((1,)))), NONE, K(("option", 1, 5)), K(("truth", 1, T())), K(("order", 2, T()))]
jobs = [(op, a, b) for op in ("add", "sub", "compare") for a, b in itertools.product(vals, vals)]
jobs = random.sample(jobs, 260) + [("length", v) for v in vals] + [("get", t, i) for t in vals[-9:] for i in (0, 1, 2, 3, 4, T(), 2**70)]
jobs += [("case", v) for v in vals] + [("tuple", *random.choices(vals, k=k)) for k in range(0, 7) for _ in range(4)]
less = []
for op, *v in jobs:
    pool = {}; names = [intern(pool, x) for x in v]
    if not pool: pool["v0"] = 0
    sites = {f"a{i}": ["literal", k] for i, k in enumerate(names)}; A = list(sites)
    sites["r"] = {"add": ["prim", "add", A], "sub": ["prim", "sub", A], "compare": ["prim", "compare", A], "length": ["length", *A],
                  "get": ["get", *A], "tuple": ["tuple", A], "case": ["case", "option", 1, *A]}[op]
    (w, c), r = price(op, *v); d = program(sites, "r", pool); rc, rows, err = ev(d); W, C = 1 + len(A) + w, c
    if op == "get" and isinstance(v[0], T) and isinstance(v[1], int) and v[1] >= len(v[0]): less.append((w, 2 + bits(v[1])))
    ok(rc == 0 and paid(rows) == [W, C] and str(end(rows).get("result")) == show(r), f"{op}{v}: {rc} {err} {rc == 0 and (paid(rows), end(rows))} want {(W, C, show(r))}", "price and result on the sheet")
    if rc == 0:
        d["grant"] = {"W": W - 1, "C": C}; ok(end(ev(d)[1]).get("stop") == {"axis": "work"}, f"{op}{v} one work less", "one unit less stops")
        if C: d["grant"] = {"W": W, "C": C - 1}; ok(end(ev(d)[1]).get("stop") == {"axis": "construction"}, f"{op}{v} one construction less", "one unit less stops")
print("get outside: price, and price that an answer at the same position would have:", sorted(set(less)))
# --- the pages' own numbers ----------------------------------------------------------------
def page(name, W, C, res, change=lambda d: None):
    d = load(name); change(d); rc, rows, err = ev(d); ok(rc == 0 and paid(rows) == [W, C] and end(rows).get("result") == res, f"{name} {rc} {err} {rc == 0 and (paid(rows), end(rows))}", "numbers on the pages")
page("first.json", 36, 3, 7); page("times.json", 639, 55, 42); page("no-solution.json", 6682, 455, "contradiction.0(⟨⟩)")
def twelve(W):
    def f(d): d["pool"]["twelve"] = 12; d["admissions"]["input"] = "twelve"; d["grant"]["W"] = W
    return f
page("first.json", 44, 4, 14, twelve(44))
d = load("first.json"); twelve(40)(d); r = ev(d)[1]; ok(end(r) == {**end(r), "stop": {"axis": "work"}} and r[3]["site"] == "main.sum" and r[3]["requested"][0] == 41, "x = 12 stops at 41", "numbers on the pages")
d = load("first.json"); d["grant"]["W"] = 35; r = ev(d)[1]; ok(r[3]["deficits"] == [1, 0] and r[3]["settled"] == [32, 5] and r[3]["event_debit"] == [0, 0], "W 35", "numbers on the pages")
def bad_cert(d): d["pool"]["multipliers"][1][2] = "+2"
d = load("no-solution.json"); bad_cert(d); ok(end(ev(d)[1])["result"] == "truth.0(⟨⟩)", "changed certificate", "numbers on the pages")
# --- own equations, as "Your own equations" says --------------------------------------------
from fractions import Fraction
def system(A, b, cert):
    d = load("no-solution.json"); p = d["pool"]; keep = "zero one two three four five empty none false true solution contradiction".split()
    pool = {k: p[k] for k in keep}
    def put(name, v):
        for k, w in pool.items():
            if w == v and type(w) is type(v): return k
        pool[name] = v; return name
    nat = lambda k: put(f"n{k}", k)
    sg = lambda k: put(f"s{k}", ["case", "signed", 2, 0 if k >= 0 else 1, nat(abs(k))])
    vec = lambda name, xs: put(name, ["tuple", [sg(x) for x in xs]])
    kind, body = cert
    left = put("left", ["tuple", [vec(f"row{i}", r) for i, r in enumerate(A)]]); right = vec("right", b)
    c = put("cert", ["case", "certificate", 2, kind, vec("mult", body) if kind else put("found", ["tuple", [nat(body[0]), vec("num", body[1])]])])
    top = put("all", ["tuple", [nat(len(A)), nat(len(A[0])), left, right, c]]); d["pool"] = pool; d["admissions"] = {"input": top}
    rc, rows, err = ev(d); return end(rows).get("result", end(rows)) if rc == 0 else err
for _ in range(60):
    m, k = random.randint(1, 4), random.randint(1, 4); A = [[random.randint(-6, 6) for _ in range(k)] for _ in range(m)]
    if random.random() < .5:
        q = random.randint(1, 5); x = [random.randint(-9, 9) for _ in range(k)]; b = [sum(a * z for a, z in zip(r, x)) for r in A]; A2 = [[q * a for a in r] for r in A]
        good = random.random() < .6
        if not good: x = [z + 1 for z in x]
        truth = all(sum(a * z for a, z in zip(r, x)) == q * t for r, t in zip(A2, b)); want = "solution.0(⟨⟩)" if truth else "truth.0(⟨⟩)"; got = system(A2, b, (0, (q, x)))
    else:
        y = [random.randint(-3, 3) for _ in range(m)]
        if random.random() < .6 and m > 1: A[-1] = [sum(y[i] * A[i][j] for i in range(m - 1)) for j in range(k)]; y[-1] = -1
        b = [random.randint(-6, 6) for _ in range(m)]
        truth = all(sum(y[i] * A[i][j] for i in range(m)) == 0 for j in range(k)) and sum(p * q for p, q in zip(y, b)) != 0; want = "contradiction.0(⟨⟩)" if truth else "truth.0(⟨⟩)"; got = system(A, b, (1, y))
    ok(got == want, f"{A} {b}: {got}, want {want}", "own equations -> " + want)
# --- the rule example and the names in local ------------------------------------------------
f = json.loads("{" + re.search(r'```json\n("f": \{.*?)```', (START / "SHEET.md").read_text(), re.S)[1] + "}")
for v, want in ((K(("option", 1, 5)), 5), (5, 5), (NONE, "option.0(⟨⟩)")):
    pool = {}; i = intern(pool, v); r = ev(program({"c": ["call", "f", ["a"]], "a": ["local", "main.x"]}, "c", pool, extra=f, inp=i)); ok(end(r[1])["result"] == want, f"rule {v}", "sheet: names, rules, choice")
s = {"l": ["let", "i", "b"], "i": ["literal", "five"], "b": ["prim", "add", ["u", "u"]], "u": ["local", "main.l"]}
r = ev(program(s, "l", {"five": 5})); ok(r[0] == 0 and end(r[1])["result"] == 10, f"let {r[2]}", "sheet: names, rules, choice")
co = {"o": ["case_of", "s", "option", [[0, "z"], [1, "c"]], None], "s": ["local", "main.x"], "z": ["literal", "five"], "c": ["local", "main.o.b1"]}
for v, want in ((K(("option", 1, 2)), 2), (NONE, 5), (2, "option.0(⟨⟩)")):
    pool = {"five": 5}; i = intern(pool, v); r = ev(program(co, "o", pool, inp=i)); ok(r[0] == 0 and end(r[1])["result"] == want, f"case_of {v} {r}", "sheet: names, rules, choice")
only = {"f": {"parameters": ["p"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "k"}], "sites": {"k": ["local", "f.r0.v"]}}}
r = ev(program({"c": ["call", "f", ["a"]], "a": ["local", "main.x"]}, "c", {"five": 5}, extra=only)); ok("failure" in end(r[1]) and paid(r[1])[0] == 3, "no rule fits, call paid", "sheet: names, rules, choice")
# --- messages: own slips ----------------------------------------------------------------------
first = (START / "first.json").read_text()
def slip(text, want, *changes, name=first, obs="ordinary"):
    t = name
    for a, b in changes: assert a in t, a; t = t.replace(a, b, 1)
    rc, rows, err = raw(t.encode(), "mine/first" if name is first else "mine/times", obs); got = err if rc else (end(rows).get("cause") or json.dumps(end(rows)))
    ok(text + ("!" if PLANT and text.startswith("unknown pool") else "") in got and (rc != 0) == want, f"{text!r}: got {got!r}", "messages")
times = (START / "times.json").read_text()
R, Q = True, False
slip("expected ',' or '}' at byte", R, ('"mine",', '"mine"')); slip("expected ',' or '}' at byte", R, ('"five": 5', '"five": 5.5')); slip("expected '\"' at byte", R, ('"two": 2', '"two": 2,')); slip("expected '\"' at byte", R, ('"batch"', "'batch'"))
for x in ("-5", "true", "'5'", "/* c */ 5"): slip("unexpected byte at byte", R, ('"five": 5', '"five": ' + x))
slip("noncanonical natural at byte", R, ('"five": 5', '"five": 05')); slip("repeated member five at byte", R, ('"two": 2', '"five": 2'))
slip("unknown member grnat at", R, ('"grant"', '"grnat"')); slip("missing member grant at", R, ('  "grant": {"W": 40, "C": 5},\n', ""))
for x in ("a3b", "a3b_pair", "E3"): slip("unknown B8 primitive", R, ("a3b-pair", x)); slip("missing member fixture_key", R, ("a3b-pair", x), ('["prim", "add", ["left", "right"]]', '["tuple", ["left", "right"]]'))
slip("expected a natural at", R, ('"W": 40', '"W": "40"')); slip("expected a string at", R, ('["literal", "two"]', '["literal", 2]')); slip("expected reserved roots at /builtin_pool", R, (',\n  "builtin_pool": []', ""))
slip("expected 3 elements, found 4 at", R, ('["left", "right"]', '"left", "right"')); slip("unknown pool entry form at", R, ('"five": 5', '"five": ["pair", ["two", "two"]]'))
slip("two pool references hold one natural:", R, ('"two": 2', '"two": 2, "deux": 2')); slip("hold one value:", R, ('"two": 2', '"two": 2, "e": ["tuple", []], "f": ["tuple", []]'))
slip("admission to an unknown pool reference", R, ('"input": "five"', '"input": "six"')); slip("literal outside the pool at", R, ('"literal", "two"', '"literal", "too"'))
slip("unknown site main.lft at", R, ('["left", "right"]', '["lft", "right"]')); slip("unknown definition tims at", R, ('"call", "times", ["a", "b"]', '"call", "tims", ["a", "b"]'), name=times)
slip("unknown definition man at", R, ('"entry": "main"', '"entry": "man"')); slip("unbound local x at main.left at", R, ('"main.x"', '"x"'))
slip("argument count at", R, ('["a", "b"]]', '["a"]]'), name=times); slip("unknown site form at", R, ('["prim", "add", ["left", "right"]]', '["add", ["left", "right"]]'))
slip("unknown E3 primitive at", R, ('"add"', '"mul"')); slip("site main.left has two parents at", R, ('["prim", "add", ["left", "right"]]', '["tuple", ["left", "left", "right"]]'))
slip('parameter name "x" in main at', R, ('"left", "right"', '"x", "right"'), ('"left":', '"x":')); slip("unreachable site in main at", R, ('["left", "right"]', '["left", "left"]'))
slip("analysis as a live primitive operand at", R, ('"step": ["prim", "add", ["a1", "rest"]]', '"step": ["prim", "add", ["a1", "w"]], "w": ["case_of", "rest", "order", [], "q"], "q": ["literal", "zero"]'), name=times)
slip("definition main has either a root site or a list of rules at", R, ('        "root": "sum",\n', "")); slip("unadmitted-handle", Q, ('"offered": ["input"]', '"offered": ["imput"]'))
slip("missing-required-grant", Q, (', "C": 5', "")); slip("missing-operation-row", Q, ("a3b-pair", "a3a-pair"), name=times); slip("undeclared-analysis-choice", Q, ('"order", [[1', '"ordre", [[1'), name=times)
slip("incomplete-case-coverage", Q, ('[[1, "done"]], "step"', '[[1, "done"], [2, "step"]], null'), name=times); slip("choice-descriptor-outside-program", Q, ('"two": 2', '"two": 2, "c": ["case", "col", 2, 0, "two"]'), ('"five"}', '"c"}'))
slip("pre-entry faults", R, (', "C": 5', ""), ('"offered": ["input"]', '"offered": ["imput"]'))
for s, w in (('["main", "nosuch", 1]', "unknown-occurrence"), ('["main", "sum", 0]', "visit-zero")):
    slip(w, Q, ('["main", "sum", 1]', s), obs="linked-exact"); slip('"result": 7', Q, ('["main", "sum", 1]', s))
def ruled(text, want, rules):
    d = program({"c": ["call", "f", ["a"]], "a": ["local", "main.x"]}, "c", {"five": 5}, extra={"f": {"parameters": ["p"], "rules": rules, "sites": {"r": ["literal", "five"]}}})
    rc, rows, err = ev(d); got = err if rc else (end(rows).get("cause") or json.dumps(end(rows))); ok(text in got and (rc != 0) == want, f"{text!r}: got {got!r}", "messages")
ruled("undeclared-pattern-choice", Q, [{"patterns": [["con", "optoin", 0, []]], "body": "r"}]); ruled("unknown pattern form at", R, [{"patterns": [["is", "v"]], "body": "r"}])
# --- not on the pages: the entry can't have rules --------------------------------------------
d = load("first.json"); d["program"]["definitions"]["main"] = {"parameters": ["x"], "rules": [{"patterns": [["var", "v"]], "body": "r"}], "sites": {"r": ["literal", "two"]}}; print("an entry with rules:", ev(d)[2])
for k, (g, b) in kinds.items(): print(f"{k}: {g} as expected, {b} not")
print(n, "checks,", len(bad), "not as expected"); print("\n".join(bad[:40])); sys.exit(bool(bad))

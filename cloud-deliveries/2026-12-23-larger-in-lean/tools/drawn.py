#!/usr/bin/env python3
"""drawn.py EVALUATOR E3RUN CHECKS-FOLDER SEED PROGRAMS OP... : programs of the larger language drawn at random, e3run beside the evaluator.

Written for this review, not from the author's generator. A program is an entry, a loop that calls itself with a counter and folds an
operation, and a definition by rules over an order. Each program is run with an ample allowance; then its own events say where to stop
it: one unit of work short of an event, one of construction short, exactly at the whole price, and an interruption at a drawn visit.
Everything that checks/compare.py looks at is compared, for both observers. Exit 1 on a difference or if an operation, or a stop at
it, never occurs."""
import sys, json, random, collections, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[3])
import compare as C
ev, lean, seed, count, ops = sys.argv[1], sys.argv[2], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6:]
R = random.Random(seed); OLD = ["add", "sub"]
class P:
    def __init__(s): s.pool, s.n = {}, 0
    def lit(s, v):
        for l, e in s.pool.items():
            if json.dumps(e) == json.dumps(v): return l
        s.pool[f"k{len(s.pool)}"] = v; return f"k{len(s.pool)-1}"
def num():
    k = R.choice([1, 1, 2, 3, 4, 7, 8, 9, 31, 64, 65, 130]); return R.choice([0, 0, 1, 2, 2**k-1, 2**k, R.getrandbits(k)])
class D:
    def __init__(s, p, name, params): s.p, s.name, s.params, s.sites = p, name, params, {}
    def at(s, node): o = f"o{len(s.sites)}"; s.sites[o] = None; s.sites[o] = node; return o
    def lit(s, v): return s.at(["literal", s.p.lit(v)])
    def var(s, scope): return s.at(["local", R.choice(scope)])
    def nat(s, scope, d):
        c = R.random()
        if d == 0 or c < .12: return s.var(scope) if scope and R.random() < .7 else s.lit(num())
        if c < .66:
            op = R.choice(ops) if R.random() < .85 else R.choice(OLD)
            a = s.any(scope, d-1)
            if op in ("shl",): b = s.lit(R.choice([0, 1, 2, 3, 7, 8, 40])) if R.random() < .8 else s.nat(scope, 0)
            else: b = a if R.random() < .08 else s.any(scope, d-1)
            o = s.at(["prim", op, [a, b]])
            if op == "divmod" and R.random() < .8: return s.at(["get", o, s.lit(R.choice([0, 1, 1, 2]))])
            return o
        if c < .74:
            o = f"o{len(s.sites)}"; s.sites[o] = None
            i = s.nat(scope, d-1); b = s.nat([f"{s.name}.{o}"] + scope, d-1); s.sites[o] = ["let", i, b]
            return s.at(["get", s.at(["tuple", [o]]), s.lit(0)])
        if c < .82: return s.at(["length", s.at(["tuple", [s.nat(scope, d-1) for _ in range(R.randrange(4))]])])
        if c < .9 and s.name == "main": return s.at(["call", "loop", [s.lit(R.randrange(5)), s.nat(scope, d-1), s.nat(scope, 0)]])
        if s.name == "main": return s.at(["call", "pick", [s.at(["prim", "compare", [s.nat(scope, d-1), s.nat(scope, 0)]]), s.nat(scope, 0)]])
        return s.nat(scope, d-1)
    def any(s, scope, d):
        """now and then no number"""
        c = R.random()
        if c < .03: return s.at(["tuple", []])
        if c < .06: return s.at(["case", "option", 1, s.nat(scope, 0)])
        return s.nat(scope, d)
def program(i):
    p = P(); m = D(p, "main", ["x"]); l = D(p, "loop", ["n", "a", "b"]); k = D(p, "pick", ["o", "v"])
    x = p.lit(num() if R.random() < .9 else ["tuple", [p.lit(num()), p.lit(num())]])
    root = m.nat(["main.x"], 3)
    if R.random() < .4: root = m.at(["tuple", [root, m.nat(["main.x"], 2)]])
    # loop(n,a,b) = case n compare 0 of 1 -> a, else -> loop(n - 1, a op b, b)
    step = R.choice([o for o in ops if o != "divmod"] or OLD)
    q = ["loop.n", "loop.a", "loop.b"]; v = lambda n: l.at(["local", f"loop.{n}"])
    s = l.at(["prim", "compare", [v("n"), l.lit(0)]]); again = l.at(["call", "loop", [l.at(["prim", "sub", [v("n"), l.lit(1)]]), l.at(["prim", step, [v("a"), v("b")]]), v("b")]])
    lr = l.at(["case_of", s, "order", [[1, v("a")]], again])
    rules = []
    for j in R.sample(range(3), R.choice([1, 2, 3])):
        r = len(rules); rules.append({"patterns": [["con", "order", j, []], ["var", "w"]], "body": k.nat([f"pick.r{r}.w"], 1)})
    if R.random() < .6: r = len(rules); rules.append({"patterns": [["var", "z"], ["var", "w"]], "body": k.nat([f"pick.r{r}.w"], 1)})
    defs = {"main": {"parameters": m.params, "sites": m.sites, "root": root}, "loop": {"parameters": l.params, "sites": l.sites, "root": lr},
            "pick": {"parameters": k.params, "sites": k.sites, "rules": rules}}
    return {"batch": "R", "start": f"r{i}", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
            "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": p.pool, "admissions": {"h": x}, "offered": ["h"],
            "grant": {"W": 10**6, "C": 10**5}, "declarations": [], "program": {"entry": "main", "definitions": defs},
            "selection": ["main", root, 1], "builtin_pool": []}
def ask_lean(docs):
    L = [json.dumps(d, separators=(",", ":")) for d in docs]
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "d"; f.write_bytes(("\n".join(L) + "\n").encode()); return L, C.lean(lean, f, L, False)
base = [program(i) for i in range(count)]
L0, A0 = ask_lean(base)
more = []
for d, a in zip(base, A0):
    run = a["ordinary"].get("run")
    if not run or not run["events"]: continue
    W, K = d["grant"]["W"], d["grant"]["C"]; es = run["events"]
    late = [i for i, e in enumerate(es) if e["event"] in ops] or list(range(len(es)))
    def variant(tag, w, c, sched=None, sel=None):
        x = json.loads(json.dumps(d)); x["start"] += tag; x["grant"] = {"W": w, "C": c}
        if sched: x["context"]["schedule"] = sched
        if sel: x["selection"] = sel
        more.append(x)
    i = R.choice(late); e = es[i]; paid = [W - e["after"][0], K - e["after"][1]]
    variant("w", paid[0] - 1, R.choice([paid[1], max(0, paid[1]-1), 10**4]), sel=e["place"])
    e2 = es[R.choice([j for j in late if es[j]["price"][1]] or [i])]
    variant("c", 10**5, max(0, K - e2["after"][1] - 1), sel=e2["place"])
    variant("t", W - es[-1]["after"][0], K - es[-1]["after"][1])
    e3 = es[R.choice(late)]
    variant("i", W, K, {"selection": e3["place"], "after": R.choice(["before-quote", "hold", "commit"]), "cause": "stop"}, e3["place"])
    variant("s", R.randrange(paid[0] + 1), R.randrange(60))
L1, A1 = ask_lean(more)
lines, ours = L0 + L1, A0 + A1
with ThreadPoolExecutor(4) as pool: theirs = list(pool.map(lambda l: C.ask(ev, l), lines))
seen, bad = collections.Counter(), []
for l, x, y in zip(lines, ours, theirs):
    if any(x[o] != y[o] for o in C.OBSERVERS): bad.append((json.loads(l)["start"], next(C.difference(x[o], y[o], o) for o in C.OBSERVERS if x[o] != y[o]), l))
    run = y["ordinary"].get("run")
    if not run: seen["no run"] += 1; continue
    seen["events"] += len(run["events"])
    for e in run["events"]: seen[e["row"]] += e["event"] in ops
    end = run["end"]; seen["end " + " ".join(end[k] for k in ("kind", "axis", "after") if k in end)] += 1
    if end["kind"] == "cut":
        for r in end["rows"]: seen["cut at " + r + " " + end["axis"]] += r.split(".")[0] in ops
seen = {k: v for k, v in sorted(seen.items()) if v}
print(f"seed {seed}: {count} programs, {len(lines)} runs, {len(bad)} with a difference"); print("  ", seen)
for n, w, l in bad[:5]: print("  ", n, w[:300]); 
if bad: Path(f"/tmp/drawn-bad-{seed}.jsonl").write_text("\n".join(l for _, _, l in bad) + "\n")
need = [f"{o}." for o in ops] + [f"cut at {o}" for o in ops]
missing = [n for n in need if not any(k.startswith(n) for k in seen)]
if missing: print("   missing", missing)
sys.exit(bool(bad or missing))

#!/usr/bin/env python3
"""Compare the proved answers and prices with the reference evaluator and with e3run, and write the documents.

    evaluate.py --evaluator PROGRAM --e3run PROGRAM [--docs FILE]

Prices here come from the closed formulas that Parity.lean and TupleSum.lean prove (written again in Python) and from
a small interpreter of its own that prices the two programs event by event. Exit 1 on any difference."""
import argparse, json, random, subprocess, sys, tempfile, collections
from concurrent.futures import ThreadPoolExecutor

bits = lambda n: max(1, n.bit_length())
pw = lambda a, b: bits(2 * (a + b + 2))
def cmp_(x, y):
    a, b = bits(x), bits(y); return a + b + 4 + 4 * pw(a, b) + (2 * a if a == b else 0), 2
def add(x, y):
    a, b = bits(x), bits(y); return a + b + 3 * (max(a, b) + 1) + 4 * pw(a, b), bits(x + y)
def sub(x, y):
    a, b = bits(x), bits(y); return 2 * a + b + 4 * pw(a, b) + 2 * (max(a, b) + 1), bits(max(x - y, 0))
ONE = (1, 0)

def parity_events(n):
    yield ONE
    while True:
        yield ONE; yield ONE; yield cmp_(n, 1)
        if n < 2: yield ONE; return
        yield ONE; yield ONE; yield sub(n, 2); yield ONE
        n -= 2

def parity_formula(n):                       # Parity.fullPrice_sum and Parity.construction_closed
    m = n // 2
    w = 28
    for j in range(1, m + 1):
        a = bits(j) + 1; w += 5 * a + 14 + 4 * (bits(2 * a + 6) + bits(2 * a + 8))
    return w, (2 if m == 0 else m * bits(m) + 3 * m + 3 - 2 ** bits(m))

def sum_events(t):
    yield ONE
    for _ in range(4): yield ONE
    i = s = 0; m = len(t)
    while True:
        yield ONE; yield ONE; yield 1 + bits(m), bits(m); yield cmp_(i, m)
        if i >= m: yield ONE; return
        for _ in range(3): yield ONE
        yield add(i, 1)
        for _ in range(3): yield ONE
        yield 2 + bits(i), 0
        yield add(s, t[i]); yield ONE
        s += t[i]; i += 1

def total(es):
    w = c = 0
    for a, b in es: w += a; c += b
    return w, c

def sum_bound(t):                            # TupleSum.price_bound
    m, L, B = len(t), bits(len(t)), bits(sum(t))
    return (m * (23 + 10 * L + 5 * B + 4 * (bits(4 * L + 4) + bits(2 * L + 6) + bits(4 * B + 4))) + 13 + 5 * L + 4 * bits(4 * L + 4),
            m * (2 * L + B + 2) + L + 2)

PARITY = {"entry": "parity", "definitions": {"parity": {"parameters": ["p"], "root": "test", "sites": {
    "test": ["case_of", "cmp", "order", [[0, "zero"], [1, "oneBase"]], "rec"],
    "cmp": ["prim", "compare", ["n1", "one"]], "n1": ["local", "parity.p"], "one": ["literal", "v1"],
    "zero": ["literal", "v0"], "oneBase": ["literal", "v1"], "rec": ["call", "parity", ["sub"]],
    "sub": ["prim", "sub", ["n2", "two"]], "n2": ["local", "parity.p"], "two": ["literal", "v2"]}}}}
SUM = {"entry": "sum", "definitions": {
    "sum": {"parameters": ["a"], "root": "call", "sites": {"call": ["call", "go", ["t", "i0", "s0"]],
        "t": ["local", "sum.a"], "i0": ["literal", "v0"], "s0": ["literal", "v0"]}},
    "go": {"parameters": ["t", "i", "s"], "root": "test", "sites": {
        "test": ["case_of", "cmp", "order", [[0, "rec"]], "s2"], "cmp": ["prim", "compare", ["i1", "len"]],
        "i1": ["local", "go.i"], "len": ["length", "t1"], "t1": ["local", "go.t"], "s2": ["local", "go.s"],
        "rec": ["call", "go", ["t3", "up", "add"]], "t3": ["local", "go.t"],
        "up": ["prim", "add", ["i2", "one"]], "i2": ["local", "go.i"], "one": ["literal", "v1"],
        "add": ["prim", "add", ["s1", "field"]], "s1": ["local", "go.s"], "field": ["get", "t2", "i3"],
        "t2": ["local", "go.t"], "i3": ["local", "go.i"]}}}}

def document(name, program, x, grant):
    pool, names = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 0, "v1": 1, "v2": 2}, {0: "v0", 1: "v1", 2: "v2"}
    if program is SUM: del pool["v2"], names[2]
    def number(n):
        if n not in names: names[n] = f"n{n}"; pool[names[n]] = n
        return names[n]
    if isinstance(x, list):
        root = "e" if not x else "input"
        if x: pool["input"] = ["tuple", [number(n) for n in x]]
    else: root = number(x)
    return {"batch": "P", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P",
        "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"h": root},
        "offered": ["h"], "grant": {"W": grant[0], "C": grant[1]}, "declarations": [], "program": program,
        "selection": [program["entry"], "entry", 1], "builtin_pool": ["e", "none"]}

def ask(evaluator, d):
    b = (json.dumps(d, separators=(",", ":")) + "\n").encode()
    p = subprocess.run([evaluator, f"P/{d['start']}", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: return f"exit {p.returncode}: {p.stderr.decode()[:200]}"
    rows = [json.loads(l) for l in p.stdout.splitlines()]
    debits = [tuple(r["event_debit"]) for r in rows if r["kind"] == "private-event" and "commit" in r["terminal"]]
    shown = rows[-1]["projection"]
    return debits, ("return", shown["result"]) if "result" in shown else ("cut", shown["stop"]["axis"])

def expected(events, value, grant):
    w, c = grant; paid = []
    for a, b in events:
        if a > w: return paid, ("cut", "work")
        if b > c: return paid, ("cut", "construction")
        w -= a; c -= b; paid.append((a, b))
    return paid, ("return", value)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--evaluator", required=True); ap.add_argument("--e3run", required=True); ap.add_argument("--docs")
    a = ap.parse_args(); rnd = random.Random(20261223); bad = 0
    # formulas against the event model, on many more inputs than the evaluator sees
    for n in [*range(3000), *(2 ** k + d for k in range(12, 16) for d in (-1, 0, 1))]:
        if total(parity_events(n)) != parity_formula(n): bad += 1; print("parity formula differs at", n)
    tuples = [[], [0], [1], [0, 0], [7], [1, 2, 3], [0] * 9, [2 ** 64], [2 ** 64 - 1, 1]] + \
        [[rnd.getrandbits(rnd.randrange(1, 80)) for _ in range(rnd.randrange(1, 40))] for _ in range(60)]
    for t in tuples:
        p, b = total(sum_events(t)), sum_bound(t)
        if p[0] > b[0] or p[1] > b[1]: bad += 1; print("bound broken at", t)
    jobs = []
    for prog, x, es, v in [(PARITY, n, parity_events, n % 2) for n in [*range(40), 127, 128, 255, 256, 513]] + [(SUM, t, sum_events, sum(t)) for t in tuples]:
        p = total(es(x))
        for kind, g in (("exact", p), ("one work less", (p[0] - 1, p[1])), ("one construction less", (p[0], p[1] - 1)), ("ample", (p[0] + 5, p[1] + 7))):
            jobs.append((kind, document(f"s{len(jobs)}", prog, x, g), expected(es(x), v, g)))
    with ThreadPoolExecutor(2) as ex: got = list(ex.map(lambda j: ask(a.evaluator, j[1]), jobs))
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        f.writelines(json.dumps(j[1], separators=(",", ":")) + "\n" for j in jobs)
    if a.docs:
        with open(a.docs, "w") as g:
            g.writelines(json.dumps(d, separators=(",", ":")) + "\n" for d in (jobs[0][1], next(j[1] for j in jobs if j[1]["program"] is SUM)))
    lean = [json.loads(l) for l in subprocess.run([a.e3run, f.name], capture_output=True, check=True, text=True).stdout.splitlines()]
    count, n_int = collections.Counter(), lambda v: int(v) if isinstance(v, (str, int)) else v
    for (kind, d, (paid, end)), g, l in zip(jobs, got, lean, strict=True):
        r = l["ordinary"].get("run"); le = r and r["end"]
        lp = r and [tuple(n_int(q) for q in e["price"]) for e in r["events"]]
        same = lambda e: e[0] == end[0] and (str(e[1]) == str(end[1]) or (end[0] == "return" and str(end[1]) in json.dumps(e[1])))
        ok1 = not isinstance(g, str) and [tuple(map(int, q)) for q in g[0]] == paid and same(g[1])
        ok2 = bool(r) and lp == paid and same((le["kind"], le.get("result", le.get("axis"))))
        count[kind + " -> " + " ".join(map(str, end if end[0] == "cut" else end[:1]))] += 1
        if not (ok1 and ok2):
            bad += 1
            if bad < 6: print("differs:", kind, str(d["pool"])[:100], "evaluator", ok1, str(g)[-200:], "e3run", ok2, str(le)[:200], "expected", end)
    print(len(jobs), "documents, each on the reference evaluator and on e3run:", dict(count)); print("differences:", bad)
    return bad > 0

if __name__ == "__main__": sys.exit(main())

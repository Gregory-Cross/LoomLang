"""A: the ten definitions of a library.json against Python's integers, on the reference evaluator.
usage: a_panel.py LIBRARY EVALUATOR [RUNS] ; prints a count of outcomes for each definition."""
import json, sys, random, subprocess, collections, concurrent.futures as cf
lib = json.load(open(sys.argv[1])); EV = sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
RNG = random.Random(20261224)
# x, y signed; the naturals a, b are |x|, |y|; d is a positive divisor
BIN = ["add", "subtract", "multiply", "compare"]
def program(division, order):
    p = json.loads(json.dumps(lib)); sites = {}; k = iter(range(10**6))
    def s(e): n = f"q{next(k)}"; sites[n] = e; return n
    def arg(i): return s(["get", s(["local", "main.t"]), s(["literal", f"i{i}"])])
    calls = [("fromNat", [2]), ("negative", [2]), ("negate", [0]), ("abs", [0]), ("difference", [2, 3])] + [(f, [0, 1]) for f in BIN]
    if division: calls.append(("dividePositive", [0, 4]))
    parts = [s(["call", f, [arg(i) for i in a]]) for f, a in calls]
    root = s(["tuple", parts])
    p["program"]["definitions"]["main"] = {"parameters": ["t"], "root": root, "sites": sites}; p["program"]["entry"] = "main"
    return p, [f for f, _ in calls]
def show(z): return f"signed.0({z})" if z >= 0 else f"signed.1({-z})"
def expected(x, y, d):
    a, b = abs(x), abs(y); o = lambda u, v: f"order.{(u > v) + (u >= v)}(⟨⟩)"
    r = [show(a), show(-a), show(-x), str(a), show(a-b), show(x+y), show(x-y), show(x*y), o(x, y)]
    if d: q, m = divmod(x, d); r.append(f"⟨{show(q)},{m}⟩")
    return r
def start(i, x, y, d, forged=False):
    p, names = program(d > 0, None); pool = dict(p["pool"]); by = {json.dumps(v): k for k, v in pool.items()}
    def put(v):
        t = json.dumps(v)
        if t not in by: by[t] = f"w{len(by)}"; pool[by[t]] = v
        return by[t]
    n = lambda z: put(z)
    sg = lambda z: put(["case", "signed", 2, int(z < 0), n(abs(z))])
    for j in range(5):                                   # names for the positions 0 to 4
        k = put(j)
        for e in p["program"]["definitions"]["main"]["sites"].values():
            if e == ["literal", f"i{j}"]: e[1] = k
    X = put(["case", "signed", 2, 1, n(0)]) if forged else sg(x)
    t = put(["tuple", [X, sg(y), n(abs(x)), n(abs(y)), n(d)]])
    used = json.dumps(p["program"])
    pool = {k: v for k, v in pool.items()}
    doc = {"batch": "p", "start": str(i), "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"},
           "pool": pool, "admissions": {"input": t}, "offered": ["input"], "grant": {"W": 10**8, "C": 10**7}, "declarations": p["declarations"], "builtin_pool": p["builtin_pool"], "selection": ["main", "entry", 1], "program": p["program"]}
    return doc, names
def run(doc):
    b = json.dumps(doc).encode()
    r = subprocess.run([EV, f"p/{doc['start']}", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    if r.returncode: return "exit %d %s" % (r.returncode, r.stderr[:300])
    last = json.loads(r.stdout.splitlines()[-1])
    return last.get("projection", last).get("result", last)
def split(s):
    out, depth, cur = [], 0, ""
    for c in s[1:-1]:
        if c == "," and depth == 0: out.append(cur); cur = ""; continue
        depth += (c in "(⟨") - (c in ")⟩"); cur += c
    return out + [cur]
def questions():
    small = [0, 1, -1, 2, -2, 3, -3, 7, -7, 8, -8]
    q = [(x, y, abs(y)) for x in small for y in small]          # zero and signs first: 121
    q += [(z, z, 1) for z in (10**30, -10**30)] + [(z, -z, abs(z)) for z in (2**64, -2**64)]
    while len(q) < N:
        w = lambda: RNG.choice([1, -1]) * RNG.getrandbits(RNG.choice([1, 2, 3, 5, 8, 16, 33, 64, 100, 200]))
        x, y = w(), w()
        if RNG.random() < .1: y = RNG.choice([x, -x, x+1, x-1])
        if RNG.random() < .1: x = y * RNG.randint(-9, 9)            # exact divisions
        q.append((x, y, abs(y)))
    return q[:N]
if __name__ == "__main__":
    def one(t):
        i, (x, y, d) = t; doc, names = start(i, x, y, d); got = run(doc); want = expected(x, y, d)
        if not isinstance(got, str) or not got.startswith("⟨"): return [("run", False, (x, y, got))]
        return [(f, g == w, (x, y, g, w)) for f, g, w in zip(names, split(got), want)] + ([] if len(split(got)) == len(want) else [("run", False, got)])
    c = collections.Counter(); bad = []
    with cf.ThreadPoolExecutor(3) as ex:
        for rows in ex.map(one, enumerate(questions())):
            for f, ok, what in rows: c[f, "right" if ok else "WRONG"] += 1; ok or bad.append((f, what))
    for k in sorted(c): print(*k, c[k])
    print("WRONG:", len(bad), bad[:3])
    sys.exit(bool(bad))

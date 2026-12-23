"""Long numbers and deep calls. The due answers are worked out here from the page with Python's own integers, before either evaluator runs.

  python3 -I -B wide.py
"""
import concurrent.futures as cf, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c

bits = lambda x: max(1, x.bit_length())


def price(op, x, y):
    a, b = bits(x), bits(y)
    m, p = max(a, b), bits(2 * (a + b + 2))
    if op == "add":
        return a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y), x + y
    if op == "sub":
        return a + b + a + 4 * p + 2 * (m + 1), bits(max(x - y, 0)), max(x - y, 0)
    return a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2, "order.%d(\u27e8\u27e9)" % (0 if x < y else 1 if x == y else 2)


def start(pool, definitions, w, k):
    return {"admissions": {"h": "x"}, "batch": "wide", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption",
            "scope": "serial-root"}, "declarations": [["n", 2]], "grant": {"W": w, "C": k}, "offered": ["h"], "pool": pool,
            "program": {"definitions": definitions, "entry": "d"}, "selection": ["d", "o", 1], "start": "s"}


def two(op, x, y, w, k):
    pool = {"x": x} if x == y else {"x": x, "y": y}
    return start(pool, {"d": {"parameters": ["p"], "root": "o", "sites": {"o": ["prim", op, ["l", "r"]], "l": ["local", "d.p"], "r": ["literal", "x" if x == y else "y"]}}}, w, k)


r = random.Random("wide")
jobs = []                                                     # (document, due answer, also the reference)
sizes = [1, 2, 63, 64, 65, 127, 128, 129, 191, 192, 193, 640, 1000, 4096, 9999]
pairs = []
for a in sizes:
    for b in sizes:
        x, y = (r.getrandbits(n) | 1 << n - 1 for n in (a, b))
        pairs += [(x, y)] + ([(x, x), (x, x ^ 1), ((1 << a) - 1, 1), (1 << a, 1), ((1 << a) - 1, (1 << a) - 1), (1 << a, (1 << a) - 1)] if a == b else [])
for x, y in pairs:
    for op in ("add", "sub", "compare"):
        w, k, v = price(op, x, y)
        w += 3
        jobs.append((two(op, x, y, w, k), ("run", "result", w, k, v, ([w - 3, k], [0, 0])), True))
        jobs.append((two(op, x, y, w - 1, k), ("run", "work", 3, 0, None, ([0, 0], [w - 4, k])), True))
        jobs.append((two(op, x, y, w, k - 1), ("run", "construction", 3, 0, None, ([0, 0], [w - 3, k - 1])), True))
for a, b in ((10**5, 10**5), (10**6, 64), (3 * 10**6 + 1, 3 * 10**6)):    # this evaluator alone
    x, y = r.getrandbits(a) | 1 << a - 1, r.getrandbits(b) | 1 << b - 1
    for op in ("add", "sub", "compare"):
        w, k, v = price(op, x, y)
        jobs.append((two(op, x, y, w + 3, k), ("run", "result", w + 3, k, v, ([w, k], [0, 0])), False))


def nested(n):
    """f(k) = k + f(k-1), f(0) = 0: every sum waits. The amounts are added up here step by step."""
    w, k, v = 3 + 2 + price("compare", 0, 0)[0] + 1, 2, 0     # entry, the argument, the call; at 0 two reads, the test, the read of 0
    for i in range(1, n + 1):
        test, less, total = price("compare", i, 0), price("sub", i, 1), price("add", i, v)
        w += 2 + test[0] + 3 + less[0] + 1 + total[0]         # two reads, the test, k and k and 1, k-1, the call, the sum
        k += 2 + less[1] + total[1]
        v = total[2]
    return w, k, v


f = {"parameters": ["k"], "root": "a", "sites": {"a": ["case_of", "t", "order", [[1, "e"]], "o"], "t": ["prim", "compare", ["t1", "t2"]], "t1": ["local", "f.k"],
     "t2": ["literal", "z"], "e": ["literal", "z"], "o": ["prim", "add", ["o1", "o2"]], "o1": ["local", "f.k"], "o2": ["call", "f", ["m"]],
     "m": ["prim", "sub", ["m1", "m2"]], "m1": ["local", "f.k"], "m2": ["literal", "one"]}}
d = {"parameters": ["p"], "root": "o", "sites": {"o": ["call", "f", ["i"]], "i": ["local", "d.p"]}}
for n, too in ((1, True), (2, True), (30, True), (150, True), (100000, False)):
    w, k, v = nested(n)
    for a, b in ((0, 0), (1, 0), (0, 1)):
        doc = start({"x": n, "z": 0, **({"one": 1} if n != 1 else {})}, {"d": d, "f": json.loads(json.dumps(f).replace('"one"', '"x"')) if n == 1 else f}, w - a, k - b)
        jobs.append((doc, None if a or b else ("run", "result", w, k, v, ([1, 0], [w - 3, k])), too))
        if a:                                                 # the last event is the outermost sum, and the grant is one work short of it
            t = price("add", n, v - n)
            jobs[-1] = (doc, ("run", "work", w - t[0], k - t[1], None, ([1, 0], [w - 4, k])), too)
        if b:
            jobs[-1] = (doc, ("run", "construction", w - t[0], k - t[1], None, ([1, 0], [w - 3, k - 1])), too)


def one(job):
    doc, due, too = job
    t = c.pack(doc)
    due = json.dumps(due)
    return json.dumps(c.rust(t, "linked-exact")) == due, not too or json.dumps(c.reference(t, "linked-exact")) == due


with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
    found = list(pool.map(one, jobs))
print("documents %d, of them on the reference too %d" % (len(jobs), sum(j[2] for j in jobs)))
print("this evaluator differs from the due answer: %d, the reference: %d" % (sum(not a for a, _ in found), sum(not b for _, b in found)))
for j, ok in zip(jobs, found):
    if not all(ok):
        t = c.pack(j[0])
        print(ok, t[:200], "\n due", str(j[1])[:200], "\n here", str(c.rust(t, "linked-exact"))[:200])
        break
sys.exit(not all(a and b for a, b in found))

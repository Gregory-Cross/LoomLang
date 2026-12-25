"""Holds the evaluator against model.py. python3 check.py EVALUATOR [70 | grid | wide]   ;  FAULT=1 in the environment plants a fault in the model.
Every start reads two literals and does one operation; the grant leaves exactly W and C at that event."""
import collections, concurrent.futures as cf, json, os, random, subprocess, sys
import model as M
EV, MODE = sys.argv[1], (sys.argv[2:] or ["70"])[0]
OPS = ["mul", "divmod", "shl", "shr", "and", "or", "xor"]
if os.environ.get("FAULT"):
    old = M.price
    def price(op, x, y):
        q = old(op, x, y)
        if q["row"] == os.environ["FAULT"]: q["g"] += 1; q["w"] += 1
        return q
    M.price = price

def run(op, x, y, W, C):
    pool = {"x": x}
    if y != x: pool["y"] = y
    ly = "y" if y != x else "x"
    doc = {"batch": "B", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
           "pool": pool, "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": W + 3, "C": C}, "declarations": [],
           "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n", "sites": {"n": ["prim", op, ["a", "b"]], "a": ["literal", "x"], "b": ["literal", ly]}}}}, "selection": ["d", "n", 1]}
    raw = json.dumps(doc, separators=(",", ":")).encode()
    r = subprocess.run([EV, "B/s", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True)
    lines = [json.loads(l) for l in r.stdout.splitlines()]
    name = lambda v, l: ["canonical", "natural-zero"] if v == 0 else l
    want = M.event(op, x, y, W, C, [name(x, "x"), name(y, ly)])
    got = lines[3] if r.returncode == 0 and len(lines) == 5 else {}
    bad = [k for k in want if got.get(k, "missing") != want[k]]
    if got.get("balances_before") != [W, C]: bad.append("balances")
    if want["phase"] == "Commit":
        z = {"mul": x * y, "shl": x << y if op == "shl" else 0, "shr": x >> y, "and": x & y, "or": x | y, "xor": x ^ y}.get(op)
        if op == "divmod": z = "⟨%d,%d⟩" % (divmod(x, y) if y else (0, x))
        if lines[4]["projection"].get("result") != z: bad.append("result")
    return want["phase"], M.price(op, x, y)["row"], bad, (op, x, y, W, C), got.get("requested")

def grants(op, x, y):
    q = M.price(op, x, y); w, c = q["w"], q["c"]
    g = {(w, c), (w - 1, c), (w, c - 1), (w - 1, c - 1), (w + 5, 0), (w - 1, 0), (0, 0), (1, 1), (2, c + 3), (w - 1, c + 2 ** min(q["b"], 9))}
    return sorted(g)
def deal():
    if MODE == "70":
        from hand import CASES
        for op, x, y, w, c in CASES: yield from ((op, x, y, W, C) for W, C in ((w, c), (w - 1, c), (w, c - 1)))
    elif MODE == "grid":
        for op in OPS:
            for x in range(18):
                for y in range(18):
                    for g in grants(op, x, y): yield (op, x, y, *g)
    else:
        r = random.Random(4)
        for op in OPS:
            for i in range(250):
                x = r.getrandbits(r.choice([1, 2, 7, 8, 9, 31, 32, 33, 63, 64, 65, 127, 128, 200]))
                y = r.getrandbits(r.choice([1, 2, 3, 6, 9] if op == "shl" else [1, 3, 6, 7, 8, 9, 64, 200] if op == "shr" else [1, 2, 7, 8, 9, 31, 32, 33, 63, 64, 65, 127, 128, 200]))
                for g in grants(op, x, y): yield (op, x, y, *g)
if __name__ == "__main__":
    seen, wrong = collections.Counter(), []
    with cf.ThreadPoolExecutor(4) as ex:
        for phase, row, bad, case, got in ex.map(lambda a: run(*a), list(deal())):
            seen[row, phase] += 1
            if bad: wrong.append((case, bad, got))
    for k, n in sorted(seen.items()): print("%-15s %-18s %d" % (*k, n))
    for w in wrong[:5]: print("DIFFERENT", w)
    print("events", sum(seen.values()), "different", len(wrong)); sys.exit(bool(wrong) or not seen)

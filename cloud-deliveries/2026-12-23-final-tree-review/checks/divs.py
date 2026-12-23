"""divs.py FROM TO : programs of 16 hard divisions, products and shifts each, image against Python's own arithmetic, and against the evaluator where that ends soon.
Hard: divisors whose two top words are 2^31 and 2^32-1 or runs of ones and zeros, dividends q*y+r with q full of ones and r = 0 or y-1, up to 20,000 digits."""
import sys, os, random, json, collections
sys.path.insert(0, os.environ["LOOM_CHECKS"]); sys.set_int_max_str_digits(0)
import both
B = 2 ** 32; count = collections.Counter()
def words(rng, n): return sum(rng.choice([0, 1, B - 1, B - 2, 2 ** 31, 2 ** 31 - 1, rng.getrandbits(32)]) << 32 * i for i in range(n))
def pair(rng, n):
    b = rng.randint(1, n); y = rng.choice([2 ** 31, 2 ** 31 + 1, B - 1, 1, rng.getrandbits(32) | 1]) << 32 * (b - 1) | words(rng, b - 1)
    q = words(rng, rng.randint(1, n)) + 1; r = rng.choice([0, 1, y - 1, max(0, y - 2), words(rng, b) % y])
    return max(0, q * y + rng.choice([-1, 1, 0]) * r), y
for seed in range(int(sys.argv[1]), int(sys.argv[2])):
    rng = random.Random(seed); n = rng.choice([2, 3, 3, 4, 6, 20, 300]); pool, names, sites, want = {}, {}, {}, []
    def lit(v):
        if v not in names: names[v] = "k%d" % len(names); pool[names[v]] = v
        return names[v]
    for k in range(16):
        x, y = pair(rng, n); op = "divmod" if k < 12 else rng.choice(["mul", "xor", "and", "shr", "shl"])
        if op == "shr": y = rng.randrange(x.bit_length() + 2)
        if op == "shl": y = rng.randrange(200)
        sites.update({"r%d" % k: ["prim", op, ["a%d" % k, "b%d" % k]], "a%d" % k: ["literal", lit(x)], "b%d" % k: ["literal", lit(y)]})
        want.append((op, list(divmod(x, y)) if op == "divmod" else [dict(mul=lambda: x * y, xor=lambda: x ^ y, shr=lambda: x >> y, shl=lambda: x << y, **{"and": lambda: x & y})[op]()]))
    sites["t"] = ["tuple", ["r%d" % k for k in range(16)]]; lit(7)
    d = dict(batch="RV", start="div%d" % seed, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
             pool=pool, builtin_pool=[], admissions=dict(h=names[7]), offered=["h"], grant=dict(W=10 ** 15, C=10 ** 12), declarations=[], selection=["d", "entry", 1], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="t", sites=sites))))
    c = both.compiled(both.image(d, both.MODES[seed % 2]), d, "ordinary", 60); got = []
    for l in c[1].splitlines():
        r = json.loads(l)
        if r["kind"] == "private-event" and r["phase"] == "Commit" and r["event"] in ("divmod", "mul", "xor", "and", "shr", "shl"):
            p = r["fragments"][-1]["publication"]; got.append((r["event"], [int(s["binary_digits"], 2) for s in p["natural_stages"]] if "natural_stages" in p else [int(p["binary_digits"], 2)] if "binary_digits" in p else None))
    ok = c[0] == 0 and [g for g in got] == want
    count["operations right" if ok else "PROGRAMS WRONG"] += 16 if ok else 1
    if not ok: print(seed, n, "exit", c[0], c[2][:200], [i for i, (g, w) in enumerate(zip(got, want)) if g != w][:5], flush=True)
    if n <= 20:
        w = both.difference(both.evaluated(d, "ordinary", 30), c); count["evaluator equal" if not w else "EVALUATOR DIFFERS"] += 1
        if w: print(seed, w[:200])
print("TOTAL", sys.argv[1:], dict(count))

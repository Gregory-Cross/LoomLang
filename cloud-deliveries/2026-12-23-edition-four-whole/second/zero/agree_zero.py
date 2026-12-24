"""python3 agree_zero.py [N] [SEED] : both programs (variant c12) on every start of starts.jsonl and on N drawn starts that aim at
left shifts, for both observers, whole records byte for byte. The price of a shift is worked out here a third time, from table E4-b,
to lay the budgets at its edges, and the end of each drawn shift (paid, or refused for what) is foretold from it.
Exit 1 if anything differs, if a start is not judged, or if a kind of case is missing."""
import sys, os, json, random, collections, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/writer"]
import ev4, writer
ev4.use("c12"); CH = dict(writer.CHOICES, variant="c12"); OBS = ("ordinary", "linked-exact")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
R = random.Random(sys.argv[2] if len(sys.argv) > 2 else "zero-1"); BIG = 10 ** 60
c = collections.Counter(); bad = []; t0 = time.time()
width = lambda n: len(format(n, "b"))
line = lambda D: json.dumps(D, sort_keys=True, separators=(",", ":"))

def both(text, name, group):
    out = []
    for o in OBS:
        a = writer.write(text, o, CH)[:2]; b = ev4.judge(text, o); c[group + " runs"] += 1; c["%s exit %s" % (group, a[0])] += 1
        if tuple(a) != tuple(b): bad.append((name, o, a[0], b[0]))
        out.append(a)
    return out

for l in open(H + "/starts.jsonl", encoding="utf8", newline="\n"): both(l, json.loads(l)["start"], "stored")

def price(x, y):                                               # table E4-b
    a, b = width(x), width(y); r = 1 if x == 0 else a + 2 ** b - 1; g = 1 if x == 0 else b + r
    return a + b + r + 4 * width(2 * (r + 2)) + g, 1 if x == 0 else a + y

def amount(x, form):
    k = R.choice(["zero", "small", "long", "long", "edge"])
    if form == "nested" and x: k = R.choice(["zero", "small"])
    if k == "zero": return 0
    if k == "small": return R.randrange(1, 70)
    if k == "edge": e = R.randrange(1, 130); return max(0, 2 ** e + R.choice([-1, 0, 1]))
    d = R.randrange(1, 41); return R.randrange(10 ** (d - 1), 10 ** d)

def draw(i):
    x = R.choice([0, 0, 0, 1, 1, R.randrange(2, 9), R.getrandbits(R.randrange(2, 90)) | 2])
    form = R.choice(["plain", "plain", "literal", "computed-left", "computed-left", "computed-amount", "shared", "nested", "call-twice", "wrong"]); y = amount(x, form)
    if form == "shared": y = x
    if form == "wrong": y = 0                                  # the amount is the empty tuple; for the widths it counts 1
    pool = {}; S = {}; defs = {}; at = "d"; visit = 1
    def lit(v):
        l = next((l for l, z in pool.items() if z == v), None)
        if l is None: l = "v%d" % len(pool); pool[l] = v
        return ["literal", l]
    def make(k, v):                                            # a site k whose value v is formed in the run
        if v == 0:
            z = R.choice([1, 5, 77]); how = R.choice(["sub", "mul", "and", "shr", "shl", "get"])
            u, w, op = {"sub": (z, z, "sub"), "mul": (0, z, "mul"), "and": (5, 2, "and"), "shr": (z, 200, "shr"), "shl": (0, z, "shl"), "get": (z, z, "divmod")}[how]
            t = k
            if how == "get": t = k + "t"; S[k] = ["get", t, k + "i"]; S[k + "i"] = lit(1)
            S[t] = ["prim", op, [k + "a", k + "b"]]; S[k + "a"] = lit(u); S[k + "b"] = lit(w)
        else: S[k] = ["prim", "add", [k + "a", k + "b"]]; S[k + "a"] = lit(v - 1); S[k + "b"] = lit(1)
    if form in ("plain", "shared"): lit(x); S["a"] = ["local", "d.p"]
    elif form in ("computed-left",): make("a", x)
    else: S["a"] = lit(x)
    if form == "computed-amount": make("b", y)
    elif form == "wrong": S["b"] = ["tuple", []]
    elif form != "shared": S["b"] = lit(y)
    S["n"] = ["prim", "shl", ["a", "a" if form == "shared" else "b"]]; root = site = "n"
    if form == "nested": S["m"] = ["prim", "shl", ["n", "e"]]; S["e"] = lit(R.choice([0, 1, 3])); root = "m"
    if form == "call-twice":
        at = "f"; visit = R.choice([1, 2]); defs = {"f": {"parameters": ["q", "r"], "root": "n", "sites": {"n": ["prim", "shl", ["g", "h"]], "g": ["local", "f.q"], "h": ["local", "f.r"]}}}
        if x and y > 70: y = 0 if y % 2 else 9; S["b"] = lit(y)
        S = {"n": ["let", "l", "k"], "l": ["call", "f", ["a", "b"]], "a": S["a"], "b": S["b"], "k": ["call", "f", ["v", "u"]], "v": list(S["a"]), "u": list(S["b"])}
    if not pool: lit(0)
    D = {"batch": "DRAW0", "start": "zero-%s-%d" % (form, i), "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
         "export": "b", "program": "P", "schedule": {"selection": [at, "n", visit], "after": "before-quote", "cause": "probe"}, "scope": "serial-root"}, "pool": pool, "admissions": {"h": next(iter(pool))}, "offered": ["h"],
         "builtin_pool": [], "grant": {"W": BIG, "C": BIG}, "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": root, "sites": S}, **defs}}, "selection": [at, "n", visit] if R.random() < .8 else ["d", "a", 1]}
    _, probe, _ = writer.write(line(D), "ordinary", CH); L = [json.loads(z) for z in probe.splitlines()]; e = L[-2]; assert e["phase"] == "HostStop", e
    w0, c0 = e["committed_pair"]; w, k = (width(x) + 2, 0) if form == "wrong" else price(x, y); a, b = width(x), width(y)
    stop = R.choice([None, None, None, "before-quote", "hold", "commit"])
    budgets = ["at", "at", "work-1", "construction-1", "both-1", "C0", "much", "little", "long-W", "long-W", "C-near"]; how = R.choice(budgets); W, C = w, k
    if how == "work-1": W = w - 1
    if how == "construction-1": C = max(0, k - 1)
    if how == "both-1": W, C = w - 1, max(0, k - 1)
    if how == "C0": C = 0
    if how == "much": W, C = w + R.randrange(9999), k + R.randrange(9999)
    if how == "little": W, C = R.randrange(w) if w < 9 ** 9 else R.randrange(9 ** 6), R.randrange(5)
    if how == "long-W":                                        # W at the edges of the certificate: b = bits(W)+1, +2, +3
        e = max(1, b - R.choice([1, 2, 2, 3])); W = R.choice([2 ** e - 1, 2 ** (e - 1)]); C = R.choice([0, 1, 2, a, a + 1, a + (2 ** (b - 1) if b > 1 else 0) + R.choice([-1, 0, 1]), a + 2 ** b - 1 + R.choice([-1, 0, 1])])
    if how == "C-near": W = w - 1; C = max(0, a + R.choice([0 if b == 1 else 2 ** (b - 1), 2 ** b - 1]) + R.choice([-1, 0, 1]))
    if W >= w and C >= k and k > 4000 and stop != "hold": stop = R.choice(["hold", "before-quote"])      # a result that nobody can write down
    D["grant"] = {"W": w0 + W, "C": c0 + C}; D["context"]["schedule"] = {"selection": [at, "n", visit], "after": stop, "cause": "drawn"} if stop else "no-external-interruption"
    end = "stop before-quote" if stop == "before-quote" else "certified" if x and form != "wrong" and b >= width(W) + 2 else "work" if W < w else "construction" if C < k else "stop " + stop if stop else "paid"
    return D, (at, "n", visit), end, how, x, y, [w, k], form

need = collections.Counter()
for i in range(N):
    D, me, end, how, x, y, pr, form = draw(i); t = line(D); out = both(t, D["start"], "drawn")
    if out[0][0] != 0: bad.append((D["start"], "exit", out[0][0])); continue
    l = next(z for z in map(json.loads, out[0][1].splitlines()) if z["kind"] == "private-event" and (z["definition"], z["occurrence"], z["visit"]) == me)
    s = l["terminal"].get("stop", {}); got = "certified" if l["requested"] == [None, None] else "stop " + s["after"] if "cause" in s else s.get("axis", "paid")
    row = "shl.wrong-kind" if form == "wrong" else "shl.zero" if x == 0 else "shl.natural"; route = l["fragments"][0]["e4_price"]["route"] if l["fragments"] else row
    if got != end or route != row or end in ("paid", "construction", "stop hold", "stop commit") and l["requested"] != pr: bad.append((D["start"], "foretold", end, "is", got, route, l["requested"], pr))
    if "point-interval" in out[0][1] or "zero-test" in out[0][1]: bad.append((D["start"], "old words"))
    need[row + " " + end] += 1; need[row + " budget " + how] += 1; need["x " + ("0" if x == 0 else "1" if x == 1 else "larger")] += 1; need["form " + form] += 1
    need["amount of %s digits" % ("0, zero" if y == 0 else "1-9" if y < 10 ** 9 else "10-40")] += 1
    if row == "shl.zero" and width(y) >= width(l["balances_before"][0]) + 2: need["shl.zero, the old rule would certify: " + end] += 1
    if y >= 10 ** 39: need["amount of 40 digits"] += 1
for r in ("shl.zero", "shl.natural", "shl.wrong-kind"):
    for e in ["paid", "work", *["construction"] * (r != "shl.wrong-kind"), "stop before-quote", "stop hold", "stop commit"] + ["certified"] * (r == "shl.natural"):
        if not need[r + " " + e]: bad.append(("missing", r, e))
if need["shl.zero certified"]: bad.append(("shl.zero certified",))
print(dict(sorted(c.items()))); print(*("  %-52s %d" % z for z in sorted(need.items())), sep="\n")
print("DIFFER", len(bad), bad[:6], "%.0fs" % (time.time() - t0)); sys.exit(bool(bad))

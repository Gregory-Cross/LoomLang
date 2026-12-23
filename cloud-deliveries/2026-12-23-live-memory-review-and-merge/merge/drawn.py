"""drawn.py SCOPE LAST OLD_B COUNT SEED : drawn programs with the ten operations, tuples, get, lets, analyses and jumps.
Asked of each: (1) a4-pair gives the same bytes on SCOPE, LAST and OLD_B (draft B alone); (2) under a4-live with room for all, scope and last read
have the same events, names, prices and ending, and largest(last) <= largest(scope); (3) with L = largest the run is the same, with L one less it is
refused by L; (4) V <= C paid so far at every check; (5) no exit code but 0 (4: limit of the build)."""
import json, random, subprocess, sys
from collections import Counter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
S, L, B, COUNT, SEED = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
rnd = random.Random(SEED); OPS = ["add", "sub", "compare", "mul", "divmod", "divmod", "shl", "shr", "and", "or", "xor"]
NUM = {"zero": 0, "one": 1, "two": 2, "five": 5, "nine": 9}
def program(x):
    sites, names = {}, [0]
    def put(depth, env, tail):
        n = "n%d" % len(sites); sites[n] = None; r = rnd.random()
        if depth == 0 or r < .08: f = ["local", rnd.choice(env)] if env and rnd.random() < .6 else ["literal", rnd.choice([*NUM, "x"] if x not in NUM.values() else [k for k in NUM])]
        elif r < .28: f = ["let", put(depth - 1, env, False), put(depth - 1, env + ["f.%s" % n], tail)]
        elif r < .62:
            op = rnd.choice(OPS)
            if rnd.random() < .15: c = put(depth - 1, env, "op"); f = ["prim", op, [c, c]]
            else: f = ["prim", op, [put(depth - 1, env, "op"), put(depth - 1, env, "op")]]
        elif r < .8: f = ["get", put(depth - 1, env, "op"), put(0, env, "op")]
        elif r < .88: f = ["tuple", [put(depth - 1, env, False) for _ in range(rnd.randrange(4))]]
        elif tail != "op": f = ["case_of", put(depth - 1, env, False), "order", [[j, put(depth - 1, env + ["f.%s.b%d" % (n, j)], tail)] for j in range(rnd.randrange(3))], put(depth - 1, env, tail)]
        else: f = ["prim", "divmod", [put(depth - 1, env, "op"), put(0, env, "op")]]
        sites[n] = f; return n
    # f(k, a) = if k = 0 then body else f(k-1, step)
    root = "r"; sites["r"] = ["case_of", "c", "order", [[1, None]], "j"]; sites["c"] = ["prim", "compare", ["c1", "c2"]]
    sites["c1"], sites["c2"] = ["local", "f.k"], ["literal", "zero"]; env = ["f.a", "f.k"]
    sites["r"][3][0][1] = put(4, env + ["f.r.b0"], True)
    sites["k1"], sites["k2"], sites["k3"] = ["local", "f.k"], ["literal", "one"], ["prim", "sub", ["k1", "k2"]]
    sites["j"] = ["call", "f", ["k3", put(3, env, False)]]
    if x in NUM.values(): sites_text = json.dumps(sites).replace('["literal", "%s"]' % [k for k in NUM if NUM[k] == x][0], '["literal", "x"]'); sites.update(json.loads(sites_text))
    lit = lambda k: "x" if NUM[k] == x else k
    return {"f": {"parameters": ["k", "a"], "root": root, "sites": sites},
            "main": {"parameters": ["x"], "root": "m", "sites": {"m": ["call", "f", ["m1", "m2"]], "m1": ["literal", lit(rnd.choice(["zero", "one", "two"]))], "m2": ["local", "main.x"]}}}
def ask(image, x, defs, grant, profile, observer="ordinary"):
    pool = {"x": x, **{k: v for k, v in NUM.items() if v != x}, "empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"]}
    doc = {"admissions": {"h": "x"}, "batch": "E3", "builtin_pool": ["empty", "none"], "declarations": [], "grant": grant, "offered": ["h"], "pool": pool, "selection": ["main", "entry", 1], "start": "S",
           "context": {"admission": "A0", "admission_map": "M", "build": "B0", "export": "b", "program": "P", "scope": "serial-root", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "schedule": "no-external-interruption"},
           "program": {"definitions": defs, "entry": "main"}}
    data = json.dumps(doc).encode()
    try: p = subprocess.run([image, "E3/S", observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=5)
    except subprocess.TimeoutExpired: return None
    return p.returncode, p.stdout, p.stderr
def view(out):
    lines = [json.loads(l) for l in out.splitlines()]; ev = []; checks = []; paid = 0
    for e in lines:
        if e["kind"] != "private-event": continue
        for f in e["fragments"]:
            if f["phase"] == "LiveCheck":
                assert f["values"] <= paid, "V above C paid"; checks.append((f["values"], f["rooms"], f["growth"]))
        ev.append([e["site"], e["visit"], e["requested"], e["terminal"], [f.get("reference") for f in e["fragments"] if f["phase"] == "Stage"]]); paid += e["event_debit"][1]
    return ev, checks, lines[-1].get("largest_alive"), lines[-1]["projection"]
count = Counter()
for _ in range(COUNT):
    x = rnd.choice([0, 1, 5, 12, 100, 1000, 2**40 + 3]); defs = program(x); big = {"W": 3000, "C": 3000} if rnd.random() < .3 else {"W": 10**5, "C": 10**5}
    three = [ask(i, x, defs, big, "a4-pair", "linked-exact") for i in (B, S, L)]
    if None in three: count["not judged: slow"] += 1; continue
    assert three[0] == three[1] == three[2], ("a4-pair", json.dumps(defs)); count["a4-pair equal, exit %d" % three[0][0]] += 1
    if three[0][0] == 2: count[three[0][2][:60].decode()] += 1; continue
    a, b = [ask(i, x, defs, {**big, "L": 10**7}, "a4-live") for i in (S, L)]
    if a is None or b is None or a[0] or b[0]: count["a4-live exits %s %s" % (a and a[0], b and b[0])] += 1; assert a and b and (a[0], b[0]) == (4, 4), json.dumps(defs); continue
    (e1, c1, n1, p1), (e2, c2, n2, p2) = view(a[1]), view(b[1])
    assert (e1, p1) == (e2, p2) and n2 <= n1 and all(v2[0] <= v1[0] and v2[1:] == v1[1:] for v1, v2 in zip(c1, c2)), json.dumps(defs)
    count["last read lower"] += n2 < n1; count["endings: " + (list(p1)[2] if len(p1) > 2 else "?")] += 1
    for i, n, e in ((S, n1, e1), (L, n2, e2)):
        assert view(ask(i, x, defs, {**big, "L": n}, "a4-live")[1])[0] == e; low = view(ask(i, x, defs, {**big, "L": n - 1}, "a4-live")[1])
        assert low[3]["stop"] == {"axis": "live"}, json.dumps(defs)
    for e in (json.loads(l) for l in a[1].splitlines()):
        if e["kind"] == "private-event" and "commit" in e["terminal"] and e["event"] in OPS: count["committed %s%s" % (e["event"], "" if e["event_debit"][1] else ", nothing formed")] += 1
    count["compared"] += 1
for k, v in sorted(count.items()): print("%7d  %s" % (v, k))

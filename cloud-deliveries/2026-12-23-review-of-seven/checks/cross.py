"""cross.py EVALUATOR COUNT SEED new|old [OTHER_EVALUATOR] : random programs, grants and stops.
new: profile a4-pair with the seven operations; every event's name, price and formed value, and the ending, against the small model here
(written from E3-b, E3-c and the table of dot/0430; R+1 for and, or, xor). old: a3a-pair and a3b-pair without the seven operations, but
with the seven words as names of definitions, choices, sites, parameters and pool labels; here also the bytes of OTHER_EVALUATOR."""
import collections, json, random, resource, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.setrecursionlimit(100000)
SEVEN = ["mul", "divmod", "shl", "shr", "and", "or", "xor"]
bits = lambda n: max(1, n.bit_length()); NONE = ("c", "option", 2, 0, ("t",))
h = lambda v: bits(v) if isinstance(v, int) else 1
class Stop(Exception): pass
class Fail(Exception): pass
def row(op, x, y, W):
    """(w, c, value, how many names)"""
    if not (isinstance(x, int) and isinstance(y, int)): return h(x) + h(y) + 1, 0, NONE, 0
    a, b, m = bits(x), bits(y), max(bits(x), bits(y)); p = bits(2 * (a + b + 2)); al = a + b
    if op == "add": return al + m + 1 + 4 * p + 2 * (m + 1), bits(x + y), x + y, 1
    if op == "sub": v = max(x - y, 0); return al + a + 4 * p + 2 * (m + 1), bits(v), v, 1
    if op == "compare": return al + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2, ("c", "order", 3, 0 if x < y else 1 if x == y else 2, ("t",)), 1
    if op == "mul": return al + al + 8 * p + 2 * (a * b + al), bits(x * y), x * y, 1
    if op == "divmod":
        if y == 0: return al + 4, 3, ("t", 0, x), 1
        q, r = divmod(x, y); R = a + 4
        if a < b: return al + R + 8 * p + 2 * R, a + 4, ("t", q, r), 3
        B, K = b + 1, a - b + 1; return al + R + B + 8 * p + 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3, 3 + bits(q) + bits(r), ("t", q, r), 3
    if op == "shl":
        if b >= bits(W) + 2: return None, None, None, 0
        R = a + 2 ** b - 1; return al + R + 4 * bits(2 * (R + 2)) + b + 1 + R, (a + y if x else 1), x << y, 1
    if op == "shr":
        t = 4 * bits(2 * (a + 2))
        if b > bits(a): return al + 1 + t + 1, 1, 0, 1
        R = max(1, a - (0 if b == 1 else 2 ** (b - 1))); return al + R + t + b + R, bits(x >> y), x >> y, 1
    R = min(a, b) if op == "and" else m; v = x & y if op == "and" else x | y if op == "or" else x ^ y
    return al + R + 4 * p + R + 1, bits(v), v, 1
def model(d):
    W, C = d["grant"]["W"], d["grant"]["C"]; D = d["program"]["definitions"]; ev = []; formed = [0]; bal = [W, C]; vis = collections.Counter(); sch = d["context"]["schedule"]; prof = d["context"]["descriptors"]["profile"]
    def pool(l):
        e = d["pool"][l]
        return e if isinstance(e, int) else ("t", *map(pool, e[1])) if e[0] == "tuple" else ("c", e[1], e[2], e[3], pool(e[4]))
    def pay(where, name, w, c, k, paired):
        vis[where] += 1; at = sch["after"] if isinstance(sch, dict) and tuple(sch["selection"]) == (*where, vis[where]) else None
        if at == "before-quote": ev.append((name, None, 0)); raise Stop("cause")
        if w is None or w > bal[0]: ev.append((name, None, 0)); raise Stop("work")
        if c > bal[1]: ev.append((name, None, 0)); raise Stop("construction")
        if at == "hold": ev.append((name, None, 0)); raise Stop("cause")
        bal[0] -= w; bal[1] -= c; formed[0] += k; ev.append((name, [w, c], formed[0] if k else 0))
        if at == "commit": raise Stop("cause")
    def run(dn, env, s):
        while True:
            site = D[dn]["sites"][s]; t = site[0]; at = (dn, s)
            if t == "literal": pay(at, t, 1, 0, 0, 0); return pool(site[1])
            if t == "local": pay(at, t, 1, 0, 0, 0); return env[site[1]]
            if t == "prim":
                x = run(dn, env, site[2][0]); y = run(dn, env, site[2][1]); w, c, v, k = row(site[1], x, y, bal[0]); pay(at, site[1], w, c, k, 0); return v
            if t == "tuple": v = [run(dn, env, u) for u in site[1]]; pay(at, t, sum(map(h, v)) + len(v) + 1, len(v) + 1, 1, 1); return ("t", *v)
            if t == "case": v = run(dn, env, site[3]); pay(at, t, h(v) + 2, 2, 1, 1); n = next(c for c in d["declarations"] + [["option", 2], ["order", 3], ["truth", 2]] if c[0] == site[1])[1]; return ("c", site[1], n, site[2], v)
            if t == "length":
                v = run(dn, env, site[1])
                if isinstance(v, tuple) and v[0] == "t": j = len(v) - 1; pay(at, t, 1 + bits(j), bits(j), 1, 1); return j
                pay(at, t, h(v) + 1, 0, 0, 0); return NONE
            if t == "get":
                v = run(dn, env, site[1]); i = run(dn, env, site[2]); good = isinstance(v, tuple) and v[0] == "t" and isinstance(i, int)
                if good and i < len(v) - 1: pay(at, t, 2 + bits(i), 0, 0, 0); return v[1 + i]
                pay(at, t, h(v) + h(i) + 1, 0, 0, 0); return NONE
            if t == "let": env = {**env, dn + "." + s: run(dn, env, site[1])}; s = site[2]; continue
            if t == "case_of":
                v = run(dn, env, site[1])
                if not (isinstance(v, tuple) and v[0] == "c" and v[1] == site[2]): return NONE
                hit = next(((n, b) for n, (k, b) in enumerate(site[3]) if k == v[3]), None)
                if hit: env = {**env, "%s.%s.b%d" % (dn, s, hit[0]): v[4]}; s = hit[1]
                else: s = site[4]
                continue
            assert t == "call"; v = [run(dn, env, u) for u in site[2]]; pay(at, t, 1, 0, 0, 0); dn = site[1]; g = D[dn]
            if "root" in g: env = {dn + "." + q: x for q, x in zip(g["parameters"], v)}; s = g["root"]; continue
            for n, r in enumerate(g["rules"]):
                pat, sub = r["patterns"][0], {}
                def match(p, x):
                    if p[0] == "var": sub["%s.r%d.%s" % (dn, n, p[1])] = x; return True
                    return isinstance(x, tuple) and x[0] == "c" and x[1] == p[1] and x[3] == p[2] and (match(p[3][0], x[4]) if p[3] else x[4] == ("t",))
                if match(pat, v[0]): env = sub; s = r["body"]; break
            else: raise Fail(v)
    e = d["program"]["entry"]
    try: pay((e, "entry"), "entry", 1, 0, 0, 0); r = run(e, {e + "." + D[e]["parameters"][0]: pool(d["admissions"]["h"])}, D[e]["root"]); end = ("result", r)
    except Stop as s: end = ("stop", s.args[0])
    except Fail as s: end = ("failure", s.args[0])
    return ev, end, [W - bal[0], C - bal[1]]
def text(v): return str(v) if isinstance(v, int) else "⟨" + ",".join(map(text, v[1:])) + "⟩" if v[0] == "t" else "%s.%d(%s)" % (v[1], v[3], text(v[4]))
def size(v, memo):
    """length of the text of v, shared parts counted each time, without writing it"""
    if isinstance(v, int): return 1
    if id(v) not in memo: memo[id(v)] = 1 + sum(size(x, memo) for x in (v[1:] if v[0] == "t" else v[4:]))
    return memo[id(v)]
def shown(v): return v if isinstance(v, int) else text(v)
def make(rnd, n, old):
    prof = rnd.choice(["a3b-pair", "a3b-pair", "a3a-pair"]) if old else "a4-pair"; plain = prof == "a3a-pair"
    words = SEVEN + ["k%d" % i for i in range(200)] if old else ["s%d" % i for i in range(300)]
    en, fn, gn = (rnd.sample(SEVEN, 3) if old else ["d", "f", "g"]); ch = rnd.choice(SEVEN) if old else "u"; par = {q: rnd.choice(SEVEN) if old else "p" for q in (en, fn, gn)}
    big = lambda: rnd.choice([0, 0, 1, 1, 2, 3, 4, 5, 7, 8, 15, 16, rnd.randrange(40), rnd.randrange(300), rnd.randrange(2 ** 20), 2 ** rnd.randrange(24)])
    labels = [("v%d" % i) for i in range(6)]; labels = (SEVEN[:6] if old and rnd.random() < .5 else labels); vals = []
    while len(vals) < 4:
        v = big()
        if v not in vals: vals.append(v)
    pool = dict(zip(labels, vals)); pool[labels[4]] = ["tuple", [labels[0], labels[1]]]; pool[labels[5]] = ["case", ch, 3, rnd.randrange(3), labels[rnd.choice([0, 4])]]
    ops = ["add", "sub", "compare"] if old else SEVEN * 3 + ["add", "sub", "compare"]
    def body(dn, scope, depth, tail, fns):
        sites = {}; names = iter(rnd.sample(words, len(words))) if not old else iter([w for w in rnd.sample(SEVEN, 7) if w != par.get(dn)] + words[7:])
        def put(f):
            s = next(names); f(s); return s
        def ex(scope, k, operand, tail, num=False):
            def go(s):
                c = rnd.random()
                if k <= 0 or c < .1:
                    if num or rnd.random() < .5: sites[s] = ["literal", rnd.choice(labels[:4] * 4 + labels[4:]) if not num else rnd.choice(labels[:4])]
                    else: sites[s] = ["local", rnd.choice(scope)]
                elif c < .55:
                    if rnd.random() < .1: u = ex(scope, k - 1, True, False); sites[s] = ["prim", rnd.choice(ops), [u, u]]
                    else: sites[s] = ["prim", rnd.choice(ops), [ex(scope, k - 1, True, False), ex(scope, k - 1 if rnd.random() < .5 else 0, True, False, rnd.random() < .7)]]
                elif c < .62: sites[s] = ["tuple", [ex(scope, k - 1, False, False) for _ in range(rnd.randrange(4))]]
                elif c < .67: sites[s] = ["case", ch, rnd.randrange(3), ex(scope, k - 1, False, False)]
                elif c < .77: sites[s] = ["get", ex(scope, k - 1, True, False), ex(scope, rnd.randrange(2), True, False, True)]
                elif c < .80: sites[s] = ["length", ex(scope, k - 1, True, False)]
                elif c < .90: i = ex(scope, k - 1, False, False); sites[s] = ["let", i, ex(scope + ["%s.%s" % (dn, s)], k - 1, operand, tail)]
                elif c < .95 and not operand and not plain:
                    sub = ex(scope, k - 1, False, False); C, N = rnd.choice([(ch, 3), ("order", 3)]); m = rnd.sample(range(N), rnd.randrange(1, N + 1))
                    sites[s] = ["case_of", sub, C, [[a, ex(scope + ["%s.%s.b%d" % (dn, s, j)], k - 1, False, tail)] for j, a in enumerate(m)], ex(scope, k - 1, False, tail)]
                elif fns: sites[s] = ["call", rnd.choice(fns + ([dn] if tail and dn != en and rnd.random() < .5 else [])), [ex(scope, k - 1, False, False)]]
                else: sites[s] = ["literal", rnd.choice(labels)]
            return put(go)
        return sites, ex, scope, depth, tail
    def plainone(dn, fns, depth): s, ex, sc, k, t = body(dn, [dn + "." + par[dn]], depth, True, fns); r = ex(sc, k, False, True); return dict(parameters=[par[dn]], root=r, sites=s)
    defs = {gn: plainone(gn, [], 2)}
    if not plain and rnd.random() < .7:
        s, ex, *_ = body(fn, [], 2, True, [gn]); x = rnd.choice(SEVEN) if old else "z"
        rules = [dict(patterns=[["con", ch, rnd.randrange(3), rnd.choice([[["var", x]], []])]]), dict(patterns=[["con", "order", rnd.randrange(3), []]])] + ([dict(patterns=[["var", x]])] if rnd.random() < .6 else [])
        for i, r in enumerate(rules):
            sc = ["%s.r%d.%s" % (fn, i, x)] if "var" in json.dumps(r) else None
            r["body"] = ex(sc, 2, False, True) if sc else ex([None], 0, False, True, True)
        defs[fn] = dict(parameters=[par[fn]], rules=rules, sites=s)
    else: defs[fn] = plainone(fn, [gn], 2)
    defs[en] = plainone(en, [fn, gn], 4)
    sch = "no-external-interruption"
    sel = [en, defs[en]["root"], 1]
    d = dict(batch="X", start="n%d" % n, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=prof), export="b", program="P", schedule=sch, scope="serial-root"), pool=pool,
      admissions={"h": rnd.choice(labels)}, offered=["h"], grant=dict(W=6000, C=600), declarations=[[ch, 3]], program=dict(entry=en, definitions=defs), selection=sel, builtin_pool=[])
    ev, end, used = model(d); g = rnd.random()
    if end[0] != "stop" and size(end[1] if end[0] == "result" else ("t", *end[1]), {}) > 20000: raise IndexError   # its text would be too long
    if g < .25: d["grant"] = dict(W=max(0, rnd.randrange(used[0] + 1)), C=600)
    elif g < .4: d["grant"] = dict(W=6000, C=rnd.randrange(used[1] + 1))
    elif g < .5: d["grant"] = dict(W=used[0], C=used[1])
    elif g < .7:
        priced = [(q, s) for q, D_ in defs.items() for s, t in D_["sites"].items() if t[0] not in ("let", "case_of")]
        d["context"]["schedule"] = dict(selection=[*rnd.choice(priced), rnd.choice([1, 1, 1, 2])], after=rnd.choice(["before-quote", "hold", "commit"]), cause="k")
    return d
def ask(ev, d, obs):
    b = json.dumps(d, ensure_ascii=False).encode(); 
    try: p = subprocess.run([ev, d["batch"] + "/" + d["start"], obs, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=10, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (10 ** 9, 10 ** 9)))
    except subprocess.TimeoutExpired: return 99, b"", b"no end within 10 s"
    return p.returncode, p.stdout, p.stderr
def one(a):
    n, seed, old, ev, other = a; rnd = random.Random("%s/%d" % (seed, n))
    try: d = make(rnd, n, old)
    except IndexError: return "not made", None
    obs = rnd.choice(["ordinary", "linked-exact"]); r = ask(ev, d, obs)
    if other and ask(other, d, obs) != r: return "BYTES DIFFER", d
    if r[0]: return "exit %d %s" % (r[0], " ".join(w for w in r[2].decode().split(" at ")[0].split() if "/" not in w)[:70]), d if r[0] not in (2,) else None
    L = [json.loads(l) for l in r[1].splitlines()]
    if L[0]["kind"] == "pre-entry": return "pre-entry " + L[0]["report"]["cause"], None
    ev_, end, used = model(d); got = []; k = 0
    for l in L:
        if l["kind"] != "private-event": continue
        st = next((f for f in l["fragments"] if f["phase"] == "Stage"), {}); ref = st.get("reference"); k_ = ref[1] if isinstance(ref, list) and ref[0] == "formed" and l["event"] not in ("local", "literal", "get", "call", "entry") else 0
        if l["event"] == "divmod" and "natural_stages" in st and [s["reference"][1] for s in st["natural_stages"]] != [k_ - 2, k_ - 1]: return "DIFFERENT names of a division", d
        got.append((l["event"], l["attempted_debit"], k_))
    pr = L[-1]["projection"]; want = {"result": lambda v: pr.get("result", "?") == shown(v), "stop": lambda v: pr.get("stop") == ({"cause": "k"} if v == "cause" else {"axis": v}), "failure": lambda v: pr.get("failure", {}).get("payload", {}).get("arguments") == list(map(shown, v))}[end[0]](end[1])
    if got != ev_ or not want: return "DIFFERENT", (d, [t for t in zip(got, ev_) if t[0] != t[1]][:2], len(got), len(ev_), pr, str(end)[:200])
    return "equal, " + end[0] + (" " + end[1] if end[0] == "stop" else ""), collections.Counter(e[0] for e in ev_ if e[1])
if __name__ == "__main__":
    ev, count, seed, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; other = sys.argv[5] if len(sys.argv) > 5 else None
    t = collections.Counter(); e = collections.Counter(); shown_ = 0
    from multiprocessing import Pool
    with Pool(4) as p:
        for how, x in p.imap_unordered(one, [(n, seed, kind == "old", ev, other) for n in range(count)], 50):
            t[how] += 1
            if isinstance(x, collections.Counter): e.update(x)
            elif x is not None and shown_ < 3: shown_ += 1; print(how, json.dumps(x, ensure_ascii=False)[:2500])
    for k, v in t.most_common(): print("%7d  %s" % (v, k))
    print("paid events that the model followed", dict(e.most_common())); sys.exit(any(k[0].isupper() for k in t))

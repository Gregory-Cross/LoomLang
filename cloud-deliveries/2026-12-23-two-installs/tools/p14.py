"""p14.py SHELF EVALUATOR N: N drawn inputs for program 14 against a plain Python table, and the price against an own count from the prices of the sheet.
own(): a small evaluator of the forms that the program uses, written from docs/start/SHEET.md. PLANT=x plants a fault in the program."""
import sys, os, json, random, subprocess, runpy, concurrent.futures as cf, collections, copy
shelf, exe, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); sys.setrecursionlimit(100000)
R = runpy.run_path(shelf + "/run.py"); T = json.loads(open(shelf + "/14-changing-table/program.json").read())
plant = os.environ.get("PLANT")
def swap(s, a, b): D = T["program"]["definitions"]; assert D[s]["sites"][a] != b; D[s]["sites"][a] = b
if plant == "1": swap("change", "keep2_3_at", ["literal", "two"])          # takes over the wrong branch
if plant == "2": swap("read", "branch3_at", ["literal", "zero"])
if plant == "3": swap("writes", "again", ["call", "writes", ["tree1", "rest"]]); [T["program"]["definitions"]["writes"]["sites"].pop(k) for k in ("next", "way", "way_of", "way_at", "number", "number_of", "number_at")]
if plant == "4": swap("reads", "more", ["prim", "sub", ["sum1", "found"]])
bits = lambda n: max(1, n.bit_length()); isn = lambda v: type(v) is int; h = lambda v: bits(v) if isn(v) else 1
NONE = ("case", "option", 0, ())
class Fails(Exception): pass
def own(doc):
    pool = doc["pool"]; P = {}
    def val(k):
        if k not in P:
            v = pool[k]; P[k] = v if isn(v) else tuple(val(x) for x in v[1]) if v[0] == "tuple" else ("case", v[1], v[3], val(v[4]))
        return P[k]
    D = doc["program"]["definitions"]; paid = [1, 0]
    def pay(w, c): paid[0] += w; paid[1] += c
    def fit(p, v, env, pre):
        if p[0] == "var": env[pre + p[1]] = v; return True
        if type(v) is not tuple or len(v) != 4 or v[0] != "case" or v[1] != p[1] or v[2] != p[2]: return False
        return v[3] == () if not p[3] else fit(p[3][0], v[3], env, pre)
    def call(name, args):
        while True:                      # a self call in last place is a round, not a deeper level
            d = D[name]
            if "root" in d: env = {name + "." + p: a for p, a in zip(d["parameters"], args)}; root = d["root"]
            else:
                for j, r in enumerate(d["rules"]):
                    env = {}
                    if all(fit(p, a, env, "%s.r%d." % (name, j)) for p, a in zip(r["patterns"], args)): root = r["body"]; break
                else: raise Fails(name)
            k, *r = d["sites"][root]
            if k == "case_of":
                _, s = ev(d["sites"], r[0], env), 0; assert _[1] == r[1]; root = dict((a, b) for a, b in r[2]).get(_[2], r[3]); k, *r = d["sites"][root]
            if k != "call": return ev(d["sites"], root, env)
            args = [ev(d["sites"], a, env) for a in r[1]]; pay(1, 0); name = r[0]
    def ev(S, s, env):
        k, *r = S[s]
        if k == "local": pay(1, 0); return env[r[0]]
        if k == "literal": pay(1, 0); return val(r[0])
        if k == "call": a = [ev(S, x, env) for x in r[1]]; pay(1, 0); return call(r[0], a)
        if k == "tuple": v = tuple(ev(S, x, env) for x in r[0]); pay(sum(map(h, v)) + len(v) + 1, len(v) + 1); return v
        if k == "case": v = ev(S, r[2], env); pay(h(v) + 2, 2); return ("case", r[0], r[1], v)
        if k == "get":
            t, i = ev(S, r[0], env), ev(S, r[1], env)
            if not (type(t) is tuple and not (len(t) == 4 and t[0] == "case") and isn(i) and i < len(t)): pay(h(t) + h(i) + 1, 0); return NONE
            pay(2 + bits(i), 0); return t[i]
        assert k == "prim"; x, y = (ev(S, q, env) for q in r[1])
        if not (isn(x) and isn(y)): pay(h(x) + h(y) + 1, 0); return NONE
        a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
        if r[0] == "add": pay(a + b + 3 * (m + 1) + 4 * p, bits(x + y)); return x + y
        if r[0] == "sub": pay(2 * a + b + 2 * (m + 1) + 4 * p, bits(max(0, x - y))); return max(0, x - y)
        pay(a + b + 4 + 4 * p + (2 * m if a == b else 0), 2); return ("case", "order", (x > y) - (x < y) + 1, ())
    v = call("main", [val(doc["admissions"]["input"])]); return v, paid
def draw(j):
    r = random.Random("two-installs/%d" % j); n = r.choice([1, 1, 2, 3, 4, 5, 15, 16, 17, 63, 64, 65, 255, 256, 257, 1000, 4 ** 6, 4 ** 6 + 1, 10 ** 9, r.randrange(1, 90), 2 ** 80])
    hot = [r.randrange(n) for _ in range(4)] + [0, n - 1]; pos = lambda: r.choice(hot) if r.random() < .6 else r.randrange(n)
    num = lambda: r.choice([0, 1, r.randrange(200), r.getrandbits(64), 2 ** r.randrange(1, 200) - 1])
    return [n, [[pos(), num()] for _ in range(r.randrange(0, 14))], [pos() for _ in range(r.randrange(0, 12))]]
def table(x):
    n, ch, rd = x; t = {}
    for p, v in ch: t[p] = v
    return sum(t.get(q, 0) for q in rd)
def one(j):
    x = draw(j); d, b, _ = R["make_start"](copy.deepcopy(T), "table", dict(data=x, grant=dict(W=10 ** 7, C=10 ** 7)))
    p = subprocess.run([exe, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    rows = p.stdout.splitlines()
    last = json.loads(rows[-1])["projection"] if rows else {}; paid = next((json.loads(l)["committed_pair"] for l in reversed(rows) if b'"committed_pair"' in l), None)
    try: mine = own(d)
    except Fails as f: mine = ("no rule", str(f)), None
    return j, last.get("result", "other: %s" % list(last)) == table(x), mine == (last.get("result"), paid), x[0], len(x[1]), len(x[2])
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(3) as ex: got = list(ex.map(one, range(N)))
    print(N, "inputs, right answer", sum(g[1] for g in got), ", own price and answer the same", sum(g[2] for g in got), ", sizes", sorted({g[3] for g in got})[:8], "... without changes", sum(g[4] == 0 for g in got), "without reads", sum(g[5] == 0 for g in got))
    print("first bad:", [g for g in got if not (g[1] and g[2])][:3])

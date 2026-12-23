"""caps.py WORKDIR: nasty documents and proofs through the delivered command line (safe_cli.py), each in its own process under ulimit -v 1.2 GB and 60 s. Wall time, peak memory, answer."""
from common import *
from wrong_bounds import helper, loop
import subprocess, time, resource
W = sys.argv[1]; os.makedirs(W, exist_ok=True)
def cli(cmd, doc, cert):
    t = time.time(); p = subprocess.Popen(["bash", "-c", "ulimit -v 1200000; exec %s %s/safe_cli.py %s %s %s" % (sys.executable, FINAL, cmd, doc, cert)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try: out = p.communicate(timeout=60)[0]
    except subprocess.TimeoutExpired: p.kill(); p.communicate(); out = "TIME OUT 60 s"
    return time.time() - t, out.strip()
def run(name, raw, cert=None):
    d = W + "/doc"; open(d, "wb").write(raw); res = []
    for w in "ab":
        c = W + "/cert"
        if os.path.exists(c): os.remove(c)
        if cert is None: t, o = cli("make-" + w, d, c); res.append("make-%s %.2f s %s" % (w, t, o[:60] if o[:4] != "COND" else "CONDITIONAL"))
        else: open(c, "wb").write(cert); t, o = cli("check-" + w, d, c); res.append("check-%s %.2f s %s" % (w, t, (o.splitlines() or [""])[-1][:60]))
    print("%-46s %7d B | %s" % (name, len(raw), " | ".join(res)), flush=True)
def small(f, inp=1, ch=None):
    p = Prog(ch); p.d("main", ["i"]); p.defs["main"]["root"] = f(p); return enc(p.doc(inp))
L = lambda p, d="main", b="main.i": p.loc(d, b)
def pairs(n):
    def f(p):
        ks = []; prev = "main.i"
        for _ in range(n): k = p.new(); ks.append((k, p.at("main", ["tuple", [L(p, b=prev), L(p, b=prev)]]))); prev = "main." + k
        r = p.lit("main", 0)
        for k, x in reversed(ks): r = p.at("main", ["let", x, r], k)
        return r
    return f
for n in (6, 11, 60): run("%d lets of pairs (2^n places)" % n, small(pairs(n)))
def pool(n):
    p = Prog(); p.d("main", ["i"]); p.defs["main"]["root"] = L(p); d = p.doc(1); prev = d["admissions"]["h"]
    for i in range(n): d["pool"]["z%d" % i] = ["tuple", [prev, prev]]; prev = "z%d" % i
    d["admissions"]["h"] = prev; return enc(d)
run("pool of 60 doubled tuples as input", pool(60)); run("pool of 3000 doubled tuples", pool(3000))
def ack(p):
    """A(m,n) with chains for numbers"""
    p.d("f", ["m", "n"]); a = lambda b: p.loc("f", "f." + b); q = lambda x: p.at("f", ["case", "q", 1, x]); one = p.lit("f", ("c", "q", 3, 1, ("c", "q", 3, 0, ("t", ()))))
    p.defs["f"]["rules"] = [{"patterns": [["con", "q", 0, []], ["var", "n"]], "body": q(a("r0.n"))}, {"patterns": [["con", "q", 1, [["var", "m"]]], ["con", "q", 0, []]], "body": p.at("f", ["call", "f", [a("r1.m"), one]])},
        {"patterns": [["con", "q", 1, [["var", "m"]]], ["con", "q", 1, [["var", "n"]]]], "body": p.at("f", ["call", "f", [a("r2.m"), p.at("f", ["call", "f", [q(a("r2.m")), a("r2.n")]])]])}]
    c = lambda k: __import__("functools").reduce(lambda v, _: ("c", "q", 3, 1, v), range(k), ("c", "q", 3, 0, ("t", ())))
    return p.at("main", ["call", "f", [p.lit("main", c(4)), p.lit("main", c(4))]])
run("Ackermann(4,4) on chains", small(ack))
def widths(k):
    """k compares of two naturals whose widths range over 1..1000"""
    def f(p):
        big = ("natural", 1000); x = p.at("main", ["prim", "sub", [L(p), L(p)]]); s = p.new(); r = p.lit("main", 0)
        for _ in range(k): t = p.new(); c = p.at("main", ["prim", "compare", [L(p, b="main." + s), L(p, b="main." + s)]]); r = p.at("main", ["let", c, r], t)
        return p.at("main", ["let", x, r], s)
    return f
for k in (1, 40): run("%d compares, widths 1..380 each" % k, small(widths(k), (1 << 380) - 1))
run("1 compare, widths 1..1000 each", small(widths(1), (1 << 1000) - 1))
def fan(rows, arms, same):
    """get at an unknown place of a tuple of 100 different cases, then an analysis with many branches, repeated"""
    def f(p):
        t = ("t", tuple(("c", "m", arms, j * (arms // 100), 1) for j in range(100))); x = p.at("main", ["get", p.lit("main", t), L(p)]); s = p.new(); r = p.lit("main", 0)
        for _ in range(rows):
            c = p.at("main", ["case_of", L(p, b="main." + s), "m", [[j, p.lit("main", 1)] for j in range(arms - 1, -1, -1)], None]); r = p.at("main", ["let", c, r])
        return p.at("main", ["let", x, r], s)
    return f
run("100 cases, 3 analyses of 700 branches", small(fan(3, 700, 0), 100, {"m": 700})); run("100 cases, 30 analyses of 100 branches", small(fan(30, 100, 0), 100, {"m": 100}))
def env(n, k):
    def f(p):
        p.d("f", ["a%d" % i for i in range(n)]); r = p.lit("f", 0)
        for _ in range(k): r = p.at("f", ["let", p.lit("f", 1), r])
        p.defs["f"]["root"] = r; x = p.at("main", ["call", "f", [L(p) for _ in range(n)]]); return x
    return f
run("call with 300 arguments, 60 lets", small(env(300, 60))); run("call with 5000 arguments", small(env(5000, 1)))
def many(p):
    """tree of calls f_k(x) = f_{k-1}(x)+f_{k-1}(x+..): 2^18 calls, few rows"""
    p.d("f0", ["n"]); p.defs["f0"]["root"] = p.loc("f0", "f0.n")
    for k in range(1, 19): d = "f%d" % k; p.d(d, ["n"]); p.defs[d]["root"] = p.at(d, ["prim", "sub", [p.at(d, ["call", "f%d" % (k - 1), [p.loc(d, d + ".n")]]) for _ in range(2)]])
    return p.at("main", ["call", "f18", [L(p)]])
run("2^18 calls in 20 rows", small(many))
run("document of 200,000 brackets", b"[" * 200000 + b"\n"); run("document of 1.5 MB", b" " * 1500000 + enc(helper(1))); run("a plain document of 30 kB text", small(lambda p: p.at("main", ["tuple", [p.lit("main", 5) for _ in range(500)]])))
run("same, 1500 places", small(lambda p: p.at("main", ["tuple", [p.lit("main", 5) for _ in range(1500)]])))
h = enc(helper(1)); c = proof(h, "a")[0]
x = json.loads(json.dumps(c)); x["table"] = [dict(x["table"][0], args=[[["n", i, 1 << 200 + j] for j in range(40)]]) for i in range(200)]; run("proof with 200 big useless rows", h, json.dumps(x).encode())
x = json.loads(json.dumps(c)); v = [["n", 1, 1]]
for _ in range(37): v = [["t", [v]]]
x["table"][0]["args"] = [v]; run("proof with a deep domain", h, json.dumps(x).encode())
run("proof of 5,000,000 brackets", h, b"[" * 5000000); run("proof: a number of 900,000 digits", h, b'{"a":' + b"9" * 900000 + b"}"); run("proof: empty file", h, b""); run("proof: a list", h, b"[1,2]"); run("proof: null", h, b"null")
run("document: null, good proof", b"null", json.dumps(c).encode())
print("largest memory of a child: %d MB" % (resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024))

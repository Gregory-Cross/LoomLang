"""hard.py OLD NEW...: chosen hard inputs, whole outputs compared (hash, exit, words). Then every single cut of twelve starts."""
import sys, json, subprocess, hashlib, random, time, threading, concurrent.futures as cf
sys.path.insert(0, __file__.rsplit("/", 1)[0]); IM = sys.argv[1:]; sys.argv = ["x", "0", "0", IM[0]]; import draw2
def doc(defs, pool, x="k0", W=10 ** 9, C=10 ** 9, decl=()): return dict(batch="d", start="t", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool={"k0": 0, "k1": 1, **pool}, admissions={"h": x}, offered=["h"], grant=dict(W=W, C=C), declarations=list(decl), program=dict(entry="main", definitions=defs), selection=["main", "entry", 1], builtin_pool=[])
fn = lambda root, sites, *p: dict(parameters=list(p) or ["p"], root=root, sites=sites); lit = lambda k="k1": ["literal", k]
def deep(n): p = {"t0": ["tuple", ["k0"]]}; p.update({"t%d" % i: ["tuple", ["t%d" % (i - 1)]] for i in range(1, n)}); return doc(dict(main=fn("r", dict(r=["tuple", ["a", "b"]], a=["local", "main.p"], b=["get", "c", "d"], c=["local", "main.p"], d=lit("k0")))), p, "t%d" % (n - 1))
def lets(n, name): s = {name(j): ["let", "i%d" % j, name(j + 1)] for j in range(n)}; s.update({"i%d" % j: lit() for j in range(n)}); s[name(n)] = ["local", "main." + name(0)]; return doc(dict(main=fn(name(0), s)), {})
def add(v, op="add"): return doc(dict(main=fn("r", dict(r=["prim", op, ["a", "b"]], a=lit("v"), b=["local", "main.p"]))), {"v": ["natural", v.bit_length(), bin(v)[:1:-1]]}, "k1")
def same(n): return doc({"main": fn("s", {"s": ["call", "d0", ["a"]], "a": lit()}), **{"d%d" % j: fn("s", {"s": ["call", "d%d" % (j + 1), ["a"]] if j < n - 1 else ["tuple", ["a"]], "a": ["local", "d%d.p" % j]}) for j in range(n)}}, {})
def empties(n): return doc(dict(main=fn("r", dict(r=["tuple", ["e%d" % j for j in range(n)]], **{"e%d" % j: ["tuple", []] for j in range(n)}))), {})
def chain(n):   # n activations wait, each with a formed tuple
    return doc(dict(main=fn("r", dict(r=["call", "w", ["a"]], a=lit("n"))), w=fn("l", {"l": ["case_of", "t", "order", [[1, "e"]], "o"], "t": ["prim", "compare", ["i", "z"]], "i": ["local", "w.p"], "z": lit("k0"), "e": ["tuple", []], "o": ["tuple", ["c"]], "c": ["call", "w", ["m"]], "m": ["prim", "sub", ["i2", "u"]], "i2": ["local", "w.p"], "u": lit()})), {"n": n}, W=10 ** 12, C=10 ** 12)
LONGN = "z" * 5000
CASES = {"deep-value-60": deep(60), "deep-value-3000": deep(3000), "deep-value-30000": deep(30000), "lets-3000": lets(3000, lambda j: "s%d" % j), "lets-sorted-names": lets(1500, lambda j: "s%06d" % j), "lets-turned-names": lets(1500, lambda j: "s%06d" % (9999 - j)),
    "lets-1200-names-alike-to-letter-5000": lets(300, lambda j: LONGN + str(j)), "300-definitions-with-the-same-two-names": same(300), "empties-1": empties(1), "empties-3000": empties(3000), "waiting-300": chain(300),
    "add-2^100000": add(2 ** 100000 - 1), "sub-2^100000": add(2 ** 100000, "sub"), "compare-2^99999": add(2 ** 99999, "compare"), "add-2^200000": add(2 ** 200000 - 1),
    **{"edge-%d%+d" % (e, d): add(2 ** e + d) for e in (30, 60, 62, 63, 64) for d in (-1, 0, 1)}, "grant-huge": doc(dict(main=fn("r", dict(r=["tuple", []]))), {}, W=10 ** 400, C=2 ** 62), "grant-0": doc(dict(main=fn("r", dict(r=["tuple", []]))), {}, W=0, C=0)}
def run(im, raw, o):
    t = time.time(); p = subprocess.Popen([im, "d/t", o, "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE); threading.Thread(target=lambda: (feed(p, raw)), daemon=True).start(); h = hashlib.sha256(); n = 0; k = threading.Timer(55, p.kill); k.start()
    e = []; q = threading.Thread(target=lambda: e.append(p.stderr.read())); q.start()
    while b := p.stdout.read(1 << 18): h.update(b); n += len(b)
    q.join(); c = p.wait(); k.cancel(); return ("ENDED BY US" if c == -9 else c, n, h.hexdigest(), e[0][-200:]), time.time() - t
def feed(p, raw):
    try: p.stdin.write(raw); p.stdin.close()
    except OSError: pass
def job(x):
    n, o = x; raw = json.dumps(CASES[n], ensure_ascii=False).encode(); r = [run(i, raw, o) for i in IM]; return n, o, r
bad = 0
import os
if os.environ.get("REST"): CASES = {k: v for k, v in CASES.items() if k.startswith(("add-2^2", "edge", "grant"))}
with cf.ThreadPoolExecutor(3) as ex:
    for n, o, r in ex.map(job, [(n, o) for n in CASES for o in ("ordinary", "linked-exact")]):
        a = r[0][0]; ok = all(x[0] == a for x in r) and a[0] != "ENDED BY US"; bad += not ok
        if o == "ordinary" or not ok: print("same" if ok else "DIFFERENT OR CUT SHORT", n, o, "exit", a[0], a[1], "bytes", ["%.1f s" % x[1] for x in r], a[3][:90] if ok else [x[0] for x in r])
    print("hard inputs", len(CASES), "x 2, not the same:", bad)
    cuts = steps = wrong = 0; j = 9000; t0 = time.time()
    while cuts < 12:
        j += 1; d = draw2.G(j).doc(); w = draw2.ask(IM[0], json.dumps(d).encode(), "ordinary")
        if w[0]: continue
        pays = [json.loads(l)["committed_pair"] for l in w[1].splitlines() if b'"committed_pair"' in l]
        if not 15 < len(pays) < 160: continue
        cuts += 1; docs = []
        for i, (a, b) in enumerate(pays):
            for g in ((a, b), (max(a - 1, 0), b), (a, max(b - 1, 0))): d["grant"] = dict(W=g[0], C=g[1]); docs.append((json.dumps(d).encode(), ("ordinary", "linked-exact")[i % 2]))
        for r in ex.map(lambda x: len({draw2.ask(i, *x) for i in IM}), docs): steps += 1; wrong += r != 1
    print("twelve starts cut at every step:", steps, "cuts, not the same:", wrong)

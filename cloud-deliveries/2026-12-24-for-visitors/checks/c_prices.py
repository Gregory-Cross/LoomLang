"""C: ten price sentences of the pages against inputs of my own. The price comes from the evaluator's record, the lines too."""
import sys, json, random, subprocess, pathlib, tempfile, concurrent.futures as cf
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H/"examples")); import run
EV = str(H.parents[1]/"loom-linux/evaluator"); rnd = random.Random(643)
def ev(doc):
    b = json.dumps(doc).encode()
    p = subprocess.Popen([EV, f"{doc['batch']}/{doc['start']}", "ordinary", "program-stdin", str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    import threading; threading.Thread(target=lambda: (p.stdin.write(b), p.stdin.close())).start()
    n = size = 0; paid = None; last = b""
    for l in p.stdout:
        n += 1; size += len(l); last = l
        if b'"committed_pair"' in l: keep = l
    p.wait()
    if p.returncode: raise SystemExit(p.stderr.read()[:300])
    r = json.loads(last)["projection"]
    if "result" not in r: raise SystemExit(r)
    return dict(W=json.loads(keep)["committed_pair"][0], C=json.loads(keep)["committed_pair"][1], lines=n, bytes=size, result=r["result"])
def shelf(folder, kind, data, profile="a4-pair"):
    t = json.loads((H/"examples"/folder).read_text()); return ev(run.make_start(t, kind, {"data": data, "grant": {"W": 10**9, "C": 10**9}}, profile)[0])
def script(py, data):
    with tempfile.TemporaryDirectory() as d:
        i, o = pathlib.Path(d)/"i.json", pathlib.Path(d)/"o.json"; i.write_text(json.dumps({"data": data, "grant": {"W": 1, "C": 1}})); subprocess.run([sys.executable, H/"examples"/py, i, o], check=True); return ev(json.loads(o.read_text()))
def loop(kind, xs):
    """Three ways to add a list, edition 3: carry the sum, let each addition wait, position and sum in one tuple."""
    s = {}; c = iter(range(999))
    def e(*x): k = f"s{next(c)}"; s[k] = list(x); return k
    L = lambda n: e("local", n); K = lambda n: e("literal", n)
    if kind == "tuple":
        g = lambda i: e("get", L("walk.p"), K(i)); i = lambda: g("zero")
        end = g("one"); step = e("call", "walk", [L("walk.list"), e("tuple", [e("prim", "add", [i(), K("one")]), e("prim", "add", [g("one"), e("get", L("walk.list"), i())])])])
        root = e("case_of", e("prim", "compare", [i(), e("length", L("walk.list"))]), "order", [[0, step]], end); ps = ["list", "p"]
    else:
        i = lambda: L("walk.i"); nxt = lambda: e("prim", "add", [i(), K("one")]); entry = lambda: e("get", L("walk.list"), i())
        if kind == "carry": end = L("walk.sum"); step = e("call", "walk", [L("walk.list"), nxt(), e("prim", "add", [L("walk.sum"), entry()])]); ps = ["list", "i", "sum"]
        else: end = K("zero"); step = e("prim", "add", [entry(), e("call", "walk", [L("walk.list"), nxt()])]); ps = ["list", "i"]
        root = e("case_of", e("prim", "compare", [i(), e("length", L("walk.list"))]), "order", [[0, step]], end)
    first = {"carry": ["z", "z2"], "wait": ["z"], "tuple": ["t"]}[kind]
    m = {"c": ["call", "walk", ["x1", *first]], "x1": ["local", "main.x"], "z": ["literal", "zero"], "z2": ["literal", "zero"], "t": ["tuple", ["z", "z2"]]}
    if kind == "wait": del m["z2"], m["t"]
    if kind == "carry": del m["t"]
    t = {"pool": {"zero": 0, "one": 1}, "declarations": [], "builtin_pool": [], "program": {"entry": "main", "definitions": {"main": {"parameters": ["x"], "root": "c", "sites": m}, "walk": {"parameters": ps, "root": root, "sites": s}}}}
    r = ev(run.make_start(t, "value", {"data": xs, "grant": {"W": 10**9, "C": 10**9}})[0]); assert r["result"] == sum(xs), (kind, r); return r
def ratios(a, b): return " ".join(f"{k} {a[k]/b[k] if b[k] else float('nan'):.2f}" for k in ("W", "C", "lines", "bytes"))
def compare():
    print("02 compare, x against 6:", {x: shelf("02-larger-number/program.json", "value", x, "a3b-pair")["W"] for x in (0, 1, 3, 4, 6, 7, 8, 15, 16, 255, 65536, 2**40, 2**100)})
def lists():
    for name, xs in (("small", lambda n: [rnd.randrange(12) for _ in range(n)]), ("40 digits", lambda n: [rnd.randrange(10**40) for _ in range(n)]), ("zeros", lambda n: [0]*n)):
        for n in (4, 40, 200):
            l = xs(n); a, b, t = (loop(k, l) for k in ("carry", "wait", "tuple")); print(f"list, {n} {name}: carry {a['W']} W, {a['W']/n:.0f} each | wait/carry {ratios(b, a)} | tuple/carry {ratios(t, a)}")
def pell():
    for d in (3, 5, 7, 13, 19, 61, 94):
        from math import isqrt
        a0 = isqrt(d); m, D, a = 0, 1, a0; per = []; h, h1, k, k1 = a0, 1, 1, 0; rows = []
        while not per or a != 2*a0:
            m = D*a - m; D = (d - m*m)//D; a = (a0 + m)//D; per.append([m, D, a])
        x = y = 0; y = 1
        while True:
            q = d*y*y + 1; r = isqrt(q)
            if r*r == q: x = r; break
            y += 1
            if y > 3*10**6: break
        if not x: x, y = {61: (1766319049, 226153980), 94: (2143295, 221064)}[d]
        for order in (per,):
            data = {"question": {"d": d, "claim": "plus", "x": x, "y": y}, "evidence": {"a0": a0, "period": order}}
            try: rs = [shelf(f"10-pell-least-solution/{p}", "pell", data, q) for p, q in (("program.json", "a3b-pair"), ("edition-3-faster/program.json", "a3b-pair"), ("edition-4/program.json", "a4-pair"))]
            except ValueError as e: print("pell", d, e); break
            print(f"10 pell d={d}: {rs[0]['result']} {[r['W'] for r in rs]} edition 4 / faster: {ratios(rs[2], rs[1])}")
def equations():
    for n, m in ((2, 2), (4, 4), (8, 8), (12, 12), (16, 16), (24, 24), (64, 4), (400, 3), (1000, 4), (4, 40)):
        x = [rnd.randrange(2) for _ in range(n)]; A = [[rnd.randrange(2) for _ in range(n)] for _ in range(m)]; b = [sum(p*q for p, q in zip(r, x)) % 2 for r in A]
        eq = ["".join(map(str, r)) + f"={c}" for r, c in zip(A, b)]; s = "".join(map(str, x))
        A2 = [r[:] for r in A[:-1]]; mark = [rnd.randrange(2) for _ in A2]; last = [sum(r[i] for r, k in zip(A2, mark) if k) % 2 for i in range(n)]; rhs = (sum(c for c, k in zip(b, mark) if k) + 1) % 2
        eq2 = eq[:-1] + ["".join(map(str, last)) + f"={rhs}"]; cert = "".join(map(str, mark)) + "1"
        for claim, es, dg in (("solution", eq, s), ("no solution", eq2, cert)):
            data = {"question": {"unknowns": n, "equations": es, "claim": claim}, "evidence": {"digits": dg}}
            p, q = shelf("17-binary-equations/program.json", "bits", data), script("17-binary-equations/one-by-one.py", data); print(f"17 {m} eq, {n} unknowns, {claim}: this/one by one {ratios(p, q)} {p['result']} {q['result']}")
def networks():
    def bubble(n): return [[i, i+1] for k in range(n) for i in range(n-1-k)]
    def odd(n): return [[i, i+1] for k in range(n) for i in range(k % 2, n-1, 2)]
    for name, net, n in [(f"bubble {n}", bubble(n), n) for n in (3, 4, 5, 6, 7, 8)] + [("odd-even 5", odd(5), 5), ("odd-even 7", odd(7), 7)] + [("bubble 7 less the first", bubble(7)[1:], 7), ("bubble 7 less the last", bubble(7)[:-1], 7), ("empty 7", [], 7), ("bubble 5 twice", bubble(5)*2, 5)]:
        p, q = shelf("18-sorting-network/program.json", "value", [n, net]), script("18-sorting-network/case-by-case.py", [n, net]); print(f"18 {name}: this/case by case {ratios(p, q)} {p['result']} {q['result']}")
def primes():
    row = []
    for n in list(range(0, 61)) + [100, 200, 500, 1000]:
        p, q = shelf("19-primes-below/program.json", "value", n), shelf("19-primes-below/edition-3/program.json", "value", n, "a3b-pair"); assert p["result"] == q["result"]; row.append((n, p["W"]/q["W"], p["lines"] < q["lines"], p["bytes"] < q["bytes"]))
    print("19 W ratio at most 1 for N =", [n for n, w, _, _ in row if w <= 1], "largest ratio %.1f" % max(w for _, w, _, _ in row)); print("19 record not shorter in lines:", [n for n, _, l, _ in row if not l]); print("19 not shorter in bytes:", [n for n, _, _, l in row if not l])
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()

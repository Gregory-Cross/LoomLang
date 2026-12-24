"""Ten long starts: eight made from the programs of the shelf, the graph on 42 points, and the same with too little work. argv: tree, new folder"""
import json, math, pathlib, subprocess, sys, tempfile
T, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); OUT.mkdir(); G = {"W": 10**10, "C": 10**10}
def factors(m):
    r = []; p = 2
    while p * p <= m:
        k = 0
        while m % p == 0: m //= p; k += 1
        if k: r.append((p, k))
        p += 1
    return r + ([(m, 1)] if m > 1 else [])
def tree(n):
    if n == 2: return {"leaf": True}
    f = factors(n - 1); g = next(g for g in range(2, n) if all(pow(g, (n - 1) // q, n) != 1 for q, _ in f))
    return {"g": g, "factors": [{"q": q, "k": k, "t": (n - 1) // q ** k, "proof": tree(q)} for q, k in f]}
def proth(e):
    k = 2 ** 20 + 1
    while True:
        n = k * 2 ** e + 1
        for a in (3, 5, 7, 11, 13):
            if pow(a, (n - 1) // 2, n) == n - 1: return [n, k, e, a]
        k += 2
def pell(d):
    a0 = math.isqrt(d); m, q, a, period = 0, 1, a0, []; p0, p1, q0, q1 = 1, a0, 0, 1
    while True:
        m = a * q - m; q = (d - m * m) // q; a = (a0 + m) // q; period.append([m, q, a])
        if a == 2 * a0: break
        p0, p1, q0, q1 = p1, a * p1 + p0, q1, a * q1 + q0
    return p1, q1, a0, period
def batcher(n):
    out = []; p = 1
    while p < n:
        k = p
        while k >= 1:
            for j in range(k % p, n - k, 2 * k):
                for i in range(k):
                    if i + j + k < n and (i + j) // (2 * p) == (i + j + k) // (2 * p): out.append([i + j, i + j + k])
            k //= 2
        p *= 2
    return out
D = 9739; x, y, a0, period = pell(D)
while x * x - D * y * y != 1: D += 1; D += math.isqrt(D) ** 2 == D; x, y, a0, period = pell(D)      # the first whose least solution is one of +1
made = {"08-prime-100003": ("08-prime-proof-tree", {"question": {"n": 100003, "claim": "prime"}, "evidence": {"proof": tree(100003)}}),
        "16-prime-100-digits": ("16-proth-prime", proth(312)), "18-network-10-wires": ("18-sorting-network", [10, [c for c in batcher(16) if c[1] < 10]]),
        "19-primes-below-9000": ("19-primes-below", 9000), "19-primes-below-3000-e3": ("19-primes-below/edition-3", 3000), "10-pell-large": ("10-pell-least-solution", {"question": {"d": D, "claim": "plus", "x": x, "y": y}, "evidence": {"a0": a0, "period": period}}),
        "03-sum-to-600": ("03-recursive-sum", 600), "12-polynomial": ("12-irreducible-polynomial", json.loads((T/"examples/12-irreducible-polynomial/input-2.json").read_bytes())["data"])}
for name, (program, data) in made.items():
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t, name + ".json"); f.write_text(json.dumps({"data": data, "grant": {"W": 10**7, "C": 10**7}})); p = subprocess.run([sys.executable, "-B", str(T/"examples/run.py"), program, "--input", str(f), "--prepare", "--records", t + "/r"], capture_output=True, text=True)
        got = list(pathlib.Path(t, "r").glob("*")) if pathlib.Path(t, "r").exists() else []
        if not got: print(name, "NOT MADE", p.stdout[-300:], p.stderr[-300:]); continue
        for g in got: d = json.loads(g.read_bytes()); d["grant"] = G; b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); (OUT/(name + ("-" + g.name.split("-edition-")[1][:1] if "-edition-" in g.name else "") + ".json")).write_bytes(b)
g = json.loads((T/"examples/20-ramsey-graph/graph-42.start.json").read_bytes()); (OUT/"20-graph-42.json").write_bytes((T/"examples/20-ramsey-graph/graph-42.start.json").read_bytes())
g["grant"]["W"] = 2 * 10**6; g["start"] += "-less"; (OUT/"20-graph-42-too-little-work.json").write_text(json.dumps(g, separators=(",", ":")))

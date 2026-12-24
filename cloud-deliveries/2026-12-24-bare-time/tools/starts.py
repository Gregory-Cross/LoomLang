"""Long starts of six programs, and the lists of all starts. env S: scratch folder with the tree `shelf` (base, ten patches, the five programs of
after-the-freeze) and the prepared starts st-*. argv: nothing"""
import itertools, json, math, os, pathlib, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); T = S/"shelf"; OUT = S/os.environ.get("OUT", "long"); PAID = {"08-a": (9, 8), "08-b": (9, 8), "10-a": (9, 8), "10-b": (10, 9), "13-a": (8, 7), "13-b": (8, 7), "16-a": (12, 9), "16-b": (13, 9), "19-a": (7, 7), "19-b": (8, 7), "20-a": (8, 7), "20-b": (9, 8), "20-42": (8, 7)}
def G(name): return {k: 10**n for k, n in zip("WC", PAID[name] if "OUT" not in os.environ else (9, 9))}     # the next power of ten above the price: the length of the allowance costs time
sys.set_int_max_str_digits(0)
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
    return {"g": g, "factors": [{"q": q, "k": k, "t": (n - 1) // q, "proof": tree(q)} for q, k in f]}
def prime(n): return n > 1 and all(pow(a, n - 1, n) == 1 for a in (2, 3, 5, 7, 11, 13) if a < n)
def after(last):
    """The first prime k * 2 * 3 * 5 * ... * last + 1"""
    b = math.prod(p for p in range(2, last + 1) if prime(p)); return next(k * b + 1 for k in itertools.count(1) if prime(k * b + 1))
def proth(ke):
    k, e = ke; n = k * 2 ** e + 1                                   # known primes of this kind: a search would take minutes
    return [n, k, e, next(a for a in (2, 3, 5, 7, 11, 13, 17) if pow(a, (n - 1) // 2, n) == n - 1)]
def pell(d):
    a0 = math.isqrt(d); m, q, a, period = 0, 1, a0, []; p0, p1, q0, q1 = 1, a0, 0, 1
    while True:
        m = a * q - m; q = (d - m * m) // q; a = (a0 + m) // q; period.append([m, q, a])
        if a == 2 * a0: break
        p0, p1, q0, q1 = p1, a * p1 + p0, q1, a * q1 + q0
    return d, p1, q1, a0, period
def pell_from(d):
    while True:
        if math.isqrt(d) ** 2 != d:
            d, x, y, a0, period = pell(d)
            if x * x - d * y * y == 1 and len(period) % 2 == 0: return {"question": {"d": d, "claim": "plus", "x": x, "y": y}, "evidence": {"a0": a0, "period": period}}
        d += 1
def code(k, n):
    """k rows: the unit matrix and then a fixed odd-looking pattern"""
    G_ = [[int(i == j) for j in range(k)] + [(i * i * 7 + 3 * i * j + j * j * 5 + j) % 11 % 2 for j in range(n - k)] for i in range(k)]
    words = []
    for m in range(2 ** k): words.append([sum(G_[i][j] for i in range(k) if m >> i & 1) % 2 for j in range(n)])
    best = min(range(1, 2 ** k), key=lambda m: sum(words[m]) or 10**9)
    return {"question": {"n": n, "G": G_, "d": sum(words[best]), "claim": "plain"}, "evidence": {"witness": [[best >> i & 1 for i in range(k)], words[best]], "lower": words}}
def paley(p, s, t): return [p, s, t, [sum(1 << j for j in range(p) if j != i and pow((i - j) % p, (p - 1) // 2, p) == 1) for i in range(p)]]
SIZES = json.loads(os.environ.get("SIZES", "{}"))
made = {"08-a": ("08-prime-proof-tree", lambda: (lambda n: {"question": {"n": n, "claim": "prime"}, "evidence": {"proof": tree(n)}})(after(SIZES.get("08-a", 59)))),
        "08-b": ("08-prime-proof-tree", lambda: (lambda n: {"question": {"n": n, "claim": "prime"}, "evidence": {"proof": tree(n)}})(after(SIZES.get("08-b", 71)))),
        "10-a": ("10-pell-least-solution", lambda: pell_from(SIZES.get("10-a", 5000134))), "10-b": ("10-pell-least-solution", lambda: pell_from(SIZES.get("10-b", 10000036))),
        "13-a": ("13-code-distance", lambda: code(*SIZES.get("13-a", [11, 42]))), "13-b": ("13-code-distance", lambda: code(*SIZES.get("13-b", [12, 22]))),
        "16-a": ("16-proth-prime", lambda: proth(SIZES.get("16-a", [5, 5947]))), "16-b": ("16-proth-prime", lambda: proth(SIZES.get("16-b", [9, 7967]))),
        "19-a": ("19-primes-below/edition-3", lambda: SIZES.get("19-a", 30000)), "19-b": ("19-primes-below/edition-3", lambda: SIZES.get("19-b", 45000)),
        "20-a": ("20-ramsey-graph", lambda: paley(SIZES.get("20-a", 53), 6, 6)), "20-b": ("20-ramsey-graph", lambda: paley(SIZES.get("20-b", 61), 6, 6))}
def main():
    only = sys.argv[1:]; big = T/"examples/run-big.py"               # run.py takes numbers up to 4096 binary digits only. The language has no such bound
    big.write_text((T/"examples/run.py").read_text().replace("x.bit_length() <= 4096", "x.bit_length() <= 1000000").replace("import ", "import sys; sys.set_int_max_str_digits(0); import ", 1))
    for name, (program, data) in made.items():
        if only and name not in only: continue
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t, name + ".json"); f.write_text(json.dumps({"data": data(), "grant": {"W": 10**7, "C": 10**7}}))
            p = subprocess.run([sys.executable, "-B", str(big), program, "--input", str(f), "--prepare", "--records", t + "/r"], capture_output=True, text=True)
            got = sorted(pathlib.Path(t, "r").glob("*")) if pathlib.Path(t, "r").exists() else []
            if not got: print(name, "NOT MADE", p.stdout[-300:], p.stderr[-300:]); continue
            d = json.loads(got[0].read_bytes()); d["grant"] = G(name); b = (json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode(); (OUT/(name + ".json")).write_bytes(b); print(name, len(b), flush=True)
    if not only or "20-42" in only:
        d = json.loads((T/"examples/20-ramsey-graph/graph-42.start.json").read_bytes()); d["grant"] = G("20-42"); (OUT/"20-42.json").write_text(json.dumps(d, separators=(",", ":")) + "\n")
    (S/"lists").mkdir(exist_ok=True)
    (S/"lists"/(OUT.name + ".tsv")).write_text("".join("%s\t%s\n" % (p.stem, p) for p in sorted(OUT.glob("*.json"))))
    shelf = sorted(S.glob("st-*/*.start.json")); (S/"lists/shelf.tsv").write_text("".join("%s\t%s\n" % (p.parent.name[3:] + "/" + p.name.split(".")[0], p) for p in shelf))
    e = S/"e4set"; e.mkdir(exist_ok=True); rows = []
    for i, l in enumerate(open(T/"compiler/m2/editions/E4/tests/starts.jsonl", "rb")):
        p = e/("%04d.json" % i); p.write_bytes(l); rows.append("e4/%s\t%s\n" % (json.loads(l)["start"], p))
    (S/"lists/e4.tsv").write_text("".join(rows)); print(len(shelf), len(rows))
main()

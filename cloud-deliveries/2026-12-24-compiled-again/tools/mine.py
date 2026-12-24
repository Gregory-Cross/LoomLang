"""My own inputs for the eight programs, two sizes or more each, with the answer worked out here in another way.
python3 -B mine.py TREE DOTS NEW_FOLDER     TREE: base, patches, shelf. DOTS: a folder with the deliveries 0600, 0603, 0604 unpacked
16 and 17 are the mended shelf programs, the others stand as delivered. The numbers are random with a fixed seed, and none is 0606's but the two marked `same`."""
import itertools, json, math, pathlib, random, sys, glob
tree, dots, out = map(pathlib.Path, sys.argv[1:]); out.mkdir(); sys.set_int_max_str_digits(0)
sys.path.insert(0, str(tree / "examples")); import run as shelf
R = random.Random(132); due = {}
def at(pattern): return json.loads(pathlib.Path(glob.glob(str(dots / pattern))[0]).read_text())
def put(name, program, kind, data, answer, grant=10**15):
    doc, _, _ = shelf.make_start(program, kind, dict(data=data, grant=dict(W=1, C=1)), "a4-pair")
    doc["grant"] = dict(W=grant, C=grant); (out / (name + ".json")).write_bytes(shelf.raw(doc)); due[name] = answer
def prime(n):
    if n < 2 or any(n % p == 0 for p in (2, 3, 5, 7, 11, 13)): return n in (2, 3, 5, 7, 11, 13)
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for _ in range(24):
        x = pow(R.randrange(2, n - 1), d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
# 16, the mended prime program
p16 = json.loads((tree / "examples/16-proth-prime/program.json").read_text())
def proth(digits, kbits):
    e = math.ceil(digits * math.log2(10)) - kbits
    while True:
        k = R.getrandbits(kbits) | 1 | 1 << (kbits - 1); n = k * 2**e + 1
        if len(str(n)) == digits and prime(n):
            return n, k, e, next(a for a in range(2, 999) if pow(a, (n - 1) // 2, n) == n - 1)
for digits, kbits in ((30, 20), (60, 40), (100, 70)): put("16-prime-%d" % digits, p16, "value", list(proth(digits, kbits)), 1)
n, k, e, a = proth(60, 30); put("16-reject-60", p16, "value", [n, k, e, next(a for a in range(2, 999) if pow(a, (n - 1) // 2, n) == 1)], 0)
for line in open(glob.glob(str(dots / "*0595*/PRIMES.jsonl"))[0]):
    z = json.loads(line)
    if z["digits"] in (50, 100, 200): put("16-same-%d" % z["digits"], p16, "value", [z[x] for x in "nkea"], 1)
# 17, the mended binary equations
p17 = json.loads((tree / "examples/17-binary-equations/program.json").read_text())
def par(v): return bin(v).count("1") & 1
for n in (40, 200):
    x = R.getrandbits(n); rows = [(c := R.getrandbits(n)) | par(c & x) << n for _ in range(n)]
    put("17-solution-%d" % n, p17, "value", [n, rows, 0, x], "linear.0(⟨⟩)")
    w = R.getrandbits(n - 1) | 1; s = 0
    for i in range(n - 1):
        if w >> i & 1: s ^= rows[i]
    put("17-none-%d" % n, p17, "value", [n, rows[:-1] + [s ^ 1 << n], 1, w | 1 << (n - 1)], "linear.1(⟨⟩)")
# sorting: bubble networks, not Batcher's. One comparator left out, judged by trying all inputs
ps = at("*0600*/measurement/program.json")
def fails(n, net):
    bad = []
    for v in range(1 << n):
        b = [v >> i & 1 for i in range(n)]
        for i, j in net:
            if b[i] > b[j]: b[i], b[j] = b[j], b[i]
        if b != sorted(b): bad.append(v)
    return bad
for n in (5, 9):
    net = [[i, i + 1] for top in range(n - 1, 0, -1) for i in range(top)]; assert not fails(n, net)
    put("sort-%d" % n, ps, "value", [n, net], "sorting.0(⟨⟩)")
    less = net[:-1]; bad = fails(n, less); put("sort-%d-short" % n, ps, "value", [n, less], ["sorting.1(%d)" % v for v in bad])
# 03, sum of 1..n
p3 = at("*0603*/programs/03-recursive-sum.json")
for name, n in (("small", 12345), ("wide", 10**300 + 7)): put("03-" + name, p3, "value", n, n * (n + 1) // 2)
# 08, tree of prime certificates
p8 = at("*0603*/programs/08-prime-proof-tree.json")
def tree_of(p):
    if p == 2: return dict(leaf=True)
    m, q, fs = p - 1, 2, []
    while m > 1:
        if q * q > m: q = m
        k = 0
        while m % q == 0: m //= q; k += 1
        if k: fs.append((q, k))
        q += 1
    g = next(g for g in range(2, p) if all(pow(g, (p - 1) // q, p) != 1 for q, _ in fs)) if p > 3 else 2
    return dict(g=g, factors=[dict(q=q, k=k, t=(p - 1) // q, proof=tree_of(q)) for q, k in fs])
for p in (1009, 1000000007): put("08-%d" % p, p8, "prime", dict(question=dict(n=p, claim="prime"), evidence=dict(proof=tree_of(p))), "prime.0(⟨⟩)")
# 10, least solution of x^2 - d y^2 = 1, found here by trying y
p10 = at("*0603*/programs/10-pell-least-solution.json")
for d in (13, 109):
    a0 = math.isqrt(d); m, q, a, period = 0, 1, a0, []
    while a != 2 * a0: m = q * a - m; q = (d - m * m) // q; a = (a0 + m) // q; period.append([m, q, a])
    x0, x1, y0, y1, k = 1, a0, 0, 1, 0
    while x1 * x1 - d * y1 * y1 != 1: a = period[k % len(period)][2]; x0, x1, y0, y1, k = x1, a * x1 + x0, y1, a * y1 + y0, k + 1
    if d == 13: assert (x1, y1) == next((math.isqrt(1 + d * y * y), y) for y in range(1, 10**6) if math.isqrt(1 + d * y * y)**2 == 1 + d * y * y)
    put("10-pell-%d" % d, p10, "pell", dict(question=dict(d=d, claim="plus", x=x1, y=y1), evidence=dict(a0=a0, period=period)), "pell.0(⟨⟩)")
# 12, irreducible by Eisenstein at 7
p12 = at("*0603*/programs/12-irreducible-polynomial.json")
for deg in (5, 30):
    f = [7 * (7 * R.randrange(1, 10**6) + R.randrange(1, 7))] + [7 * R.randrange(-10**9, 10**9) for _ in range(deg - 1)] + [1]
    put("12-degree-%d" % deg, p12, "polynomial", dict(question=dict(coefficients=f, claim="eisenstein"), evidence=dict(prime=7, shift=0)), "answer.1(⟨⟩)")
# 0604, how many primes below n
pc = at("*0604*/measurement/program.json")
for n in (500, 5000): put("sieve-%d" % n, pc, "value", n, sum(prime(i) for i in range(n)))
(out / "DUE.json").write_text(json.dumps(due, ensure_ascii=False, indent=1) + "\n")
print(len(due), "starts")

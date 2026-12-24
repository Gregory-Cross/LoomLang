"""nat_fuzz.py SEED COUNT: the C passes against Python's integers and the tables of the page, all fields of the quote and every range too."""
import collections, os, random, subprocess, sys
from pathlib import Path
from price import OPS, bits, price
HERE = Path(__file__).resolve().parent; TREE = Path(os.environ["TREE"]) / "compiler/m2/runtime"; seed, count = int(sys.argv[1]), int(sys.argv[2])
exe = Path(os.environ["WORK"]) / f"nat_fuzz-{TREE.parts[-4]}"
if not exe.exists():
    subprocess.run(["gcc", "-std=c11", "-g", "-O1", "-Wall", "-Wextra", "-DA4_WATCH", "-fsanitize=address,undefined", "-fno-sanitize-recover", "-I", str(TREE), str(HERE / "nat_fuzz.c"), *(str(TREE / f) for f in ("a4_nat.c", "a1_nat.c", "m1_nat.c")), "-o", str(exe) + str(seed)], check=True); os.replace(str(exe) + str(seed), exe)
r = random.Random(seed); L = [0, 0, 1, 2, 0x7fffffff, 0x80000000, 0x80000001, 0xfffffffe, 0xffffffff, 0xffffffff]
def number(top=9):
    k = r.random()
    if k < .15: return r.choice([0, 1, 2, 3, 2**30 - 1, 2**30, 2**60, 2**60 - 1])
    if k < .3: return max(0, 2 ** r.choice([1, 29, 30, 31, 32, 33, 59, 60, 61, 63, 64, 65, 95, 96, 97, 128]) + r.choice([-1, 0, 1]))
    if k < .4: return r.getrandbits(r.randint(1, 32 * top))
    n = 0
    for _ in range(r.randint(1, top)): n = n << 32 | (r.choice(L) if r.random() < .8 else r.getrandbits(32))
    return n
def expect(op, x, y, W):
    a, b = bits(x), bits(y); m, n = max(a, b), min(a, b)
    if op == "shl" and x and b >= W + 2: return "certified"
    if op == "shl" and x and b > 62: return "capacity"
    row, w, c = price(op, x, y); u, l = 2 ** min(b, 70) - 1, 0 if b == 1 else 2 ** (min(b, 70) - 1); COL, DVD, _, DVS, REM, AMT, CPY = range(7); iv = 1
    def rng(*t): return [f"{p}:{o}:{f}:{q}:{s}" for p, o, f, q, s in t]
    known, res, lo, hi, reads = 0, None, 0, 0, []
    if op == "mul": iv = 0; lo, hi = (1, m) if n == 1 else (a + b - 1, a + b); res = [x * y]; reads = [(0, 1, 0, a - 1, COL), (0, 2, 0, b - 1, COL)]
    if op == "divmod":
        if row == "divmod.zero": known = 3
        elif row == "divmod.short": known = c; res = [0, x]; reads = [(1, 1, a - 1, 0, REM)]
        else: lo, hi = (a + 4, a + 4) if b == 1 else (max(5, a - b + 4), a + 4); res = [x // y, x % y]; reads = [(0, 1, a - 1, 0, DVD), (0, 2, 0, b - 1, DVS)]
    if op == "shl":
        if not x: known = 1; res = [0]
        else: lo, hi = a + l, a + u; res = [x << y] if hi <= 3000000 else None; reads = [(0, 2, b - 1, 0, AMT), (1, 1, 0, a - 1, CPY)] if res else []
    if op == "shr":
        res = [x >> y]; far = b > bits(a); lo, hi = (1, 1) if far else (max(1, a - u), max(1, a - l)); reads = ([] if far else [(0, 2, b - 1, 0, AMT)]) + ([(1, 1, y, a - 1, CPY)] if y < a else [])
    if op in ("and", "or", "xor"):
        res = [{"and": x & y, "or": x | y, "xor": x ^ y}[op]]; t = n if op == "and" else m
        lo, hi, iv = {"and": (a, a, 0) if a == b else (1, n, 1), "or": (m, m, 0), "xor": (m, m, 0) if a != b else (1, max(1, a - 1), 1)}[op]
        reads = [(0, k, min(t, v) - 1, c - 1, COL) for k, v in ((1, a), (2, b)) if min(t, v) >= c] + [(1, k, 0, min(c, v) - 1, COL) for k, v in ((1, a), (2, b))]
    return w, known, iv if not known else None, lo, hi, res, rng(*reads)
cases = []
for i in range(count):
    op = r.randrange(7); x = number(); y = number() if op not in (2, 3) or r.random() < .1 else r.choice([r.randint(0, 700), r.randrange(70), 32 * r.randrange(12), max(0, bits(x) + r.randint(-3, 3)), 2**r.randrange(12) - 1, r.getrandbits(r.randint(1, 200))])
    if op == 1 and r.random() < .4: q = number(5); y = y or 1; x = max(0, q * y + r.choice([-1, 0, 1, y - 1, r.randrange(y)]))
    if r.random() < .03: y = x
    cases.append((op, x, y, r.choice([1, 5, 40, 64, bits(y) - 1 or 1, max(1, bits(y) - 2)])))
out = subprocess.run([str(exe)], input="".join("%d %x %x %d\n" % t for t in cases), capture_output=True, text=True); lines = out.stdout.splitlines(); seen = collections.Counter(); bad = 0
if out.returncode or len(lines) != count: print("BROKE OFF", out.returncode, len(lines), out.stderr[:1500]); bad += 1
for (o, x, y, W), l in zip(cases, lines):
    op = OPS[o]; e = expect(op, x, y, W); f = l.split(" |"); q = list(map(int, f[0].split())); got = f[1].split() if len(f) == 3 else None; ranges = f[-1].split()
    if isinstance(e, str): ok = q[0] == {"certified": 1, "capacity": 2}[e]; seen[op, e] += 1
    else:
        w, known, iv, lo, hi, res, reads = e; row = price(op, x, y)[0]; seen[op, row] += 1
        ok = q[0] == 0 and q[2] == w and q[7] == known and (known or [q[8], q[9], q[10]] == [iv, lo, hi]) and ranges == reads
        if res is not None: ok = ok and got[0] == "1" and [int(v, 16) for v in got[-len(res):]] == res and list(map(int, got[1:-len(res)])) == [bits(v) for v in res]
        else: ok = ok and got is None
    if not ok: bad += 1; bad < 6 and print("BAD", op, hex(x), hex(y), W, l[:300], str(e)[:300])
print("seed", seed, "cases", count, "bad", bad, dict(sorted(seen.items())))

"""The reviewer's test of a4_nat.c (in the draft) and of the transcription dot0243.c. Judge: Python integers and prices.py.
Run: python3 -B c_test.py PATH_OF_a4_nat.c SCRATCH_FOLDER"""
import collections, itertools, pathlib, random, subprocess, sys
from prices import bits, row
HERE = pathlib.Path(__file__).resolve().parent; RT = HERE.parents[2] / "compiler/m2/runtime"
A4, TMP = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); TMP.mkdir(parents=True, exist_ok=True)
SAN = ["-g", "-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
BUILDS = {"gcc asan+ubsan": ["gcc", *SAN], "clang ubsan trap": ["clang", "-O1", "-fsanitize=undefined,bounds", "-fsanitize-trap=all"],
          "gcc -O3": ["gcc", "-O3", "-Wno-dangling-pointer"], "clang -O3": ["clang", "-O3"]}  # clang's address checker is not installed here
OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")


def build(name, flags, a4=None, dot=None):
    exe = TMP / name.replace(" ", "_").replace("+", "_")
    cmd = [*flags, "-std=c11", "-Wall", "-Wextra", "-Werror", "-DA4_WATCH", "-I", str(RT), "-I", str(A4.parent), "-I", str(HERE), str(HERE / "c_driver.c"),
           str(dot or HERE / "dot0243.c"), str(a4 or A4), str(RT / "a1_nat.c"), str(RT / "m1_nat.c"), "-o", str(exe)]
    subprocess.run(cmd, check=True); return exe


def numbers(rng):
    """Words chosen where carries, estimates and shifts go wrong; then plain random ones."""
    odd = [0, 1, 2, 3, 0x7fffffff, 0x80000000, 0x80000001, 0xfffffffe, 0xffffffff, 0x10000, 0xffff]
    def one(n):
        w = [rng.choice(odd) if rng.random() < .75 else rng.getrandbits(32) for _ in range(n)]
        w[-1] = w[-1] or rng.choice(odd[1:])
        return sum(v << 32 * i for i, v in enumerate(w))
    small = list(itertools.product(range(34), repeat=2)); yield from small
    for e in (31, 32, 33, 63, 64, 65, 95, 96, 97):
        for f in (1, 31, 32, 33, 64, 65):
            for u, v in itertools.product((-1, 0, 1), repeat=2): yield 2 ** e + u, 2 ** f + v
    for _ in range(9000):
        x, y = one(rng.randint(1, 9)), one(rng.randint(1, 5)); yield x, y
        q = one(rng.randint(1, 4))
        yield q * y + rng.choice((0, y - 1, rng.randrange(y) if y else 0)), y or 1      # chosen remainders
        B = 2 ** 32; n = rng.randint(2, 4); d = rng.choice((B // 2, B // 2 + 1, B - 1)) * B ** (n - 1) + rng.choice((0, 1, B - 1, B ** (n - 1) - 1))
        d >>= rng.choice((0, 1, 17, 31)); yield max(0, q * d - rng.choice((1, 2, B, d // 2 + 1))), max(1, d)   # just under a multiple


def reads(op, x, y):
    """What the pages let the size pass read, as the ranges the draft writes."""
    a, b = bits(x), bits(y); s = lambda *t: "".join("%d:%d-%d:%d," % r for r in t) or "-"
    if op == "mul": return s((1, 0, a - 1, 0), (2, 0, b - 1, 0))
    if op == "divmod": return s() if y == 0 or a < b else s((1, a - 1, 0, 1), (2, b - 1, 0, 2))
    if op == "shl": return s(*[(2, b - 1, 0, 3)] + [(1, 0, 0, 4)] * (a == 1))
    if op == "shr": return s(*[(2, b - 1, 0, 3)] * (b <= bits(a)))
    top = min(a, b) if op == "and" else max(a, b); c = bits({"and": x & y, "or": x | y, "xor": x ^ y}[op])
    return s(*[(k, min(top, n) - 1, c - 1, 0) for k, n in ((1, a), (2, b)) if min(top, n) >= c and (op == "and" or n == top)])


def within(r, m1, m2):
    """Every word that was touched holds a digit of a range that was reported."""
    ok = {1: 0, 2: 0}
    for t in r.strip("-,").split(",") if r != "-" else []:
        p, fl, _ = t.split(":"); f, l = map(int, fl.split("-"))
        for i in range(min(f, l) // 32, max(f, l) // 32 + 1): ok[int(p)] |= 1 << i
    return not (m1 & ~ok[1] or m2 & ~ok[2])


def cases(seed, thin=1):
    rng = random.Random(seed); out = []
    for i, (x, y) in enumerate(numbers(rng)):
        if i % thin: continue
        for op in ("mul", "divmod", "and", "or", "xor", "dmul"): out.append((op, x, y))
        out.append(("shr", x, y)); out.append(("shr", x, rng.randrange(bits(x) + 3))); out.append(("shl", x, rng.randrange(200)))
        if x < 34 and y < 34: out.append(("shl", x, y))
        if y: out.append(("ddiv", x, y)); out.append(("dword", x, y % 2 ** 32 or 1))
        if i % 7 == 0: out += [("=" + op, x, x) for op in ("mul", "divmod", "and", "or", "xor")]
    return out


def run(exe, todo):
    """Returns (first difference or None, counts by kind)."""
    text = "".join("%s %x %x\n" % t for t in todo)
    p = subprocess.run([str(exe)], input=text, capture_output=True, text=True)
    if p.returncode: return "exit %d: %s" % (p.returncode, (p.stderr or p.stdout[-80:]).strip().split("\n")[0][:110]), None
    lines = p.stdout.split("\n")[:-1]; assert len(lines) == len(todo)
    kinds = collections.Counter()
    for (name, x, y), line in zip(todo, lines):
        t = line.split(); op = name.lstrip("="); bad = None
        if op == "dmul": bad = int(t[0], 16) != x * y
        elif op in ("ddiv", "dword"): bad = (int(t[0], 16), int(t[1], 16)) != divmod(x, y)
        else:
            if op == "divmod" and y == 0: bad = t[0] != "zero"; kinds["divisor zero"] += 1; t = t[1:]
            elif op == "divmod":
                q, r = divmod(x, y); bad = [int(t[0], 16), int(t[1], 16), int(t[2]), int(t[3])] != [q, r, bits(q), bits(r)]; t = t[4:]
                kinds["short" if x < y and bits(x) < bits(y) else "funded"] += 1
            else:
                z = {"mul": x * y, "and": x & y, "or": x | y, "xor": x ^ y, "shl": x << y if op == "shl" else 0, "shr": x >> y}[op]
                bad = (int(t[0], 16), int(t[1])) != (z, bits(z)) or len(t[0]) != 8 * ((bits(z) - 1) // 32 + 1); t = t[2:]
            bad = bad or t[1] != "1" or t[0] != reads(op, x, y)
            if name[0] != "=": bad = bad or not within(t[0], int(t[2], 16), int(t[3], 16))
        if bad: return "%s %x %x -> %s" % (name, x, y, line[:90]), kinds
        kinds[name] += 1
    return None, kinds


def price_check(exe, N=130):
    """a4_price against the pages for all widths, and at the edges of what a size_t holds: right or refused, never a wrong number."""
    ask = [(o, a, b, z, 10 ** 6) for o in range(7) for a in range(1, N) for b in range(1, N if o != 2 else 50) for z in ((0, 1) if o == 1 and b == 1 else (0,))]
    edge = sorted({2 ** e + d for e in (1, 2, 3, 28, 29, 30, 31, 32, 33, 57, 58, 59, 60, 61, 62, 63, 64) for d in (-2, -1, 0, 1)} - {0})
    ask += [(o, a, b, 0, 10 ** 6) for o in range(7) for a in edge for b in edge if a < 2 ** 64 > b]
    ask += [(2, a, b, 0, g) for a in (1, 2, 90) for b in range(1, 70) for g in range(1, 66)]
    p = subprocess.run([str(exe)], input="".join("P %d %d %d %d %d\n" % t for t in ask), capture_output=True, text=True)
    if p.returncode: return "exit %d" % p.returncode, None
    kinds = collections.Counter()
    for (o, a, b, z, g), line in zip(ask, p.stdout.split("\n")):
        t = line.split(); kinds[t[0]] += 1; op = OPS[o]; m = max(a, b)
        if t[0] == "L":
            if m < 2 ** 28 and (o != 2 or b < 60): return "needless limit %s" % ((op, a, b),), kinds
            continue
        if (t[0] == "C") != (o == 2 and b >= g + 2): return "certificate %s" % ((op, a, b, g),), kinds
        if t[0] == "C": continue
        r, R, T, G, w, c, form, lo, hi = map(int, t[1:])
        U, L = (2 ** b - 1, 0 if b == 1 else 2 ** (b - 1)) if o in (2, 3) and b < 70 else (2 ** 70, 2 ** 69)
        if o == 1 and z: want = (1, a + b + 4, 3)
        elif o == 1 and a < b: want = (2, a + b + 3 * (a + 4) + 8 * bits(2 * (a + b + 2)), a + 4)
        else: want = (3 if o == 1 else 0, row("div" if o == 1 else op, a, b if o != 3 or b < 70 else 70, "page")[1] - (0 if o != 3 or b < 70 else 70 - b), 0)
        if (r, w, c) != want or w != a + b + R + T + G: return "price %s: %s, page %s" % ((op, a, b), (r, w, c), want), kinds
        if c == 0:
            S = {0: (0, 1, m) if min(a, b) == 1 else (0, a + b - 1, a + b), 1: (1, a + 4, a + 4) if b == 1 else (1, 5, a + 4), 2: (2 if a == 1 < b else 1, a + L, a + U) if (a, b) != (1, 1) else (1, 1, 2),
                 3: (1, max(1, a - U), max(1, a - L)), 4: (1, a if a == b else 1, min(a, b)), 5: (1, m, m), 6: (1, m, m) if a != b else (1, 1, max(1, a - 1))}[o]
            if (form, lo, hi) != S: return "set %s: %s, page %s" % ((op, a, b), (form, lo, hi), S), kinds
    return None, kinds


PLANTS = [  # (what, text of a4_nat.c, its replacement)
    ("mul: lost high carry", "high+=low<v;", "high+=0*(low<v);"), ("mul: one column early", "k-(y->count-1)", "k-(y->count-1)+(k>5)"),
    ("div: no add-back", "if (next<carry) {", "if (0) {"), ("div: no estimate test", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", ""),
    ("div: no borrow", "carry=(v>>32)+(old<(uint32_t)v);", "carry=(v>>32);"), ("div: top digit not capped", "s[N-1]==e ? UINT32_MAX : head/e", "head/e"),
    ("div: remainder left shifted", "? 32*i+width(s[i])-k : 1", "? 32*i+width(s[i]) : 1"), ("div: third word wrong for N=2", "N>2 ? s[N-3] : next", "N>2 ? s[N-3] : 0"),
    ("shr: high word dropped", "s ? padded(x,j+k+1) : 0", "0"), ("shl: carry word dropped", "j>k ? padded(x,j-k-1) : 0", "0"),
    ("or: reads the shorter operand", "op!=A4_AND && q->a!=q->b", "0"), ("bits: stops one word late", "&& i) --i;", "&& i>1) --i;"),
    ("shl: zero not noticed", "if (!word(x,0)) return", "if (0) return")]
PRICE_PLANTS = [("price: 8a(b+1) one round less", "gamma+=8*a*(b+1);", "gamma+=8*(a-1)*(b+1);"), ("price: certificate one width early", "b-2>=grant", "b-1>=grant"),
                ("price: mul wraps", "if (a>SIZE_MAX/16/b) return A4_CAPACITY;", ""), ("price: xor set too wide", "a>1 ? a-1 : 1", "a")]
DOT_PLANTS = [("dot mul: last carry", "z[i+n]=(uint32_t)carry;", "z[i+n]=0;"), ("dot div: borrow", "borrow=v>>63;", "borrow=0;"), ("dot div: top word", "int more=r[n]!=0;", "int more=0;"), ("dot word: remainder", "r=s%d;", "r=(uint32_t)s%d;")]

if __name__ == "__main__":
    todo = cases(20261222); wrong = 0
    for name, flags in BUILDS.items():
        exe = build(name, flags); bad, kinds = run(exe, todo); pbad, pk = price_check(exe)
        wrong += bool(bad) + bool(pbad)
        print("%-32s %d calls: %s. prices: %s %s" % (name, len(todo), bad or "agree", pbad or "agree", dict(pk or {})))
    print("calls by kind:", dict(kinds))
    few = cases(7, 3); src = A4.read_text(); dsrc = (HERE / "dot0243.c").read_text()
    for group, text, target in ((PLANTS, src, "a4"), (PRICE_PLANTS, src, "price"), (DOT_PLANTS, dsrc, "dot")):
        for i, (what, old, new) in enumerate(group):
            assert text.count(old) == 1, (what, text.count(old))
            f = TMP / ("plant_%s.c" % target); f.write_text(text.replace(old, new))
            exe = build("plant", ["gcc", *SAN, "-Wno-error", "-Wno-unused"], **({"dot": f} if target == "dot" else {"a4": f}))
            bad = price_check(exe)[0] if target == "price" else run(exe, few)[0]
            wrong += not bad; print("  plant %-36s %s" % (what, "noticed: " + bad[:80] if bad else "NOT NOTICED"))
    sys.exit(wrong)

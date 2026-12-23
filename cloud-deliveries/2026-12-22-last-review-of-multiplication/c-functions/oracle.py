"""Reviewer's oracle: exact answers from the tables of EDITION.md (E4-b) and the limits in a4_nat.h, in Python integers.
usage: oracle.py BINARY WORDSIZE full|quick       exit 1 on any unexplained difference"""
import sys, subprocess, random, collections, tempfile, os
binary, D, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
fixed = "fixed" in sys.argv[4:]      # judge the proposed text: E4-b with 0..min(a,c)-1 for the emission of mul, and checked shifts
M = 2**D - 1
MUL, DIV, SHL, SHR, AND, OR, XOR = range(7)
NAMES = "mul divmod shl shr and or xor".split()
COLUMN, DIVIDEND, COMPARE, SUBTRACT, REMAINDER, AMOUNT, ZERO, COPY = range(8)
QUOTED, CERTIFIED, CAPACITY = range(3)
PAIR, INTERVAL, POINT = range(3)
bits = lambda x: max(1, x.bit_length())

def price(op, a, b, zero, W):
    """The quote as the text has it, then the build's limits as a4_nat.h states them."""
    if a == 0 or b == 0: return [CAPACITY]
    m = max(a, b)
    if op == SHL and b >= W + 2:
        return [CERTIFIED, 0, a, b, m, POINT if a == 1 else INTERVAL]
    if m > M // 64: return [CAPACITY]
    p = bits(2 * (a + b + 2)); row = 0; form = INTERVAL; c = lo = hi = 0
    if op == MUL:
        if a * b > M // 4: return [CAPACITY]
        R = a + b; T = 8 * p; g = 2 * (a * b + R)
        form = PAIR; lo, hi = (1, m) if min(a, b) == 1 else (a + b - 1, a + b)
    elif op == DIV:
        if zero: row, R, T, g, c = 1, 3, 0, 1, 3
        elif a < b: row, R, T = 2, a + 4, 8 * p; g = 2 * R; c = a + 4
        else:
            B, K = b + 1, a - b + 1
            if B * K > M // 8: return [CAPACITY]
            row, R, T, g = 3, a + 4, B + 8 * p, 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
            lo, hi = (a + 4, a + 4) if b == 1 else (5, R)
    elif op == SHL:
        if b > D - 2: return [CAPACITY]
        L, U = (0, 1) if b == 1 else (2**(b - 1), 2**b - 1)
        R = a + U; p = bits(2 * (R + 2)); T = 4 * p; g = b + 1 + R; lo, hi = a + L, a + U
        if a == 1 and b > 1: form = POINT
    elif op == SHR:
        p = bits(2 * (a + 2)); T = 4 * p
        if b <= bits(a):
            L, U = (0, 1) if b == 1 else (2**(b - 1), 2**b - 1)
            R = max(1, a - L); g = b + R; lo, hi = max(1, a - U), max(1, a - L)
        else: R = g = lo = hi = 1
    else:
        R = min(a, b) if op == AND else m
        T = 4 * p; g = 2 * (m + 1)
        lo, hi = {AND: (a if a == b else 1, min(a, b)), OR: (m, m), XOR: (m, m) if a != b else (1, max(1, a - 1))}[op]
    w = a + b + R + T + g
    if w > M: return ["WRAP"]                      # the header's limits would admit a price that does not fit
    return [QUOTED, row, a, b, m, form, p, R, T, g, w, c, lo, hi]

def ranges(op, x, y):
    a, b = bits(x), bits(y)
    if op == MUL:
        r = [(1, 0, a - 1, COLUMN), (2, 0, b - 1, COLUMN)]; c = bits(x * y)
        return r, [(1, 0, min(a, c) - 1, COLUMN), (2, 0, min(b, c) - 1, COLUMN)] if fixed else r
    if op == DIV:
        if a < b: return [], [(1, a - 1, 0, REMAINDER)]
        r = [(1, a - 1, 0, DIVIDEND), (2, b - 1, 0, COMPARE)] + ([(2, 0, b - 1, SUBTRACT)] if x >= y else []); return r, r
    if op == SHL: return [(2, b - 1, 0, AMOUNT)] + ([(1, 0, 0, ZERO)] if a == 1 else []), ([(1, 0, a - 1, COPY)] if x else [])
    if op == SHR: return [(2, b - 1, 0, AMOUNT)] if b <= bits(a) else [], [(1, y, a - 1, COPY)] if y < a else []
    c = bits({AND: x & y, OR: x | y, XOR: x ^ y}[op]); t = min(a, b) if op == AND else max(a, b)
    return [(k, min(t, v) - 1, c - 1, COLUMN) for k, v in ((1, a), (2, b)) if min(t, v) >= c], [(k, 0, min(c, v) - 1, COLUMN) for k, v in ((1, a), (2, b))]

def result(op, x, y):
    if op == MUL: return x * y, None
    if op == DIV: return divmod(x, y)
    if op == SHL: return x << y if x else 0, None
    if op == SHR: return x >> y if y < bits(x) else 0, None
    return {AND: x & y, OR: x | y, XOR: x ^ y}[op], None

def show(rs): return "[" + ";".join(",".join(map(str, r)) for r in rs) + "]"
def words(rs, k):
    s = set()
    for r in rs:
        if r[0] == k: s |= set(range(min(r[1:3]) // 32, max(r[1:3]) // 32 + 1))
    return s
def parse(t):
    s = set()
    for part in t[1:].split(","):
        if part: i, j = part.split("-"); s |= set(range(int(i), int(j) + 1))
    return s
def nat(v):
    if v is None: return "0:"
    n = (bits(v) - 1) // 32 + 1
    return "%d:%0*x" % (n, 8 * n, v)

cases = []
P = lambda op, a, b, z, g: cases.append(("P", op, a, b, z, g))
def V(op, x, y, flags="-", grant=D):
    if op == SHL and x and y > 200000: return
    if x == y: flags = flags.replace("-", "") + "s"
    cases.append(("V", op, x, y, flags, grant))
rnd = random.Random(20261223)
quick = mode == "quick"
# prices, small widths exhaustive
top = 40 if quick else 140
for op in range(7):
    for a in range(0, top):
        for b in range(0, top):
            for g in ((D,) if op != SHL else (1, 2, 5, b - 2, b - 1, b, D)):
                if g >= 1: P(op, a, b, 0, g)
            if op == DIV and b == 1: P(op, a, b, 1, D)
# prices at the limits
near = set()
for v in [1, 2, 3, M // 64, M // 32, M // 4, M // 8, M, D, D - 2] + [2**i for i in range(D)] + [int((M // 4)**.5), int((M // 8)**.5)]:
    near |= {n for n in range(v - 3, v + 4) if 0 <= n <= M}
near = sorted(near)
for op in range(7):
    for a in near:
        for b in near:
            if quick and rnd.random() > .05: continue
            P(op, a, b, 0, rnd.choice([1, D, max(1, min(b, M) - 2), max(1, min(b, M) - 1)]))
for a in [n for n in near if 0 < n <= M // 64] + [rnd.randrange(1, M // 64) for _ in range(50 if quick else 3000)]:
    for d in (-1, 0, 1, 2):
        b = M // 4 // a + d
        if 0 <= b <= M: P(MUL, a, b, 0, 1); P(MUL, b, a, 0, 1)
        # b' with (a-b'+1)(b'+1) at the limit
        lim = M // 8; s = a + 2; disc = s * s - 4 * lim
        if disc >= 0:
            import math
            for root in ((s - math.isqrt(disc)) // 2, (s + math.isqrt(disc)) // 2):
                b2 = root - 1 + d
                if 1 <= b2 <= a: P(DIV, a, b2, 0, 1)
# values: exhaustive small, with perturbation
top = 24 if quick else 100
for op in range(7):
    for x in range(top):
        for y in range(top): V(op, x, y, "p")
# word boundary widths with special patterns
W = [1, 2, 31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 129]
def patterns(w):
    if w == 1: return [0, 1]
    h = 1 << (w - 1)
    r = {h, 2 * h - 1, h + 1, 2 * h - 2, h | rnd.getrandbits(w - 1), h | (h >> 1)}
    return sorted(r)
for op in range(7):
    for a in W:
        for b in W:
            for x in patterns(a):
                for y in patterns(b):
                    if op in (SHL, SHR) and b > 33: continue
                    if quick and rnd.random() > .15: continue
                    V(op, x, y, "p" if rnd.random() < .04 else "-")
# shifts by amounts beside words and beside the width; huge amounts of zero
for a in W + [1000, 4097]:
    for x in patterns(a):
        for n in sorted(set(W + [0, 3, 30, 34, 62, 66, a - 2, a - 1, a, a + 1, 2 * a, 2**(bits(a) - 1), 2**bits(a) - 1, 2**bits(a), 5 * 10**4]) - {-1}):
            V(SHL, x, n, "p" if a < 70 else "-"); V(SHR, x, n, "p" if a < 130 else "-")
for n in [2**k for k in range(D - 2)] + [2**(D - 2) - 1, 2**(D - 3) + 5]:
    V(SHL, 0, n, "-"); V(SHR, 0, n, "-"); V(SHR, 5, n, "-")
for n in (2**(D - 2), 2**D, 2**(D + 1)): V(SHL, 0, n, "-", D); V(SHR, 1, n)
# xor/and results with long cancelled or empty tops
for w in (40, 70, 100, 129):
    for low in (0, 1, 31, 32, 33, 39, 64):
        if low < w:
            x = 1 << (w - 1) | rnd.getrandbits(w - 1); V(XOR, x, x ^ (1 << low), "p"); V(AND, 1 << (w - 1) | (1 << low), 1 << w | 1 << low, "p"); V(AND, 1 << w, (1 << w) - 1, "p"); V(OR, x, 1 << low, "p")
# division: sparse words, which provoke the correction steps
wv = [0, 1, 2, 2**31 - 1, 2**31, 2**31 + 1, 2**32 - 2, 2**32 - 1]
def sparse(n):
    v = 0
    for _ in range(n): v = v << 32 | (rnd.choice(wv) if rnd.random() < .85 else rnd.getrandbits(32))
    return v | (0 if v >> (32 * (n - 1)) else 1 << (32 * n - rnd.randrange(1, 33)))
for _ in range(300 if quick else 40000):
    n = rnd.randrange(1, 6); V(DIV, sparse(n + rnd.randrange(0, 5)), sparse(n))
for _ in range(100 if quick else 8000):   # x = yq + r at the edge of a quotient digit
    y = sparse(rnd.randrange(1, 5)); q = sparse(rnd.randrange(1, 5)); x = y * q + rnd.choice([0, -1, 1, y - 1]); V(DIV, max(0, x), y)
for _ in range(60 if quick else 6000):    # the top word of the remainder equals that of the divisor (t = e), with a carry at its greatest
    n = rnd.randrange(3, 6); y = 2**(32 * n) - 1 - rnd.choice([0, 0, 1, rnd.getrandbits(32)]); s = y - rnd.choice([1, 2, 2**32, rnd.getrandbits(32 * (n - 2)) + 1]); t = rnd.randrange(0, 32); k = rnd.randrange(1, 4)
    V(DIV, (s << 32 * k | rnd.choice([0, 2**(32 * k) - 1, rnd.getrandbits(32 * k)])) >> t, max(1, y >> t))
for _ in range(40 if quick else 1500):
    op = rnd.randrange(7); a = rnd.choice([rnd.randrange(1, 400), rnd.randrange(1, 9000)]); b = rnd.choice([rnd.randrange(1, 400), rnd.randrange(1, 9000)])
    x = rnd.getrandbits(a); y = rnd.getrandbits(b)
    if op in (SHL, SHR): y = rnd.randrange(0, 9000)
    if op == DIV and y == 0: y = 1
    V(op, x, y); V(op, 0, y); V(op, x, x if op not in (SHL,) else 0)

lines = []
for c in cases:
    if c[0] == "P": lines.append("P %d %d %d %d %d" % c[1:])
    else: lines.append("V %d %d %s %x %x" % (c[1], c[5], c[4], c[2], c[3]))
lines.append("M")
with tempfile.NamedTemporaryFile("w", dir=os.path.dirname(os.path.abspath(binary)), delete=False) as f: f.write("\n".join(lines) + "\n")
try:
    out = open(f.name + ".out", "w+"); r = subprocess.run([binary], stdin=open(f.name), stdout=out, stderr=subprocess.PIPE)
    out.seek(0); got = out.read().split("\n"); out.close()
finally: os.remove(f.name); os.remove(f.name + ".out")
SHOW = 1 if quick else 6; bad = 0; count = collections.Counter(); notes = collections.OrderedDict()
def fail(kind, c, want, have):
    global bad
    bad += 1
    if bad <= SHOW: print("DIFFERENCE", kind, [hex(v) if isinstance(v, int) else v for v in c][:6] if len(str(c)) < 400 else c[:2], "want", str(want)[:300], "have", str(have)[:300])
def note(k, c):
    n = notes.setdefault(k, [0, None]); n[0] += 1
    size = lambda c: (c[2] + c[3])
    if n[1] is None or size(c) < size(n[1]): n[1] = c
if r.returncode not in (0,): print("EXIT", r.returncode, r.stderr.decode()[:600]); bad += 1
MISUSE = {"shl-width-false": "1 1", "shr-width-false": "1 1", "shl-lost-digits": "1 1", "price-b2-zero": "0 1"}   # C-REVIEW.md, finding 1 and remark; every other misuse is refused without a range
if fixed: MISUSE = {"price-b2-zero": "0 1"}
it = iter(got)
for c in cases:
    line = next(it, "")
    if c[0] == "P":
        want = "P " + " ".join(map(str, price(c[1], c[2], c[3], c[4], c[5]))); count["price " + NAMES[c[1]] + " " + ("quoted", "certified", "capacity")[want.split()[1] == "2" and 2 or want.split()[1] == "1" and 1 or 0]] += 1
        if line != want: fail("price", c, want, line)
        continue
    _, op, x, y, flags, grant = c
    pr = price(op, bits(x), bits(y), y == 0, grant)
    want = ["V"] + [str(v) for v in pr]
    have = line.split(" ")
    if have[:len(want)] != want: fail("quote", c, want, line); 
    rest = have[len(want):]
    if pr[0] != QUOTED or pr[1] == 1 and op == DIV:
        count["value %s without passes" % NAMES[op]] += 1
        if rest: fail("extra", c, "", line)
        continue
    count["value " + NAMES[op] + (" short" if op == DIV and pr[1] == 2 else "")] += 1
    u, v = result(op, x, y); size, em = ranges(op, x, y)
    for turn in range(2 if "s" in flags else 1):
        if turn: rest = next(it, "").split(" ")[1:]; count["value on one shared object"] += 1
        want2 = [str(bits(u)), str(bits(v)) if v is not None else "0", show(size), None, None, "1", show(em), None, None, nat(u), nat(v)]
        if len(rest) < 11: fail("short line", c, want2, rest); break
        for i, w in enumerate(want2):
            if w is not None and rest[i] != w: fail("field %d turn %d" % (i, turn), c, w, rest[i]); break
        if u.bit_length() and not (pr[12] <= bits(u) <= pr[13] or pr[11] or pr[1] == 3): fail("set", c, pr, bits(u))
        cc = bits(u) if op != DIV else 3 + bits(u) + bits(v)
        if cc > pr[7]: fail("c > R", c, pr[7], cc)
        for name, rs, t1, t2 in (("size", size, rest[3], rest[4]), ("emission", em, rest[7], rest[8])):
            T = parse(t1), parse(t2)
            need = words(rs, 1), words(rs, 2)
            if turn: T = (T[0] | T[1],) * 2; need = (need[0] | need[1],) * 2
            for k in (0, 1):
                if T[k] - need[k]: note("%s %s: a word outside the ranges is read" % (NAMES[op], name), c)
                if need[k] - T[k]: note("%s %s: a word of the ranges is not read%s" % (NAMES[op], name, " (a factor is 0)" if op == MUL and not (x and y) else ""), c)
        extra = rest[11:]
        if "p" in flags and not turn:
            if len(extra) != 5: fail("extra", c, "5 counts", extra); break
            e = list(map(int, extra)); count["digits outside flipped, size pass"] += e[0]; count["digits outside flipped, emission"] += e[2]
            if e[1]: note(NAMES[op] + " size: a digit outside the ranges changes the answer", c)
            if e[3]: note(NAMES[op] + " emission: a digit outside the ranges changes the number", c)
            if e[4]: note(NAMES[op] + " emission: a digit outside the ranges turns true into false", c)
        elif extra: fail("extra", c, "", extra)
for line in it:
    if line and line.split(" ", 2)[2] != MISUSE.get(line.split()[1], "0 0"): fail("misuse", line, "", "")
    if line: count["misuse"] += 1
if count["misuse"] != 20: fail("misuse count", (), 20, count["misuse"])
for k in sorted(count): print("  %-48s %9d" % (k, count[k]))
for k, (n, c) in notes.items():
    print("NOTE %s: %d, smallest x=%s y=%s" % (k, n, *(hex(v) if v < 2**200 else "%d digits" % bits(v) for v in c[2:4])))
allowed = {"mul emission: a word of the ranges is not read (a factor is 0)", "xor emission: a digit outside the ranges turns true into false", "and emission: a digit outside the ranges turns true into false"}
if fixed: allowed = {k for k in allowed if not k.startswith("mul")}
if set(notes) - allowed: print("UNEXPECTED NOTE", sorted(set(notes) - allowed)); bad += 1
print("cases %d, differences %d" % (len(cases), bad))
sys.exit(1 if bad else 0)

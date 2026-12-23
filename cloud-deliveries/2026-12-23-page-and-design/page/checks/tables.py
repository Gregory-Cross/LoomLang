"""tables.py [FAULT] : tables S, R and digits of the page of seven, and the division schedule, against plain integers.
All pairs of numbers of up to N digits. FAULT is 1, 2 or 3: a planted fault, which must be reported."""
import sys, collections
F = int(sys.argv[1]) if len(sys.argv) > 1 else 0
bits = lambda x: max(1, x.bit_length()); bad = collections.Counter(); done = collections.Counter()
def need(ok, what):
    done[what] += 1
    if not ok: bad[what] += 1
N = 7; got = collections.defaultdict(set); I = lambda l, u: set(range(l, u + 1))
OPS = {"add": lambda x, y: x + y, "sub": lambda x, y: max(0, x - y), "mul": lambda x, y: x * y, "and": lambda x, y: x & y, "or": lambda x, y: x | y, "xor": lambda x, y: x ^ y}
for x in range(1 << N):
    for y in range(1 << N):
        a, b = bits(x), bits(y)
        for o, f in OPS.items(): got[o, a, b].add(bits(f(x, y)))
        if y and a >= b: q, r = divmod(x, y); got["div", a, b].add(3 + bits(q) + bits(r))
        if y < 1 << 4: got["shl", a, b].add(bits(x << y))
        if b <= bits(a): got["shr", a, b].add(bits(x >> y))
        elif x >> y: bad["far shift is not 0"] += 1
for (o, a, b), s in got.items():
    m, lo = max(a, b), min(a, b); L, U = (0 if b == 1 else 2 ** (b - 1)), 2 ** b - 1
    S = {"add": {a + 1} if a == b >= 2 else {m, m + 1},
         "sub": I(1, 1) if a < b else I(1, max(1, a - 1)) if a == b else I(1, a) if a == b + 1 else {a - 1, a},
         "mul": {1, m} if lo == 1 else {a + b - 1, a + b}, "and": {a} if a == b else I(1, lo), "or": {m}, "xor": {m} if a != b else I(1, max(1, a - 1)),
         "shl": I(a + L, a + U) if a >= 2 else I(1, 2) if b == 1 else {1} | I(1 + L, 1 + U), "shr": I(max(1, a - U), max(1, a - L)),
         "div": {a + 4} if b == 1 else I(5, a + 4)}[o]
    if F == 1 and o == "xor" and a == b: S = I(1, a)
    R = {"add": m + 1, "sub": a, "mul": a + b, "and": lo, "or": m, "xor": m, "shl": a + U, "shr": max(1, a - L), "div": a + 4}[o]
    need(s <= S if o == "div" else s == S, "S of " + o); need(max(s) <= R, "R covers c, " + o)
loose = sorted((a, b) for (o, a, b), s in got.items() if o == "div" and b > 1 and s != I(5, a + 4))
# the schedule of DIVISION-PRICE, section 1, step by step
for n in range(1 << N):
    for d in range(1, 1 << N):
        a, b = bits(n), bits(d)
        if a < b: continue
        B, K = b + 1, a - b + 1; acts = skipped = 0; wq = wr = None; q = 0
        s = [0] * B
        for i in range(b - 2, -1, -1): s[i] = n >> i + K & 1
        acts += B; reads = collections.Counter()
        for k in range(K - 1, -1, -1):
            need(s[B - 1] == 0, "the top place of the buffer is 0 before a shift")
            s = [n >> k & 1] + s[:-1]; acts += B
            v = sum(z << i for i, z in enumerate(s)); acts += B; reads["compare"] += 1
            if v >= d + (F == 2): v -= d; s = [v >> i & 1 for i in range(B)]; x = 1; reads["subtract"] += 1
            else: x = 0; skipped += B
            acts += B; q = 2 * q + x; acts += 1
            if wq is None and (x or k == 0): wq = k + 1
        for i in range(b - 1, -1, -1):
            acts += 1
            if wr is None and (s[i] or i == 0): wr = i + 1
        r = sum(z << i for i, z in enumerate(s))
        NN = 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3 + (F == 3)
        need((q, r) == divmod(n, d), "schedule gives q and r"); need((wq, wr) == (bits(n // d), bits(n % d)), "widths noted")
        need(2 * acts + 3 == NN, "two passes and the pair are N actions"); need(2 * skipped == 2 * B * (K - bin(n // d).count("1")), "skipped actions")
        need((reads["subtract"] > 0) == (n >= d), "subtract sweep if q > 0")
        p = bits(2 * (a + b + 2)); need(max(K, b, 2, a + 4, 13) < 2 ** p, "fields fit")
# the count behind R+1 for and, or, xor
for (o, a, b), s in got.items():
    if o in ("and", "or", "xor"):
        t = min(a, b) if o == "and" else max(a, b)
        for c in s: need((t - c + 1) + c == t + 1, "size pass and emission visit R+1 places")
print("widths a,b with division widths that never occur in 5..R:", len(loose), "smallest", loose[:1]); print(sum(done.values()), "checks,", sum(bad.values()), "wrong", dict(bad))
sys.exit(bool(bad))

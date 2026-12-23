"""a4_nat.c by itself against Python and the tables of the edition (dot/0415, E4-b).   python3 -B nat_test.py RUNTIME_DIR WORK [FAULT] [-O2]
FAULT: a number or 'all' of PLANTS below, planted into the text of a4_nat.c first; then a difference is wanted."""
import ctypes, itertools, random, subprocess, sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
MUL, DIV, SHL, SHR, AND, OR, XOR = range(7)
NAMES = "mul divmod shl shr and or xor".split()
COLUMN, DIVIDEND, COMPARE, SUBTRACT, REMAINDER, AMOUNT, ZERO_TEST, COPY = range(8)
QUOTED, CERTIFIED, CAPACITY = range(3)
PAIR, INTERVAL, POINT = range(3)
M = 2**64 - 1
bits = lambda n: max(1, n.bit_length())
PLANTS = [
    ("first correction left out", "(r<<32|third)) --g;", "(r<<32|third)) (void)0;"),
    ("first correction also at equality", "g*f>(r<<32|third)", "g*f>=(r<<32|third)"),
    ("first correction ignores r>=B", "if (r<=UINT32_MAX && g*f", "if (g*f"),
    ("no adding back", "if (next<carry) {", "if (0) {"),
    ("adding back keeps the digit", "            --g;\n            carry=0;", "            carry=0;"),
    ("guess when the head is the divisor's", "s[N-1]==e ? UINT32_MAX : head/e", "head/e"),
    ("third word of a two-word divisor", "third=N>2 ? s[N-3] : next", "third=N>2 ? s[N-3] : 0"),
    ("product's carry into the high word", "high+=low<v;", ""),
    ("remainder's width with the moved zeros", "32*i+width(s[i])-k : 1", "32*i+width(s[i]) : 1"),
    ("shift right across a word", "s ? padded(x,j+k+1) : 0", "s>1 ? padded(x,j+k+1) : 0"),
    ("borrow of the subtraction", "carry=(v>>32)+(old<(uint32_t)v);", "carry=(v>>32);"),
    ("shift left's lower neighbour", "(j>k ? padded(x,j-k-1) : 0)", "(j>k+1 ? padded(x,j-k-1) : 0)"),
    ("certificate one late", "b-2>=grant", "b-2>grant"),
    ("limit of a division", "K>SIZE_MAX/8/B", "K>SIZE_MAX/2/B"),
    ("limit of a product", "a>SIZE_MAX/4/b", "a>SIZE_MAX/b"),
]


def build(runtime, work, plant=None, opt="-O1"):
    text = (Path(runtime) / "a4_nat.c").read_text()
    if plant is not None:
        _, old, new = PLANTS[plant]
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    at = Path(work) / f"nat-{'x' if plant is None else plant}{opt}"
    at.mkdir(parents=True, exist_ok=True)
    (at / "a4_nat.c").write_text(text)
    so = at / "nat.so"
    subprocess.run(["gcc", "-std=c11", opt, "-shared", "-fPIC", "-DA4_WATCH", "-I", str(runtime), "-o", str(so), str(at / "a4_nat.c"),
                    str(HERE / "nat_drive.c"), f"{runtime}/m1_nat.c", f"{runtime}/a1_nat.c"], check=True)
    return ctypes.CDLL(str(so))


def limbs(v):
    n = (bits(v) - 1) // 32 + 1
    return (ctypes.c_uint32 * n).from_buffer_copy(v.to_bytes(4 * n, "little")), n


value = lambda z, n: int.from_bytes(bytes(memoryview(z).cast("B")[:4 * n]), "little")


def model(op, a, b, zero, grant):
    """The quote by the tables, in whole numbers. None beyond the limits that a4_nat.h names."""
    m, t = max(a, b), min(a, b)
    if op == SHL and b >= grant + 2:
        return "certified"
    if m > M // 64:
        return None
    p, row, c = bits(2 * (a + b + 2)), 0, 0
    if op == MUL:
        if a * b > M // 4: return None
        R, T, g = a + b, 8 * p, 2 * (a * b + a + b)
        S = (PAIR, 1, m) if t == 1 else (PAIR, a + b - 1, a + b)
    elif op == DIV:
        if zero: row, R, T, g, c, S = 1, 3, 0, 1, 3, None
        elif a < b: row, R, T, g, c, S = 2, a + 4, 8 * p, 2 * (a + 4), a + 4, None
        else:
            B, K = b + 1, a - b + 1
            if B * K > M // 8: return None
            row, R, T, g = 3, a + 4, b + 1 + 8 * p, 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
            S = (INTERVAL, a + 4, a + 4) if b == 1 else (INTERVAL, 5, R)
    elif op == SHL:
        if b > 62: return None
        L, U = (0 if b == 1 else 2**(b - 1)), 2**b - 1
        R = a + U; p = bits(2 * (R + 2)); T = 4 * p; g = b + 1 + R
        S = (INTERVAL, a + L, a + U) if a >= 2 else (INTERVAL, 1, 2) if b == 1 else (POINT, 1 + L, 1 + U)
    elif op == SHR:
        p = bits(2 * (a + 2)); T = 4 * p
        if b > bits(a): R, g, S = 1, 1, (INTERVAL, 1, 1)
        else:
            L, U = (0 if b == 1 else 2**(b - 1)), 2**b - 1
            R = max(1, a - L); g = b + R; S = (INTERVAL, max(1, a - U), max(1, a - L))
    else:
        R = t if op == AND else m; T = 4 * p; g = R + 1
        S = {AND: (PAIR, a, a) if a == b else (INTERVAL, 1, t), OR: (PAIR, m, m), XOR: (PAIR, m, m) if a != b else (INTERVAL, 1, max(1, a - 1))}[op]
    return row, p, R, T, g, a + b + R + T + g, c, S


def ranges(op, x, y, a, b, c, row):
    """(size, emission) by the table of digits read: (operand, first, last, sweep)."""
    if op == MUL: return [(1, 0, a - 1, COLUMN), (2, 0, b - 1, COLUMN)], [(1, 0, min(a, c) - 1, COLUMN), (2, 0, min(b, c) - 1, COLUMN)]
    if op == DIV:
        if row == 2: return [], [(1, a - 1, 0, REMAINDER)]
        one = [(1, a - 1, 0, DIVIDEND), (2, b - 1, 0, COMPARE)] + ([(2, 0, b - 1, SUBTRACT)] if x // y else [])
        return one, one
    if op == SHL: return [(2, b - 1, 0, AMOUNT)] + ([(1, 0, 0, ZERO_TEST)] if a == 1 else []), [(1, 0, a - 1, COPY)] if x else []
    if op == SHR: return [] if b > bits(a) else [(2, b - 1, 0, AMOUNT)], [(1, y, a - 1, COPY)] if y < a else []
    t = min(a, b) if op == AND else max(a, b)
    return ([(k, min(t, v) - 1, c - 1, COLUMN) for k, v in ((1, a), (2, b)) if min(t, v) >= c], [(k, 0, min(c, v) - 1, COLUMN) for k, v in ((1, a), (2, b))])


ANSWER = {MUL: lambda x, y: x * y, SHL: lambda x, y: x << y, SHR: lambda x, y: x >> y if y < 10**9 else 0, AND: int.__and__, OR: int.__or__, XOR: int.__xor__}


class Judge:
    def __init__(self, lib):
        self.lib, self.count, self.bad = lib, collections.Counter(), []
        self.out, self.z, self.r, self.t = (ctypes.c_uint64 * 100)(), (ctypes.c_uint32 * 8200)(), (ctypes.c_uint32 * 8200)(), (ctypes.c_ubyte * 16384)()
        lib.drive.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t] + [ctypes.c_void_p] * 4
        lib.price.argtypes = [ctypes.c_int, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_int, ctypes.c_size_t, ctypes.c_void_p]

    def quote(self, op, a, b, zero, grant, out):
        m = model(op, a, b, zero, grant)
        if m is None: return "" if out[0] == CAPACITY else "no capacity"
        if m == "certified": return "" if out[0] == CERTIFIED and out[2] == a and out[3] == b and out[10] == (POINT if a == 1 else INTERVAL) else "no certificate"
        row, p, R, T, g, w, c, S = m
        if w > M: return "the model itself passes a word"
        got = (out[1], out[4], out[5], out[6], out[7], out[8], out[9], None if c else (out[10], out[11], out[12]))
        want = (row, p, R, T, g, w, c, None if c else S)
        return "" if out[0] == QUOTED and got == want else f"quote {got} for {want}"

    def one(self, op, x, y, grant=60):
        X, nx = limbs(x); Y, ny = limbs(y); o = self.out
        self.lib.drive(op, X, nx, Y, ny, grant, o, self.z, self.r, self.t)
        a, b = bits(x), bits(y)
        fault = self.quote(op, a, b, y == 0, grant, o)
        way = NAMES[op] + ("" if op != DIV else "/zero" if y == 0 else "/short" if a < b else "/funded")
        if o[0] != QUOTED: way += " " + ("certified" if o[0] == CERTIFIED else "capacity")
        self.count[way] += 1
        if not fault and o[0] == QUOTED and not (op == DIV and y == 0) and o[14] <= 32 * 4095:
            if op == DIV:
                q, r = divmod(x, y); c = 3 + bits(q) + bits(r)
                ok = o[14] == bits(q) and o[15] == bits(r) and o[16] and value(self.z, o[17]) == q and value(self.r, o[18]) == r and o[18] == (bits(r) - 1) // 32 + 1
            else:
                q = ANSWER[op](x, y); c = bits(q)
                ok = o[14] == c and o[16] and value(self.z, o[17]) == q
            ok = ok and o[17] == (bits(q) - 1) // 32 + 1 and (o[1] == 2 or c in range(o[11], o[12] + 1) or o[10] == POINT and c == 1)
            if not ok: fault = f"answer: widths {o[14]} {o[15]}, said {o[16]}"
            want = ranges(op, x, y, a, b, c, o[1])
            got = [[tuple(o[21 + 5 * i:25 + 5 * i]) for i in range(o[19]) if o[20 + 5 * i] == k] for k in (0, 1)]
            if [list(w) for w in want] != got: fault = fault or f"ranges {got} for {want}"
            for k in (0, 1):  # a word that is read holds a digit of a range of the same pass
                for j in (1, 2):
                    allowed = {w for (pos, f, l, _) in want[k] if pos == j for w in range(min(f, l) // 32, max(f, l) // 32 + 1)}
                    base = 8192 * k + 4096 * (j - 1)
                    n = nx if j == 1 else ny
                    read = {i for i in range(n) if self.t[base + i]}
                    if not read <= allowed: fault = fault or f"pass {k} reads words {sorted(read - allowed)} of operand {j} outside its ranges"
        if value(X, nx) != x or value(Y, ny) != y: fault = "an operand was changed"
        if fault: self.bad.append((bits(x) + bits(y), NAMES[op], x, y, grant, fault))
        return not fault


def corrections(x, y):
    """Which corrections does Algorithm D with one test make here? A model of my own: (first, second, head equal, big rest) counted."""
    B, n = 2**32, (bits(y) - 1) // 32 + 1
    k = 32 * n - bits(y); u, d = x << k, y << k
    e, f = d >> 32 * (n - 1), d >> 32 * (n - 2) & (B - 1)
    hit, rest = [0, 0, 0, 0, 0], 0
    for j in reversed(range((bits(u) - 1) // 32 + 1)):
        rest = rest * B + (u >> 32 * j & (B - 1))
        head = rest >> 32 * (n - 1); g = B - 1 if head >> 32 == e else head // e; r = head - g * e
        hit[2] += head >> 32 == e; hit[3] += r >= B
        first = r < B and g * f > (r << 32 | rest >> 32 * (n - 2) & (B - 1))
        g -= first; second = g * d > rest; g -= second
        hit[0] += first; hit[1] += second; hit[4] += first and second
        rest -= g * d; assert 0 <= rest < d and g < B
    return hit


def guesses(r, n):
    """Divisions whose quotient digits need the corrections: a divisor with a small high half and full words below, remainders at both ends."""
    B = 2**32
    for _ in range(n):
        N = r.choice([2, 2, 3, 3, 4, 7]); k = r.randrange(32)
        top = r.choice([2**31, 2**31, 2**31 + 1, B - 1, r.randrange(2**31, B)])
        low = [r.choice([0, 1, B - 1, B - 2, 2**31, r.randrange(B)]) for _ in range(N - 1)]
        d = top
        for w in low: d = d * B + w
        d >>= k
        q = 0
        for _ in range(r.randint(1, 4)): q = q * B + r.choice([0, 1, B - 1, B - 2, 2**31, r.randrange(B)])
        rest = r.choice([0, 1, d - 1, d - 2, r.randrange(d), max(0, d - r.randrange(1, B)), d - (d >> 32) - 1])
        yield q * d + max(0, min(rest, d - 1)), d


def run(lib, big=1):
    J, r = Judge(lib), random.Random(20261223)
    small = range(20)
    for op in range(7):
        for x, y in itertools.product(small, small): J.one(op, x, y)
    edges = [w for e in (31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 129, 1023, 1024, 1025) for w in (2**e - 1, 2**e, 2**e + 1)] + [0, 1, 2, 3]
    amounts = [0, 1, 2, 30, 31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 129, 1022, 1023, 1024, 1025, 1026, 2047, 2048]
    for x, y in itertools.product(edges, edges):
        for op in (MUL, DIV, AND, OR, XOR): J.one(op, x, y)
    for x in edges:
        for y in amounts + [bits(x) + i for i in (-2, -1, 0, 1) if bits(x) + i >= 0]:
            J.one(SHL, x, y); J.one(SHR, x, y)
        for y in edges:
            if y > 2048: J.one(SHR, x, y); J.one(SHL, x, y, 20); J.one(SHL, x, y, bits(y) - 2); J.one(SHL, x, y, bits(y) - 1)
    for _ in range(4000 * big):
        a, b = (r.choice([1, 31, 32, 33, 63, 64, 65, 96, 97, 160, 320, 700]) + r.choice([-1, 0, 0, 1]) for _ in "xy")
        shape = lambda w: r.choice([r.getrandbits(w), 2**w - 1, 1 << max(0, w - 1), (2**w - 1) ^ r.getrandbits(max(1, w // 2)), (1 << w) - (1 << w // 2)]) if w > 0 else 0
        x, y = shape(a), shape(b)
        for op in (MUL, DIV, AND, OR, XOR): J.one(op, x, y)
        J.one(XOR, x, x ^ r.getrandbits(r.randint(1, a + 1))); J.one(AND, x, r.getrandbits(a + 1) << 40)
        y = r.choice([r.randrange(2 * bits(x) + 70), bits(x) - 1, 32 * r.randrange(20), 32 * r.randrange(1, 20) - 1])
        J.one(SHL, x, y); J.one(SHR, x, y)
    hits = collections.Counter()
    for x, d in guesses(r, 6000 * big):
        J.one(DIV, x, d)
        if x >= d:
            for i, h in enumerate(corrections(x, d)): hits["first,second,equal heads,rest beyond a word,both in one digit".split(",")[i]] += h
    # the quotes alone: widths that no memory holds, around each limit
    root = 2**31
    wide = [1, 2, 3, 61, 62, 63, 64, 65, 2**29, root - 1, root, root + 1, 2**33, M // 64 - 1, M // 64, M // 64 + 1, M // 4, M - 1, M]
    out = J.out
    pairs = list(itertools.product(wide, wide)) + [(M // 4 // b + i, b) for b in (17, 1000, 2**20 + 7, root - 5) for i in (-1, 0, 1)]
    pairs += [(M // 8 // (b + 1) + b - 1 + i, b) for b in (3, 17, 1000, 2**20 + 7, 2**28 + 3) for i in (-1, 0, 1, 2)]
    for op in range(7):
        for a, b in pairs:
            for grant in (1, 2, 60, 61, 62, 63, 64, 2**40):
                lib.price(op, a, b, 0, grant, out); f = J.quote(op, a, b, False, grant, out); J.count["quote alone"] += 1
                if f: J.bad.append((a + b, "price " + NAMES[op], a, b, grant, f))
            if op == DIV:
                lib.price(op, a, b, 1, 1, out); f = J.quote(op, a, b, True, 1, out)
                if f: J.bad.append((a + b, "price zero", a, b, 1, f))
    return J, hits


def mistakes(lib):
    """Destinations, widths, shifts and rows that do not belong to the operands. true must mean: the number is right."""
    r, count, bad = random.Random(7), collections.Counter(), []
    lib.misuse.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p] + [ctypes.c_size_t] * 5 + [ctypes.c_int] * 2 + [ctypes.c_void_p] * 2
    for _ in range(20000):
        op = r.randrange(7); x, y = (r.getrandbits(r.choice([1, 2, 31, 32, 33, 64, 65, 100])) for _ in "xy")
        if op in (SHL, SHR): y = r.randrange(130)
        X, nx = limbs(x); Y, ny = limbs(y)
        z, z2 = (ctypes.c_uint32 * 64)(), (ctypes.c_uint32 * 64)()
        q, rest = (divmod(x, y) if y else (0, 0)) if op == DIV else (ANSWER[op](x, y), 0)
        words = lambda v: (bits(v) - 1) // 32 + 1
        near = lambda n: max(1, n + r.choice([0, 0, 0, -1, 1, 2]))
        width, amount, zero, row = near(bits(q)), max(0, y + r.choice([0, 0, 0, -1, 1, 32, -32, bits(x)])), int(q == 0) if r.random() < .8 else r.randrange(2), r.choice([1, 2, 3, 3, 0])
        zw, rw, scratch = r.choice([near(words(q)), (width - 1) // 32 + 1]), near(words(rest)), r.random() < .9
        said = lib.misuse(op, row, X, nx, Y, ny, zw, rw, width, amount, zero, scratch, z, z2)
        said &= 1
        right = value(z, zw) == q and zw == words(q) and (op != DIV or value(z2, rw) == rest and rw == words(rest))
        beyond = any(z[zw:]) or any(z2[rw:])
        if op in (SHL, SHR) and said and not right:  # a shift of the same x by another amount, told consistently, is another right answer
            other = ANSWER[op](x, amount); right = value(z, zw) == other and zw == words(other)
        few = op in (AND, OR, XOR) and width < bits(q)  # the header says that a width which is too small can pass
        count[NAMES[op], "taken" if said else "refused", "right" if right else "not right"] += 1
        if beyond or said and not right and not few: bad.append((NAMES[op], x, y, zw, rw, width, amount, zero, row))
    return count, bad


def main():
    runtime, work = sys.argv[1:3]
    rest = sys.argv[3:]; opt = next((o for o in rest if o.startswith("-O")), "-O1"); rest = [o for o in rest if not o.startswith("-O")]
    if not rest:
        J, hits = run(build(runtime, work, None, opt), 12)
        print(opt, sum(J.count.values()), "cases", dict(J.count)); print("corrections reached:", dict(hits))
        J.bad.sort(key=lambda b: b[0]); print("WRONG:", len(J.bad)); [print("  ", b[1:]) for b in J.bad[:8]]
        count, bad = mistakes(build(runtime, work, None, opt))
        print("a caller's mistakes:", {" ".join(k): v for k, v in sorted(count.items())}); print("taken and wrong:", len(bad), bad[:3])
        sys.exit(bool(J.bad or bad))
    for k in range(len(PLANTS)) if rest[0] == "all" else [int(rest[0])]:
        p = subprocess.run([sys.executable, "-B", __file__, runtime, work, "one", str(k)], capture_output=True, text=True) if rest[0] == "all" else None
        if p: print(p.stdout.strip() or "ENDED " + str(p.returncode)); continue
if __name__ == "__main__":
    if sys.argv[3:4] == ["one"]:
        k = int(sys.argv[4]); J, _ = run(build(sys.argv[1], sys.argv[2], k)); J.bad.sort(key=lambda b: b[0])
        print(f"{len(J.bad):6} wrong  {PLANTS[k][0]}" + (f": smallest {J.bad[0][1]} {J.bad[0][2]} {J.bad[0][3]}: {J.bad[0][5][:90]}" if J.bad else "  NOT SEEN"))
    else: main()

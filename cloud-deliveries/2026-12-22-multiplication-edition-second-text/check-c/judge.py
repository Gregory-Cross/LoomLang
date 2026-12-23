"""What driver.c must print, from Python integers and the pages' formulas alone, and the operands to ask for. Nothing here calls C.

A corpus is a list of (check, line in, line out). `check` names the family.
"""
import collections
import itertools
import random

MUL, DIVMOD, SHL, SHR, AND, OR, XOR = range(7)
NAMES = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
ONE, ZERO_DIVISOR, SHORT, FUNDED = range(4)
COLUMN, DIVIDEND, COMPARE, SUBTRACT, REMAINDER, AMOUNT, ZERO_TEST, COPY = range(8)
PAIR, INTERVAL, POINT_INTERVAL = range(3)
B32 = 2 ** 32
BUILT = 200000


def bits(n): return n.bit_length() or 1


def limit(op, a, b, zero, D):
    """The limits as a4_nat.h names them, for a size_t of D digits."""
    M = 2 ** D - 1
    return (max(a, b) > M // 64 or op == MUL and a * b > M // 4 or op == SHL and b > D - 2
            or op == DIVMOD and not zero and a >= b and (a - b + 1) * (b + 1) > M // 8)


def price(op, a, b, zero, grant, D):
    """The line of a price. The schedules are summed pass by pass here, not taken in the closed form of the C text."""
    m = max(a, b)
    if op == SHL and b >= grant + 2:
        return "CERTIFIED %d %d %d %d" % (a, b, m, POINT_INTERVAL if a == 1 else INTERVAL)
    if limit(op, a, b, zero, D):
        return "LIMIT"
    p, row, c, form, lo, hi = bits(2 * (a + b + 2)), ONE, 0, INTERVAL, 0, 0
    if op == MUL:
        R, T, gamma = a + b, 8 * p, 2 * (a * b + a + b)
        form, (lo, hi) = PAIR, (1, m) if min(a, b) == 1 else (a + b - 1, a + b)
    elif op == DIVMOD and zero:
        row, R, T, gamma, c = ZERO_DIVISOR, 3, 0, 1, 3
    elif op == DIVMOD and a < b:
        row, R, T, c = SHORT, 3 + 1 + a, 8 * p, 3 + 1 + a
        gamma = 2 * R
    elif op == DIVMOD:
        cells, rounds = b + 1, a - b + 1
        one_pass = cells + rounds * (cells + cells + cells + 1) + b          # load, (shift, compare, subtract, quotient digit), remainder
        row, R, T, gamma = FUNDED, 3 + rounds + b, cells + 8 * p, one_pass + one_pass + 3
        lo, hi = (a + 4, a + 4) if b == 1 else (5, R)
    elif op == SHL:
        low, high = (0, 1) if b == 1 else (2 ** (b - 1), 2 ** b - 1)
        R = a + high
        p = bits(2 * (R + 2))
        T, gamma, lo, hi = 4 * p, b + 1 + R, a + low, R
        form = POINT_INTERVAL if a == 1 and b > 1 else INTERVAL
    elif op == SHR:
        p = bits(2 * (a + 2))
        if b > bits(a):
            R, gamma, lo, hi = 1, 1, 1, 1
        else:
            low, high = (0, 1) if b == 1 else (2 ** (b - 1), 2 ** b - 1)
            R = max(1, a - low)
            gamma, lo, hi = b + R, max(1, a - high), R
        T = 4 * p
    else:
        R, T, gamma = min(a, b) if op == AND else m, 4 * p, 2 * (m + 1)
        lo, hi = {AND: (a if a == b else 1, min(a, b)), OR: (m, m), XOR: (m, m) if a != b else (1, max(1, a - 1))}[op]
    return "%d %d %d %d %d %d %d %d %d %d %d %d %d" % (row, a, b, m, p, R, T, gamma, a + b + R + T + gamma, c, form, lo, hi)


def value(op, x, y):
    return divmod(x, y) if op == DIVMOD else ({MUL: x * y, AND: x & y, OR: x | y, XOR: x ^ y}[op] if op not in (SHL, SHR) else x << y if op == SHL else x >> y)


def widths(op, x, y):
    if op == DIVMOD:
        return tuple(map(bits, divmod(x, y)))
    return (1 if x == 0 else x.bit_length() + y,) if op == SHL else (bits(value(op, x, y)),)


def ranges(op, x, y):
    """(of the size pass, of the emission), each a list of (position, first, last, sweep)."""
    a, b = bits(x), bits(y)
    if op == MUL:
        s = [(1, 0, a - 1, COLUMN), (2, 0, b - 1, COLUMN)]
        return s, s
    if op == DIVMOD:
        if a < b:
            return [], [(1, a - 1, 0, REMAINDER)]
        s = [(1, a - 1, 0, DIVIDEND), (2, b - 1, 0, COMPARE)] + [(2, 0, b - 1, SUBTRACT)] * (x >= y)
        return s, s
    if op == SHL:
        return [(2, b - 1, 0, AMOUNT)] + [(1, 0, 0, ZERO_TEST)] * (a == 1), [(1, 0, a - 1, COPY)] * (x > 0)
    if op == SHR:
        return [(2, b - 1, 0, AMOUNT)] * (b <= bits(a)), [(1, y, a - 1, COPY)] * (y < a)
    c = widths(op, x, y)[0]
    top = (min if op == AND else max)(a, b) - 1
    return ([(k, min(top + 1, w) - 1, c - 1, COLUMN) for k, w in ((1, a), (2, b)) if min(top + 1, w) >= c],
            [(k, 0, min(c, w) - 1, COLUMN) for k, w in ((1, a), (2, b))])


def runs(them, same):
    """The words in which the digits of the ranges lie, as runs."""
    words = {1: set(), 2: set()}
    for k, first, last, _ in them:
        words[1 if same else k].update(range(min(first, last) // 32, max(first, last) // 32 + 1))
    out = ""
    for k in (1, 2):
        w = sorted(words[k])
        while w:
            n = 1
            while n < len(w) and w[n] == w[0] + n:
                n += 1
            out += " %d:%d:%d" % (k, w[0], w[n - 1])
            w = w[n:]
    return out


def told(them): return " ; R" + "".join(" %d:%d:%d:%d" % r for r in them)


def show(n): return " %0*x" % (8 * ((bits(n) - 1) // 32 + 1), n)


def answer(op, x, y, grant, same, D, how=0):
    head = price(op, bits(x), bits(y), y == 0, grant, D)
    if not head[0].isdigit() or op == DIVMOD and y == 0:
        return head + " ; kept"
    size, emission = ranges(op, x, y)
    c = widths(op, x, y)
    out = head + " ; C" + "".join(" %d" % n for n in c) + told(size) + " ; T" + runs(size, same)
    if op != DIVMOD and c[0] > BUILT:
        return out + " ; not built ; kept"
    # A zero product is done after word 0 of each operand. It is the one case in which fewer words are touched than told.
    touched = runs([(1, 0, 0, 0), (2, 0, 0, 0)] if op == MUL and 0 in (x, y) else emission, same)
    v = value(op, x, y)
    out += told(emission) + " ; T" + touched + " ; E 1" + "".join(map(show, v if op == DIVMOD else (v,)))
    return out + " ; kept"


def kinds_of_steps(x, y):
    """What Algorithm D meets when it divides x by y: a model in Python of the estimate, to count that the families do reach each branch."""
    n = (bits(y) - 1) // 32 + 1
    if n < 2 or x < y:
        return ()
    k = 32 * n - y.bit_length()
    D, U = y << k, x << k
    e, f = D >> 32 * (n - 1), D >> 32 * (n - 2) & B32 - 1
    s, out = 0, []
    words = (bits(x) - 1) // 32 + 2
    for j in range(words - 1, -1, -1):
        M = s << 32 | U >> 32 * j & B32 - 1
        q, s = divmod(M, D)
        if j > words - 1 - n:
            continue
        head, third = M >> 32 * (n - 1), M >> 32 * (n - 2) & B32 - 1
        capped = head >> 32 == e
        g = B32 - 1 if capped else head // e
        r = head - g * e
        lowered = r < B32 and g * f > (r << 32 | third)
        g -= lowered
        assert g in (q, q + 1) and (not capped or head >> 32 <= e)
        out.append(("estimate capped" if capped else "estimate plain") + (", lowered" if lowered else "") + (", added back" if g > q else ""))
    return out


# ---- operands -------------------------------------------------------------------------------------------------------------------------------------
EDGE = (0, 1, 2, 3, 2 ** 16 - 1, 2 ** 16, 2 ** 31 - 1, 2 ** 31, 2 ** 31 + 1, B32 - 2, B32 - 1)


def number(rng, n, edge=.5):
    w = [rng.choice(EDGE) if rng.random() < edge else rng.getrandbits(32) for _ in range(n)]
    w[-1] = w[-1] or rng.choice(EDGE[1:])
    return sum(v << 32 * i for i, v in enumerate(w))


def division_family(rng, n):
    """Dividends just under or on a multiple of the divisor, for divisors whose lower words are much larger than the two top ones tell.
    There the estimate is one too large after its test, and the sum must be added back."""
    out = []
    for i in range(n):
        N = rng.randint(2, 6)
        e = rng.choice((2 ** 31, 2 ** 31, 2 ** 31 + 1, B32 - 1, B32 - 2, rng.getrandbits(31) | 2 ** 31))
        f = rng.choice((0, 0, 1, B32 - 1, rng.getrandbits(32)))
        rest = 32 * (N - 2)
        low = rng.choice((0, 2 ** rest - 1, max(0, 2 ** rest - 1 - rng.getrandbits(20)), rng.getrandbits(rest) if rest else 0)) if rest else 0
        d = (e << 32 | f) << rest | min(low, 2 ** rest - 1)
        k = rng.choice((0, 0, 1, 17, 31))
        d = max(d >> k, 1)
        q = number(rng, rng.randint(1, 4), .7)
        r = rng.choice((0, d - 1, d - 1, d - 2, rng.randrange(d)))
        out.append((d * q + r, d))
        if i % 5 == 0:                                                       # the top word of the dividend equals that of the divisor: the capped estimate
            out.append((d * B32 ** rng.randint(1, 3) - rng.choice((1, 2, B32, d // 3 + 1)), d))
    return out


def corpus(D, quick=False, seed=1222):
    rng = random.Random(seed + D)
    out, steps = [], collections.Counter()

    def ask(check, op, x, y, grant=10 ** 6, same=0):
        out.append((check, "v %d %d %d %x %x" % (op, grant, same, x, y), answer(op, x, y, grant, same, D)))

    def quote(check, op, a, b, zero=0, grant=10 ** 6):
        out.append((check, "p %d %d %d %d %d" % (op, a, b, zero, grant), price(op, a, b, zero, grant, D)))
    # --- prices
    top = 24 if quick else 131
    for op, a, b in itertools.product(range(7), range(1, top), range(1, top)):
        quote("price: small widths", op, a, b)
        if op == DIVMOD and b == 1:
            quote("price: small widths", op, a, 1, 1)
    M = 2 ** D - 1
    near = sorted({v for e in range(1, D + 1) for v in (2 ** e - 2, 2 ** e - 1, 2 ** e, 2 ** e + 1, 2 ** e // 3) if 0 <= v <= M} | {M // 64 + i for i in (-1, 0, 1)} | {0})
    near = near[::3] + [M // 64, M // 64 + 1] if quick else near
    for op, a, b in itertools.product(range(7), near, near):
        if a and b:
            quote("price: machine word edges", op, a, b)
    for op, a, b in itertools.product(range(7), (0, 1, 5), (0, 1, 5)):
        if not a or not b:
            out.append(("price: width 0 refused", "p %d %d %d 0 9" % (op, a, b), "LIMIT"))
    for _ in range(300 if quick else 4000):                                 # beside the limits of ab and of KB
        b = max(1, rng.getrandbits(rng.randint(1, D - 7)))
        for i in (-1, 0, 1):
            for op, a in ((MUL, M // 4 // b + i), (DIVMOD, M // 8 // (b + 1) + b - 1 + i)):
                if 1 <= a <= M // 64 + 1:
                    quote("price: beside the limits", op, a, b)
        a = b + rng.randint(0, 9)                                           # long, and nearly as long: the shorter schedule makes these affordable
        quote("price: beside the limits", DIVMOD, a, b)
    for a, b, grant in itertools.product((1, 2, 90, M // 64, M // 64 + 1), range(1, D + 9), range(1, 70)):
        quote("price: certificates", SHL, a, b, 0, grant)
    # --- values
    n = 24 if quick else 64
    for x, y in itertools.product(range(n), repeat=2):
        for op in (MUL, DIVMOD, AND, OR, XOR, SHR):
            ask("small operands", op, x, y)
        ask("small operands", SHL, x, y)
    each = (MUL, DIVMOD, AND, OR, XOR)
    for i in range(300 if quick else 5000):
        x, y = number(rng, rng.randint(1, 9)), number(rng, rng.randint(1, 6))
        ops = (each + (SHR,))
        for op in ops if i % 3 == 0 else (rng.choice(ops),):
            ask("words at their edges", op, x, y)
        near2 = [max(0, (1 << rng.randint(0, 200)) + rng.randint(-2, 2)) for _ in range(2)]
        ask("beside powers of two", rng.choice(each), *near2)
        close = x ^ rng.getrandbits(rng.randint(1, 70))                     # XOR and AND with a high run of equal digits
        for op in (AND, OR, XOR, DIVMOD):
            ask("equal but for low digits", op, x, close)
        ask("equal operands, two naturals", rng.choice(each), x, x)
        w = [rng.getrandbits(bits(x)) for _ in range(2)]                    # no common digit: AND scans down to a low word or to column 0
        ask("disjoint digits", AND, 1 << bits(x) | w[0] & w[1], 1 << bits(x) + 1 | w[0] & ~w[1])
        k = bits(x) + rng.randint(1, 200)
        ask("products beside a power of two", MUL, x, (1 << k) // max(x, 1) + rng.randint(0, 1))
    for x, y in division_family(rng, 300 if quick else 9000):
        ask("divisions by the add-back family", DIVMOD, x, y)
        steps.update(kinds_of_steps(x, y))
    for i in range(12 if quick else 160):
        x, y = (number(rng, rng.randint(1, 400), rng.choice((0, .5, 1))) for _ in range(2))
        for op in each:
            ask("up to 400 words", op, max(x, y), min(x, y))
            if op == DIVMOD:
                ask("up to 400 words", op, min(x, y), max(x, y))
        z = rng.randrange(bits(x) + 40)
        ask("up to 400 words", SHR, x, z), ask("up to 400 words", SHL, x, rng.randrange(20000))
    for x in [0, 1, 2, 3, 5, B32 - 1, B32, B32 ** 3 - 1, B32 ** 3] + [number(rng, rng.randint(1, 40)) for _ in range(40 if quick else 600)]:
        for op in each:
            ask("one natural twice", op, x, x, same=1)
        for op in each:
            ask("a zero operand", op, 0, x), ask("a zero operand", op, x, 0)
    for x in (0, 1, 3, 9, 33):
        ask("one natural twice", SHL, x, x, same=1), ask("one natural twice", SHR, x, x, same=1)
    values = [0, 1, 2, 5, B32 - 1, B32, 2 ** 63, B32 ** 3 - 1, B32 ** 5, int("5a" * 21, 16)] + [number(rng, rng.randint(1, 7)) for _ in range(4 if quick else 40)]
    for x in values:
        a = bits(x)
        for y in sorted({32 * i + d for i in range(0, 9) for d in (-1, 0, 1)} | {a + d for d in (-2, -1, 0, 1, 2)} | set(range(0, 0 if quick else 70))):
            if y >= 0:
                ask("shifts", SHL, x, y), ask("shifts", SHR, x, y)
        for y in (2 ** bits(a) - 1, 2 ** bits(a), 65535, 65536, 99991, 2 ** 40, 2 ** 100 + 1, B32 ** 9):
            ask("shifts", SHR, x, y)
        for y in (65535, 65536, 2 ** 20 + 3, 2 ** (D - 6) + 5, 2 ** (D - 2) - 1, 2 ** (D - 2)):  # sized; built up to BUILT digits
            ask("shifts", SHL, x, y)
        ask("shifts", SHL, x, B32 ** 9, 200)                                # certified
    for _ in range(100 if quick else 3000):
        x = rng.getrandbits(rng.randint(1, 1500))
        ask("shifts", SHL, x, rng.randint(0, 1600)), ask("shifts", SHR, x, rng.randint(0, 1600))
    # --- misuse: the emission must answer false and tell no range
    def misuse(check, op, how, x, y, ok=False):
        right = answer(op, x, y, 10 ** 6, 0, D)
        if not ok:
            head, _, _ = right.rpartition(" ; R")
            right = head + " ; R ; T ? ; E 0 ; kept"
        out.append((check, "m %d %d %x %x" % (op, how, x, y), right))
    pairs = [(rng.getrandbits(rng.randint(1, 300)), rng.getrandbits(rng.randint(1, 200))) for _ in range(60 if quick else 500)] + [(0, 0), (0, 7), (7, 0), (3, 5), (5, 2)]
    for x, y in pairs:
        for op in range(7):
            y0 = y % 300 if op in (SHL, SHR) else y
            if op == DIVMOD and not y0:
                continue
            c = widths(op, x, y0)
            misuse("misuse: destination a word too long", op, 1, x, y0)
            if c[0] > 32:
                misuse("misuse: destination a word too short", op, 2, x, y0)
            if op == DIVMOD:
                misuse("misuse: remainder a word too long", op, 3, x, y0)
                if c[1] > 32:
                    misuse("misuse: remainder a word too short", op, 4, x, y0)
                funded = bits(x) >= bits(y0)
                if funded:
                    misuse("misuse: no scratch", op, 5, x, y0)
                    misuse("misuse: row short for a funded one", op, 6, x, y0)
                else:
                    misuse("misuse: row funded for a short one", op, 9, x, y0)
                    misuse("a short row ignores its scratch", op, 12, x, y0, True)
                for how in (7, 8):
                    misuse("misuse: a row that forms no number", op, how, x, y0)
            if op in (AND, OR, XOR):
                misuse("misuse: wrong width told", op, 10, x, y0)
                if c[0] > 1:
                    misuse("misuse: wrong width told", op, 11, x, y0)
    return out, steps


FIELDS = {"C": "width", "R": "range", "T": "touched words", "E": "value or answer"}


def differs(line, got, want, watch=True):
    """None, or the name of the first field that differs. `T ?` asks for nothing: the words touched before a refusal are not judged."""
    g, w = got.split(" ; "), want.split(" ; ")
    phase = 0
    for i, (u, v) in enumerate(itertools.zip_longest(g, w, fillvalue="")):
        if v == "T ?" or v[:1] == "T" and not watch and u == "T -":
            continue
        phase += v[:1] == "R"
        if u != v:
            return "price" if i == 0 and line[0] != "m" else ("" if v[:1] not in "RT" else "size " if phase == 1 else "emission ") + FIELDS.get(v[:1], "end of the line")
    return None


def sets_against_values(most=6):
    """Which members of the set in a quote occur? By trying all operands of widths up to `most` (shift amounts up to 5 digits)."""
    out = []
    seen = collections.defaultdict(set)
    for op in range(7):
        for x in range(2 ** most):
            for y in range(32 if op in (SHL, SHR) else 2 ** most):
                if op != DIVMOD or y:
                    c = widths(op, x, y)
                    seen[op, bits(x), bits(y)].add(sum(c) + 3 * (op == DIVMOD))
    for (op, a, b), have in sorted(seen.items()):
        line = price(op, a, b, 0, 10 ** 6, 64).split()
        c, form, lo, hi = map(int, line[9:])
        S = {c} if c else {lo, hi} if form == PAIR else set(range(lo, hi + 1)) | ({1} if form == POINT_INTERVAL else set())
        assert have <= S, (NAMES[op], a, b)
        if have != S:
            out.append((NAMES[op], a, b, sorted(S - have)))
    return len(seen), out

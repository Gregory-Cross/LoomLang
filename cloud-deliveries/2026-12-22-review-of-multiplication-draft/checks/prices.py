"""The reviewer's own count of work. Uses only the pages, no file of an author.

Part 1: every pair of NUMBERS of width 1..W (default 7): each stated method is carried out digit by digit, its actions are counted by a
counter that the method itself advances, its answer is compared with Python's, and the count with the scheduled work gamma of the row.
Part 2: every pair of WIDTHS 1..N (default 256): the closed counts of the three division schedules, the three prices, extreme ratios.
Part 3: planted faults; each must be noticed.
Run: python3 -B prices.py [W] [N]"""
import sys
from fractions import Fraction as F

bits = lambda x: max(1, x.bit_length())
dig = lambda x, i: x >> i & 1
P = lambda a, b: bits(2 * (a + b + 2))


class Count:
    def __init__(s): s.done = s.skipped = 0
    def go(s, n=1): s.done += n
    def skip(s, n): s.skipped += n
    reserved = property(lambda s: s.done + s.skipped)


# ---- the methods. Each takes numbers and a counter, returns the answer. ----
def mul(x, y, k, short_carry=False):
    """MUL.md: binary product columns, twice. One action for each digit pair, one for each column's output digit."""
    a, b = bits(x), bits(y)
    for sweep in range(2):
        carry = z = 0
        for c in range(a + b):
            for i in range(max(0, c - b + 1), min(a, c + 1)):
                carry += dig(x, i) & dig(y, c - i); k.go()
            assert carry < 2 ** P(a, b)                      # the field "column sum" holds it
            z |= (carry & 1) << c; carry >>= 1; k.go()
            if short_carry: carry &= 1
        assert carry == 0 or short_carry
    return z


def rounds(s, d, x, top, B, k):
    """`top` rounds of the rolling remainder: shift B, compare B, subtract B (held even if not used), one quotient update."""
    q = 0
    for i in range(top - 1, -1, -1):
        s = 2 * s + dig(x, i); assert s < 2 ** B; k.go(B)
        k.go(B)
        if s >= d: s -= d; k.go(B); q = 2 * q + 1
        else: k.skip(B); q = 2 * q
        k.go()
    return q, s


def div_page(x, d, k):
    """DIVMOD.md: clear, a rounds, the low remainder positions; tuple cells in the second pass."""
    a, b, B = bits(x), bits(d), bits(d) + 1
    for sweep in range(2):
        k.go(B); q, s = rounds(0, d, x, a, B, k); k.go(min(a, b))
    k.go(3)
    return q, s


def div_load(x, d, k, separate_clear):
    """The first b-1 digits are put into the buffer at once, then K = a-b+1 rounds. separate_clear: the draft's way, clear and then load."""
    a, b, B = bits(x), bits(d), bits(d) + 1; K = a - b + 1
    for sweep in range(2):
        k.go(B + (b - 1 if separate_clear else 0))
        s = x >> K; assert s < d                             # what makes the short way right
        q, s = rounds(s, d, x, K, B, k); k.go(b)
        if separate_clear: k.go(3)                           # the draft counts the tuple cells in both passes
    if not separate_clear: k.go(3)
    return q, s


def bitwise(op, x, y, k):
    f = {"and": lambda u, v: u & v, "or": lambda u, v: u | v, "xor": lambda u, v: u ^ v}[op]
    top = min(bits(x), bits(y)) if op == "and" else max(bits(x), bits(y)); c = 1
    for i in range(top - 1, -1, -1):
        k.go()
        if f(dig(x, i), dig(y, i)): c = i + 1; break
    z = 0
    for i in range(c): z |= f(dig(x, i), dig(y, i)) << i; k.go()
    return z


def shl(x, n, k):
    k.go(bits(n)); k.go(bits(x) == 1)
    k.go(bits(x) + n if x else 1)
    return x << n


def shr(x, n, k):
    if bits(n) <= bits(bits(x)): k.go(bits(n))
    k.go(max(1, bits(x) - n))
    return x >> n


# ---- the rows: scheduled work gamma, and the whole price w ----
def row(op, a, b, way="page"):
    p, m = P(a, b), max(a, b)
    if op == "mul": R, T, g = a + b, 8 * p, 2 * (a * b + a + b)
    elif op == "div":
        B, K = b + 1, a - b + 1; R, T = a + 4, B + 8 * p
        g = {"page": 8 * a * B + 2 * R, "draft": 8 * K * B + 2 * b + 2 * R, "dot": 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3,
             "mine": 8 * K * B + 2 * R}[way]
    elif op in ("and", "or", "xor"): R, T, g = min(a, b) if op == "and" else m, 4 * p, 2 * (m + 1)
    elif op == "shl": R = a + 2 ** b - 1; T, g = 4 * bits(2 * (R + 2)), b + 1 + R
    elif op == "shr":
        by = b > bits(a); R = 1 if by else max(1, a - (0 if b == 1 else 2 ** (b - 1)))
        T, g = 4 * bits(2 * (a + 2)), (0 if by else b) + R
    return g, a + b + R + T + g


def check_numbers(W, methods, rows=row, right=None):
    """Raises AssertionError at the first wrong answer or uncovered action. Returns extremes per method."""
    out = {}
    for name, (op, way, run) in methods.items():
        n = 0; hi = lo = None; tight = 0
        for x in range(2 ** W):
            for y in range(2 ** W):
                if op == "div" and (y == 0 or bits(x) < bits(y)): continue
                if op == "shl" and y > 40: continue
                k = Count(); z = run(x, y, k)
                want = {"mul": lambda: x * y, "div": lambda: divmod(x, y), "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y,
                        "shl": lambda: x << y, "shr": lambda: x >> y}[op]()
                assert z == want, ("answer", name, x, y)
                g, w = rows(op, bits(x), bits(y), way)
                assert k.reserved <= g, ("not covered", name, x, y, k.reserved, g)
                n += 1; tight += k.reserved == g
                r = F(w, k.done)
                if hi is None or r > hi[0]: hi = (r, x, y)
                if lo is None or r < lo[0]: lo = (r, x, y)
        assert n, "nothing selected"
        out[name] = (n, tight, hi, lo)
    return out


METHODS = {
    "mul": ("mul", "page", mul), "div, page way, page price": ("div", "page", div_page),
    "div, load way, draft price": ("div", "draft", lambda x, y, k: div_load(x, y, k, True)),
    "div, load way, Dot price": ("div", "dot", lambda x, y, k: div_load(x, y, k, False)),
    "div, load way, 8K(b+1)+2R": ("div", "mine", lambda x, y, k: div_load(x, y, k, False)),
    "and": ("and", "", lambda x, y, k: bitwise("and", x, y, k)), "or": ("or", "", lambda x, y, k: bitwise("or", x, y, k)),
    "xor": ("xor", "", lambda x, y, k: bitwise("xor", x, y, k)), "shl": ("shl", "", shl), "shr": ("shr", "", shr)}


def check_widths(N):
    n = 0; best = {}; low = None
    for a in range(1, N + 1):
        for b in range(1, a + 1):
            n += 1
            B, K = b + 1, a - b + 1
            page = 2 * (B + a * (3 * B + 1) + b) + 3; joined = 2 * (B + K * (3 * B + 1) + b) + 3; apart = joined + 2 * (b - 1) + 3
            g = {w: row("div", a, b, w) for w in ("page", "draft", "dot", "mine")}
            assert g["dot"][0] == joined == 6 * K * B + 2 * K + 4 * B + 1
            assert g["draft"][0] - g["dot"][0] == 2 * K * B + 1        # so never equal, Dot always less
            assert g["mine"][0] - joined == 2 * (K - 1) * B + 3
            assert page <= g["page"][0] and apart <= g["draft"][0]
            assert g["dot"][1] < g["page"][1]                          # Dot: lower for all widths
            assert g["draft"][1] - g["page"][1] == 2 * b - 8 * (b - 1) * B
            for name, r in (("page price / page way", F(g["page"][1], page)), ("page price / load way", F(g["page"][1], joined)),
                            ("draft price / its way", F(g["draft"][1], apart)), ("draft price / load way", F(g["draft"][1], joined)),
                            ("Dot price / load way", F(g["dot"][1], joined)), ("draft price / Dot price", F(g["draft"][1], g["dot"][1])),
                            ("Dot price / subtractions left out", F(g["dot"][1], joined - 2 * K * B))):
                if name not in best or r > best[name][0]: best[name] = (r, a, b)
    dearer = [(a, 1) for a in range(1, N + 1) if row("div", a, 1, "draft")[1] > row("div", a, 1, "page")[1]]
    return n, best, len(dearer)


if __name__ == "__main__":
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 256
    show = lambda r: "%.3f at %s" % (float(r[0]), r[1:])
    print("Part 1. All numbers below 2^%d (shl: amounts up to 40). Price over actions done:" % W)
    for name, (n, tight, hi, lo) in check_numbers(W, METHODS).items():
        print("  %-28s %6d pairs, gamma met exactly %6d times, highest %s, lowest %s" % (name, n, tight, show(hi), show(lo)))
    n, best, dearer = check_widths(N)
    print("Part 2. All %d pairs of widths N >= a >= b >= 1, N = %d. Highest ratio of price to scheduled actions:" % (n, N))
    for name, r in best.items(): print("  %-36s %s = %s" % (name, show(r), r[0]))
    print("  width pairs where the draft's new price is above the page's price:", dearer, "(all b = 1)")
    for a, b in ((100, 100), (100, 99), (200, 100), (1000, 999)):
        print("  widths", (a, b), {w: row("div", a, b, w)[1] for w in ("page", "draft", "dot", "mine")})
    print("Part 3. Planted faults:")
    def cheaper(what, less):
        def f(op, a, b, way="page"):
            g, w = row(op, a, b, way)
            return (g - less(a, b), w) if op == what else (g, w)
        return f
    plants = {
        "mul price one less": ({"m": METHODS["mul"]}, cheaper("mul", lambda a, b: 1)),
        "Dot price one less": ({"d": METHODS["div, load way, Dot price"]}, cheaper("div", lambda a, b: 1)),
        "page way at Dot's price": ({"d": ("div", "dot", div_page)}, row),
        "draft price without its 2b, one factor 6": ({"d": ("div", "draft", METHODS["div, load way, draft price"][2])}, cheaper("div", lambda a, b: 2 * (a - b + 1) * (b + 1) + 2 * b)),
        "load b digits, not b-1": ({"d": ("div", "dot", lambda x, y, k: (k.go(), rounds(x >> (bits(x) - bits(y)), y, x, bits(x) - bits(y), bits(y) + 1, k))[1])}, row),
        "carry of one digit in mul": ({"m": ("mul", "page", lambda x, y, k: mul(x, y, k, True))}, row),
        "or price from the shorter operand": ({"o": METHODS["or"]}, cheaper("or", lambda a, b: 2 * abs(a - b) + 2)),
        "shr without the amount's digits": ({"s": METHODS["shr"]}, cheaper("shr", lambda a, b: b if b <= bits(a) else 0)),
        "shl with R = a + smallest amount": ({"s": METHODS["shl"]}, cheaper("shl", lambda a, b: 2 ** (b - 1) if b > 1 else 1))}
    missed = 0
    for name, (methods, rows) in plants.items():
        try: check_numbers(5, methods, rows); print("  NOT NOTICED", name); missed += 1
        except AssertionError as e: print("  noticed:", name, "->", e.args[0] if e.args else "assertion")
    sys.exit(missed)

"""Checks a4_nat.c against Python's integers, against nat7.c and against the tables of E4-b. Run: python3 compare.py

It takes nat7, its patch and rows.py out of three published branches with `git show`. If they lie in a folder already, name it: compare.py FOLDER
(with nat7.c, nat7.h, already patched, and rows.py). Needs gcc and patch. Everything is built in a temporary folder.
The expected answers here are written from the tables of E4-b and the limits in a4_nat.h. rows.py is the second source, used for prices, sets and
digit ranges. It still pays 2(m+1) for and, or, xor, so it is held against a build with that price too.
"""
import ctypes as C, os, pathlib, random, subprocess, sys, tempfile, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = ROOT / "compiler/m2/runtime"
FLAGS = "-std=c11 -Wall -Wextra -Wconversion -Wshadow -Werror -fPIC".split()
NAT7 = "origin/dot/0407-seven-operations-in-c:dot-deliveries/2026-12-23-DOT-0407-SEVEN-OPERATIONS-IN-C/"
PATCH = "origin/claude/cloud-2026-12-23-review-of-c-operations:cloud-deliveries/2026-12-23-review-of-c-operations/0407-c/nat7.patch"
ROWS = "origin/claude/cloud-2026-12-22-bitwise-in-the-evaluator:cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/cases/rows.py"
OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
SWEEPS = ("column", "dividend", "compare", "subtract", "remainder-emission", "amount", "zero-test", "copy")
ONE, ZERO, SHORT, FUNDED = range(4)
PAIR, INTERVAL, POINT = range(3)
QUOTED, CERTIFIED, CAPACITY = range(3)
B, M, ROOM = 2**32, 2**64 - 1, 4096
FAULTS = ("guard word changed", "operand changed", "word read without a digit in a range", "no such word", "destination header changed", "bad range")


class Different(Exception):
    pass


def need(ok, *what):
    if not ok:
        raise Different(" ".join(v if isinstance(v, str) else short(v) for v in what))


def short(v):
    return hex(v) if isinstance(v, int) and v > 10**6 and v < 2**200 else f"<{v.bit_length()} digits>" if isinstance(v, int) and v >= 2**200 else str(v)


def bits(v):
    return max(1, v.bit_length())


def words(v):
    return (bits(v) - 1) // 32 + 1


# ---- expected answers

def price(op, a, b, zero, grant, steps=lambda m, R: R + 1):
    """(answer, quote) as a4_nat.h and table E4-b say. Exact integers, so a sum that ran over in C would differ."""
    m, D = max(a, b), 64
    K = a - b + 1
    none = (ONE,) + (0,) * 12
    if op == "shl" and a and b >= grant + 2:
        return CERTIFIED, (ONE, a, b, m, 0, 0, 0, 0, 0, 0, POINT if a == 1 else INTERVAL, 0, 0)
    if (not a or not b or m > M // 64 or op == "mul" and a * b > M // 4 or op == "shl" and b > D - 2
            or op == "divmod" and not zero and a >= b and K * (b + 1) > M // 8):
        return CAPACITY, none
    p, row, c, S = bits(2 * (a + b + 2)), ONE, 0, None
    L, U = (0, 1) if b == 1 else (2**(b - 1), 2**b - 1) if b < 64 else (None, None)     # used only for b <= 62
    if op == "mul":
        R, T, g = a + b, 8 * p, 2 * (a * b + a + b)
        S = (PAIR, 1, m) if min(a, b) == 1 else (PAIR, a + b - 1, a + b)
    elif op == "divmod" and zero:
        row, R, T, g, c = ZERO, 3, 0, 1, 3
    elif op == "divmod" and a < b:
        row, R, T, g, c = SHORT, a + 4, 8 * p, 2 * (a + 4), a + 4
    elif op == "divmod":
        row, R, T = FUNDED, 3 + K + b, b + 1 + 8 * p
        g = 2 * (b + 1) + 2 * K * (3 * (b + 1) + 1) + 2 * b + 3
        S = (INTERVAL, a + 4, a + 4) if b == 1 else (INTERVAL, 5, R)
    elif op == "shl":
        R = a + U
        p = bits(2 * (R + 2))
        T, g = 4 * p, b + 1 + R
        S = (INTERVAL, a + L, R) if a > 1 or b == 1 else (POINT, a + L, R)
    elif op == "shr":
        far, p = b > bits(a), bits(2 * (a + 2))
        R = 1 if far else max(1, a - L)
        T, g = 4 * p, 1 if far else b + R
        S = (INTERVAL, 1, 1) if far else (INTERVAL, max(1, a - U), R)
    else:
        R = min(a, b) if op == "and" else m
        T, g = 4 * p, steps(m, R)
        S = {"and": (PAIR, a, a) if a == b else (INTERVAL, 1, min(a, b)), "or": (PAIR, m, m),
             "xor": (PAIR, m, m) if a != b else (INTERVAL, 1, max(1, a - 1))}[op]
    S = S or (INTERVAL, 0, 0)
    return QUOTED, (row, a, b, m, p, R, T, g, a + b + R + T + g, c) + S


def answer(op, x, y):
    """The numbers, without forming a shift that is too long."""
    if op == "divmod":
        return divmod(x, y)
    if op == "shl":
        return (x << y if x else 0,)
    if op == "shr":
        return (x >> y if y < bits(x) else 0,)
    return ({"mul": lambda: x * y, "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y}[op](),)


def ranges(op, x, y, c):
    """(size, emission) from the table of digits read."""
    a, b = bits(x), bits(y)
    if op == "mul":
        return [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")], [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]
    if op == "divmod":
        if a < b:
            return [], [(1, a - 1, 0, "remainder-emission")]
        both = [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")] + ([(2, 0, b - 1, "subtract")] if x >= y else [])
        return both, both
    if op == "shl":
        return [(2, b - 1, 0, "amount")] + [(1, 0, 0, "zero-test")] * (a == 1), [(1, 0, a - 1, "copy")] * (x > 0)
    if op == "shr":
        return [(2, b - 1, 0, "amount")] * (b <= bits(a)), [(1, y, a - 1, "copy")] * (y < a)
    t = min(a, b) if op == "and" else max(a, b)
    return ([(k, min(t, v) - 1, c - 1, "column") for k, v in ((1, a), (2, b)) if min(t, v) >= c],
            [(k, 0, min(c, v) - 1, "column") for k, v in ((1, a), (2, b))])


def rounds(x, y):
    """What Knuth's step must do for x/y in base B: [rounds, corrected by f, added back, guess capped, both]. From exact quotient digits."""
    n, k, out = words(y), 32 * words(y) - bits(y), [0] * 5
    D, U = y << k, x << k
    e, f = D >> 32 * (n - 1), D >> 32 * (n - 2) & B - 1
    for j in range(words(x) - n, -1, -1):
        s = (U >> 32 * (j + 1)) % D
        rest = s * B + (U >> 32 * j & B - 1)
        head, third = rest >> 32 * (n - 1), rest >> 32 * (n - 2) & B - 1
        t = head >> 32
        g = B - 1 if t == e else head // e
        first = g * f > (head - g * e) * B + third
        need(0 <= g - first - rest // D <= 1, "the proof in a4_nat.c: guess", g, "digit", rest // D)
        back = g - first != rest // D
        for i, v in enumerate((1, first, back, t == e, first and back)):
            out[i] += v
    return out


# ---- builds and calls

def show(name):
    return subprocess.run(["git", "-C", ROOT, "show", name], check=True, capture_output=True).stdout


def fetch(folder):
    folder = pathlib.Path(folder)
    for name in ("nat7.c", "nat7.h"):
        (folder / name).write_bytes(show(NAT7 + name))
    subprocess.run(["patch", "-s", "-p1", "-d", folder], input=show(PATCH), check=True)
    (folder / "rows.py").write_bytes(show(ROWS))


def once(text, old, new):
    assert text.count(old) == 1, f"{text.count(old)} times: {old}"
    return text.replace(old, new)


def counting(text):
    """The counting copy. Row 0 of a4_hits takes the size passes, the row min(N,5) the emissions with a divisor of N words."""
    text = once(text, '#include "a4_nat.h"\n', '#include "a4_nat.h"\nextern unsigned long a4_hits[6][5];\n')
    text = once(text, "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;",
                "unsigned long *hit=a4_hits[z ? (N>5 ? 5 : N) : 0]; bool first=false; ++hit[0]; if (s[N-1]==e) ++hit[3];\n"
                "        if (r<=UINT32_MAX && g*f>(r<<32|third)) { --g; first=true; ++hit[1]; }")
    return once(text, "if (next<carry) {", "if (next<carry) {\n            ++hit[2]; if (first) ++hit[4];")


def twice(text):
    return once(text, "#define A4_BIT_STEPS(m,R) ((R)+1)", "#define A4_BIT_STEPS(m,R) (2*((m)+1))")


def build(folder, name, opt, edit=None, nat7=None, quiet=False):
    out = pathlib.Path(folder) / name
    out.mkdir()
    text = (HERE / "a4_nat.c").read_text()
    (out / "a4_nat.c").write_text(edit(text) if edit else text)
    more = ["-DWITH_NAT7", f"-I{nat7}", f"{nat7}/nat7.c"] if nat7 else []
    subprocess.run(["gcc", *FLAGS, *["-w"] * quiet, opt, "-DA4_WATCH", "-shared", f"-I{HERE}", f"-I{RUNTIME}", out / "a4_nat.c", HERE / "driver.c",
                    RUNTIME / "a1_nat.c", RUNTIME / "m1_nat.c", *more, "-o", out / "a4.so"], check=True)
    return out / "a4.so"


class Lib:
    def __init__(self, so):
        self.lib = lib = C.CDLL(str(so))
        n, i, p = C.c_size_t, C.c_int, C.POINTER(C.c_uint64)
        lib.h_load.argtypes, lib.h_load.restype = [C.c_char_p, n, C.c_char_p, n, i], None
        lib.h_price.argtypes, lib.h_run.argtypes = [i, n, n, i, n, p], [i, n, p]
        lib.h_emit.argtypes = [i, i, n, n, n, n, i, i]
        lib.h_result.argtypes, lib.h_result.restype = [i], C.POINTER(C.c_uint32)
        self.out = (C.c_uint64 * 18)()
        self.ranges = (C.c_uint64 * 64).in_dll(lib, "h_ranges")
        self.faults, self.n, self.touched = (C.c_uint64.in_dll(lib, "h_" + v) for v in ("faults", "n", "touched"))

    def load(self, x, y, same=False):
        nx, ny = words(x), words(y)
        self.lib.h_load(x.to_bytes(4 * nx, "little"), nx, y.to_bytes(4 * ny, "little"), ny, same)

    def number(self, second, count):
        return int.from_bytes(C.string_at(self.lib.h_result(second), 4 * count), "little")

    def told(self):
        r = self.ranges[:4 * self.n.value]
        return [(r[i], r[i + 1], r[i + 2], SWEEPS[r[i + 3]]) for i in range(0, len(r), 4)]

    def clean(self, *what):
        need(not self.faults.value, *what, *(": " + f for i, f in enumerate(FAULTS) if self.faults.value >> i & 1))


# ---- checks

def check(L, op, x, y, tally, same=False, nat7=False, grant=64, steps=lambda m, R: R + 1):
    """One operation on two numbers, the whole way."""
    code, what = OPS.index(op), (op, " ", x, " ", y, "one number" if same else "")
    L.load(x, y, same)
    got = L.lib.h_run(code, grant, L.out)
    out = L.out[:]
    kind, quote = price(op, bits(x), bits(y), y == 0, grant, steps)
    tally[op] += 1
    if kind != QUOTED:
        need(got == 2, *what, ": should have no price")
        return
    need(tuple(out[:13]) == quote, *what, f": price {out[:13]}, expected {quote}")
    if quote[0] == ZERO:
        return need(got == 3 and not L.n.value, *what, ": zero divisor")
    huge = op == "shl" and x and y > 32 * ROOM
    result = None if huge else answer(op, x, y)
    size = [bits(x) + y] if huge else [bits(v) for v in result]
    need(out[13:13 + len(size)] == size, *what, f": widths {out[13:15]}, expected {size}")
    if op in ("shl", "shr"):
        gone = x == 0 if op == "shl" else y >= bits(x)
        amount = y if op == "shl" or bits(y) <= bits(bits(x)) else bits(x)
        need(out[15:17] == [amount, gone], *what, f": shift {out[15:17]}, expected {amount} {gone}")
    c = 3 + sum(size) if op == "divmod" else size[0]
    form, lo, hi = quote[10:] if not quote[9] else (INTERVAL, quote[9], quote[9])
    need(c in (lo, hi) if form == PAIR else lo <= c <= hi or form == POINT and c == 1, *what, ": construction", c, "is not in the set")
    before, after = ranges(op, x, y, c)
    if huge:
        after = []
    need(got == (4 if huge else 1), *what, ": emission", got)
    need(L.told() == before + after and out[17] == len(before), *what, f": ranges {L.told()}, expected {before} {after}")
    L.clean(*what)
    if huge:
        return
    for i, v in enumerate(result):
        need(L.number(i, words(v)) == v, *what, ": number", i + 1, "is", L.number(i, words(v)))
    if nat7:
        need(L.lib.h_nat7(code, L.out) == 1 and L.out[:len(result)] == [words(v) for v in result], *what, ": nat7 has another length")
        for i, v in enumerate(result):
            need(L.number(i, words(v)) == v, *what, ": nat7 differs")
        tally["also by nat7"] += 1


def refuse(L, tally, kind, what, op, ok, *told, row=ONE, n=1, m=1, width=1, amount=0, zero=False, scratch=True):
    """One emission told by hand on the loaded operands. ok is the expected answer."""
    L.n.value = L.faults.value = 0
    got = L.lib.h_emit(OPS.index(op), row, n, m, width % 2**64, amount % 2**64, zero, scratch)
    tally[kind, bool(ok)] += 1
    what = (*what, f" told row {row} words {n},{m} width {width} amount {amount} zero {zero} scratch {scratch}")
    need(got == ok, *what, ": answer", got)
    need(got or not L.n.value, *what, ": false, but ranges told")
    if kind == "shift" and not got:
        need(not L.touched.value and not L.number(0, n), *what, ": false, but a word was read or written")
    if got:
        L.clean(*what)
    need(not L.faults.value & ~4, *what, ": a guard word or an operand changed")


def wrong_calls(L, tally, accepted):
    R = random.Random(4)
    top = 2**64
    some = [0, 1, 2, 5, B - 1, B, B + 9, 2**63, B * B - 1, B * B, 5 * B * B, R.getrandbits(96) | 1 << 95, R.getrandbits(130) | 1 << 129]
    # A told shift. The answer is true exactly if width, amount and mark belong to x, and the words to the width.
    for op in ("shl", "shr"):
        for x in some:
            a = bits(x)
            L.load(x, 0)
            for n in sorted({0, 1, 2, 3, 4, 8, 31, 32, 33, 63, 64, 65, 96, a - 1, a, a + 1, 2 * a, top // 2, top - a, top - 1, top - 32}):
                for w in {1, 2, a - 1, a, a + 1, a + 32, abs(a - n), a - n + 1, a + n, a + n - 1, a + n + 1, a + n + 32, top - 1}:
                    w %= top
                    right = (w - 1) // 32 + 1 if 0 < w <= 32 * 64 else None
                    for zero in (False, True):
                        mine = (x == 0) == zero and w == (1 if zero else a + n) if op == "shl" else (n >= a) == zero and w == (1 if zero else a - n)
                        for count in {1, 2, words(x), right or 1, (right or 1) + 1}:
                            ok = mine and count == right
                            refuse(L, tally, "shift", (op, " ", x), op, ok, n=count, width=w, amount=n, zero=zero)
                            if ok:
                                need(L.number(0, count) == answer(op, x, n if not zero else a)[0], op, " ", x, "told", n)
    # The examples that the shape before this one accepted.
    for op, x, w, n, count in (("shl", B + 9, 4, 0, 1), ("shl", 5, 1, 0, 1), ("shr", B + 9, 1, 64, 1), ("shr", 5, 1, 0, 1)):
        L.load(x, 0)
        refuse(L, tally, "shift", (op, " ", x), op, False, n=count, width=w, amount=n)
    for x in some:
        for y in some:
            L.load(x, y)
            z = words(x * y)
            for n in range(0, z + 4):
                refuse(L, tally, "mul", ("mul ", x, " ", y), "mul", n == z, n=n)
            for row in range(4):
                fits = y and row == (SHORT if bits(x) < bits(y) else FUNDED)
                q, r = (words(v) for v in divmod(x, y)) if y else (1, words(x))
                for n in range(0, q + 3):
                    for m in range(0, r + 3):
                        for scratch in (True, False):
                            ok = bool(fits and (n, m) == (q, r) and (scratch or row == SHORT))
                            refuse(L, tally, "divmod", ("divmod ", x, " ", y), "divmod", ok, row=row, n=n, m=m, scratch=scratch)
                            if ok:
                                need((L.number(0, n), L.number(1, m)) == divmod(x, y), "divmod ", x, " ", y)
            for op in ("and", "or", "xor"):
                v = answer(op, x, y)[0]
                c, z = bits(v), words(v)
                for w in {0, 1, c - 1, c, c + 1, 32, 33, 64, 65, 97, 32 * z, 32 * z + 1}:
                    for n in {0, 1, z - 1, z, z + 1, (w - 1) // 32 + 1}:
                        if w != c and n == (w - 1) // 32 + 1 and n != z:
                            # Width and destination agree with each other but not with the result. Shown in the output, not hidden.
                            L.n.value = 0
                            got = L.lib.h_emit(OPS.index(op), ONE, n, 1, w, 0, 0, 1)
                            tally["bits, both told wrong", bool(got)] += 1
                            if got:
                                need(n <= z, f"bits accept a destination that is too long: {op} of {x} and {y}, c = {w}, {n} words")
                                accepted.append(("short", w + n, x + y, op, x, y, w, n, L.number(0, n)))
                            continue
                        refuse(L, tally, "bits", (op, " ", x, " ", y), op, w == c and n == z, n=n, width=w)


def edges():
    """Widths at the exact borders of the limits."""
    G = M // 64
    near = lambda v: [v - 1, v, v + 1]
    some = [0, 1, 2, 3, 31, 32, 33, 64, 1000, 2**20, 2**29, 2**31 - 1, 3 * 715827883, *near(2**32), *near(G), M // 2, M]
    for a in some:
        for b in some:
            yield a, b
        if a:
            for v in near(M // 4 // a) + near(M // 8 // (a + 1)):
                yield from ((a, v), (v, a), (a + v, a), (a + v - 1, a), (a + v - 2, a))
        for b in range(1, 70):
            yield a, b


def prices(L, tally, rows, steps, old):
    def one(op, a, b, zero, grant):
        want = price(op, a, b, zero, grant, steps)
        got = L.lib.h_price(OPS.index(op), a, b, zero, grant, L.out)
        need((got, tuple(L.out[:13])) == want, "price of", op, f"{a} {b} zero {zero} grant {grant}: {got} {L.out[:13]}, expected {want}")
        tally["priced" if got == QUOTED else "certified" if got == CERTIFIED else "capacity"] += 1
        return got
    for a, b in sorted({(a, b) for a, b in edges() if 0 <= a <= M and 0 <= b <= M}):
        for op in OPS:
            one(op, a, b, False, 64)
        one("divmod", a, 1, True, 1)
        for g in (1, 2, 63, M):
            one("shl", a, b, False, g)
    for a in (1, 2, 40, M // 64, M // 64 + 1, M):
        for grant in [*range(1, 70), 200, M // 64 - 2, M - 2, M]:
            for b in range(max(1, grant - 1), min(M, grant + 4) + 1):
                if one("shl", a, b, False, grant) == CERTIFIED and b < 64:
                    need(price("shl", a, b, False, M)[1][8] > 2**(b - 1) > 2**grant - 1 or b > 62 or a > M // 64, "the certificate is no proof")
    # rows.py, the second source. It names a set by its members or by its ends.
    for a in [*range(1, 40), 63, 64, 65, 1000, 2**40]:
        for b in [*range(1, 40), 60, 2**20]:
            for op in OPS:
                for zero in (False, True) if op == "divmod" and b == 1 else (False,):
                    if op == "shl" and b > 60:
                        continue
                    kind, q = price(op, a, b, zero, 64, steps)
                    r = rows.quote(op, a, b, zero, 2**64 - 1)
                    v = r["w"] if old or op not in ("and", "or", "xor") else r["w"] - r["gamma"] + r["R"] + 1
                    need(kind == QUOTED and (q[4], q[5], q[6], q[8], q[9] or None) == (r["p"], r["R"], r["T"], v, r["c"]), "rows.py differs", op, f"{a} {b}")
                    if r["S"]:
                        lo, hi = rows.least(dict(r["S"], point=r["S"]["lower"]) if "lower" in r["S"] else r["S"]), rows.most(r["S"])
                        form = {"set": PAIR, "interval": INTERVAL, "point-interval": POINT}[r["S"]["kind"]]
                        need((form, lo, hi) == q[10:], "rows.py has another set", op, f"{a} {b}")
                    tally["held against rows.py"] += 1


def borders():
    R = random.Random(1)
    out = {0, 1, 3}
    for w in (31, 32, 33, 63, 64, 65, 95, 96, 97):
        out |= {1 << w - 1, (1 << w) - 1, (1 << w - 1) + 1, R.getrandbits(w) | 1 << w - 1, 5 << w - 3, (R.getrandbits(w) | 1 << w - 1) & ~(B - 1) or 1}
    return sorted(out | {B * B - B, (B - 1) * B * B, B**3 - B * B, B**3 + 1})


def divisions():
    """Pairs made so that the guess is wrong. D is the divisor moved up to a full highest word: e, f and the words below.
    a: e, f any, the rest all ones, remainder near D: the test with f sees nothing, and D is added back (3 words or more).
    b: e = B/2, f near B-1, quotient digits near B-1, remainder near D: the guess is 2 over, so the test and the adding back both happen.
    c: f middling, digits near B-1, remainder D-1 or D-2: the highest word of s is e, and the guess is capped."""
    R = random.Random(2)
    for n in (2, 3, 4, 5, 9, 40):
        low = B**(n - 2)
        for k in (0, 1, 7, 20, 31):
            for shape in "abc":
                for i in range(20 if n < 40 else 4):
                    e = R.randrange(B // 2, B) if shape == "a" or shape == "c" and i % 2 else B // 2
                    f = R.randrange(B) if shape == "a" else B - 1 - R.randrange(4) if shape == "b" else R.randrange(B // 2, B)
                    D = (e * B + f) * low + (low - 1 if shape != "c" else R.randrange(low))
                    y = D >> k
                    Q = 0
                    for _ in range(1 + i % 4):
                        Q = Q * B + (R.randrange(B // 2, B - 1) if shape == "a" else B - 1 - R.randrange(2, 200) if shape == "b" else B - 1 - R.randrange(3))
                    yield Q * y + y - 1 - (R.randrange(max(1, min(y, low // 2 >> k))) if shape == "a" else R.randrange(2)), y
                    yield Q * y + R.randrange(y), y


def longs():
    R = random.Random(3)
    def number(w):
        v = 0
        for _ in range((w + 31) // 32):
            v = v * B + R.choice((0, B - 1, 1 << 31, R.getrandbits(32), R.getrandbits(32)))
        return v % 2**w | 1 << w - 1
    for i in range(700):
        big = 6000 if i % 20 == 0 else 400
        yield number(R.randrange(1, big)), number(R.randrange(1, big)), i % 20 > 0 or i % 100 == 0


def operations(L, tally, nat7, steps):
    run = lambda op, x, y, **k: check(L, op, x, y, tally, nat7=k.pop("nat7", nat7), steps=steps, **k)
    for x in range(64):
        for y in range(64):
            for op in OPS:
                run(op, x, y)
        for op in OPS:
            run(op, x, x, same=True)
    edge = borders()
    for x in edge:
        for op in OPS:
            run(op, x, x, same=True, nat7=nat7 and op != "shl")
            for y in edge:
                if op != "shl" or not x or y < 2**62:
                    run(op, x, y, nat7=nat7 and (op != "shl" or y < 20000))
        a = bits(x)
        for n in sorted({*range(0, 70), 95, 96, 97, 127, 128, 129, a - 1, a, a + 1, 4095, 4096, 20000}):
            run("shl", x, n)
            run("shr", x, n)
        for e in (31, 32, 61, 62, 63, 64, 65, 100, 2000):
            for y in (2**e - 1, 2**e, 2**e + 1):
                run("shr", x, y)
                run("shl", x, y, nat7=False)                    # up to 62 digits sized, a zero also emitted; 63 capacity; 64 and 65 over; then certified
    for x in (0, 1, 6, 2**70):
        for g in range(1, 8):
            for y in (2**g - 1, 2**g, 2**(g + 1) - 1, 2**(g + 1), 2**(g + 2)):
                run("shl", x, y, grant=g, nat7=False)
    for x, y in divisions():
        run("divmod", x, y, nat7=nat7 and bits(x) < 400)
    for x, y, also in longs():
        for op in OPS:
            if op in ("shl", "shr"):
                for n in (y % 9000, y % (bits(x) + 2)):
                    run(op, x, n, nat7=nat7 and also)
            else:
                run(op, x, y, nat7=nat7 and also)
        run("mul", x, x, same=True, nat7=False)
        run("divmod", x * y + x % y, y, nat7=False)


def whole(so, folder, nat7=False, old=False):
    """All checks on one build. Returns the counts and the wrong calls that were accepted."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(folder))
    import rows
    L, tally, accepted, steps = Lib(so), Counter(), [], (lambda m, R: 2 * (m + 1)) if old else (lambda m, R: R + 1)
    prices(L, tally, rows, steps, old)
    if not old:
        wrong_calls(L, tally, accepted)
        operations(L, tally, nat7, steps)
        for op in OPS:                                          # the ranges again, by rows.py
            for x in range(0, 40):
                for y in range(op == "divmod", 40):
                    a, b, c = bits(x), bits(y), rows.width(op, x, y)
                    none = op == "divmod" and a < b or op == "shr" and b > bits(a)
                    need(ranges(op, x, y, c) == ([] if none else rows.ranges(op, x, y, "SizePass"), rows.ranges(op, x, y, "Stage")), "rows.py: ranges of", op)
    return tally, accepted


def count(so):
    """The counting copy on the divisions, and what must be counted, from Python's quotient digits."""
    L, want, tally = Lib(so), [[0] * 5 for _ in range(6)], Counter()
    hits = (C.c_ulong * 30).in_dll(L.lib, "a4_hits")
    parts = []
    for name, pairs in (("made pairs", divisions()), ("random pairs", ((x, y) for x, y, _ in longs()))):
        C.memset(hits, 0, C.sizeof(hits))
        want = [[0] * 5 for _ in range(6)]
        for x, y in pairs:
            check(L, "divmod", x, y, tally)
            if words(y) > 1 and bits(x) >= bits(y):
                for at in (0, min(5, words(y))):
                    want[at] = [u + v for u, v in zip(want[at], rounds(x, y))]
        got = [hits[i:i + 5] for i in range(0, 30, 5)]
        need(got == want, f"counts {got}, expected {want}")
        parts.append((name, got))
    return parts


def main():
    start = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        given = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
        if not given:
            fetch(tmp)
        given = given or tmp
        flat = {opt: build(tmp, opt[1:], opt, nat7=given if opt == "-O2" else None) for opt in ("-O0", "-O2", "-O3")}
        with ProcessPoolExecutor(2) as pool:
            jobs = {opt: pool.submit(whole, so, given, opt == "-O2") for opt, so in flat.items()}
            other = pool.submit(whole, build(tmp, "twice", "-O2", twice), given, False, True)
            counts = pool.submit(count, build(tmp, "count", "-O2", counting))
            done = {opt: job.result() for opt, job in jobs.items()}
            print("Built with", *FLAGS, "in -O0, -O2, -O3: no warning. All answers as expected, but for the wrong calls listed at the end.")
            for opt, (tally, _) in done.items():
                plain = {k: v for k, v in tally.items() if isinstance(k, str)}
                print(f"\n{opt}: " + ", ".join(f"{k} {v}" for k, v in plain.items()))
                print("    calls told by hand (refused, accepted): " +
                      ", ".join(f"{k} {tally[k, False]}, {tally[k, True]}" for k in ("shift", "mul", "divmod", "bits", "bits, both told wrong")))
            print("\nWith A4_BIT_STEPS = 2*(m+1), -O2, prices only: " + ", ".join(f"{k} {v}" for k, v in other.result()[0].items()))
            print("\nDivision, counted in an instrumented copy (emissions only), equal to what Python's quotient digits ask for:")
            for name, got in counts.result():
                print(f"  {name:13} {'divisor':>9} {'rounds':>7} {'less by f':>10} {'added back':>11} {'both':>6} {'guess capped':>13}")
                for n, (r, first, back, cap, both) in enumerate(got[1:], 1):
                    if r:
                        print(f"  {'':13} {('5 or more' if n == 5 else str(n)):>9} {r:7} {first:10} {back:11} {both:6} {cap:13}")
        lists = [sorted(v[1]) for v in done.values()]
        need(lists[0] == lists[1] == lists[2], "the builds accept different wrong calls")
        print("\nnat_bits with a told width c and a destination that fit each other but not the result, accepted with true:")
        for kind in ("short",):
            of = [v for v in lists[0] if v[0] == kind]
            print(f"  too {kind}: {len(of)}" + (". Smallest: {3} of {4} and {5}, told c = {6} and {7} words, gives the words of {8}".format(*of[0]) if of else ""))
        print(f"\nAll checks done in {time.time() - start:.0f} s.")


if __name__ == "__main__":
    main()

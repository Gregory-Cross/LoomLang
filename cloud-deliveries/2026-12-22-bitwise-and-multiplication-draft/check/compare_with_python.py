"""The C functions against Python's integers and against cases/pages.py. Run: python3 -B compare_with_python.py FOLDER [--quick]

For each pair of operands: every field of the price, the exact width of the size pass, the result, that the operands are unchanged, that no
digit is touched before the size pass, that the announced digits are those of the page, and that the touched words are the words of these digits.
"""
from multiprocessing import Pool
from pathlib import Path
import random
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "cases")]
import build
import pages
from pages import AND, DIVMOD, MUL, OPS, OR, SHL, SHR, XOR, bits

B = 2 ** 32
PATIENCE = 60  # seconds for one batch
SWEEP = {"column": 0, "dividend": 1, "compare": 2, "amount": 3, "zero-test": 4}  # the C function tells the divisor once, `subtract` is a part of it
FORM = {"set": 0, "interval": 1, "point-interval": 2}
ROW = {"divmod.zero": 1, "divmod.short": 2, "divmod.funded": 3}


def price_line(op, x, y, W):
    """What the driver must print for the price. x and y are numbers, or widths dressed as numbers."""
    q = pages.quote(op, x, y, W)
    if q["certificate"]:
        return "1 %d" % FORM[q["S"]["kind"]]
    form, lo, hi = 1, 0, 0
    if q["S"]:
        s = q["S"]
        form = FORM[s["kind"]]
        lo, hi = (s["members"][0], s["members"][-1]) if form == 0 else (s["lower"], s["upper"])
        if op == OR or op in (AND, XOR) and form == 0:     # one member: C keeps it as an interval with equal ends
            form = 1
        if form == 2:
            lo = s["lower"]
        if op == SHL and q["a"] == q["b"] == 1:
            form = 1
    return "0 %d %d %d %d %d %d %d %d %d %d" % (ROW.get(q["row"], 0), q["p"], q["R"], q["T"], q["gamma"], q["w"], q["c"] or 0, form, lo, hi)


def limited(op, a, b, zero, answer, size):
    """The build's own limit, as a4_nat.c states it, for a size_t of `size` bits. A certificate comes before it."""
    top = 2 ** size - 1
    beyond = (max(a, b) > top // 64 or op == MUL and a > top // 16 // b or op == DIVMOD and not zero and a >= b and a > top // 16 // (b + 1) or op == SHL and b > size - 4)
    assert beyond or answer[0] == "1" or int(answer.split()[6]) <= top
    return "2" if beyond and answer[0] == "0" else answer


def want(op, x, y, W, size=64):
    head = limited(op, bits(x), bits(y), y == 0, price_line(op, x, y, W), size)
    if head[0] in "12" or op == DIVMOD and y == 0:
        return head
    c = pages.construction(op, x, y)
    size, emission = pages.reads(op, x, y)
    announced = "".join(" r:%d:%d:%d:%d" % (r["position"], r["first"], r["last"], SWEEP[r["sweep"]]) for r in size if r["sweep"] != "subtract")

    def words(ranges):
        """Words touched: a packed load covers the digits of its word. For equal operands the driver sees both slots, so ask with same=0."""
        out = ""
        for k in (1, 2):
            ends = [v // 32 for r in ranges if r["position"] == k for v in (r["first"], r["last"])]
            if ends:
                out += " t:%d:%d:%d" % (k, min(ends), max(ends))
        return out
    if c > 10 ** 6:  # as in driver.c: planned and not built
        return head + " |%s %d%s | -" % (announced, c, words(size))
    v = pages.value(op, x, y)
    return head + " |%s %d%s |%s%s" % (announced, c, words(size), "".join(" %x" % n for n in (v[1:] if op == DIVMOD else (v,))), words(emission))


def agree(op, got, answer):
    """Equal, except that an emission may touch fewer words than the page's digits lie in (a zero product is done after one word), and that a
    bitwise emission may look at the words above its destination, to see that nothing is lost there."""
    if got == answer:
        return True
    parts, wanted = got.rpartition("|"), answer.rpartition("|")
    if parts[0] != wanted[0] or parts[2].partition(" t:")[0] != wanted[2].partition(" t:")[0]:
        return False

    def ends(text): return {t[0]: (int(t[1]), int(t[2])) for t in (w[2:].split(":") for w in text.split() if w.startswith("t:"))}
    page = ends(wanted[2])
    return all(k in page and page[k][0] <= lo and (hi <= page[k][1] or op in (AND, OR, XOR)) for k, (lo, hi) in ends(parts[2]).items())


def ask(program, lines, *more, limit=1000000):
    try:
        made = subprocess.run([str(program), str(limit), *more], input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=PATIENCE)
    except subprocess.TimeoutExpired:
        raise AssertionError("no end after %d seconds" % PATIENCE) from None
    return made.stdout.splitlines(), made.returncode, made.stderr


def pairs(quick, seed=20261222):
    """Operand pairs by family. The families are for the proofs' corners, the lengths for everything else."""
    draw = random.Random(seed)
    edge = (0, 1, 2 ** 31 - 1, 2 ** 31, 2 ** 31 + 1, B - 2, B - 1, 0x55555555)

    def number(n, words=None):
        """n words, the highest not zero."""
        pick = (lambda: draw.choice(words)) if words else (lambda: draw.getrandbits(32))
        top = 0
        while not top:
            top = pick()
        v = top
        for _ in range(n - 1):
            v = v << 32 | pick()
        return v
    small = 24 if quick else 70
    out = {"all small pairs": [(x, y) for x in range(small) for y in range(small)]}
    n = 200 if quick else 6000
    lengths = lambda: draw.choice((1, 1, 2, 2, 3, 3, 4, 5, 6, 8, 13, 21, 40))
    out["random words"] = [(number(lengths()), number(lengths())) for _ in range(n)]
    out["extreme words"] = [(number(lengths(), edge), number(lengths(), edge)) for _ in range(2 * n)]
    three = [a + b * B + c * B * B for a in edge[:-1] for b in edge[:-1] for c in edge[:-1]]
    out["three extreme words"] = [(draw.choice(three), draw.choice(three)) for _ in range(2 * n)] if quick else [(x, y) for x in three for y in three]
    near = lambda k: max(0, (1 << k) + draw.choice((-2, -1, 0, 1, 2)))
    out["beside a power of two"] = [(near(draw.randint(0, 200)), near(draw.randint(0, 200))) for _ in range(n)]
    out["equal but for the low digits"] = [(x, x ^ draw.getrandbits(draw.randint(1, 70))) for x in (number(lengths(), draw.choice((edge, None))) for _ in range(n))]
    # Products whose width is decided by the last carry: y is 2^k/x rounded down or up.
    turn = []
    for _ in range(n):
        x = number(lengths(), draw.choice((edge, None)))
        k = bits(x) + draw.randint(1, 200)
        turn.append((x, (1 << k) // x + draw.choice((0, 1))))
    out["products beside a power of two"] = turn
    # Divisions with a chosen quotient and a remainder at an end of its range, as D*q + D-1. The correction after the subtraction comes from here:
    # a divisor with a normalized top, a small second word and a remainder D-1 (0247 found this family).
    ends = []
    for _ in range(3 * n):
        d = number(draw.randint(2, 6), draw.choice((edge, None)))
        if draw.random() < .4:
            d = d | 1 << (d.bit_length() - 1) // 32 * 32 + 31
        q = number(draw.randint(1, 6), draw.choice((edge, None)))
        ends.append((d * q + draw.choice((0, d - 1, max(0, d - 2), draw.randrange(d))), d))
    out["divisions with a chosen quotient"] = ends
    return out


def amounts(quick, draw):
    """Shifts: values of many lengths by each amount near the word borders."""
    values = [0, 1, 2, 5, B - 1, B, 2 ** 63, B ** 3 - 1, B ** 5, int("5a" * 21, 16)]
    out = [(x, n) for x in values for n in range(0, 40 if quick else 200)]
    out += [(x, n) for x in values for n in (bits(x) - 1, bits(x), bits(x) + 1, 2 ** 16 - 1, 2 ** 16, 99991)]
    out += [(draw.getrandbits(draw.randint(1, 2000)), draw.randint(0, 2100)) for _ in range(300 if quick else 9000)]
    return out + [(x, n) for x in (0, 1, B - 1, 9) for n in (2 ** 30, 2 ** 33 + 1, 2 ** 50, 2 ** 59 + 5)]  # planned, not built, unless the result is short


class Width:
    """A number of which only the width is known: enough for a price."""
    def __init__(self, a, zero=False): self.a, self.zero = a, zero
    def bit_length(self): return self.a
    def __eq__(self, other): return other == 0 and self.zero
    __hash__ = None


def run(program, quick=False, tell=print, size=64):
    """The number of agreeing answers by family, or an AssertionError with the first difference."""
    draw = random.Random(7)
    count = {}

    def compare(family, jobs, *more):
        lines = [j[0] for j in jobs]
        got, code, err = ask(program, lines, *more)
        for (line, answer, op), g in zip(jobs, got):
            assert agree(op, g, answer), "%s: %s\n  C    %s\n  page %s" % (family, line[:300], g[:600], answer[:600])
        assert code == 0 and len(got) == len(jobs), "%s: exit %d after %d of %d: %s\n%s" % (family, code, len(got), len(jobs), lines[len(got)][:300] if len(got) < len(jobs) else "", err[:1500])
        count[family] = count.get(family, 0) + len(jobs)

    def job(op, x, y, W=2 ** 200 - 1, same=0):
        return "%d %d %d %x %x" % (OPS.index(op), bits(W), same, x, y), want(op, x, y, W, size), op
    for family, them in pairs(quick).items():
        ops = (DIVMOD,) if family.startswith("divisions") else (MUL, DIVMOD, AND, OR, XOR)
        compare(family, [job(op, x, y) for x, y in them for op in ops])
    compare("shifts", [job(op, x, n) for x, n in amounts(quick, draw) for op in (SHL, SHR)])
    compare("one natural twice", [job(op, x, x, same=1) for x in [0, 1, 2, 5, B - 1, B, B ** 3 - 1] + [draw.getrandbits(draw.randint(1, 900)) for _ in range(300)]
                                  for op in (MUL, DIVMOD, AND, OR, XOR)])
    # Certificates: every amount width against every grant width around it.
    cut = [(x, 2 ** (b - 1), W) for x in (0, 1, 6) for b in range(1, 70) for W in {0, 1, 2 ** max(0, b - 3), max(0, 2 ** max(0, b - 2) - 1), 2 ** max(0, b - 2)} if b >= bits(W) + 2 or b <= 60]
    compare("certificates", [job(SHL, x, n, W) for x, n, W in cut])
    # Prices of numbers far too long to build, up to the largest that a size_t can hold.
    wide = []
    for _ in range(2000 if quick else 60000):
        op = draw.choice(OPS)
        a, b = (draw.choice((1, 2, 3, draw.getrandbits(draw.randint(1, size - 6)) | 1, 1 << draw.randint(0, size - 7))) for _ in range(2))
        if op == SHL:
            b = draw.randint(1, 70)
        zero, W = op == DIVMOD and b == 1 and draw.random() < .5, 1 << draw.randint(0, 80)
        answer = price_line(op, Width(a), Width(b, zero), W)
        answer = limited(op, a, b, zero, answer, size)
        wide.append(("p %d %d %d %d %d" % (OPS.index(op), a, b, zero, bits(W)), answer, op))
    compare("prices of any width", wide)
    count["of these, beyond the build's limit"] = sum(j[1] == "2" for j in wide)
    # A destination of a wrong length is refused.
    some = [(op, x, y) for x, y in pairs(True, 5)["random words"] for op in (MUL, DIVMOD, AND, OR, XOR)] + [(op, x, n) for x, n in amounts(True, draw)[:400] for op in (SHL, SHR)]
    for digits in (32, -32):
        them = [t for t in some if not (t[0] == DIVMOD and t[2] == 0) and (digits > 0 or max(map(bits, pages.value(*t)[1:] if t[0] == DIVMOD else (pages.value(*t),))) > 32)]
        got, code, err = ask(program, [job(*t)[0] for t in them], str(digits))
        assert code == 0 and len(got) == len(them), err[:1500]
        for t, g in zip(them, got):
            assert "FALSE" in g, ("a wrong destination was accepted", digits, t, g[:300])
        count["destinations %+d words, refused" % (digits // 32)] = len(them)
    for family, n in count.items():
        tell("  %-38s %7d" % (family, n))
    return count


VARIANTS = (("gcc, address and undefined", "gcc", build.SANITIZE), ("clang, address and undefined", "clang", build.SANITIZE),
            ("gcc -O3, no sanitizer", "gcc", ["-O3", "-DA4_WATCH"]), ("clang -O3, no sanitizer", "clang", ["-O3", "-DA4_WATCH"]),
            ("gcc, a size_t of 32 bits, address and undefined", "gcc", ["-m32", *build.SANITIZE]))


def variant(job):
    folder, k, quick = job
    name, compiler, flags = VARIANTS[k]
    out = [name]
    run(build.build(folder / ("variant-%d" % k), compiler, flags), quick, out.append, 32 if "-m32" in flags else 64)
    return "\n".join(out)


if __name__ == "__main__":
    with Pool(4) as pool:                              # each worker has its own folder and its own program
        for text in pool.imap(variant, [(Path(sys.argv[1]), k, "--quick" in sys.argv) for k in range(len(VARIANTS))]):
            print(text, flush=True)

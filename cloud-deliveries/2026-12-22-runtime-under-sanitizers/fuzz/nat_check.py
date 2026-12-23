"""The numbers of the C runtime against Python's integers.

  python nat_check.py CONFIG [--seconds N] [--seed N] [--part all|small|edges|random|texts|prices]
  python nat_check.py --plants          planted faults, each of which the comparison or a sanitizer must see

Python makes each operation and its right answer; the driver gives its own; the two lines must be equal. The answers here are made from
integers and from the price formulas of editions E1 to E3 (EDITION.md, the rows add.natural, sub.natural and compare), not from the C text."""
import argparse, collections, random, subprocess, sys, tempfile, time
import build
import lab

sys.set_int_max_str_digits(0)
TOP = 2**64 - 1
ENV = dict(lab.ENV, MSAN_OPTIONS="exitcode=97:allocator_may_return_null=1")


def bits(n):
    return max(1, n.bit_length())


def nat(n):
    k = (bits(n) + 31) // 32
    return f"{k}:{n:0{8*k}x}"


def price(add, a, b):
    """R, T, w and the possible widths, from the rows of the editions."""
    m = max(a, b)
    p = bits(2 * (a + b + 2))
    r = m + 1 if add else a
    w = a + b + r + 4 * p + 2 * (m + 1)
    if add:
        low, high, interval = (a + 1, a + 1, 0) if a == b >= 2 else (m, m + 1, 0)
    elif a < b:
        low, high, interval = 1, 1, 1
    elif a == b:
        low, high, interval = 1, max(1, a - 1), 1
    elif a == b + 1:
        low, high, interval = 1, a, 1
    else:
        low, high, interval = a - 1, a, 0
    return f"{a},{b},{m},{p},{r},{4*p},{w},{low},{high},{interval}"


def order(a, b):
    m = max(a, b)
    p = bits(2 * (a + b + 2))
    return f"{a},{b},{m},{p},3,{4*p},{a + b + 3 + 4*p + (1 + 2*m if a == b else 1)},0,0,0"


def B(x, y):
    a, b = bits(x), bits(y)
    parts = [f"{(x > y) - (x < y)} {int(x == y)}"]
    seen = f"{a},{x.bit_count()},{b},{y.bit_count()},0"
    for add in (True, False):
        z = x + y if add else max(x - y, 0)
        w, z = bits(z), nat(z)
        parts.append(f"{price(add, a, b)} {w} {seen} {z} {w} {'false' if w > 32 else '-'} {z} {w}")
    return f"B {x:x} {y:x}", " ".join(parts)


def U(x, v):
    return f"U {x:x} {v}", f"{bits(x)} {x} {int(x == 0)} {int(x == v)} 1 {nat(x)} " + (f"0 {nat(x - 1)}" if x else "1") + " 1"


def P(t):
    ok = t.isdigit() and t.isascii() and (len(t) == 1 or t[:1] != b"0")
    return f"P {t.hex()}", f"0 {nat(int(t))}" if ok else "1"


def Q(a, b):
    m = max(a, b)
    fits = a and b and m <= (TOP - 4 * 64 - 8) // 6
    space = f"1 {(a - 1)//32 + 1}" if a and (a - 1) // 32 + 1 <= (2**63 - 1) // 4 else "0 0"
    return f"Q {a} {b}", (f" {price(True, a, b)} {price(False, a, b)} {order(a, b)}" if fits else " no no no") + f" {space} {bits(a)}"


def T(n, v):
    left = str(n - v) if n >= v else "fault"
    return f"T {n} {v}", f"{min(n, TOP)} {int(min(n, TOP) >= v)} {max(0, v - min(n, TOP))} {left} {v}"


def W(width, digits):
    ok = digits and set(digits) <= {"0", "1"} and (digits == "0" or digits[-1] == "1") and width == str(len(digits))
    return f"W {width} {digits}", f"1 {nat(int(digits[::-1], 2))}" if ok else "0"


def L(a, b):
    return f"L {a} {b}", str((a > b) - (a < b))


def small():
    for x in range(300):
        yield U(x, x)
        yield U(x, x + 1)
        for y in range(300):
            yield B(x, y)


def edge(k):
    return (2**k - 1, 2**k, 2**k + 1)


def edges(r):
    near = [e for k in range(1, 201) for e in edge(k)]
    for x in near:
        yield U(x, x & TOP)
        yield U(x, r.getrandbits(64))
        k = bits(x)
        for y in {0, 1, x, x - 1, x + 1, *edge(max(1, k - 1)), *edge(k), *edge(k + 1), *edge(k // 2 + 1)}:
            yield B(x, y)
            yield B(y, x)
    wide = [e for w in (*range(1, 40), 63, 64, 65, 100, 128, 200, 250) for d in (-1, 0, 1) if 32 * w + d > 0 for e in edge(32 * w + d)]
    for x in wide:
        yield U(x, x & TOP)
        k = bits(x)
        for y in (0, 1, x, x - 1, x + 1, 2**(k - 1), 2**k - 1, 2**(32 * (k // 64)), 2**(k // 2) - 1, x ^ 1, x ^ (1 << (k // 2))):
            yield B(x, y)
            yield B(y, x)


def lumpy(r, k):
    """A number of k bits with long runs of ones and of zeros, for long carries and borrows."""
    n, left = 1, k - 1
    while left:
        run = min(left, r.choice((1, 5, 31, 32, 33, 64, r.randint(1, 400))))
        n = n << run | r.choice((0, 2**run - 1, r.getrandbits(run)))
        left -= run
    return n


def pairs(r):
    while True:
        k = r.choice((r.randint(1, 70), r.randint(1, 300), r.randint(1, 3000), r.randint(1, 20000) if r.random() < .2 else r.randint(1, 600)))
        x = lumpy(r, k)
        kind = r.randrange(8)
        if kind == 0: y = x
        elif kind == 1: y = x + r.choice((-1, 1)) * r.choice((1, 2**r.randrange(k), r.getrandbits(max(1, k // 2))))
        elif kind == 2: y = 2**k - x                       # the sum is a power of two: one carry through all limbs
        elif kind == 3: y = lumpy(r, k)
        elif kind == 4: x, y = 2**k, lumpy(r, r.randint(1, k))  # one borrow through all limbs
        elif kind == 5: y = x >> r.randrange(k)
        else: y = lumpy(r, r.randint(1, max(1, 2 * k if k < 9000 else k)))
        x, y = (max(y, 0), x) if r.random() < .5 else (x, max(y, 0))
        yield B(x, y)
        if r.random() < .3:
            yield U(x, r.choice((x & TOP, y & TOP)))


def texts(r):
    for t in (b"", b"0", b"00", b"01", b"-1", b"+1", b" 1", b"1 ", b"1x", b"/", b":", b"1/", b"1:", b"\xb2", b"0x1", b"1\n", b"9" * 20, b"0" * 9):
        yield P(t)
    for a in range(256):                                   # every text of one byte, and each byte after a digit
        if a:
            yield P(bytes([a])); yield P(b"7" + bytes([a])); yield P(bytes([a]) + b"7")
    for k in range(1, 400):
        for n in (10**k - 1, 10**k, 10**k + 1, 2**(8 * k), 2**(8 * k) - 1):
            yield P(str(n).encode())
    for v in (0, 1, 9, 10, 99, 2**32, TOP - 1, TOP):
        for n in (0, 1, 9, 10, 2**32, TOP - 9, TOP - 1, TOP, TOP + 1, 10 * TOP, 10**40, 10**20):
            yield T(n, v)
    for n in range(1200):
        for v in (0, 1, n, max(0, n - 1), n + 1, n // 2, 10, 99, 100):
            yield T(n, v)
    while True:
        k = r.choice((r.randint(1, 30), r.randint(1, 400), r.randint(1, 3000)))
        t = str(r.randrange(10**(k - 1), 10**k)).encode()
        yield P(t)
        i = r.randrange(k + 1)
        yield P(t[:i] + bytes([r.randint(1, 255)]) + t[i + r.randrange(2):])
        n = r.choice((int(t), r.getrandbits(r.randint(1, 70)), TOP + r.randint(-30, 30)))
        v = min(TOP, r.choice((r.getrandbits(r.randint(1, 64)), n, abs(n - r.randint(-20, 20)), 10**r.randrange(20))))
        yield T(n, v)
        yield L(n, r.choice((n, n + 1, r.getrandbits(80), max(0, n - 1))))
        w = r.choice((r.randint(1, 40), r.randint(1, 200), r.randint(1, 5000)))
        d = "".join(r.choice(("0", "1")) for _ in range(w))
        d = r.choice((d, d[:-1] + "1", d[:-1] + "1", d[:-1] + "0", d[:-1] + r.choice("2x9/:"), "0", "1"))
        yield W(r.choice((str(len(d)), str(len(d)), str(len(d)), "0" + str(len(d)), str(len(d) + 1), "9" * 30, "0")), d)


def prices(r):
    limit = (TOP - 4 * 64 - 8) // 6
    around = [limit + d for d in range(-3, 4)] + [TOP, TOP - 1, 2**63, 2**63 - 1, 2**62, 2**61, 2**61 + 1, 0, 1, 2, 3]
    for a in around:
        for b in around:
            yield Q(a, b)
    for a in range(200):
        for b in range(200):
            yield Q(a, b)
    for n in (2**62, 2**63, TOP):
        yield f"H {n}", "0 0"                              # storage that no host has
    while True:
        a = r.getrandbits(r.randint(1, 64))
        yield Q(a, r.choice((a, a + 1 if a < TOP else a, max(0, a - 1), r.getrandbits(r.randint(1, 64)))))


def feed(program, cases, kinds, stop, limit):
    """Gives None, or the first difference. Batches keep memory small."""
    while True:
        batch = []
        size = 0
        for c in cases:
            batch.append(c)
            size += len(c[0]) + len(c[1])
            if size > 4_000_000 or len(batch) == 20000 or time.time() > stop:
                break
        if not batch:
            return None
        done = subprocess.run([program], input="".join(q + "\n" for q, _ in batch).encode(), capture_output=True, env=ENV, timeout=600)
        err = b"\n".join(l for l in done.stderr.split(b"\n") if b"failed to allocate" not in l).decode(errors="replace")  # the operation H
        got = done.stdout.decode(errors="replace").split("\n")[:-1]
        for k, (q, want) in enumerate(batch):
            if k >= len(got) or got[k] != want:
                return dict(operation=q[:300], want=want[:300], got=got[k][:300] if k < len(got) else None, exit=done.returncode, stderr=err[:1500])
            kinds[q[0]] += 1
        if done.returncode or err:
            return dict(exit=done.returncode, stderr=err[:3000])
        if time.time() > stop or sum(kinds.values()) >= limit:
            return None


ENDLESS = {"random": pairs, "texts": texts, "prices": prices}


def check(program, seconds, seed, part="all", limit=10**9):
    kinds, wall = collections.Counter(), {}
    for name in ("small", "edges", "texts", "prices", "random"):
        if part not in ("all", name):
            continue
        r = random.Random(f"{seed} {name}")
        t0 = time.time()
        cases = small() if name == "small" else edges(r) if name == "edges" else ENDLESS[name](r)
        stop = t0 + (1e9 if name in ("small", "edges") else seconds * (1 if name == "random" else .2))
        k = collections.Counter()
        bad = feed(program, cases, k, stop, limit)
        kinds.update({f"{name} {o}": c for o, c in k.items()})
        wall[name] = round(time.time() - t0, 1)
        if bad:
            return bad, kinds, wall
    return None, kinds, wall


NAT, A1 = "m1_nat.c", "m1_admission.c"  # the second holds a1_nat.c
PLANTS = [  # (name, edits, the part that must see it)
    ("the carry of a sum is lost", [(A1, "        carry=v>>32;\n#ifdef", "        carry=0;\n#ifdef")], "edges"),
    ("a borrow into an equal limb is lost", [(A1, "borrow=a<limb(y,i)+borrow;", "borrow=a<limb(y,i);")], "random"),
    ("the storage of a result is one limb short", [(A1, "uint32_t *p=calloc(n,sizeof *p);", "uint32_t *p=calloc(n>1?n-1:n,sizeof *p);")], "edges"),
    ("the scan forgets the last carry", [(A1, "return add ? q->m+carry", "return add ? q->m")], "edges"),
    ("the storage of a numeral is one limb short", [(NAT, "1 + (length - 1) / 8", "1 + (length - 1) / 10")], "texts"),
    ("the numeral's highest limb is not counted", [(NAT, "if (carry) n.limbs[n.count++]", "if (carry && n.count<40) n.limbs[n.count++]")], "texts"),
    ("the storage of the decimal text is short", [(NAT, "malloc(10 * n->count + 1)", "malloc(9 * n->count + 1)")], "edges"),
    ("a copy leaves the number's storage unset", [(NAT, "n->limbs = calloc(capacity, sizeof *n->limbs);", "n->limbs = malloc(capacity * sizeof *n->limbs);"),
                                                   (NAT, "memcpy(copy.limbs, in->limbs, in->count * sizeof *copy.limbs);", "memcpy(copy.limbs, in->limbs, (in->count>2?in->count-1:in->count) * sizeof *copy.limbs);")], "edges"),
    ("the price has no limit on a width", [(A1, "if (!a || !b || m > (SIZE_MAX-4*sizeof(size_t)*8-8)/6) return false;", "if (!a || !b) return false;")], "prices"),
    ("the width of the price is one bit short", [(A1, "t=2*(a+b+2)", "t=2*(a+b+1)")], "prices"),
    ("a balance forgets the borrow", [("m1_records.c", "if (n<0) { ++spent; n+=10; }", "if (n<0) { n+=10; }")], "texts"),
    ("the clamp is one step late", [("m1_runtime.c", "if (n>(SIZE_MAX-d)/10) return SIZE_MAX;", "if (n>SIZE_MAX/10) return SIZE_MAX;")], "texts"),
    ("a binary numeral may end in 0", [("child.c", "|| (n > 1 && digits[n - 1] == '0')", "")], "texts"),
]


def main():
    a = argparse.ArgumentParser(); a.add_argument("config", nargs="?"); a.add_argument("--seconds", type=float, default=60)
    a.add_argument("--seed", type=int, default=1); a.add_argument("--part", default="all"); a.add_argument("--plants", action="store_true")
    a = a.parse_args()
    if a.plants:
        missed = 0
        for name, edits, part in PLANTS:
            seen = 0
            for config in ("gcc-asan", "clang-asan", "clang-msan"):
                bad, kinds, wall = check(build.nat(config, edits), 20, 5, part, 100000)
                seen += bool(bad)
                how = "not seen" if not bad else "wrong answer" if not bad["stderr"] else next(l for l in bad["stderr"].splitlines() if "ERROR: " in l or "runtime error: " in l or "WARNING: " in l)
                how = how.split("ERROR: ")[-1].split("runtime error: ")[-1].split("WARNING: ")[-1].split(" on address")[0]
                print(f"{name}: {config}: {how}; {sum(kinds.values())} right before it", flush=True)
            missed += not seen
        print("plants that no build saw:", missed)
        sys.exit(bool(missed))
    bad, kinds, wall = check(build.nat(a.config), a.seconds, a.seed, a.part)
    print(a.config, "seed", a.seed, "operations", sum(kinds.values()), dict(kinds), "seconds", wall)
    print("first difference:", bad)
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()

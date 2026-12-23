#!/usr/bin/env python3
"""Carry out the division schedule of DIVISION-PRICE.md, section 1, one digit action at a time, and count.

The schedule (function `one_pass`) knows no price formula: every action calls Run.act, which adds one. The checks
(function `check_pair`) then compare the count, the order of every sweep, the operand digits read, the scratch fields and
the answer with what the page says. Any wrong thing raises Wrong.

  part 1  every pair of numbers n >= 0, d >= 1 with d's width <= n's width <= W          (default W = 8)
  part 2  for every pair of widths 1 <= b <= a <= 64: end points; and random pairs       (default 4000 random)
  part 3  formulas only, every pair of widths 1 <= b <= a <= M                           (default M = 300)

Run: python3 -B count_division.py [W] [random pairs] [M]"""
import random, sys, time
from fractions import Fraction as F
from multiprocessing import Pool


class Wrong(Exception): pass


def need(ok, *what):
    if not ok: raise Wrong(*what)


def bits(x): return max(1, x.bit_length())                    # the number of binary digits; bits(0) = 1


# ---------------------------------------------------------------- the prices, as formulas
def price(a, b):
    """The new price of the funded row, a >= b."""
    B, K = b + 1, a - b + 1
    p = bits(2 * (a + b + 2)); R = a + 4; T = B + 8 * p
    N = 6 * K * B + 2 * K + 4 * B + 1
    return dict(B=B, K=K, p=p, R=R, T=T, N=N, w=a + b + R + T + N)


def old_gamma(a, b): return 8 * a * (b + 1) + 2 * (a + 4)
def draft_gamma(a, b): return 8 * (a - b + 1) * (b + 1) + 2 * b + 2 * (a + 4)
def old_count(a, b): return 2 * (b + 1 + a * (3 * (b + 1) + 1) + b) + 3


# ---------------------------------------------------------------- the machine: operands, buffer, eight fields, counter
PHASES = ("load", "shift", "compare", "subtract", "quotient", "remainder", "tuple")
FIELDS = ("round", "place", "source", "qwidth", "rwidth", "formed", "control", "small")


class Fields:
    """Eight scratch fields; writing a number that p binary digits cannot hold is Wrong."""
    def __init__(s, p):
        s.__dict__["limit"] = 2 ** p; s.__dict__["top"] = dict.fromkeys(FIELDS, 0)
        for f in FIELDS: s.__dict__[f] = 0
    def __setattr__(s, f, v):
        need(f in FIELDS and 0 <= v < s.limit, "field", f, v)
        s.__dict__[f] = v
        if v > s.top[f]: s.top[f] = v


class Run:
    def __init__(s, n, d, a, b, p):
        s.n, s.d, s.a, s.b = n, d, a, b
        s.buffer = [None] * (b + 1); s.f = Fields(p)
        s.done = s.skipped = 0
        s.log = []                                             # (sweep number, phase, place, dividend place read, divisor place read)
        s.sweep = 0; s.cells = []                              # logical cells formed, in order
        s.x = s.y = None
    def dividend(s, i):
        need(0 <= i < s.a and s.x is None, "dividend place", i); s.x = i; return s.n >> i & 1
    def divisor(s, i):
        need(0 <= i < s.b and s.y is None, "divisor place", i); s.y = i; return s.d >> i & 1
    def enter(s, second, phase): s.f.control = 7 * second + PHASES.index(phase); s.phase = phase; s.sweep += 1
    def act(s, place):                                         # one counted action has been carried out
        s.done += 1; s.log.append((s.sweep, s.phase, place, s.x, s.y)); s.x = s.y = None
    def skip(s): s.skipped += 1                                # one counted action is reserved and not carried out
    def value(s):
        need(None not in s.buffer, "buffer place not set"); return sum(v << i for i, v in enumerate(s.buffer))


# ---------------------------------------------------------------- the schedule of section 1
def one_pass(m, second):
    f, buf, b = m.f, m.buffer, m.b
    B, K = b + 1, m.a - b + 1
    # (i) load
    m.enter(second, "load")
    for i in range(B - 1, -1, -1):
        f.place = i
        if i >= b - 1: buf[i] = 0
        else: f.source = i + K; buf[i] = m.dividend(f.source)
        m.act(i)
    need(m.value() < m.d, "prefix not below the divisor")
    # (ii) rounds
    for k in range(K - 1, -1, -1):
        f.round = k; before = m.value()
        m.enter(second, "shift")
        for i in range(B - 1, -1, -1):
            f.place = i
            if i > 0: buf[i] = buf[i - 1]
            else: f.source = k; buf[0] = m.dividend(k)
            f.small = buf[i]; m.act(i)
        need(m.value() == 2 * before + (m.n >> k & 1), "a digit was lost in the shift")
        m.enter(second, "compare")
        state = 0                                              # 0 equal so far, 1 buffer greater, 2 buffer less
        for i in range(B - 1, -1, -1):
            f.place = i
            t = m.divisor(i) if i < b else 0
            f.small = 4 * state + 2 * buf[i] + t
            if state == 0 and buf[i] != t: state = 1 if buf[i] > t else 2
            f.small = state; m.act(i)
        if state != 2:
            m.enter(second, "subtract")
            borrow = 0
            for i in range(B):
                f.place = i
                t = m.divisor(i) if i < b else 0
                f.small = 4 * borrow + 2 * buf[i] + t
                v = buf[i] - t - borrow; buf[i] = v & 1; borrow = int(v < 0)
                f.small = borrow; m.act(i)
            need(borrow == 0, "borrow left over"); state = 0
        else:
            for i in range(B): m.skip()
        f.small = state
        m.enter(second, "quotient")
        x = int(state != 2)                                    # the quotient digit of place k
        if not second:
            if f.qwidth == 0 and (x or k == 0): f.qwidth = k + 1
        elif k < f.qwidth: m.cells.append(("q", k, x)); f.formed += 1
        m.act(k)
        need(m.value() < m.d, "remainder not below the divisor")
    # (iii) remainder
    m.enter(second, "remainder")
    for i in range(b - 1, -1, -1):
        f.place = i; f.small = buf[i]
        if not second:
            if f.rwidth == 0 and (buf[i] or i == 0): f.rwidth = i + 1
        elif i < f.rwidth: m.cells.append(("r", i, buf[i])); f.formed += 1
        m.act(i)
    if second:
        m.enter(second, "tuple")
        for i in range(3): f.place = i; m.cells.append(("t", i, ("header", "quotient", "remainder")[i])); f.formed += 1; m.act(i)


# ---------------------------------------------------------------- what the page says must come out
def expected_log(a, b, q):
    """Every sweep of both passes in order, from the ranges of section 1 and the digits of the true quotient."""
    B, K = b + 1, a - b + 1; out = []; no = 0
    for second in (0, 1):
        no += 1
        out += [(no, "load", b, None, None), (no, "load", b - 1, None, None)]
        out += [(no, "load", j - K, j, None) for j in reversed(range(K, a))]
        for k in reversed(range(K)):
            no += 1; out += [(no, "shift", i, None, None) for i in reversed(range(1, B))] + [(no, "shift", 0, k, None)]
            no += 1; out += [(no, "compare", b, None, None)] + [(no, "compare", i, None, i) for i in reversed(range(b))]
            if q >> k & 1: no += 1; out += [(no, "subtract", i, None, i) for i in range(b)] + [(no, "subtract", b, None, None)]
            no += 1; out += [(no, "quotient", k, None, None)]
        no += 1; out += [(no, "remainder", i, None, None) for i in reversed(range(b))]
    no += 1; return out + [(no, "tuple", i, None, None) for i in range(3)]


def check_pair(n, d):
    a, b = bits(n), bits(d); need(d > 0 and a >= b, "not a funded pair")
    c = price(a, b); B, K, p, N, w = c["B"], c["K"], c["p"], c["N"], c["w"]
    m = Run(n, d, a, b, p); one_pass(m, 0)
    first = m.done + m.skipped; measured = m.f.qwidth, m.f.rwidth
    one_pass(m, 1)
    q, r = divmod(n, d); ones = bin(q).count("1")
    # value and widths
    got = [sum(x << i for name, i, x in m.cells if name == z) for z in "qr"]
    need(got == [q, r], "value", n, d, got)
    need(measured == (bits(q), bits(r)) == (m.f.qwidth, m.f.rwidth), "widths", n, d, measured)
    need(bits(q) <= K and bits(r) <= b, "width bounds", n, d)
    need(len(m.cells) == m.f.formed == 3 + bits(q) + bits(r) <= c["R"], "cells", n, d, len(m.cells))
    # the count
    need(m.done + m.skipped == N, "count", n, d, m.done + m.skipped, N)
    need(2 * first + 3 == N, "first pass", n, d, first)
    need(m.skipped == 2 * B * (K - ones), "skipped", n, d, m.skipped)
    need(w >= N >= m.done, "price below the count", n, d)
    # order of every sweep, and the operand digits read: as a list, then as ranges
    need(m.log == expected_log(a, b, q), "order", n, d)
    reads = {}
    for s, phase, place, x, y in m.log:
        if x is not None: reads.setdefault(("dividend", phase in ("load", "shift")), []).append(x)
        if y is not None: reads.setdefault((phase, True), []).append(y)
    need(reads[("dividend", True)] == list(range(a - 1, -1, -1)) * 2, "dividend range", n, d)
    need(reads[("compare", True)] == list(range(b - 1, -1, -1)) * (2 * K), "divisor range, compare", n, d)
    need(reads.get(("subtract", True), []) == list(range(b)) * (2 * ones), "divisor range, subtract", n, d)
    need(set(reads) == {("dividend", True), ("compare", True)} | ({("subtract", True)} if q else set()), "reads", n, d)
    # ratios
    need(F(w, N) <= F(64, 23) and (F(w, N) == F(64, 23)) == (a == b == 1), "ratio to reserved actions", n, d)
    need(F(w, m.done) <= F(64, 19) and (F(w, m.done) == F(64, 19)) == ((n, d) == (0, 1)), "ratio to actions done", n, d)
    return N, m.done, w, m.f.top


def old_pass(n, d):
    """Counts of the schedule on the old page: clear B, a rounds, b places; twice; three tuple cells."""
    a, b = bits(n), bits(d); done = skipped = q = 0
    for second in (0, 1):
        s = q = 0
        for i in range(b + 1): done += 1
        for k in reversed(range(a)):
            s = 2 * s + (n >> k & 1)
            for i in range(b + 1): done += 1
            for i in range(b + 1): done += 1
            q *= 2
            for i in range(b + 1):
                if s >= d: done += 1
                else: skipped += 1
            if s >= d: s -= d; q += 1
            done += 1
        for i in range(b): done += 1
    need((q, s) == divmod(n, d), "old value", n, d)
    return done + 3, skipped


def check_widths(M):
    """Formulas only: every pair of widths 1 <= b <= a <= M. Returns the count and the extremes."""
    ex = {}
    def note(name, v, at, best):
        if name not in ex or best(v, ex[name][0]) != ex[name][0]: ex[name] = (v, [at])
        elif v == ex[name][0]: ex[name][1].append(at)
    pairs = 0
    for a in range(1, M + 1):
        for b in range(1, a + 1):
            pairs += 1; c = price(a, b); B, K, p, N, w = (c[x] for x in "BKpNw"); s = a + b
            need(N == 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3, "two forms of N", a, b)
            need(c["R"] == 3 + max(1, K) + min(a, b), "R", a, b)
            need(w == N + 2 * s + 5 + 8 * p, "w", a, b)
            need(a == K + B - 2 and s == K + 2 * B - 3, "a and s", a, b)
            need(2 ** (p - 1) <= 2 * (s + 2) < 2 ** p and p >= 4 and 4 * (p - 4) <= s - 2, "p", a, b)
            need(max(K, a - 1, b, c["R"], 13) < 2 ** p, "fields", a, b)
            need(N - (5 * s + 13) == 3 * (2 * B - 1) * (K - 1), "N and 5s+13", a, b)
            D = N - 2 * K * B
            need(45 * D - 19 * (4 * s + 33 + 2 * K * B) == 142 * K * B + 14 * K + 28 * B - 354, "second bound", a, b)
            need(old_gamma(a, b) - N == 2 * K * B + 8 * B * B - 18 * B + 3 > 0, "old minus new", a, b)
            need(draft_gamma(a, b) - N == 2 * K * B + 1, "draft minus new", a, b)
            need(old_count(a, b) - N == 2 * (b - 1) * (3 * b + 4), "old schedule minus new", a, b)
            need(old_count(a, b) <= old_gamma(a, b), "old price, old schedule", a, b)
            note("old - new, least", old_gamma(a, b) - N, (a, b), min)
            note("draft - new, least", draft_gamma(a, b) - N, (a, b), min)
            note("w / N, greatest", F(w, N), (a, b), max)
            note("w / (N - 2KB), greatest", F(w, D), (a, b), max)
            if old_count(a, b) > N: note("old schedule above N, first a+b", s, (a, b), min)
            if old_count(a, b) > w: note("old schedule above w, first a+b", s, (a, b), min)
    need(pairs == M * (M + 1) // 2, "pairs selected", pairs)
    return pairs, ex


def numbers(W, share=0, of=1):
    for n in range(share, 2 ** W, of):
        for d in range(1, 2 ** bits(n)): yield n, d


def sizes(count, seed=20261222):
    """End points of every width pair up to 64, then `count` random pairs."""
    lo = lambda a: 0 if a == 1 else 2 ** (a - 1)
    for a in range(1, 65):
        for b in range(1, a + 1):
            for n in sorted({lo(a), 2 ** a - 1}):
                for d in sorted({max(1, lo(b)), 2 ** b - 1}): yield n, d
    rnd = random.Random(seed)
    for i in range(count):
        a = rnd.randint(9, 64); b = rnd.randint(1, a); yield rnd.randrange(lo(a), 2 ** a), max(1, rnd.randrange(lo(b), 2 ** b))


def work(job):
    kind, size, share, of = job
    pairs = numbers(size, share, of) if kind == "all" else (x for i, x in enumerate(sizes(size)) if i % of == share)
    out = dict(pairs=0, actions=0, tops={f: (0, 0) for f in FIELDS}, reserved=(F(0), None), done=(F(0), None), full=0)
    for n, d in pairs:
        N, done, w, top = check_pair(n, d)
        out["pairs"] += 1; out["actions"] += done; out["full"] += N == done
        limit = 2 ** price(bits(n), bits(d))["p"]
        for f in FIELDS: out["tops"][f] = max(out["tops"][f], (F(top[f], limit), top[f]))
        out["reserved"] = max(out["reserved"], (F(w, N), (n, d))); out["done"] = max(out["done"], (F(w, done), (n, d)))
    return out


def main():
    arg = [int(x) for x in sys.argv[1:]] + [8, 4000, 300][len(sys.argv) - 1:]
    W, extra, M = arg; t = time.time(); jobs = 4
    with Pool(jobs) as pool:
        for part, kind, size in ((1, "all", W), (2, "sizes", extra)):
            got = pool.map(work, [(kind, size, i, 4 * jobs) for i in range(4 * jobs)], 1)
            n = sum(g["pairs"] for g in got)
            want = sum(2 ** bits(x) - 1 for x in range(2 ** W)) if part == 1 else sum(1 for _ in sizes(extra))
            need(n == want > 0, "pairs selected", n, want)
            print("Part %d. %s" % (part, "All pairs n < 2^%d, 1 <= d, width of d <= width of n." % W if part == 1 else
                  "Widths up to 64: end points of every width pair, and %d random pairs." % extra))
            print("  %d pairs, %d actions carried out; count = N, skipped = 2B(K - ones(q)), order, reads, fields, widths, value: all hold"
                  % (n, sum(g["actions"] for g in got)))
            print("  pairs with nothing skipped: %d" % sum(g["full"] for g in got))
            for name, text in (("reserved", "w / N"), ("done", "w / actions done")):
                v = max(g[name][0] for g in got); at = min(g[name][1] for g in got if g[name][0] == v)
                print("  greatest %s = %s, first at (n, d) = %s" % (text, v, at))
            print("  greatest share of 2^p in each field: " + ", ".join("%s %s" % (f, max(g["tops"][f] for g in got)[0]) for f in FIELDS))
        parts = pool.apply(check_widths, (M,))
    print("Part 3. Formulas, all %d width pairs 1 <= b <= a <= %d: all identities hold" % (parts[0], M))
    for name, (v, at) in parts[1].items(): print("  %s: %s at (a, b) = %s%s" % (name, v, at[0], "" if len(at) == 1 else " and %d more" % (len(at) - 1)))
    first = []
    for n in range(16):
        for d in range(1, 2 ** bits(n)):
            done, skipped = old_pass(n, d); N = price(bits(n), bits(d))["N"]
            need(done + skipped == old_count(bits(n), bits(d)), "old count", n, d)
            need((done + skipped > N) == (bits(d) >= 2), "old schedule above N exactly for b >= 2", n, d)
            if done + skipped > N: first.append((n, d, done + skipped, done, N))
    n, d, reserved, done, N = first[0]
    need(all(x[0] >= n and x[1] >= d for x in first), "least pair")
    print("Old schedule at the new price: first uncovered pair n = %d, d = %d: %d actions reserved, %d done, N = %d" % (n, d, reserved, done, N))
    a = 1 << 40
    print("Limits of w / N, at widths near 2^40: b = 1: %.6f (8/7), a = b: %.6f (7/5), a = 2b: %.6f (1)" % tuple(price(x, y)["w"] / price(x, y)["N"] for x, y in ((a, 1), (a, a), (a, a // 2))))
    print("ALL HOLD"); print("%.0f s" % (time.time() - t), file=sys.stderr)


if __name__ == "__main__": main()

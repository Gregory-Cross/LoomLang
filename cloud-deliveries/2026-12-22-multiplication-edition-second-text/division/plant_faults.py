#!/usr/bin/env python3
"""Plant one fault at a time in the text of count_division.py and see that its checks notice it.

Each fault replaces a text that must occur exactly once. The changed copy is run on all pairs n < 2^5 and on all width
pairs up to 12. "Noticed" means that a check raised Wrong; any other exception is reported as CRASH and counts as a miss.
The unchanged text must pass the same run first. Run: python3 -B plant_faults.py"""
import pathlib, sys

text = (pathlib.Path(__file__).resolve().parent / "count_division.py").read_text(encoding="utf-8")
SCHEDULE = [
 ("load b digits, not b-1", "if i >= b - 1: buf[i] = 0", "if i >= b: buf[i] = 0"),
 ("load the digits one place too low", "f.source = i + K; buf[i]", "f.source = i + K - 1; buf[i]"),
 ("load b-1 places instead of B", "for i in range(B - 1, -1, -1):\n        f.place = i\n        if i >= b - 1", "for i in range(B - 1, 1, -1):\n        f.place = i\n        if i >= b - 1"),
 ("load from the lowest place up", "for i in range(B - 1, -1, -1):\n        f.place = i\n        if i >= b - 1", "for i in range(B):\n        f.place = i\n        if i >= b - 1"),
 ("K-1 rounds", "for k in range(K - 1, -1, -1):", "for k in range(K - 1, 0, -1):"),
 ("K+1 rounds", "for k in range(K - 1, -1, -1):", "for k in range(K, -1, -1):"),
 ("shift from low to high", "for i in range(B - 1, -1, -1):\n            f.place = i\n            if i > 0", "for i in range(B):\n            f.place = i\n            if i > 0"),
 ("compare over b places, not B", "for i in range(B - 1, -1, -1):\n            f.place = i\n            t = ", "for i in range(b - 1, -1, -1):\n            f.place = i\n            t = "),
 ("compare from low to high", "for i in range(B - 1, -1, -1):\n            f.place = i\n            t = ", "for i in range(B):\n            f.place = i\n            t = "),
 ("equal does not subtract", "if state != 2:\n            m.enter", "if state == 1:\n            m.enter"),
 ("no reserve for a subtraction not made", "for i in range(B): m.skip()", "pass"),
 ("subtract over b places, not B", "for i in range(B):\n                f.place = i", "for i in range(b):\n                f.place = i"),
 ("borrow forgotten", "v = buf[i] - t - borrow", "v = buf[i] - t"),
 ("no quotient action", "f.formed += 1\n        m.act(k)", "f.formed += 1"),
 ("remainder from low to high", "for i in range(b - 1, -1, -1):\n        f.place = i; f.small", "for i in range(b):\n        f.place = i; f.small"),
 ("zero quotient measured as width 0", "if f.qwidth == 0 and (x or k == 0)", "if f.qwidth == 0 and x"),
 ("tuple cells in both passes", "    if second:\n        m.enter(second, \"tuple\")", "    if True:\n        m.enter(second, \"tuple\")"),
]
FORMULA = [
 ("N without its 1", "N = 6 * K * B + 2 * K + 4 * B + 1", "N = 6 * K * B + 2 * K + 4 * B"),
 ("N with 2B, not 4B", "N = 6 * K * B + 2 * K + 4 * B + 1", "N = 6 * K * B + 2 * K + 2 * B + 1"),
 ("N with a, not K", "N = 6 * K * B + 2 * K + 4 * B + 1", "N = 6 * a * B + 2 * a + 4 * B + 1"),
 ("p one too small", "p = bits(2 * (a + b + 2))", "p = bits(a + b + 2)"),
 ("p from 2(a+b), without the 2", "p = bits(2 * (a + b + 2))", "p = bits(2 * (a + b))"),
 ("T without the buffer", "T = B + 8 * p", "T = 8 * p"),
 ("R one too small", "R = a + 4; T", "R = a + 3; T"),
 ("bound 64/23 a little lower", "need(F(w, N) <= F(64, 23)", "need(F(w, N) <= F(63, 23)"),
 ("bound 64/19 a little lower", "need(F(w, m.done) <= F(64, 19)", "need(F(w, m.done) <= F(63, 19)"),
]


def outcome(source, part):
    space = {"__name__": "planted"}; exec(compile(source, "planted", "exec"), space)
    try:
        if part in ("numbers", "both"):
            pairs = 0
            for n, d in space["numbers"](5): space["check_pair"](n, d); pairs += 1
            if pairs != sum(2 ** max(1, x.bit_length()) - 1 for x in range(32)): return "CRASH", "pairs selected %d" % pairs
        if part in ("widths", "both"): space["check_widths"](12)
    except space["Wrong"] as e: return "noticed", " ".join(str(x) for x in e.args)
    except Exception as e: return "CRASH", type(e).__name__ + " " + str(e)
    return "passed", ""


def main():
    base = outcome(text, "both"); print("unchanged text:", base[0])
    bad = base[0] != "passed"; total = 0
    for part, group in (("numbers", SCHEDULE), ("numbers", FORMULA), ("widths", FORMULA[:7])):
        print("faults in the %s, seen by the check of %s:" % ("schedule" if group is SCHEDULE else "price or the bounds",
              "the counted runs" if part == "numbers" else "the formulas alone"))
        for name, old, new in group:
            assert text.count(old) == 1, ("the text to replace must occur once", name, text.count(old))
            got = outcome(text.replace(old, new), part); total += 1; bad += got[0] != "noticed"
            print("  %-40s %s: %s" % (name, got[0], got[1]))
    print("%d faults planted, %d not noticed" % (total, bad)); sys.exit(bool(bad))


if __name__ == "__main__": main()

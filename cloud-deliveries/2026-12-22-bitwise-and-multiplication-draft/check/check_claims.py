"""Three INFERENCES of OPEN-POINTS.md that no page states, checked by trying all small cases. Run: python3 -B check_claims.py"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cases"))
from pages import bits, event, quote


def short_schedule(x, y):
    """DIVMOD.md's division with the first b-1 digits loaded at once. Gives (q, r) and the steps of one pass, counted as that page counts them."""
    a, b = bits(x), bits(y)
    steps = b + 1                                      # clear the buffer
    s, q = x >> (a - b + 1), 0
    steps += b - 1                                     # load the digits that cannot give a digit of the quotient
    assert s < y
    for i in range(a - b, -1, -1):
        s = 2 * s + (x >> i & 1)
        steps += 3 * (b + 1) + 1                       # shift, compare, subtract, and one digit of the quotient
        q = 2 * q + (s >= y)
        s -= y * (s >= y)
    return (q, s), steps + b + 3                       # the remainder's positions, header and slots


worst = 0
seen = {}
for x in range(1, 1 << 9):
    for y in range(1, x + 1):
        a, b = bits(x), bits(y)
        if a < b:
            continue
        got, steps = short_schedule(x, y)
        assert got == divmod(x, y)
        R, K = a + 4, a - b + 1
        assert 2 * steps <= 8 * K * (b + 1) + 2 * b + 2 * R, (x, y)
        seen.setdefault((a, b), set()).add(3 + bits(x // y) + bits(x % y))
print("point 6: the short schedule divides rightly and stays in its price, all x < 512")
for (a, b), c in seen.items():
    if b > 1:
        assert 4 + max(1, a - b) <= min(c) and max(c) <= a + 4
print("point 11: 4+max(1,a-b)..R holds every construction; widths (3,2) give", sorted(seen[3, 2]), "and the page's S is", quote("divmod", 7, 3)["S"])
for a in (1, 2, 7, 100):
    for n in range(1, 5000):
        w = event("shl", (1 << a) - 1, n, 10 ** 30, 10 ** 30)["request"][0]
        assert w <= 4 * n + 3 * a + 90, (a, n, w)
print("point 12: the price of a left shift is at most 4n+3a+90 for n < 5000; 1 by 31, 32, 64, 127:", [event("shl", 1, n, 10 ** 9, 10 ** 9)["request"][0] for n in (31, 32, 64, 127)])
new = lambda a, b: a + b + a + 4 + b + 1 + 8 * bits(2 * (a + b + 2)) + 8 * (a - b + 1) * (b + 1) + 2 * b + 2 * (a + 4)
print("point 6, price now and proposed:", {(a, b): (quote("divmod", 2 ** a - 1, 2 ** b - 1)["w"], new(a, b)) for a, b in ((100, 100), (200, 100))})

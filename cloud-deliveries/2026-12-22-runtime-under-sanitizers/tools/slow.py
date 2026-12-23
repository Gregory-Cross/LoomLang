"""Times that grow with the square of a number's length or of the count of names, in a plain gcc -O2 image and the team's -O0.  python slow.py"""
import time, lab, own
from own import doc, tree, V, L, add, NUMBERS
for digits in (50000, 100000, 200000):
    raw = doc("s", tree(V("d.p")), dict(NUMBERS, x=["natural", digits, "1" * digits]), "x")[1]
    for c in ("gcc-plain", "gcc-O2"):
        im, _ = lab.build(raw, c); o = lab.offer_of(raw); t = time.time(); g = lab.run(im, o); print("print a natural of", digits, "binary digits,", c, g[0], f"{time.time()-t:.2f} s", len(o), "bytes of offer")
for digits in (50000, 100000, 200000):
    raw = doc("s", tree(L("one")), dict(NUMBERS, x="@"), "one")[1].replace(b'"@"', b"9" * digits)
    im, _ = lab.build(raw, "gcc-plain"); o = lab.offer_of(raw); t = time.time(); g = lab.run(im, o); print("read an unused decimal natural of", digits, "digits", g[0], f"{time.time()-t:.2f} s")
for n in (20000, 40000):
    raw = doc("s", tree(L("one")), dict(NUMBERS, **{f"x{i}": i for i in range(2, n)}), "one")[1]
    im, _ = lab.build(raw, "gcc-plain"); o = lab.offer_of(raw); t = time.time(); g = lab.run(im, o); print("a pool of", n, "naturals", g[0], f"{time.time()-t:.2f} s")

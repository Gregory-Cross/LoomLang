"""My answers to the thirty integer questions. Results and construction typed by hand; work from page 2's table,
written out again here and not taken from the delivery's model. usage: python3 -I mine.py > mine.tsv"""
bits = lambda n: max(1, abs(n).bit_length())
HAND = {   # id: (result, construction, form of the price, x, y, note)
 1: ("T(I(-1),I(255))", 14, "div", -1, 256, ""),
 2: ("T(I(256),I(0))", 15, "div", -256, -1, ""),
 3: ("T(I(-1),I(1))", 7, "div", -255, 256, ""),
 4: ("T(I(-2),I(254))", 15, "div", -256, 255, ""),
 5: ("T(I(-1),I(0))", 7, "div", 1, -1, ""),
 6: ("A none | B T(I(0),I(0))", "0 | 3", "div0", 0, 0, ""),
 7: ("T(I(0),I(0))", 7, "div", 0, -1, "no minus zero"),
 8: ("I(0)", 2, "add", -1, 1, ""), 9: ("I(-256)", 10, "add", -128, -128, ""), 10: ("I(-256)", 10, "add", -1, 255, ""),
 11: ("A none, 3 and 2 left | B refused for construction by 1, nothing paid", "0 | 3", "div0", -7, 0, ""),
 12: ("I(0)", 2, "mul", -1, 0, "no minus zero"), 13: ("I(256)", 10, "mul", -128, -2, ""),
 14: ("order.0", 2, "cmp1", -1, 0, "less, though |x| > |y|"), 15: ("order.2", 2, "cmp1", -255, -256, "greater"),
 16: ("I(0)", 2, "un", 0, 0, ""), 17: ("none", 0, "natneg", -1, 0, ""), 18: ("I(255)", 9, "un", 255, 0, ""),
 19: ("I(-1)", 2, "shr", -256, 8, ""), 20: ("I(-1)", 2, "shr", -255, 8, ""), 21: ("I(-2)", 3, "shr", -257, 8, ""), 22: ("I(-1)", 2, "shr", -1, 1000, ""),
 23: ("refused for work by 276; construction short by 2..257, really 257", 257, "shl", -1, 255, ""), 24: ("I(0)", 2, "shl0", 0, 10**6, ""),
 25: ("I(0)", 2, "bit", -256, 255, ""), 26: ("I(-1)", 2, "bit", -256, 255, ""), 27: ("I(0)", 2, "bit", -1, -1, ""), 28: ("I(-256)", 10, "bit", -1, -256, ""),
 29: ("none", 0, None, 2, 3, "the pages give no price: page 2 states h(I) for its new rows only"),
 30: ("none", 0, None, 5, 0, "as 29"),
}
def work(f, x, y):
    if f is None: return "?"
    one = f in ("un", "natneg"); a = bits(x); b = 0 if one else bits(y); m = max(a, b); p = bits(4 * (a + b + 2))
    if f == "shl": R = a + 2 ** b; RTG = (R, 4 * bits(4 * (R + 2)), b + R + 1)
    else: RTG = {"add": (m + 2, 8 * p, 4 * (m + 1) + 2), "mul": (a + b + 1, a + b + 8 * p, a * b + 2 * (a + b) + 2), "cmp1": (2, 4 * p, 1),
        "div": (a + b + 5, a + b + 5 + 2 * (b + 1) + 8 * p, 4 * a * (b + 1) + 6 * (a + b + 1)), "bit": (m + 2, 3 * (m + 1) + 8 * p, 8 * (m + 1) + 4),
        "shl0": (2, 4 * p, 1), "shr": (a + 1, a + 4 * p, 4 * a + 2 * b + 2), "un": (a + 1, 4 * p, a + 1), "natneg": (0, 0, 2), "div0": (0, 0, 1)}[f]
    w = a + b + sum(RTG)
    return f"{w} | {w + 3}" if f == "div0" else w
print("id\tresult\tW\tC\tnote")
for k, (r, c, f, x, y, n) in HAND.items(): print(k, r, work(f, x, y), c, n, sep="\t")

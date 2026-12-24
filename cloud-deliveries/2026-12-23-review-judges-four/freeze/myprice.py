"""Prices and result of each of the seven operations, from the page alone."""
def bits(x): return max(1, x.bit_length())
KIND = "natural"
def price(op, x, y, W=None):
    """x, y: ints, or None for a tuple/case. gives (row, w, c, result, paired)"""
    if x is None or y is None:
        return op + ".wrong-kind", (1 if x is None else bits(x)) + (1 if y is None else bits(y)) + 1, 0, None, "work"
    a, b = bits(x), bits(y); m = max(a, b); s = "sized"
    if op == "mul":
        R = a+b; T = R + 8*bits(2*(a+b+2)); g = a*b + 2*R; row = "mul.natural"; r = x*y; c = bits(r)
    elif op == "divmod":
        p = bits(2*(a+b+2))
        if y == 0: row, R, T, g, c, r, s = "divmod.zero", 3, 0, 1, 3, (0, x), "paired"
        elif a < b: row, R, T, g, c, r, s = "divmod.short", a+4, 8*p, a+4, a+4, (0, x), "paired"
        else:
            B, K, R = b+1, max(1, a-b+1), a+4; r = divmod(x, y)
            row, T, g, c = "divmod.funded", B+K+8*p, B+K*(B+1)+b+R, 3+bits(r[0])+bits(r[1])
    elif op == "shl":
        if x == 0: row, R, T, g, c, r, s = "shl.zero", 1, 4*bits(6), 1, 1, 0, "paired"
        else:
            if W is not None and b >= bits(W)+2: return "shl.natural", None, None, None, "certified"
            R = a+(1 << b)-1; row, T, g, c, r = "shl.natural", 4*bits(2*(R+2)), b+R, a+y, x << y
    elif op == "shr":
        T = 4*bits(2*(a+2)); row = "shr.natural"
        if b > bits(a): R, g, c, r = 1, 1, 1, 0
        else:
            R = max(1, a-(0 if b == 1 else 1 << (b-1))); g = b+R; r = x >> y; c = max(1, a-y)
    else:
        r = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
        R = min(a, b) if op == "and" else m
        T, g, c, row = 4*bits(2*(a+b+2)), R+1, bits(r), op + ".natural"
    return row, a+b+R+T+g, c, r, s
if __name__ == "__main__":
    # the page's worked examples
    for q, want in [(("mul",2,2),(56,3)),(("mul",3,3),(56,4)),(("mul",12,5),(87,6)),(("divmod",1,2),(45,5)),(("divmod",13,3),(85,7)),(("and",13,6),(34,3))]:
        assert price(*q)[1:3] == want, (q, price(*q))
    print("six worked examples of the page: ok")

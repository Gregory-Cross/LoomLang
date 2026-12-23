"""Numbers for OWNER.md and for claims on the draft's owner page. Prices from prices.py."""
from prices import bits, row
S = 2 ** 100 - 1
def member(s, v): z = s >> v; return row("shr", bits(s), bits(v))[1] + row("and", bits(z), 1)[1] + 3
c = [member(S, v) for v in range(100)]
print("is v in S, 100 vertices, three reads included: least", min(c), "at v =", c.index(min(c)), " most", max(c), "at v =", c.index(max(c)), " mean", sum(c) / 100)
print("S and T:", row("and", 100, 100)[1])
i = [row("shl", 1, bits(v))[1] + row("or", 100, v + 1)[1] + 3 for v in range(100)]; print("put v into S: least", min(i), "most", max(i), "mean", sum(i) / 100)
print("digit entries of one size pass of a product, 100 by 100 digits:", 2 * 100 * 100)
for n, d in ((7, 1), (7, 3), (7, 7), (1208925819614629174706179, 8)):
    a, b = bits(n), bits(d); print("CASES-DIVMOD-COMPARE funded pair", (n, d), {w: row("div", a, b, w)[1] for w in ("page", "draft", "dot")})

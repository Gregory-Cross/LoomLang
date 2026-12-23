"""The seven rows of E4-b as functions of the headers, and the digits that each pass reads. Exact integers only.

Written from EDITION.md E4-b. `quote` sees widths, the mark "is zero" of the divisor and the work that is left, never a digit.
"""
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
EXPRESSION = {"add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)", "divmod": "3+bits(quotient)+bits(remainder)",
              "shl": "bits(left<<right)", "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}


def bits(x):
    return max(1, x.bit_length())


def points(*members):
    return {"kind": "set", "members": sorted(set(members))}


def interval(lower, upper):
    return {"kind": "interval", "lower": lower, "upper": upper}


def power(e, plus, minus):
    """The number 2^e + plus - minus, not written out."""
    return {"minus": minus, "plus": plus, "power": e}


def old_quote(op, a, b):
    """add, sub and compare: E3-b."""
    m, p = max(a, b), bits(2 * (a + b + 2))
    if op == "compare":
        g = 1 + (2 * m if a == b else 0)
        return dict(row="compare", R=3, T=4 * p, p=p, m=m, a=a, b=b, alpha=a + b, gamma=g, w=a + b + 3 + 4 * p + g, c=2, S=None)
    if op == "add":
        R, S = m + 1, points(a + 1) if a == b >= 2 else points(m, m + 1)
    else:
        R = a
        S = (interval(1, 1) if a < b else interval(1, max(1, a - 1)) if a == b else interval(1, a) if a == b + 1 else points(a - 1, a))
    return dict(row=op, R=R, T=4 * p, p=p, m=m, a=a, b=b, w=a + b + R + 4 * p + 2 * (m + 1), c=None, S=S)


def quote(op, a, b, zero=False, W=0):
    """Table E4-b. c is None if the row has a size pass; `headers` is the width that the headers of a far right shift fix."""
    m, alpha, p = max(a, b), a + b, bits(2 * (a + b + 2))
    q = dict(a=a, b=b, alpha=alpha, c=None, S=None, headers=None, certificate=None)
    if op == "mul":
        R = a + b
        q.update(route="mul.natural", R=R, T=8 * p, gamma=2 * (a * b + R), S=points(1, m) if min(a, b) == 1 else points(a + b - 1, a + b))
    elif op == "divmod" and zero:
        q.update(route="divmod.zero", R=3, T=0, gamma=1, c=3)
    elif op == "divmod":
        K, L = max(1, a - b + 1), min(a, b)
        R = 3 + K + L
        q.update(K=K, L=L, R=R)
        if a < b:
            q.update(route="divmod.short", T=8 * p, gamma=2 * R, c=a + 4)
        else:
            B = b + 1
            q.update(route="divmod.funded", T=B + 8 * p, gamma=2 * B + 2 * K * (3 * B + 1) + 2 * b + 3,
                     S=interval(a + 4, a + 4) if b == 1 else interval(5, R))
    elif op == "shl":
        low, high = (0, 1) if b == 1 else (b - 1, b)
        if b >= bits(W) + 2:
            lower, upper = power(b - 1, a, 0), power(b, a, 1)
            S = {"kind": "point-interval", "lower": lower, "point": 1, "upper": upper} if a == 1 else interval(lower, upper)
            q.update(route="shl.natural", S=S, certificate=dict(available=W, power=b - 1, row="shl.natural", width=b), w=None)
            return q
        least, most = (0, 1) if b == 1 else (2 ** (b - 1), 2 ** b - 1)
        R = a + most
        p = bits(2 * (R + 2))
        S = interval(a + least, R) if a > 1 else interval(1, 2) if b == 1 else {"kind": "point-interval", "lower": 1 + least, "point": 1, "upper": R}
        q.update(route="shl.natural", R=R, T=4 * p, gamma=b + 1 + R, S=S)
    elif op == "shr":
        p = bits(2 * (a + 2))
        if b > bits(a):
            q.update(R=1, gamma=1, S=interval(1, 1), headers=1)
        else:
            least, most = (0, 1) if b == 1 else (2 ** (b - 1), 2 ** b - 1)
            R = max(1, a - least)
            q.update(R=R, gamma=b + R, S=interval(max(1, a - most), R))
        q.update(route="shr.natural", T=4 * p)
    else:
        R = min(a, b) if op == "and" else m
        S = (points(m) if op == "or" else (points(a) if a == b else interval(1, min(a, b))) if op == "and" else
             (points(m) if a != b else interval(1, max(1, a - 1))))
        q.update(route=op + ".natural", R=R, T=4 * p, gamma=2 * (m + 1), S=S)
    q.update(p=p, w=alpha + q["R"] + q["T"] + q["gamma"])
    return q


def less(s, C):
    """max(0, s - C) for an end point s, a number or a power."""
    if isinstance(s, dict):
        e, k = s["power"], s["minus"] + C - s["plus"]
        # 2^e <= k, decided without forming 2^e
        return 0 if k > 0 and (k.bit_length() > e) else power(e, s["plus"], s["minus"] + C)
    return max(0, s - C)


def image(S, C):
    if S["kind"] == "set":
        return points(*(max(0, s - C) for s in S["members"]))
    lower, upper = less(S["lower"], C), less(S["upper"], C)
    if S["kind"] == "interval":
        return interval(lower, upper)
    point = max(0, 1 - C)
    if lower == 0:                                     # the point is then 0 too: one piece
        return interval(0, upper)
    return {"kind": "point-interval", "lower": lower, "point": point, "upper": upper}


def least(D):
    return D["members"][0] if D["kind"] == "set" else D.get("point", D["lower"])


def most(D):
    return D["members"][-1] if D["kind"] == "set" else D["upper"]


def sole(D):
    """The one number of D, or None."""
    if D["kind"] == "set":
        return D["members"][0] if len(D["members"]) == 1 else None
    return D["lower"] if D["kind"] == "interval" and D["lower"] == D["upper"] and not isinstance(D["lower"], dict) else None


def width(op, x, y):
    """The exact construction, without forming a shifted number."""
    a = bits(x)
    if op == "shl":
        return a + y if x else 1
    if op == "shr":
        return max(1, a - y)
    if op == "divmod":
        return 3 if y == 0 else 3 + bits(x // y) + bits(x % y)
    return bits(result(op, x, y))


def result(op, x, y):
    if op == "divmod":
        return divmod(x, y)
    if op == "shr":
        return x >> y if y < bits(x) else 0
    if op == "shl":
        return x << y if x else 0
    return {"add": lambda: x + y, "sub": lambda: max(0, x - y), "mul": lambda: x * y, "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y}[op]()


def ranges(op, x, y, phase):
    """[(position, first, last, sweep)] of E4-b, for the phases "SizePass" and "Stage"."""
    a, b = bits(x), bits(y)
    size = phase == "SizePass"
    if op == "mul" and not size:                       # the columns that are written: the whole widths unless a factor is 0
        c = width(op, x, y)
        return [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]
    if op in ("mul", "add", "sub"):
        return [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")]
    if op == "compare":
        if a != b:
            return []
        d = bits(x ^ y) - 1 if x != y else 0
        return [(1, a - 1, d, "compare"), (2, a - 1, d, "compare")]
    if op == "divmod":
        if y == 0:
            return []
        if a < b:
            return [(1, a - 1, 0, "remainder-emission")]
        return [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")] + ([(2, 0, b - 1, "subtract")] if x >= y else [])
    if op == "shl":
        if size:
            return [(2, b - 1, 0, "amount")] + ([(1, 0, 0, "zero-test")] if a == 1 else [])
        return [(1, 0, a - 1, "copy")] if x else []
    if op == "shr":
        if size:
            return [(2, b - 1, 0, "amount")]
        return [(1, y, a - 1, "copy")] if y < a else []
    c, top = width(op, x, y), min(a, b) if op == "and" else max(a, b)
    if size:
        return [(k, min(top, n) - 1, c - 1, "column") for k, n in ((1, a), (2, b)) if min(top, n) >= c]
    return [(k, 0, min(c, n) - 1, "column") for k, n in ((1, a), (2, b))]

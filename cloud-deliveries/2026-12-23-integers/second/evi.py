"""An evaluator for starts of the profiles trial-integers and a4-pair, written from the page
on integers and the pages of edition 4 alone. The part for a4-pair was taken over.

    run(document, observer) -> list of record lines (no newline)
    steps(op, x, y)         -> what the step schedule of an operation on integers does (I-d)
    integer_price(op, x, y) -> row, letters, work and construction of such an operation
    python3 evi.py FILE.jsonl ordinary|linked-exact
        one JSON line for each start: the list of its record lines, or {"incomplete": reason},
        or {"refused": reason}
    python3 evi.py --one FILE ordinary|linked-exact
        FILE is one document; prints its record lines as they are. Exit 2 if refused

Checked of a document: the pool, the operations of prim and their operand counts, that a site
stands at one place, the screen of E4-d, and built-in choices declared again. For the rest it is
assumed to be valid and free of grounds.
"""
import json
import sys
import threading

sys.set_int_max_str_digits(0)

PROFILES = ("a4-pair", "trial-integers")
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
BINARY_INTEGER = ("iadd", "isub", "imul", "idivmod", "icompare")
UNARY_INTEGER = ("ineg", "iabs")
INTEGER = BINARY_INTEGER + UNARY_INTEGER
NUMBERS = ("natural", "negative")
RESULT_BIT_LIMIT = 4_000_000   # a limit of this build (E4-e), not a rule of the edition


def dumps(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# ---------------------------------------------------------------- values

class Nat:
    __slots__ = ("name", "n")
    kind = "natural"

    def __init__(self, name, n):
        self.name, self.n = name, n

    def h(self):
        return bits(self.n)

    def header(self):
        return {"kind": "natural"}


class Neg:
    """A negative; n is the number itself, so it is below 0."""
    __slots__ = ("name", "n")
    kind = "negative"

    def __init__(self, name, n):
        self.name, self.n = name, n

    def h(self):
        return bits(self.n)

    def header(self):
        return {"kind": "negative"}


class Tup:
    __slots__ = ("name", "slots")
    kind = "tuple"

    def __init__(self, name, slots):
        self.name, self.slots = name, slots

    def h(self):
        return 1

    def header(self):
        return {"kind": "tuple", "arity": len(self.slots)}


class Case:
    __slots__ = ("name", "tag", "slots")
    kind = "case"

    def __init__(self, name, tag, payload):
        self.name, self.tag, self.slots = name, tag, [payload]   # tag: [choice, count, alternative]

    def h(self):
        return 1

    def header(self):
        return {"kind": "case", "choice": self.tag[0], "count": self.tag[1],
                "alternative": self.tag[2]}


class Got:
    """An obtained value. `paid` is the payment that goes with it; `origin` is set
    exactly if the value is a bare none."""
    __slots__ = ("value", "paid", "origin")

    def __init__(self, value, paid, origin=None):
        self.value, self.paid, self.origin = value, paid, origin

    def supplier(self):
        return self.origin if self.origin else self.paid

    def item(self, position, place=None):
        """An operand (with a place) or a completed argument (without one)."""
        out = {"position": position, "reference": self.value.name}
        out["origin" if self.origin else "paid_event"] = self.supplier()
        if place:
            out["site"] = place
        return out

    def ready(self, position):
        """An item of prepayment or ready_arguments: a bare none has both members."""
        out = {"position": position, "reference": self.value.name, "paid_event": self.paid}
        if self.origin:
            out["origin"] = self.origin
        return out


# ---------------------------------------------------------------- prices

def bits(n):
    """The width; for a negative that of its magnitude."""
    return n.bit_length() or 1


def digits(n):
    return format(abs(n), "b")


def num_set(*members):
    return {"kind": "set", "members": sorted(set(members))}


def interval(lower, upper):
    return {"kind": "interval", "lower": lower, "upper": upper}


def point_interval(point, lower, upper):
    return {"kind": "point-interval", "point": point, "lower": lower, "upper": upper}


def possible_widths(row, a, b, certified=False):
    """S of table 'S and D'."""
    m = max(a, b)
    if row == "add.natural":
        return num_set(a + 1) if a == b >= 2 else num_set(m, m + 1)
    if row == "sub.natural":
        if a < b:
            return interval(1, 1)
        if a == b:
            return interval(1, max(1, a - 1))
        return interval(1, a) if a == b + 1 else num_set(a - 1, a)
    if row == "mul.natural":
        return num_set(1, m) if min(a, b) == 1 else num_set(a + b - 1, a + b)
    if row == "divmod.funded":
        return interval(a + 4, a + 4) if b == 1 else interval(max(5, a - b + 4), a + 4)
    if row == "shl.natural":
        if certified:
            low = {"minus": 0, "plus": a, "power": b - 1}
            high = {"minus": 1, "plus": a, "power": b}
        elif b == 1:
            return interval(a, a + 1) if a >= 2 else interval(1, 2)
        else:
            low, high = a + (1 << (b - 1)), a + (1 << b) - 1
        return interval(low, high) if a >= 2 else point_interval(1, low, high)
    if row == "shr.natural":
        if b > bits(a):
            return interval(1, 1)
        low = 0 if b == 1 else 1 << (b - 1)
        return interval(max(1, a - ((1 << b) - 1)), max(1, a - low))
    if row == "and.natural":
        return num_set(a) if a == b else interval(1, min(a, b))
    if row == "or.natural":
        return num_set(m)
    if row == "xor.natural":
        return num_set(m) if a != b else interval(1, max(1, a - 1))
    return None


def end_image(end, C):
    """The image of one number of S under s -> max(0, s-C), written as D writes it."""
    if isinstance(end, int):
        return max(0, end - C)
    if (1 << end["power"]) + end["plus"] <= end["minus"] + C:
        return 0
    return {"minus": end["minus"] + C, "plus": end["plus"], "power": end["power"]}


def deficit_image(S, C):
    if S["kind"] == "set":
        return num_set(*(end_image(s, C) for s in S["members"]))
    low, high = end_image(S["lower"], C), end_image(S["upper"], C)
    if S["kind"] == "interval":
        return interval(low, high)
    point = end_image(S["point"], C)
    if point == 0 and low == 0:
        return interval(0, high)
    return point_interval(point, low, high)


def ends(D):
    """Least and greatest number, as written."""
    if D["kind"] == "set":
        return D["members"][0], D["members"][-1]
    return (D["point"] if D["kind"] == "point-interval" else D["lower"]), D["upper"]


def only_member(D):
    low, high = ends(D)
    return low if isinstance(low, int) and low == high else None


def natural_price(op, x, y, W):
    """Row, letters and work of an operation of prim (compare excepted) on two numbers.
    Uses the headers of x and y and, for shl, W."""
    a, b = bits(x), bits(y)
    m = max(a, b)
    out = {"a": a, "b": b, "R": None, "p": None, "T": None, "gamma": None, "w": None}
    out["row"] = op + ".natural"
    p = bits(2 * (a + b + 2))
    if op == "add":
        R, T, gamma = m + 1, 4 * p, 2 * (m + 1)
    elif op == "sub":
        R, T, gamma = a, 4 * p, 2 * (m + 1)
    elif op == "mul":
        R = a + b
        T, gamma = 8 * p, 2 * (a * b + R)
    elif op == "divmod":
        if y == 0:
            out["row"] = "divmod.zero"
            R, T, gamma = 3, 0, 1
        else:
            out["K"], out["L"] = max(1, a - b + 1), min(a, b)
            R = a + 4
            if a < b:
                out["row"] = "divmod.short"
                T, gamma = 8 * p, R
            else:
                out["row"] = "divmod.funded"
                B, K = b + 1, out["K"]
                T, gamma = B + 8 * p, 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
    elif op == "shl":
        if b >= bits(W) + 2:
            return out                               # certified: w > 2^(b-1) > W
        R = a + (1 << b) - 1
        p = bits(2 * (R + 2))
        T, gamma = 4 * p, b + 1 + R
    elif op == "shr":
        p = bits(2 * (a + 2))
        T = 4 * p
        if b <= bits(a):
            R = max(1, a - (0 if b == 1 else 1 << (b - 1)))
            gamma = b + R
        else:
            R = gamma = 1
    else:
        R = min(a, b) if op == "and" else m
        T, gamma = 4 * p, R + 1
    out.update(R=R, p=p, T=T, gamma=gamma, w=a + b + R + T + gamma)
    return out


def construction(op, x, y):
    """c of a natural row; a shift is not formed for it."""
    if op == "add":
        return bits(x + y)
    if op == "sub":
        return bits(max(x - y, 0))
    if op == "mul":
        return bits(x * y)
    if op == "divmod":
        return 3 if y == 0 else 3 + bits(x // y) + bits(x % y)
    if op == "shl":
        return bits(x) + y if x else 1
    if op == "shr":
        return max(1, bits(x) - y)
    return bits(bitwise(op, x, y))


def bitwise(op, x, y):
    return x & y if op == "and" else x | y if op == "or" else x ^ y


def price(op, x, y, W):
    """Price of one of the seven operations on two numbers with W work left. In a certified
    stop R, p, T, gamma, w and c are None. S is in the form of the record, None if the row
    isn't sized."""
    if op not in SEVEN:
        raise ValueError(op)
    q = natural_price(op, x, y, W)
    certified = q["w"] is None
    out = {k: q[k] for k in ("row", "a", "b", "R", "p", "T", "gamma", "w")}
    out["c"] = None if certified else construction(op, x, y)
    out["S"] = possible_widths(q["row"], q["a"], q["b"], certified)
    return out


# ---------------------------------------------------------------- digit ranges

def size_ranges(op, x, y, c):
    """(position, first, last, sweep) of the size pass."""
    a, b = bits(x), bits(y)
    if op in ("add", "sub", "mul"):
        return [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")]
    if op == "divmod":
        out = [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")]
        return out + [(2, 0, b - 1, "subtract")] if x >= y else out
    if op == "shl":
        out = [(2, b - 1, 0, "amount")]
        return out + [(1, 0, 0, "zero-test")] if a == 1 else out
    if op == "shr":
        return [(2, b - 1, 0, "amount")]
    t = min(a, b) if op == "and" else max(a, b)
    return [(pos, min(t, v) - 1, c - 1, "column")
            for pos, v in ((1, a), (2, b)) if min(t, v) >= c]


def stage_ranges(op, x, y, c):
    a, b = bits(x), bits(y)
    if op in ("add", "sub", "divmod"):
        return size_ranges(op, x, y, c)
    if op == "shl":
        return [(1, 0, a - 1, "copy")] if x else []
    if op == "shr":
        return [(1, y, a - 1, "copy")] if y < a else []
    return [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]


def written_ranges(ranges, operands):
    return [{"first": first, "last": last, "position": pos,
             "reference": operands[pos - 1].name, "sweep": sweep}
            for pos, first, last, sweep in ranges]


# ---------------------------------------------------------------- integers (I-b, I-c, I-d)

def like_signs(x, y):
    """Both naturals or both negatives. The kinds alone decide."""
    return (x < 0) == (y < 0)


def integer_division(x, y):
    """(q, r) with x = yq + r and 0 <= r < |y|."""
    r = x % abs(y)
    return (x - r) // y, r


def integer_price(op, x, y=None):
    """Row, class, letters, w and c of an operation on integers. The row and w come from the
    headers alone; c of a sized row is the only thing that looks at the numbers."""
    a = bits(x)
    out = {"a": a}
    if op in UNARY_INTEGER:
        p = bits(2 * (a + 2))
        out.update(row=op + ".integer", kind="paired", alpha=a, R=a, p=p, T=2 * p, gamma=a, c=a)
        out["w"] = a + a + 2 * p + a            # alpha + R + T + gamma
        return out
    b = bits(y)
    m, p = max(a, b), bits(2 * (a + b + 2))
    out.update(b=b, alpha=a + b, p=p)
    kind = "sized"
    if op in ("iadd", "isub"):
        if like_signs(x, y) == (op == "iadd"):
            row, R, T, gamma = "sum", m + 1, 4 * p, 2 * (m + 1)
        else:
            row, R, T, gamma = "difference", m, 4 * p, 2 * m
        c = bits(x + y if op == "iadd" else x - y)
    elif op == "imul":
        row, R, T, gamma, c = "integer", a + b, 8 * p, 2 * (a * b + a + b), bits(x * y)
    elif op == "icompare":
        kind, R, T, c = "paired", 3, 4 * p, 2
        digits_read = like_signs(x, y) and a == b
        row, gamma = ("digits", 1 + 2 * m) if digits_read else ("header", 1)
    elif y == 0:
        kind, row, R, T, gamma, c = "work", "undefined", 0, 0, 1, 0
        del out["p"]
    elif a < b and x >= 0:
        kind, row, R, T, gamma, c = "paired", "short", a + 4, 8 * p, a + 4, a + 4
    else:
        q, r = integer_division(x, y)
        c = 3 + bits(q) + bits(r)
        if a < b:
            row, R, T, gamma = "short-negative", b + 4, 4 * p, 2 * b + 4
        else:
            B, K = b + 1, a - b + 1
            N = 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
            out["K"] = K
            if x >= 0:
                row, R, T, gamma = "funded", a + 4, B + 8 * p, N
            else:
                row, R, T, gamma = "funded-negative", a + 5, B + 10 * p, N + 1
    out.update(row="%s.%s" % (op, row), kind=kind, R=R, T=T, gamma=gamma, c=c,
               w=a + b + R + T + gamma)
    return out


def integer_widths(row, a, b):
    """S of the table in I-c."""
    m = max(a, b)
    if row in ("iadd.sum", "isub.sum"):
        return num_set(a + 1) if a == b >= 2 else num_set(m, m + 1)
    if row in ("iadd.difference", "isub.difference"):
        if a == b:
            return interval(1, max(1, a - 1))
        return interval(1, m) if abs(a - b) == 1 else num_set(m - 1, m)
    if row == "imul.integer":
        return num_set(1, m) if min(a, b) == 1 else num_set(a + b - 1, a + b)
    if row == "idivmod.short-negative":
        return interval(5, b + 4) if a == b - 1 else num_set(b + 3, b + 4)
    if row == "idivmod.funded":
        return interval(a + 4, a + 4) if b == 1 else interval(max(5, a - b + 4), a + 4)
    if row == "idivmod.funded-negative":
        if b == 1:
            return interval(a + 4, a + 4)
        low = 5 if a == b else 6 if a == b + 1 else a - b + 4
        return interval(low, a + 5 if a <= 2 * b - 3 else a + 4)
    return None


def integer_ranges(row, x, y, c, emission):
    """(position, first, last, sweep) of the size pass or of the emission."""
    a = bits(x)
    if row in ("ineg.integer", "iabs.integer"):
        return [(1, 0, a - 1, "copy")]
    b = bits(y)
    if row == "imul.integer" and emission:
        return [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]
    if row == "idivmod.short":
        return [(1, a - 1, 0, "remainder-emission")]
    if row == "idivmod.short-negative":
        return [(1, 0, a - 1, "complement"), (2, 0, b - 1, "complement")]
    if row in ("idivmod.funded", "idivmod.funded-negative"):
        out = [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")]
        if abs(x) >= abs(y):
            out.append((2, 0, b - 1, "subtract"))
        if row == "idivmod.funded-negative":
            out.append((2, 0, b - 1, "complement"))
        return out
    return [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")]


class Counter:
    """Counts reserved and carried-out steps, the cells formed, and the largest value that a
    field had to hold."""
    def __init__(self):
        self.reserved = self.done = self.cells = self.field = 0

    def step(self, done=True):
        self.reserved += 1
        self.done += done

    def cell(self):
        self.cells += 1

    def hold(self, *values):
        self.field = max(self.field, *values)


def steps(op, x, y=None):
    """Carry out the schedule of I-d digit by digit on the magnitudes. Gives a dict: `steps`
    reserved (gamma of the table), `done` those not skipped, `cells` formed, `field` the largest
    number held in a field, and the findings: `value` and `width`, or `quotient`, `remainder`
    and `widths` (found by the first pass). Signs are put on by the kinds alone."""
    n = Counter()
    xd = digit_list(x)
    if op in UNARY_INTEGER:
        out = []
        for i in range(len(xd)):
            n.step()
            n.cell()
            n.hold(i)
            out.append(xd[i])
        size = number(out)
        return finish(n, value=-size if op == "ineg" and x >= 0 else size, width=len(xd))
    yd = digit_list(y)
    a, b = len(xd), len(yd)
    if op == "icompare":
        if not like_signs(x, y) or a != b:
            n.step()
            order = (0 if x < 0 else 2) if not like_signs(x, y) else \
                (0 if (a < b) == (x >= 0) else 2)
            return finish(n, value=order, width=1)
        relation = 0
        for _ in range(2):              # 2m as in E4: digits of both operands, one by one
            for i in range(a - 1, -1, -1):
                n.step(relation == 0)
                n.hold(i)
                relation = relation or xd[i] - yd[i]
        n.step()
        if x < 0:
            relation = -relation
        return finish(n, value=1 + (relation > 0) - (relation < 0), width=1)
    if op == "idivmod":
        if not any(yd):
            n.step()
            return finish(n, value=None, width=None)
        if a < b:
            return (short_negative if x < 0 else short)(n, x, y, xd, yd)
        return funded(n, x, y, xd, yd)
    if op == "imul":
        return product(n, x, y, xd, yd)
    negative = y < 0 if op == "iadd" else y >= 0          # the sign with which y goes in
    if (x < 0) == negative:
        return total(n, x < 0, xd, yd)
    return difference(n, x < 0, xd, yd)


def finish(n, **found):
    return dict(found, steps=n.reserved, done=n.done, cells=n.cells, field=n.field)


def digit_list(z):
    """The digits of the magnitude, the lowest first."""
    return [int(d) for d in digits(z)[::-1]]


def at(d, i):
    return d[i] if i < len(d) else 0


def number(d):
    return sum(v << i for i, v in enumerate(d))


def total(n, negative, xd, yd):
    m = max(len(xd), len(yd))
    width, out = 0, []
    for emission in (False, True):
        carry = 0
        for i in range(m + 1):
            v = at(xd, i) + at(yd, i) + carry
            carry = v >> 1
            n.hold(i)
            if emission:
                n.step(i < (width or 1))
                if i < (width or 1):
                    out.append(v & 1)
                    n.cell()
            else:
                n.step()
                if v & 1:
                    width = i + 1
    value = number(out)
    return finish(n, value=-value if negative else value, width=width or 1)


def difference(n, x_negative, xd, yd):
    """x and y go in with unlike signs: |x| - |y| with the sign of x."""
    m = max(len(xd), len(yd))
    borrow, top = [0, 0], [0, 0]        # of |x|-|y| and of |y|-|x|
    for i in range(m):
        n.step()
        for k, (u, v) in enumerate(((xd, yd), (yd, xd))):
            t = at(u, i) - at(v, i) - borrow[k]
            borrow[k] = t < 0
            if t & 1:
                top[k] = i + 1
        n.hold(i, *top)
    k = 0 if not borrow[0] else 1
    if borrow[k]:
        raise AssertionError("both differences have a borrow")
    u, v = ((xd, yd), (yd, xd))[k]
    width, carry, out = top[k] or 1, 0, []
    for i in range(m):
        n.step(i < width)
        t = at(u, i) - at(v, i) - carry
        carry = t < 0
        if i < width:
            out.append(t & 1)
            n.cell()
    value = number(out)
    return finish(n, value=-value if value and x_negative == (k == 0) else value, width=width)


def product(n, x, y, xd, yd):
    a, b = len(xd), len(yd)
    for emission in (False, True):      # ab digit products and a+b digits of the result, twice
        rows = [0] * (a + b)
        for j in range(b):
            carry = 0
            for i in range(a):
                n.step()
                t = rows[i + j] + (xd[i] & yd[j]) + carry
                rows[i + j], carry = t & 1, t >> 1
            rows[j + a] = carry
        width = 1
        for i in range(a + b):
            n.step()
            if rows[i]:
                width = i + 1
    value = number(rows)
    n.cells = width
    return finish(n, value=value if like_signs(x, y) else -value, width=width)


def short(n, x, y, xd, yd):
    out = [0] * len(xd)
    for i in range(len(xd) - 1, -1, -1):
        n.step()
        n.hold(i)
        out[i] = xd[i]
        n.cell()
    for _ in range(1 + 3):              # the digit 0 of q, then head and two slots
        n.step()
        n.cell()
        n.hold(n.cells)
    return finish(n, quotient=0, remainder=number(out), widths=(1, len(xd)))


def short_negative(n, x, y, xd, yd):
    """r = |y| - |x|, q = -1 for y > 0 and 1 for y < 0."""
    b, width, out = len(yd), 0, []
    for emission in (False, True):
        borrow = 0
        for i in range(b):
            t = yd[i] - at(xd, i) - borrow
            borrow = t < 0
            n.hold(i)
            if not emission:
                n.step()
                if t & 1:
                    width = i + 1
                    n.hold(width)
            else:
                n.step(i < width)
                if i < width:
                    out.append(t & 1)
                    n.cell()
    for _ in range(1 + 3):
        n.step()
        n.cell()
        n.hold(n.cells)
    return finish(n, quotient=1 if y < 0 else -1, remainder=number(out), widths=(1, width))


def funded(n, x, y, xd, yd):
    """Section 1 of DIVISION on the magnitudes, with the three changes of I-d if x < 0."""
    a, b = len(xd), len(yd)
    B, K, up = b + 1, a - b + 1, x < 0
    width_q = width_r = 0               # noted by the first pass; 0 is 'none yet'
    zero_place = K                      # t: the lowest place with quotient digit 0, else K
    high_s = 0                          # highest digit 1 of s, plus 1 (only x < 0)
    q_cells, r_cells = {}, {}
    n.hold(K)
    for emission in (False, True):
        plus_one = up and emission and high_s > 0       # the case s != 0, |q| = Q+1
        # (i) load
        buffer = [0] * B
        for i in range(B - 1, -1, -1):
            n.step()
            buffer[i] = xd[i + K] if i <= b - 2 else 0
        # change 3: the digit of Q+1 at place K
        if up and emission:
            carried = plus_one and zero_place == K
            n.step(carried)
            if carried:
                q_cells[K] = 1
                n.cell()
        # (ii) rounds
        for k in range(K - 1, -1, -1):
            n.hold(k)
            for i in range(B - 1, -1, -1):              # shift
                n.step()
                buffer[i] = buffer[i - 1] if i else xd[k]
            relation = 0                                # compare
            for i in range(B - 1, -1, -1):
                n.step()
                if not relation:
                    relation = buffer[i] - at(yd, i)
            digit = int(relation >= 0)
            borrow = 0                                  # subtract, or skip
            for i in range(B):
                n.step(bool(digit))
                if digit:
                    t = buffer[i] - at(yd, i) - borrow
                    buffer[i], borrow = t & 1, int(t < 0)
            if borrow:
                raise AssertionError("borrow left")
            n.step()                                    # quotient
            if not emission:
                if not width_q and (digit or k == 0):
                    width_q = k + 1
                if up and not digit:
                    zero_place = k
            else:
                if plus_one:
                    digit = digit if k > zero_place else int(k == zero_place)
                if k < width_q:
                    q_cells[k] = digit
                    n.cell()
        # (iii) remainder
        if not up:
            for i in range(b - 1, -1, -1):
                n.step()
                if not emission:
                    if not width_r and (buffer[i] or i == 0):
                        width_r = i + 1
                elif i < width_r:
                    r_cells[i] = buffer[i]
                    n.cell()
        else:
            borrow = high_c = 0
            for i in range(b):
                n.step()
                t = yd[i] - buffer[i] - borrow
                borrow = int(t < 0)
                if not emission:
                    if buffer[i]:
                        high_s = i + 1
                    if t & 1:
                        high_c = i + 1
                elif i < width_r:
                    r_cells[i] = t & 1 if plus_one else 0
                    n.cell()
            if borrow:
                raise AssertionError("borrow left")
            if not emission:                            # both widths are known now
                width_r = high_c if high_s else 1
                if high_s and zero_place >= width_q:
                    width_q = zero_place + 1
        n.hold(width_q, width_r, zero_place, high_s)
        if not emission:
            found = (width_q, width_r)
    for _ in range(3):                                  # (iv) the pair
        n.step()
        n.cell()
    n.hold(n.cells)
    if sorted(q_cells) != list(range(found[0])) or sorted(r_cells) != list(range(found[1])):
        raise AssertionError("cells")
    size = number([q_cells[i] for i in range(found[0])])
    return finish(n, quotient=size if like_signs(x, y) else -size,
                  remainder=number([r_cells[i] for i in range(found[1])]), widths=found)

# ---------------------------------------------------------------- the machine

EXPRESSION = {
    "add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)",
    "divmod": "3+bits(quotient)+bits(remainder)", "shl": "bits(left<<right)",
    "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)",
    "xor": "bits(left^right)", "iadd": "bits(left+right)", "isub": "bits(left-right)",
    "imul": "bits(left*right)", "idivmod": "3+bits(quotient)+bits(remainder)"}

RESULT_KIND = {
    "add": "constructed-sum", "sub": "constructed-difference", "compare": "order-case",
    "mul": "constructed-product", "divmod": "formed-tuple", "shl": "constructed-shift",
    "shr": "constructed-shift", "and": "constructed-bits", "or": "constructed-bits",
    "xor": "constructed-bits", "iadd": "constructed-sum", "isub": "constructed-difference",
    "imul": "constructed-product", "idivmod": "formed-tuple", "icompare": "order-case",
    "ineg": "constructed-negation", "iabs": "constructed-absolute-value"}


class Stopped(Exception):
    """A refusal or an interruption; `stop` is terminal.stop."""
    def __init__(self, stop, public):
        self.stop, self.public = stop, public


class Unmatched(Exception):
    def __init__(self, definition, arguments):
        self.definition, self.arguments = definition, arguments


class Refused(Exception):
    """The document is refused: exit 2 and no line."""


class Incomplete(Exception):
    """A limit of this build was met; `lines` are the whole lines written before."""
    lines = ()


class Plan:
    """What an event does once it is quoted. `kind` is 'sized', 'paired' or 'work'."""
    def __init__(self, kind, w, c, quote, stage, size=None, evidence=None, position=None,
                 primitive=None):
        self.kind = kind            # sized | paired | work
        self.w = w                  # None: certified stop
        self.c = c                  # a number, or for a sized row a function giving it
        self.quote = quote          # members of the Quote besides phase
        self.stage = stage          # () -> (members of Stage, result)
        self.size = size            # c -> members of SizePass; None: no size pass
        self.evidence = evidence    # visit -> (members of a refused WorkCheck, width, deficit)
        self.position = position    # members of PositionCheck
        self.primitive = primitive  # (route, kind, route kept at a hold)


class Machine:
    def __init__(self, doc, observer, write):
        self.doc, self.observer = doc, observer
        self.profile = doc["context"]["descriptors"]["profile"]
        self.write = write          # takes each whole line as it is made
        self.definitions = doc["program"]["definitions"]
        self.entry = doc["program"]["entry"]
        self.initial = [doc["grant"]["W"], doc["grant"]["C"]]
        self.left = list(self.initial)
        self.paid_sum = [0, 0]
        self.latest = [0, 0]
        self.commits = self.activations = self.formed = 0
        self.visits = {}
        self.calls, self.primitives, self.constructions = [], [], []   # pending frames
        self.analyses = []                                             # entered, not selected
        self.sample = None
        schedule = doc["context"]["schedule"]
        self.schedule = schedule if isinstance(schedule, dict) else None
        decls = doc["declarations"]
        self.choices = dict(decls.items() if isinstance(decls, dict) else decls)
        self.choices.update(built_in_choices(self.profile))
        self.load_pool()
        self.context = self.start_context()

    # ---- pool, names, context (E4-c)

    def load_pool(self):
        pool, built = self.doc["pool"], {}

        def build(label):
            if label in built:
                return built[label]
            e = pool[label]
            if isinstance(e, int) or e[0] in NUMBERS:
                n = spelled(e)
                value = self.zero if n == 0 else Nat(label, n) if n > 0 else Neg(label, n)
            elif e[0] == "tuple":
                value = Tup(label, [build(x) for x in e[1]])
            else:
                value = Case(label, [e[1], e[2], e[3]], build(e[4]))
            built[label] = value
            return value

        self.zero = Nat(["canonical", "natural-zero"], 0)
        for label in pool:
            build(label)
        self.pool = built
        self.has_zero = any(v is self.zero for v in built.values())

        roots = [self.doc["admissions"][self.doc["offered"][0]]] + self.doc["builtin_pool"]
        for d in self.definitions.values():
            roots += [node[1] for node in d["sites"].values() if node[0] == "literal"]
        used, todo = {}, [built[label] for label in roots]
        while todo:
            v = todo.pop()
            if id(v) not in used:
                used[id(v)] = v
                if v.kind not in NUMBERS:
                    todo += v.slots
        self.empty = next((v for v in used.values() if is_empty(v)), None) \
            or Tup(["builtin", "empty-tuple"], [])
        self.none = next((v for v in used.values() if v.kind == "case"
                          and v.tag == ["option", 2, 0] and is_empty(v.slots[0])), None) \
            or Case(["builtin", "none"], ["option", 2, 0], self.empty)
        if self.profile == "trial-integers":
            self.undefined = next((v for v in used.values() if v.kind == "case"
                                   and v.tag == ["undefined", 1, 0] and is_empty(v.slots[0])),
                                  None) \
                or Case(["builtin", "undefined"], ["undefined", 1, 0], self.empty)

    def start_context(self):
        doc, coverage = self.doc, {}
        for name, d in self.definitions.items():
            if "rules" in d:
                full = any(all(p[0] == "var" for p in r["patterns"]) for r in d["rules"])
                coverage[name] = "all-variable-head" if full else "coverage-unestablished"
        effects = ["unmatched-call"] if "coverage-unestablished" in coverage.values() else []
        self.handle = doc["offered"][0]
        self.offered = self.pool[doc["admissions"][self.handle]]
        out = dict(doc["context"])
        out.update(admitted_input=self.offered.name, choices=self.choices, entry=self.entry,
                   grant=doc["grant"], offered=doc["offered"], selection=doc["selection"],
                   meaning_manifest={"head_coverage": coverage, "possible_effects": effects})
        if self.has_zero:
            out["canonical_zero"] = self.zero.name
        return out

    def new(self, make, *contents):
        """Form a value: it takes the next number."""
        self.formed += 1
        return make(["formed", self.formed], *contents)

    def new_number(self, n):
        return self.new(Neg if n < 0 else Nat, n)

    # ---- lines

    def reach(self, d, occ):
        key = (d, occ)
        self.visits[key] = self.visits.get(key, 0) + 1
        return self.visits[key]

    def emit(self, line):
        line.update(batch=self.doc["batch"], start=self.doc["start"], observer=self.observer)
        self.write(dumps(line))

    def structure(self, transition, d, occ, activation, **members):
        line = dict(members, **place(d, occ))
        line.update(transition=transition, kind="private-structure", activation=activation,
                    available=self.left, committed_prefix=self.commits,
                    start_context=self.context)
        self.emit(line)

    # ---- one event (E4-b, E4-e)

    def event(self, name, d, occ, activation, source, make_plan):
        """Runs one event and writes its line. Gives (result, paid_event), or raises Stopped."""
        visit = self.reach(d, occ)
        W, C = before = list(self.left)
        where = place(d, occ)
        after = None
        if self.schedule and self.schedule["selection"] == [d, occ, visit]:
            after = self.schedule["after"]
        fragments, reached, released = [], [], []
        line = {
            "activation": activation, "attempted_debit": None, "balances_before": before,
            "committed_prefix_before": self.commits, "debit_attempted": False,
            "event": name, "event_debit": [0, 0], "fragments": fragments, "held_account": [],
            "holds_consumed": [], "holds_reached": reached, "holds_released": released,
            "initial": self.initial, "kind": "private-event", "outstanding": [0, 0],
            "pending_arguments": self.calls, "request_prefix": [], "source": source,
            "start_context": self.context, "trail_prefix": [], "visit": visit, **where}
        if self.constructions:
            line["pending_construction"] = self.constructions
        if self.primitives:
            line["pending_primitives"] = self.primitives

        def finish(phase, terminal, public=None):
            line.update(phase=phase, terminal=terminal, settled=self.left,
                        committed_pair=self.paid_sum, committed_prefix_after=self.commits,
                        latest_debit=self.latest)
            self.emit(line)
            if public:
                raise Stopped(terminal["stop"], public)

        def interrupted(outstanding, stage=None):
            stop = {"after": after, "cause": self.schedule["cause"], "phase": "HostStop",
                    "committed_pair": list(self.paid_sum), "committed_prefix": self.commits,
                    "outstanding_at_stop": outstanding, "visit": visit, **where}
            if stage:
                stop["scheduled_stage"] = stage
            return stop

        def refused(check, axis, requested, deficits):
            line.update(requested=requested, deficits=deficits)
            stop = {"axis": axis, "limiting_scope": "serial-root", "phase": check,
                    "visit": visit, **where}
            finish(check, {"stop": stop}, {"axis": axis})

        if after == "before-quote":
            line.update(requested=None, deficits=None, pending_loops=[],
                        pending_primitives=self.primitives)
            finish("HostStop", {"stop": interrupted([0, 0])}, {"cause": self.schedule["cause"]})

        plan = make_plan(W)
        w, c, sized = plan.w, plan.c, plan.kind == "sized"
        if plan.primitive:
            line["primitive"] = {"position_check": "unreached", "result_source": "unreached",
                                 "route": "unreached"}
        fragments.append(dict(plan.quote, phase="Quote", requested=[w, None if sized else c]))

        # the check
        funded = w is not None and w <= W
        if plan.kind == "paired":
            fragments.append({"phase": "PairCheck", "work_affordable": funded,
                              "construction_affordable": c <= C})
            if not funded or c > C:
                refused("PairCheck", "construction" if funded else "work", [w, c],
                        [max(0, w - W), max(0, c - C)])
        else:
            check = {"phase": "WorkCheck", "affordable": funded}
            fragments.append(check)
            if not funded and sized:
                evidence, width, deficit = plan.evidence(visit)
                check.update(evidence)
                refused("WorkCheck", "work", [w, width],
                        [None if w is None else w - W, deficit])
            elif not funded:
                refused("WorkCheck", "work", [w, c], [w - W, 0])

        # the holds
        if sized:
            fragments.append({"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]})
            reached.append([w, 0])
            c = c()
            if plan.size:
                fragments.append(dict(plan.size(c), phase="SizePass", construction=c))
            if c > C:
                fragments.append({"phase": "ConstructionCheck", "affordable": False,
                                  "deficit": c - C})
                fragments.append({"phase": "Release", "pair": [w, 0]})
                released.append([w, 0])
                refused("ConstructionCheck", "construction", [w, c], [0, c - C])
        pair = [w, c]
        line.update(requested=pair, deficits=[0, 0])
        hold = {"phase": "FullHold", "pair": pair, "unreserved": [W - w, C - c]}
        if sized:
            hold["replaces"] = [w, 0]
        fragments.append(hold)
        reached.append(pair)
        if after == "hold":
            fragments.append({"phase": "HostStop", "after": "hold", "outstanding": pair,
                              "cause": self.schedule["cause"]})
            fragments.append({"phase": "Release", "pair": pair})
            released.append(pair)
            if plan.primitive and plan.primitive[2]:
                line["primitive"]["route"] = plan.primitive[0]
            finish("HostStop", {"stop": interrupted(pair, "after_full_hold")},
                   {"cause": self.schedule["cause"]})

        # Stage and Commit
        if plan.position:
            fragments.append(dict(plan.position, phase="PositionCheck"))
        stage, result = plan.stage()
        fragments.append(dict(stage, phase="Stage"))
        self.commits += 1
        self.left = [W - w, C - c]
        self.paid_sum = [self.paid_sum[0] + w, self.paid_sum[1] + c]
        self.latest = pair
        paid = {"activation": 1 if activation is None else activation,
                "commit_ordinal": self.commits, "visit": visit, **where}
        fragments.append({"phase": "Commit", "debit": pair, "paid_event": paid,
                          "publication": stage})
        if self.doc["selection"] == [d, occ, visit]:
            self.sample = (pair, self.left)
        line.update(attempted_debit=pair, debit_attempted=True, event_debit=pair,
                    holds_consumed=[pair])
        if plan.primitive:
            route, kind, _ = plan.primitive
            line["primitive"] = {"route": route,
                                 "result_source": {"kind": kind, "reference": result.name}}
            if route not in ("natural-compare", "icompare.header", "icompare.digits"):
                line["primitive"]["position_check"] = "unreached"
        terminal = {"commit": paid}
        if after == "commit":
            terminal["stop"] = interrupted([0, 0], "after_commit")
            finish("Commit", terminal, {"cause": self.schedule["cause"]})
        finish("Commit", terminal)
        return result, paid

    # ---- plans

    def read_plan(self, value):
        return lambda W: Plan("work", 1, 0, {}, lambda: ({"reference": value.name}, value))

    def enter_plan(self, target, values, quote):
        """top.entry and call.ordinary; the result is the new activation."""
        def stage():
            self.activations += 1
            bindings = [{"binder": target + "." + p, "bound_by_commit": self.commits + 1,
                         "reference": v.name}
                        for p, v in zip(self.definitions[target]["parameters"], values)]
            return {"activation": self.activations, "bindings": bindings,
                    "definition": target}, self.activations
        return lambda W: Plan("work", 1, 0, quote, stage)

    def form_plan(self, values, tag=None):
        def stage():
            v = self.new(Case, tag, values[0]) if tag else self.new(Tup, values)
            return {"header": v.header(), "reference": v.name,
                    "slots": [s.name for s in values]}, v
        j = len(values)
        quote = {"arity": j, "contribution_reads": contributions(values)}
        w = sum(v.h() for v in values) + (2 if tag else j + 1)
        return lambda W: Plan("paired", w, j + 1, quote, stage)

    def handed_on(self, route, value, kind, accesses=()):
        return lambda: ({"accesses": list(accesses), "reference": value.name, "route": route,
                         "result_source": {"kind": kind, "reference": value.name}}, value)

    def length_plan(self, t):
        quote = {"operand_headers": operand_headers([t], True)}
        if t.kind != "tuple":
            stage = self.handed_on("wrong-kind", self.none, "admitted-none")
            return lambda W: Plan("work", t.h() + 1, 0, quote, stage)
        j = len(t.slots)

        def stage():
            v = self.new(Nat, j)
            return {"accesses": [], "arity": j, "reference": v.name, "route": "tuple",
                    "width": bits(j),
                    "result_source": {"kind": "arity", "reference": v.name}}, v
        return lambda W: Plan("paired", 1 + bits(j), bits(j), quote, stage)

    def get_plan(self, t, i):
        quote = {"operand_headers": operand_headers([t, i])}
        w = t.h() + i.h() + 1
        if t.kind != "tuple" or i.kind != "natural":
            stage = self.handed_on("wrong-kind", self.none, "admitted-none")
            return lambda W: Plan("work", w, 0, quote, stage)
        j, n = len(t.slots), i.n
        looks = []
        if j >= 1 and bits(n) <= bits(j):
            looks.append({"access": "index-value", "phase": "PositionCheck", "position": 2,
                          "reference": i.name, "value": n})
        position = {"accesses": looks, "arity": j, "in_range": n < j, "index": i.name,
                    "tuple": t.name}
        if n < j:
            field = t.slots[n]
            access = {"access": "field-slot", "index": n, "obtained_reference": field.name,
                      "phase": "Stage", "position": 1, "reference": t.name}
            stage = self.handed_on("in-range", field, "field-slot", [access])
        else:
            stage = self.handed_on("out-of-range", self.none, "admitted-none")
        return lambda W: Plan("work", w, 0, quote, stage, position=position)

    def prim_plan(self, op, values, d, occ):
        quote = {"operand_headers": operand_headers(values)}
        if op in INTEGER:
            if any(v.kind not in NUMBERS for v in values):
                return self.wrong_kind_plan(op, values, quote)
            return lambda W: self.integer_plan(op, values, d, occ, quote)
        left, right = values
        if left.kind != "natural" or right.kind != "natural":
            return self.wrong_kind_plan(op, values, quote)
        if op == "compare":
            return self.compare_plan(left, right, quote)
        return lambda W: self.arithmetic_plan(op, left, right, d, occ, W, quote)

    def wrong_kind_plan(self, op, values, quote):
        hs = [v.h() for v in values]
        route = op + ".wrong-kind" if op in SEVEN + INTEGER else "wrong-kind"
        member = "integer_price" if op in INTEGER else "e4_price" if op in SEVEN else \
            "b8_price" if op == "compare" else "wrong_kind_%s_price" % op
        quote[member] = {"R": 0, "T": 0, "alpha": sum(hs), "contributions": hs, "gamma": 1,
                         "route": route}
        return lambda W: Plan(
            "work", sum(hs) + 1, 0, quote,
            lambda: ({"construction": 0, "reference": self.none.name}, self.none),
            primitive=(route, "admitted-none", False))

    def compare_plan(self, left, right, quote):
        x, y = left.n, right.n
        a, b = bits(x), bits(y)
        m, p = max(a, b), bits(2 * (a + b + 2))
        gamma = 1 + 2 * m if a == b else 1
        quote["b8_price"] = {"R": 3, "T": 4 * p, "a": a, "alpha": a + b, "b": b,
                             "gamma": gamma, "m": m, "p": p, "route": "natural-compare"}

        def stage():
            if a != b:
                witness = {"digit_ranges": [], "method": "width", "widths": [a, b]}
            else:
                first = None if x == y else (x ^ y).bit_length() - 1
                last = first or 0
                witness = {"method": "digits", "first_difference": first,
                           "digit_ranges": written_ranges(
                               [(1, a - 1, last, "compare"), (2, a - 1, last, "compare")],
                               [left, right])}
            v = self.new(Case, ["order", 3, 0 if x < y else 1 if x == y else 2], self.empty)
            return {"construction": 2, "header": v.header(), "order_witness": witness,
                    "payload_source": {"kind": "admitted-empty-tuple",
                                       "reference": self.empty.name},
                    "reference": v.name, "slots": [self.empty.name]}, v
        return lambda W: Plan("paired", a + b + 3 + 4 * p + gamma, 2, quote, stage,
                              primitive=("natural-compare", "order-case", False))

    def integer_plan(self, op, values, d, occ, quote):
        x, y = values[0].n, values[1].n if len(values) == 2 else None
        price = integer_price(op, x, y)
        row, a, b, w, c = price["row"], price["a"], price.get("b"), price["w"], price["c"]
        shown_price = {k: price[k] for k in ("K", "R", "T", "a", "alpha", "b", "gamma", "p")
                       if k in price}
        quote["integer_price"] = dict(shown_price, route=row)

        def ranges(emission):
            return written_ranges(integer_ranges(row, x, y, c, emission), values)

        def widths():
            if op != "idivmod":
                return {}
            q, r = integer_division(x, y)
            return {"widths": {"quotient": bits(q), "remainder": bits(r)}}

        def size(c):
            return dict(widths(), digit_ranges=ranges(False))

        def evidence(visit):
            C = self.left[1]
            S = integer_widths(row, a, b)
            D = deficit_image(S, C)
            least, greatest = ends(D)
            return {"size_pass": "unreached", "width_evidence": {
                "classification": "sufficient" if greatest == 0 else
                                  "undetermined" if least == 0 else "short",
                "deficit_image": D, "exact_deficit": only_member(D),
                "exact_width": only_member(S), "minimum": least, "possible_widths": S,
                "symbolic_deficit": {
                    "C": C, "expression": "max(0,%s-C)" % EXPRESSION[op],
                    "operands": [v.name for v in values], "price_row": row,
                    "profile": self.profile, "visit": visit, **place(d, occ)}}}, \
                only_member(S), only_member(D)

        def stage_number():
            if c > RESULT_BIT_LIMIT:
                raise Incomplete("result of %d digits at %s.%s" % (c, d, occ))
            n = x + y if op == "iadd" else x - y if op == "isub" else x * y if op == "imul" \
                else -x if op == "ineg" else abs(x)
            v = self.new_number(n)
            return {"binary_digits": digits(n), "digit_ranges": ranges(True), "integer": n,
                    "reference": v.name, "width": bits(n)}, v

        def stage_compare():
            if not like_signs(x, y):
                witness = {"digit_ranges": [], "method": "sign"}
            elif a != b:
                witness = {"digit_ranges": [], "method": "width", "widths": [a, b]}
            else:
                first = None if x == y else (abs(x) ^ abs(y)).bit_length() - 1
                witness = {"method": "digits", "first_difference": first,
                           "digit_ranges": written_ranges(
                               [(1, a - 1, first or 0, "compare"),
                                (2, a - 1, first or 0, "compare")], values)}
            v = self.new(Case, ["order", 3, 0 if x < y else 1 if x == y else 2], self.empty)
            return {"construction": 2, "header": v.header(), "order_witness": witness,
                    "payload_source": {"kind": "admitted-empty-tuple",
                                       "reference": self.empty.name},
                    "reference": v.name, "slots": [self.empty.name]}, v

        def stage_division():
            q, r = integer_division(x, y)
            parts = [("quotient", self.new_number(q)), ("remainder", self.new_number(r))]
            v = self.new(Tup, [part for _, part in parts])
            return dict(widths(), construction=c, digit_ranges=ranges(True), header=v.header(),
                        integer_stages=[
                            {"binary_digits": digits(part.n), "integer": part.n,
                             "reference": part.name, "role": role, "width": bits(part.n)}
                            for role, part in parts],
                        reference=v.name, slots=[part.name for _, part in parts]), v

        if row == "idivmod.undefined":
            return Plan("work", w, 0, quote,
                        lambda: ({"construction": 0, "reference": self.undefined.name},
                                 self.undefined),
                        primitive=(row, "admitted-undefined", False))
        stage = stage_division if op == "idivmod" else \
            stage_compare if op == "icompare" else stage_number
        primitive = (row, RESULT_KIND[op], False)
        if price["kind"] == "paired":
            return Plan("paired", w, c, quote, stage, primitive=primitive)
        return Plan("sized", w, lambda: c, quote, stage, size=size, evidence=evidence,
                    primitive=primitive)
    def arithmetic_plan(self, op, left, right, d, occ, W, quote):
        x, y = left.n, right.n
        q = natural_price(op, x, y, W)
        row, a, b, w = q["row"], q["a"], q["b"], q["w"]
        certified = w is None
        far = op == "shr" and b > bits(a)
        if op in SEVEN:
            shown = {k: q[k] for k in ("K", "L", "R", "T", "a", "b", "gamma", "p")
                     if q.get(k) is not None}
            shown.update(alpha=a + b, route=row)
            if op == "divmod":
                shown["divisor_classification"] = {
                    "classification": "positive" if y else "zero",
                    "method": "validated-width" if b >= 2 else "zero-mark",
                    "reference": right.name}
            quote["e4_price"] = shown
            if far:
                quote["header_size"] = {"basis": "headers", "construction": 1,
                                        "size_pass": "unreached"}
            route = row
        else:
            quote["natural_%s_price" % op] = {
                "R": q["R"], "T": q["T"], "left_width": a, "m": max(a, b), "p": q["p"],
                "right_width": b, "work": w}
            route = "natural-" + op
        primitive = (route, RESULT_KIND[op], op not in SEVEN)

        def widths():
            return {"widths": {"quotient": bits(x // y), "remainder": bits(x % y)}} \
                if row in ("divmod.short", "divmod.funded") else {}

        def size(c):
            return dict(widths(),
                        digit_ranges=written_ranges(size_ranges(op, x, y, c), [left, right]))

        def evidence(visit):
            C = self.left[1]
            S = possible_widths(row, a, b, certified)
            D = deficit_image(S, C)
            least, greatest = ends(D)
            about = {"operands": [left.name, right.name], "profile": self.profile, "visit": visit,
                     "price_row": row if op in SEVEN else op, **place(d, occ)}
            out = {"size_pass": "unreached", "width_evidence": {
                "classification": "sufficient" if greatest == 0 else
                                  "undetermined" if least == 0 else "short",
                "deficit_image": D, "exact_deficit": only_member(D),
                "exact_width": only_member(S), "minimum": least, "possible_widths": S,
                "symbolic_deficit": dict(about, C=C,
                                         expression="max(0,%s-C)" % EXPRESSION[op])}}
            if certified:
                out["work_certificate"] = {
                    "available": W, "power": b - 1, "row": row, "width": b,
                    "symbolic_deficit": dict(about, W=W, expression="a+b+R+T+gamma-W")}
            return out, only_member(S), only_member(D)

        def stage_number():
            c = construction(op, x, y)
            if c > RESULT_BIT_LIMIT:
                raise Incomplete("result of %d digits at %s.%s" % (c, d, occ))
            n = x + y if op == "add" else max(x - y, 0) if op == "sub" else \
                x * y if op == "mul" else (x << y if x else 0) if op == "shl" else \
                x >> y if op == "shr" else bitwise(op, x, y)
            v = self.new(Nat, n)
            ranges = written_ranges(stage_ranges(op, x, y, c), [left, right])
            return {"binary_digits": digits(n), "digit_ranges": ranges, "natural": n,
                    "reference": v.name, "width": c}, v

        def stage_zero_division():
            v = self.new(Tup, [self.zero, left])
            return {"construction": 3, "header": v.header(), "reference": v.name,
                    "slot_origins": [
                        {"reference": self.zero.name, "source": "descriptor-canonical-zero"},
                        {"reference": left.name, "source": "obtained-dividend"}],
                    "slots": [self.zero.name, left.name]}, v

        def stage_division():
            quotient, remainder = self.new(Nat, x // y), self.new(Nat, x % y)
            v = self.new(Tup, [quotient, remainder])
            ranges = [(1, a - 1, 0, "remainder-emission")] if a < b \
                else stage_ranges(op, x, y, None)
            return dict(widths(), construction=construction(op, x, y), header=v.header(),
                        digit_ranges=written_ranges(ranges, [left, right]),
                        natural_stages=[
                            {"binary_digits": digits(part.n), "natural": part.n,
                             "reference": part.name, "role": role, "width": bits(part.n)}
                            for role, part in (("quotient", quotient),
                                               ("remainder", remainder))],
                        reference=v.name, slots=[quotient.name, remainder.name]), v

        if row == "divmod.zero":
            return Plan("paired", w, 3, quote, stage_zero_division, primitive=primitive)
        if row == "divmod.short":
            return Plan("paired", w, a + 4, quote, stage_division, primitive=primitive)
        return Plan("sized", w, lambda: construction(op, x, y), quote,
                    stage_division if op == "divmod" else stage_number,
                    size=None if far else size, evidence=evidence, primitive=primitive)

    # ---- expressions

    def children(self, stack, d, occ, activation, env, names, **members):
        """Evaluate the written children of one site, left to right, inside a pending frame."""
        frame = {"activation": activation, "completed": [], **place(d, occ), **members}
        reads = stack is self.constructions
        if reads:
            frame["contribution_reads"] = []
        got = []
        stack.append(frame)
        for position, child in enumerate(names, 1):
            frame.update(child=child, position=position)
            g = self.evaluate(d, child, activation, env)
            got.append(g)
            if stack is self.calls:
                frame["completed"].append(g.item(position))
            else:
                frame["completed"].append(g.item(position, place(d, child)))
            if reads:
                frame["contribution_reads"] = contributions([x.value for x in got])
        stack.pop()
        return got

    def evaluate(self, d, occ, activation, env):
        """Let bodies, chosen bodies and bodies of calls are continued in this loop, so only
        operands, arguments, initializers and subjects nest. The first call entered here
        supplies the value, whatever its body ends in."""
        call_paid = None
        while True:
            node = self.definitions[d]["sites"][occ]
            form = node[0]
            here = place(d, occ)

            if form == "let":
                got = self.evaluate(d, node[1], activation, env)
                facts = {"binder": here["site"], "bound_at_prefix": self.commits,
                         "let_site": here, "reference": got.value.name,
                         ("initializer_origin" if got.origin else "initializer_paid_event"):
                             got.supplier()}
                self.structure("let-extension", d, occ, activation, **facts)
                env = dict(env)
                env[here["site"]] = (got.value, dict(facts, activation=activation))
                occ = node[2]
                continue

            if form == "case_of":
                chosen = self.analyse(d, occ, node, activation, env)
                if isinstance(chosen, Got):
                    result = chosen
                    break
                occ, env = chosen
                continue

            if form == "call":
                got = self.children(self.calls, d, occ, activation, env, node[2],
                                    target=node[1])
                paid, chosen = self.call(d, occ, node, activation, got)
                call_paid = call_paid or paid
                d, occ, activation, env = chosen
                continue

            result = self.operation(d, occ, node, activation, env)
            break
        return Got(result.value, call_paid) if call_paid else result

    def operation(self, d, occ, node, activation, env):
        form = node[0]
        if form == "local":
            value, source = env[node[1]]
            name, plan = "local", self.read_plan(value)
            source = dict(source, binder=node[1], reference=value.name)
        elif form == "literal":
            value = self.pool[node[1]]
            name, plan = "literal", self.read_plan(value)
            source = {"literal": node[1], "reference": value.name}
        else:
            name = node[1] if form == "prim" else form
            written = {"tuple": lambda: node[1], "case": lambda: [node[3]],
                       "prim": lambda: node[2], "length": lambda: [node[1]],
                       "get": lambda: node[1:3]}[form]()
            stack = self.constructions if form in ("tuple", "case") else self.primitives
            got = self.children(stack, d, occ, activation, env, written, event=name)
            values = [g.value for g in got]
            source = {"operands": [g.item(i, place(d, child))
                                   for i, (g, child) in enumerate(zip(got, written), 1)]}
            if form == "tuple":
                plan = self.form_plan(values)
            elif form == "case":
                tag = [node[1], self.choices[node[1]], node[2]]
                source.update(choice=tag[0], count=tag[1], alternative=tag[2])
                plan = self.form_plan(values, tag)
            elif form == "length":
                plan = self.length_plan(*values)
            elif form == "get":
                plan = self.get_plan(*values)
            else:
                plan = self.prim_plan(name, values, d, occ)
        return Got(*self.event(name, d, occ, activation, source, plan))

    def analyse(self, d, occ, node, activation, env):
        """Gives a bare none, or the chosen body with its environment."""
        _, subject, choice, branches, otherwise = node
        visit = self.reach(d, occ)
        tag = [choice, self.choices[choice]]
        common = {"choice": tag, "subject_prefix_before": self.commits, "visit": visit,
                  "subject_site": place(d, subject)}
        self.structure("analysis-enter", d, occ, activation, **common)
        self.analyses.append((d, occ, activation, common))
        got = self.evaluate(d, subject, activation, env)
        self.analyses.pop()
        value = got.value
        accesses = [{"access": "subject-header", "phase": "AnalysisSelection",
                     "reference": value.name}]
        here = place(d, occ)
        if value.kind == "case" and value.tag[:2] == tag:
            position = next((k for k, br in enumerate(branches) if br[0] == value.tag[2]), None)
            if position is None:
                selection = {"kind": "else", "body": place(d, otherwise)}
                chosen = otherwise, env
            else:
                payload, body = value.slots[0], branches[position][1]
                accesses.append({"access": "payload-reference", "phase": "AnalysisSelection",
                                 "obtained_reference": payload.name, "reference": value.name})
                binder = "%s.b%d" % (here["site"], position)
                binding = {"activation": activation, "analysis_site": here,
                           "analysis_visit": visit, "binder": binder,
                           "bound_at_prefix": self.commits, "branch_position": position,
                           "reference": payload.name, "subject_origin": got.supplier(),
                           "subject_reference": value.name}
                selection = {"kind": "branch", "position": position, "binding": binding,
                             "body": place(d, body)}
                env = dict(env)
                env[binder] = (payload, binding)
                chosen = body, env
        else:
            selection = {"kind": "Q-CaseNone", "reference": self.none.name}
            chosen = Got(self.none, got.paid,
                         {"activation": activation, "origin": "Q-CaseNone", "visit": visit,
                          **here})
        self.structure("analysis-select", d, occ, activation, accesses=accesses,
                       selection=selection, subject_header=value.header(),
                       subject_origin=got.supplier(), subject_reference=value.name, **common)
        return chosen

    # ---- calls and rules

    def call(self, d, occ, node, activation, got):
        """The event of a call, then its rules. Gives the payment and where to go on."""
        target = node[1]
        definition = self.definitions[target]
        values = [g.value for g in got]
        ready = [g.ready(i) for i, g in enumerate(got, 1)]
        source = {"child_sites": node[2], "target": target,
                  "formals": [target + "." + p for p in definition["parameters"]]}
        line = {"target": target, "ready_arguments": ready}
        try:
            callee, paid = self.event("call", d, occ, activation, source,
                                      self.enter_plan(target, values, {"prepayment": ready}))
        except Stopped as s:
            if "axis" in s.public and "rules" in definition:
                self.structure("rule-selection", d, occ, activation, phase="WorkCheck",
                               selection="unreached", visit=s.stop["visit"], **line)
            raise
        if "rules" not in definition:
            return paid, (target, definition["root"], callee,
                          parameters(target, definition, values, paid["commit_ordinal"]))

        rejected = []
        line.update(phase="RuleSelection", visit=paid["visit"], callee_activation=callee,
                    call_commit_ordinal=paid["commit_ordinal"], rejected=rejected)
        for index, rule in enumerate(definition["rules"]):
            accesses, rows, env, failure = self.match(target, index, rule, got, callee)
            if failure is None:
                self.structure("rule-selection", d, occ, activation, selection="matched",
                               selected={"accesses": accesses, "rule": index,
                                         "body": place(target, rule["body"]),
                                         "substitution": rows}, **line)
                return paid, (target, rule["body"], callee, env)
            position, failure = failure
            rejected.append({"accesses": accesses, "discarded_bindings": rows,
                             "failing_position": position, "failure": failure, "rule": index})
        self.structure("rule-selection", d, occ, activation, selection="unmatched",
                       failure={"argument_references": [v.name for v in values],
                                "definition": target, "held": []}, **line)
        raise Unmatched(target, values)

    def match(self, target, index, rule, got, callee):
        accesses, rows, env = [], [], {}
        for position, (pattern, argument) in enumerate(zip(rule["patterns"], got), 1):
            value, depth = argument.value, 0

            def look(access, value, depth, **more):
                accesses.append(dict(more, access=access, phase="RuleSelection",
                                     parameter_position=position, payload_depth=depth,
                                     reference=value.name))

            def fail(reason, depth, **more):
                return accesses, rows, env, (position, dict(more, reason=reason,
                                                            payload_depth=depth))
            while pattern[0] == "con":
                _, choice, alternative, inner = pattern
                look("pattern-header", value, depth, header=value.header())
                if value.kind != "case":
                    return fail("non-case", depth)
                expected = [choice, self.choices[choice], alternative]
                if value.tag != expected:
                    return fail("different-tag", depth, expected=expected, observed=value.tag)
                payload = value.slots[0]
                look("pattern-payload-reference", value, depth,
                     obtained_reference=payload.name)
                value, depth = payload, depth + 1
                if not inner:
                    look("empty-payload-header", value, depth, header=value.header())
                    if not is_empty(value):
                        return fail("non-empty-payload", depth)
                    break
                pattern = inner[0]
            else:
                binder = "%s.r%d.%s" % (target, index, pattern[1])
                row = {"activation": callee, "argument_paid_event": argument.paid,
                       "argument_reference": argument.value.name, "binder": binder,
                       "bound_at_prefix": self.commits, "parameter_position": position,
                       "payload_depth": depth, "reference": value.name, "rule": index}
                if argument.origin:
                    row["argument_origin"] = argument.origin
                rows.append(row)
                env[binder] = (value, row)
        return accesses, rows, env, None

    # ---- the run

    def run(self):
        d, definition = self.entry, self.definitions[self.entry]
        accesses = []
        try:
            source = {"binder": d + "." + definition["parameters"][0], "handle": self.handle,
                      "reference": self.offered.name}
            activation, paid = self.event("entry", d, "entry", None, source,
                                          self.enter_plan(d, [self.offered], {}))
            env = parameters(d, definition, [self.offered], paid["commit_ordinal"])
            value = self.evaluate(d, definition["root"], activation, env).value
            projection = {"result": shown(value)}
            self.look(value, accesses, {})
        except Stopped as s:
            for ad, aocc, activation, common in reversed(self.analyses):
                self.structure("analysis-subject-cut", ad, aocc, activation, stop=s.stop,
                               **common)
            projection = {"stop": s.public}
        except Unmatched as u:
            projection = {"failure": {"held": [], "payload": {
                "arguments": [shown(v) for v in u.arguments], "definition": u.definition}}}
            for i, v in enumerate(u.arguments, 1):
                self.look(v, accesses, {"failure_argument": i})
        projection.update(later_readable_state={}, public_actions=[])
        if self.observer == "linked-exact":
            debit, available = self.sample or ([0, 0], self.left)
            projection.update(selected_debit=debit, available=available)
        self.emit({"kind": "public-projection", "private_projection_accesses": accesses,
                   "projection": projection})

    def look(self, value, accesses, extra):
        """The accesses of the projection, from the top."""
        common = dict(extra, observer=self.observer, phase="Projection", reference=value.name)
        if value.kind in NUMBERS:
            accesses.append(dict(common, access=value.kind + "-payload"))
            return
        accesses.append(dict(common, access="construction-header"))
        for position, slot in enumerate(value.slots, 1):
            accesses.append(dict(common, access="construction-slot", position=position,
                                 obtained_reference=slot.name))
            self.look(slot, accesses, extra)


# ---------------------------------------------------------------- small helpers

def place(d, occ):
    return {"definition": d, "occurrence": occ, "site": d + "." + occ}


def is_empty(v):
    return v.kind == "tuple" and not v.slots


def contributions(values):
    return [{"access": "argument-contribution", "contribution": v.h(),
             "phase": "OperandObtained", "position": i, "reference": v.name}
            for i, v in enumerate(values, 1)]


def operand_headers(values, with_arity=False):
    out = []
    for i, v in enumerate(values, 1):
        item = {"access": "operand-header", "contribution": v.h(), "kind": v.kind,
                "phase": "Quote", "position": i, "reference": v.name}
        if v.kind in NUMBERS:
            item["width"] = v.h()
        elif v.kind == "tuple" and with_arity:
            item["arity"] = len(v.slots)
        out.append(item)
    return out


def parameters(target, definition, values, ordinal):
    return {target + "." + p: (v, {"bound_by_commit": ordinal})
            for p, v in zip(definition["parameters"], values)}


def text(v):
    if v.kind in NUMBERS:
        return str(v.n)
    if v.kind == "tuple":
        return "\u27e8" + ",".join(text(s) for s in v.slots) + "\u27e9"
    return "%s.%d(%s)" % (v.tag[0], v.tag[2], text(v.slots[0]))


def shown(v):
    return v.n if v.kind in NUMBERS else text(v)


def big_stack(work):
    """Run work() in a thread with a large stack and hand on its result or exception."""
    box = {}

    def target():
        try:
            box["result"] = work()
        except BaseException as e:
            box["error"] = e
    limit, size = sys.getrecursionlimit(), threading.stack_size(512 * 1024 * 1024)
    sys.setrecursionlimit(max(limit, 1_000_000))
    try:
        thread = threading.Thread(target=target)
        thread.start()
        thread.join()
    finally:
        threading.stack_size(size)
        sys.setrecursionlimit(limit)
    if "error" in box:
        raise box["error"]
    return box["result"]


# ---------------------------------------------------------------- what is checked of a document

def built_in_choices(profile):
    out = {"option": 2, "order": 3, "truth": 2}
    if profile == "trial-integers":
        out["undefined"] = 1
    return out


def is_natural(n):
    return isinstance(n, int) and not isinstance(n, bool) and n >= 0


def spelled(e):
    """The number that a valid pool entry of a number spells."""
    if isinstance(e, int):
        return e
    size = e[1] if len(e) == 2 else int(e[2][::-1], 2)
    return -size if e[0] == "negative" else size


def check_number(label, e, profile):
    def refuse(why):
        raise Refused("pool %s: %s" % (dumps(label), why))
    if not isinstance(e, list):
        if not is_natural(e):
            refuse("no natural number in decimal")
        return
    form = e[0]
    if form == "negative" and profile != "trial-integers":
        refuse("unknown form negative")
    if form == "negative" and len(e) == 2:
        if not is_natural(e[1]):
            refuse("the magnitude is no natural number in decimal")
        if e[1] == 0:
            refuse("negative with magnitude 0")
        return
    if len(e) != 3 or not is_natural(e[1]) or not isinstance(e[2], str):
        refuse("wrong form of " + form)
    w, s = e[1], e[2]
    if w < 1 or len(s) != w:
        refuse("the width is not the number of digits")
    if set(s) - {"0", "1"}:
        refuse("a digit is neither 0 nor 1")
    if s == "0":
        if form == "negative":
            refuse("negative with magnitude 0")
    elif s[-1] != "1":
        refuse("the highest digit is 0")


def check_pool(pool, profile):
    """Forms of the entries, references, no cycle, no two labels with equal contents."""
    for label, e in pool.items():
        if isinstance(e, list) and (not e or not isinstance(e[0], str)):
            raise Refused("pool %s: unknown form" % dumps(label))
        if not isinstance(e, list) or e[0] in NUMBERS:
            check_number(label, e, profile)
        elif e[0] == "tuple":
            if len(e) != 2 or not isinstance(e[1], list) \
                    or not all(isinstance(x, str) and x in pool for x in e[1]):
                raise Refused("pool %s: wrong tuple" % dumps(label))
        elif e[0] == "case":
            if len(e) != 5 or not isinstance(e[1], str) or not is_natural(e[2]) \
                    or not is_natural(e[3]) or not isinstance(e[4], str) or e[4] not in pool:
                raise Refused("pool %s: wrong case" % dumps(label))
        else:
            raise Refused("pool %s: unknown form" % dumps(label))
    key, seen, open_now = {}, {}, set()

    def visit(label):
        if label in key:
            return key[label]
        if label in open_now:
            raise Refused("pool %s: contains itself" % dumps(label))
        open_now.add(label)
        e = pool[label]
        if not isinstance(e, list) or e[0] in NUMBERS:
            content = ("number", spelled(e))
        elif e[0] == "tuple":
            content = ("tuple",) + tuple(visit(x) for x in e[1])
        else:
            content = ("case", e[1], e[2], e[3], visit(e[4]))
        open_now.discard(label)
        if content in seen:
            raise Refused("pool: %s and %s are equal" % (dumps(seen[content]), dumps(label)))
        seen[content] = label
        key[label] = len(key)
        return key[label]
    for label in pool:
        visit(label)


def child_sites(node):
    form = node[0]
    if form == "let":
        return node[1:3]
    if form in ("call", "prim"):
        return node[2]
    if form == "tuple":
        return node[1]
    if form == "case":
        return [node[3]]
    if form == "length":
        return node[1:2]
    if form == "get":
        return node[1:3]
    if form == "case_of":
        return [node[1]] + [body for _, body in node[3]] \
            + ([] if node[4] is None else [node[4]])
    return []


def check_prims(definitions, profile):
    for name, d in definitions.items():
        parents = [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
        for occ, node in d["sites"].items():
            children = list(child_sites(node))
            if node[0] == "prim":
                where = "%s.%s" % (name, occ)
                op = node[1]
                known = ("add", "sub", "compare") + SEVEN
                if profile == "trial-integers":
                    known += INTEGER
                if op not in known:
                    raise Refused("%s: unknown operation %s" % (where, dumps(op)))
                if len(node) != 3 or not isinstance(node[2], list) \
                        or len(children) != (1 if op in UNARY_INTEGER else 2):
                    raise Refused("%s: wrong number of operands of %s" % (where, op))
                children = list(dict.fromkeys(children))       # both may be the same site
            parents += children
        if len(set(parents)) != len(parents):
            raise Refused("%s: a site is written at two places" % name)


def screen(document):
    """E4-d: no operand of a live operation of prim, get or length ends in an analysis."""
    definitions = document["program"]["definitions"]
    todo, reached = [document["program"]["entry"]], set()
    while todo:
        name = todo.pop()
        if name in reached:
            continue
        reached.add(name)
        d = definitions[name]
        if "root" in d:
            live = [d["root"]]
        else:
            live = []
            for rule in d["rules"]:
                live.append(rule["body"])
                heads = [p[1] for p in rule["patterns"] if p[0] == "var"]
                if len(heads) == len(rule["patterns"]) == len(set(heads)):
                    break
        while live:
            occ = live.pop()
            node = d["sites"][occ]
            live += child_sites(node)
            if node[0] == "call":
                todo.append(node[1])
            if node[0] in ("prim", "get", "length"):
                for child in child_sites(node):
                    while d["sites"][child][0] == "let":
                        child = d["sites"][child][2]
                    if d["sites"][child][0] == "case_of":
                        raise Refused("%s.%s: an operand is an analysis" % (name, occ))


def redeclared(document, profile):
    """The grounds of built-in or repeated declarations: (position, cause, choice)."""
    declarations = document["declarations"]
    pairs = declarations.items() if isinstance(declarations, dict) else declarations
    out, seen = [], set()
    for position, (choice, _) in enumerate(pairs):
        if choice in built_in_choices(profile):
            out.append((position, "built-in-choice-redeclared", choice))
        if choice in seen:
            out.append((position, "duplicate-choice-declaration", choice))
        seen.add(choice)
    return out


def pre_entry(document, observer, ground):
    position, cause, choice = ground
    return dumps({
        "batch": document["batch"], "start": document["start"], "observer": observer,
        "kind": "pre-entry", "report": {
            "category": "admission", "cause": cause, "detail": cause, "phase": "pre-entry",
            "choice": choice,
            "locus": {"kind": "declaration", "declaration_position": position},
            "subject": {"kind": "program", "program": document["context"]["program"]}}})


def run_to(document, observer, write):
    """Run one start, giving each line to write(). A record grows with the square of the
    number of open frames, so a long one is better written than kept."""
    if observer not in ("ordinary", "linked-exact"):
        raise ValueError("unknown observer")
    profile = document["context"]["descriptors"]["profile"]
    if profile not in PROFILES:
        raise Incomplete("this build has no profile %s" % dumps(profile))

    def work():
        check_pool(document["pool"], profile)
        check_prims(document["program"]["definitions"], profile)
        grounds = redeclared(document, profile)
        if len(grounds) > 1:
            raise Refused("%d grounds" % len(grounds))
        if grounds:
            write(pre_entry(document, observer, grounds[0]))
            return
        screen(document)
        Machine(document, observer, write).run()
    big_stack(work)


def run(document, observer):
    lines = []
    try:
        run_to(document, observer, lines.append)
    except Incomplete as e:
        e.lines = lines
        raise
    return lines


def read(raw):
    """One document. json.loads takes more than E4-a allows; signs, fractions, repeated members
    and wrong bytes are refused here, but true, false, backslashes and depth are not."""
    def refuse(what):
        def hook(token):
            raise Refused("%s in the text: %s" % (what, token[:40]))
        return hook

    def natural(token):
        if token.startswith("-"):
            raise Refused("a number with a minus sign in the text: " + token[:40])
        return int(token)

    def members(pairs):
        out = dict(pairs)
        if len(out) != len(pairs):
            raise Refused("an object has a member twice")
        return out
    try:
        return json.loads(raw.decode("utf-8"), parse_int=natural, parse_float=refuse("a fraction"),
                          parse_constant=refuse("a constant"), object_pairs_hook=members)
    except ValueError as e:                     # also a wrong UTF-8 text
        raise Refused("no JSON document: %s" % e)


def main(argv):
    one = argv[1:2] == ["--one"]
    rest = argv[2:] if one else argv[1:]
    if len(rest) != 2 or rest[1] not in ("ordinary", "linked-exact"):
        print("usage: evi.py [--one] FILE ordinary|linked-exact", file=sys.stderr)
        return 64
    with open(rest[0], "rb") as f, open(1, "wb", closefd=False) as out:
        if one:
            def write(line):
                out.write((line + "\n").encode())
            try:
                run_to(read(f.read()), rest[1], write)
            except Refused as e:
                print("refused: %s" % e, file=sys.stderr)
                return 2
            except Incomplete as e:
                print("incomplete: %s" % e, file=sys.stderr)
                return 3
            return 0
        for raw in f:
            if not raw.strip():
                continue
            try:
                answer = run(read(raw), rest[1])
            except Refused as e:
                answer = {"refused": str(e)}
            except Incomplete as e:
                answer = {"incomplete": str(e)}
            out.write((dumps(answer) + "\n").encode())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""The seven operations as the pages price them, in exact integers. Written from the pages alone, before the C functions existed.

An independent reading of docs/spec/evaluator/MUL.md, DIVMOD.md, DIVMOD-ZERO.md, SHIFT.md, BITWISE.md, WRONG-KIND.md and, for the forms
around them, of compiler/m2/editions/E3/EDITION.md E3-b. Nothing here calls the C functions. No shifted number is formed before both
checks pass, as SHIFT.md asks, so 2**64 is an ordinary shift amount here.

`event` prices and performs one operation at balances (W, C). `run` evaluates a whole start of the E3 form, for the grammar below.
"""


def bits(x):
    """Binary digits, with bits(0) = 1."""
    return max(1, x.bit_length())


NONE = ("case", "option", 0, ("tuple",))
MUL, DIVMOD, SHL, SHR, AND, OR, XOR = OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
OLD = ("add", "sub", "compare")


def natural(v): return isinstance(v, int)
def h(v): return bits(v) if natural(v) else 1          # E3-b: "h for natural width or one on every tuple and every case"


def width_set(kind, *members):
    return dict(kind=kind, members=sorted(set(members))) if kind == "set" else dict(kind=kind, lower=members[0], upper=members[1])


def pieces(s):
    """The set as closed intervals, in increasing order."""
    if s["kind"] == "set":
        return [(m, m) for m in s["members"]]
    return ([(s["point"], s["point"])] if s["kind"] == "point-interval" else []) + [(s["lower"], s["upper"])]


def image(s, c):
    """s -> max(0, s - C), as closed intervals; overlapping pieces are one, a gap stays (SHIFT.md, basis per field)."""
    out = []
    for lo, hi in sorted((max(0, lo - c), max(0, hi - c)) for lo, hi in pieces(s)):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(hi, out[-1][1]))
        else:
            out.append((lo, hi))
    return out


def quote(op, x, y, W=None):
    """The row, the parts of its work, w, S, and c if the quote knows it (a paired check). From headers, W for the certificate, and for
    divmod whether a divisor of width one is zero."""
    a, b = bits(x), bits(y)
    m, alpha, p = max(a, b), a + b, bits(2 * (a + b + 2))
    c = None
    extra = {}
    if op == "add":
        R, T, g, row = m + 1, 4 * p, 2 * (m + 1), "add.natural"
        S = width_set("set", m + 1) if a == b >= 2 else width_set("set", m, m + 1)
    elif op == "sub":
        R, T, g, row = a, 4 * p, 2 * (m + 1), "sub.natural"
        S = (width_set("interval", 1, 1) if a < b else width_set("interval", 1, max(1, a - 1)) if a == b else
             width_set("interval", 1, a) if a == b + 1 else width_set("set", a - 1, a))
    elif op == "compare":
        R, T, g, c, S = 3, 4 * p, 1 + (2 * m if a == b else 0), 2, None
        row = "compare.same-width" if a == b else "compare.different-width"
    elif op == MUL:                                    # MUL.md: w = a+b+R+T+2(ab+R)
        R, T, row = a + b, 8 * p, "mul.natural"
        g = 2 * (a * b + R)
        S = width_set("set", 1, m) if min(a, b) == 1 else width_set("set", a + b - 1, a + b)
    elif op == DIVMOD and y == 0:                      # DIVMOD-ZERO.md: w = a+b+3+0+1, c = 3
        R, T, g, c, S, row = 3, 0, 1, 3, None, "divmod.zero"
    elif op == DIVMOD:                                 # DIVMOD.md: K, L, R; funded a>=b, short a<b
        K, L = max(1, a - b + 1), min(a, b)
        R, extra = 3 + K + L, dict(K=K, L=L)
        if a < b:
            T, g, c, S, row = 8 * p, 2 * R, a + 4, None, "divmod.short"
        else:
            T, g, row = b + 1 + 8 * p, 8 * a * (b + 1) + 2 * R, "divmod.funded"
            S = width_set("interval", a + 4, a + 4) if b == 1 else width_set("interval", 5, R)
    elif op == SHL:                                    # SHIFT.md, table "Work invoice"
        low, high = (0, 1) if b == 1 else (2 ** (b - 1), 2 ** b - 1)
        row = "shl.natural"
        S = width_set("interval", a + low, a + high)
        if a == 1:
            S = width_set("interval", 1, 2) if b == 1 else dict(kind="point-interval", point=1, lower=1 + low, upper=1 + high)
        if W is not None and b >= bits(W) + 2:
            return dict(row=row, a=a, b=b, certificate=dict(b=b, W=W, exponent=b - 1), w=None, c=None, S=S)
        R = a + high
        p = bits(2 * (R + 2))
        T, g = 4 * p, b + 1 + R
    elif op == SHR:
        p = bits(2 * (a + 2))
        bypass = b > bits(a)                           # "the quote takes that case from the two widths and never forms L_b"
        low, high = (0, 1) if b == 1 or bypass else (2 ** (b - 1), 2 ** b - 1)
        R = 1 if bypass else max(1, a - low)
        T, g, row = 4 * p, (0 if bypass else b) + R, "shr.natural"
        S = width_set("interval", 1, 1) if bypass else width_set("interval", max(1, a - high), max(1, a - low))
    else:                                              # BITWISE.md, table "Work invoice"
        R = min(a, b) if op == AND else m
        T, g, row = 4 * p, 2 * (m + 1), op + ".natural"
        S = (width_set("set", m) if op == OR else width_set("set", a) if op == AND and a == b else
             width_set("interval", 1, min(a, b)) if op == AND else width_set("set", m) if a != b else width_set("interval", 1, max(1, a - 1)))
    return dict(row=row, a=a, b=b, certificate=None, alpha=alpha, p=p, R=R, T=T, gamma=g, w=alpha + R + T + g, c=c, S=S, **extra)


def construction(op, x, y):
    """The exact logical construction, without forming a shifted number."""
    a = bits(x)
    if op == SHL:
        return a + y if x else 1
    if op == SHR:
        return max(1, a - y)
    if op == DIVMOD:
        q, r = divmod(x, y) if y else (0, x)
        return 3 + bits(q) + bits(r) if y else 3
    return 2 if op == "compare" else bits(value(op, x, y))


def value(op, x, y):
    if op == DIVMOD:
        return ("tuple",) + (divmod(x, y) if y else (0, x))
    if op == "compare":
        return ("case", "order", 0 if x < y else 1 if x == y else 2, ("tuple",))
    if op == SHR:
        return x >> y if y < bits(x) else 0
    return {"add": lambda: x + y, "sub": lambda: max(0, x - y), MUL: lambda: x * y, SHL: lambda: x << y if x else 0,
            AND: lambda: x & y, OR: lambda: x | y, XOR: lambda: x ^ y}[op]()


def span(position, first, last, times=1, sweep=None):
    return dict(position=position, first=first, last=last, times=times, sweep=sweep)


def reads(op, x, y):
    """The operand digits of the size pass and of the emission, as ranges. PROPOSED spelling (OPEN-POINTS.md, point 1); the digits are the pages'."""
    a, b, c = bits(x), bits(y), construction(op, x, y)
    if op == MUL:                                      # every column twice over: x_i meets each y_j once
        both = [span(1, 0, a - 1, b, "column"), span(2, 0, b - 1, a, "column")]
        return both, both
    if op == DIVMOD:
        if y == 0:
            return [], []
        if a < b:
            return [], [span(1, a - 1, 0, 1, "remainder-emission")]
        ones = bin(x // y).count("1")
        one = [span(1, a - 1, 0, 1, "dividend"), span(2, b - 1, 0, a, "compare")] + ([span(2, 0, b - 1, ones, "subtract")] if ones else [])
        return one, one
    if op == SHL:
        size = [span(2, b - 1, 0, 1, "amount")] + ([span(1, 0, 0, 1, "zero-test")] if a == 1 else [])
        return size, [span(1, 0, a - 1, 1, "copy")] if x else []
    if op == SHR:
        return [span(2, b - 1, 0, 1, "amount")] if b <= bits(a) else [], [span(1, y, a - 1, 1, "copy")] if y < a else []
    top = min(a, b) if op == AND else max(a, b)
    size = [span(k, min(top, n) - 1, c - 1, 1, "column") for k, n in ((1, a), (2, b)) if min(top, n) >= c]
    return size, [span(k, 0, min(c, n) - 1, 1, "column") for k, n in ((1, a), (2, b))]


def event(op, x, y, W, C):
    """One reached operation on obtained operands at the balances (W, C). `debit` is (0, 0) unless it commits."""
    if not (natural(x) and natural(y)):
        w = h(x) + h(y) + 1
        out = dict(row=op + ".wrong-kind", price=dict(alpha=w - 1, R=0, T=0, gamma=1), request=[w, 0], S=None)
        if W < w:
            return dict(out, phase="WorkCheck", outcome="work", deficits=[w - W, 0], debit=(0, 0), result=None)
        return dict(out, phase="Commit", outcome="return", deficits=[0, 0], debit=(w, 0), result=NONE)
    q = quote(op, x, y, W)
    out = dict(row=q["row"], price={k: q[k] for k in ("a", "b", "alpha", "K", "L", "p", "R", "T", "gamma") if k in q}, S=q["S"])
    stop = dict(debit=(0, 0), result=None)
    if q["certificate"]:
        D = image(q["S"], C)
        return dict(out, phase="WorkCheck", outcome="work", request=[None, None], certificate=q["certificate"], deficits=[None, None],
                    D=D, minimum=D[0][0], status=status(D), **stop)
    w = q["w"]
    if q["c"] is not None:                             # the quote knows both parts: one paired check
        c = q["c"]
        out.update(request=[w, c], deficits=[max(0, w - W), max(0, c - C)])
        if w > W or c > C:
            return dict(out, phase="PairCheck", outcome="work" if w > W else "construction", **stop)
    elif w > W:
        D = image(q["S"], C)
        sole = pieces(q["S"])
        exact = sole[0][0] if len(sole) == 1 and sole[0][0] == sole[0][1] else None
        return dict(out, phase="WorkCheck", outcome="work", request=[w, exact], deficits=[w - W, D[0][0] if len(D) == 1 and D[0][0] == D[0][1] else None],
                    D=D, minimum=D[0][0], status=status(D), **stop)
    else:
        c = construction(op, x, y)
        assert any(lo <= c <= hi for lo, hi in pieces(q["S"])), (op, x, y)
        out.update(request=[w, c], deficits=[0, max(0, c - C)])
        if c > C:
            return dict(out, phase="ConstructionCheck", outcome="construction", reads=[reads(op, x, y)[0] if op in OPS else None, None], **stop)
    assert c <= q["R"], (op, x, y)
    return dict(out, phase="Commit", outcome="return", debit=(w, c), result=value(op, x, y), reads=list(reads(op, x, y)) if op in OPS else None)


def status(D):
    return "sufficient" if D[-1][1] == 0 else "short" if D[0][0] > 0 else "undetermined"


class Stop(Exception):
    pass


def run(start):
    """The whole start: prefix, cumulative debit, linked sample, ending, and the last priced event. For entry, reads, let, call, tuple, case,
    case_of, get, length and prim, without rules."""
    pool, program = start["pool"], start["program"]
    W, C = start["grant"]["W"], start["grant"]["C"]
    paid, count, visits, sample, last = [0, 0], 0, {}, None, {}
    chosen = tuple(start["selection"])
    schedule = start["context"]["schedule"]

    def content(r):
        e = pool[r]
        if isinstance(e, int):
            return e
        if e[0] == "natural":
            return int(e[2][::-1], 2)
        return ("tuple",) + tuple(map(content, e[1])) if e[0] == "tuple" else ("case", e[1], e[3], content(e[4]))

    def reach(d, o, priced):
        """`priced(W, C)` gives the event at the balances left."""
        nonlocal count, sample, last
        visits[d, o] = v = visits.get((d, o), 0) + 1
        due = schedule["after"] if isinstance(schedule, dict) and tuple(schedule["selection"]) == (d, o, v) else None
        if due == "before-quote":
            last = dict(site=[d, o, v], phase="HostStop", prefix=list(paid))  # nothing was quoted (E3-e: null requested)
            raise Stop("interrupted")
        e = priced(W - paid[0], C - paid[1])
        last = dict(e, site=[d, o, v], prefix=list(paid))
        if e["outcome"] != "return":
            raise Stop(e["outcome"])
        if due == "hold":
            last.update(debit=(0, 0), phase="HostStop", reads=[e["reads"][0], None])  # the stop is before any emission
            raise Stop("interrupted")
        paid[0] += e["debit"][0]
        paid[1] += e["debit"][1]
        count += 1
        if (d, o, v) == chosen:
            sample = [list(e["debit"]), [W - paid[0], C - paid[1]]]
        if due == "commit":
            raise Stop("interrupted")
        return e["result"]

    def plain(row, w, c, result):
        def priced(left, build):
            phase = "Commit" if w <= left and c <= build else "PairCheck" if c else "WorkCheck"
            e = dict(row=row, request=[w, c], deficits=[max(0, w - left), max(0, c - build)], result=result, phase=phase)
            return dict(e, outcome="work" if w > left else "construction" if c > build else "return", debit=(w, c) if w <= left and c <= build else (0, 0))
        return priced

    def evaluate(d, env, n):
        site = program["definitions"][d]["sites"][n]
        form, go = site[0], lambda k: evaluate(d, env, k)
        if form == "local":
            return reach(d, n, plain("local.read", 1, 0, env[site[1]]))
        if form == "literal":
            return reach(d, n, plain("literal.read", 1, 0, content(site[1])))
        if form == "let":
            return evaluate(d, dict(env, **{d + "." + n: go(site[1])}), site[2])
        if form == "call":
            arguments = [go(k) for k in site[2]]
            reach(d, n, plain("call.ordinary", 1, 0, None))
            f = program["definitions"][site[1]]
            return evaluate(site[1], {site[1] + "." + p: v for p, v in zip(f["parameters"], arguments)}, f["root"])
        if form == "tuple":
            fields = [go(k) for k in site[1]]
            return reach(d, n, plain("tuple.form", sum(map(h, fields)) + len(fields) + 1, len(fields) + 1, ("tuple", *fields)))
        if form == "case":
            v = go(site[3])
            return reach(d, n, plain("case.form", h(v) + 2, 2, ("case", site[1], site[2], v)))
        if form == "case_of":
            v = go(site[1])
            if not (isinstance(v, tuple) and v[0] == "case" and v[1] == site[2]):
                return NONE
            for k, (number, body) in enumerate(site[3]):
                if number == v[2]:
                    return evaluate(d, dict(env, **{"%s.%s.b%d" % (d, n, k): v[3]}), body)
            return go(site[4])
        if form == "length":
            v = go(site[1])
            j = len(v) - 1 if not natural(v) and v[0] == "tuple" else None
            return reach(d, n, plain("length.wrong-kind", h(v) + 1, 0, NONE) if j is None else plain("length.tuple", 1 + bits(j), bits(j), j))
        if form == "get":
            t, i = go(site[1]), go(site[2])
            if natural(t) or t[0] != "tuple" or not natural(i):
                return reach(d, n, plain("get.wrong-kind", h(t) + h(i) + 1, 0, NONE))
            inside = i < len(t) - 1
            return reach(d, n, plain("get.inside" if inside else "get.outside", 2 + bits(i), 0, t[1 + i] if inside else NONE))
        assert form == "prim", form
        x, y = (go(k) for k in site[2])
        return reach(d, n, lambda left, build: event(site[1], x, y, left, build))

    entry = program["entry"]
    offered = content(start["admissions"][start["offered"][0]])
    try:
        reach(entry, "entry", plain("top.entry", 1, 0, None))
        d = program["definitions"][entry]
        result, outcome = evaluate(entry, {entry + "." + d["parameters"][0]: offered}, d["root"]), "return"
    except Stop as stop:
        result, outcome = None, stop.args[0]
    return dict(outcome=outcome, count=count, paid=list(paid), linked=sample or [[0, 0], [W - paid[0], C - paid[1]]], result=result, last=last)


def shown(v):
    """The text of a value in a projection (E3-e): full text of tuples and cases."""
    if v is None or natural(v):
        return v
    text = lambda x: str(x) if natural(x) else "\u27e8" + ",".join(map(text, x[1:])) + "\u27e9" if x[0] == "tuple" else "%s.%d(%s)" % (x[1], x[2], text(x[3]))
    return text(v)

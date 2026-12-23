"""Second-opinion model of E4-b/E4-c, written from EDITION.md and DIVISION-PRICE.md only.

value and cons come from plain integers and bit_length, never from the page's column c;
page_c() holds that column and is compared with cons in selftest().
"""
OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
PAIRED = ("divmod.zero", "divmod.short")
LIMIT = 10**7  # model() declines to build a left shift longer than this


def bits(n):
    return max(1, n.bit_length())


def _amounts(b):
    """Least and greatest amount of width b (the page's L and U)."""
    return (0 if b == 1 else 1 << (b - 1)), (1 << b) - 1


def price(op, a, b, yzero):
    """Everything the headers give: row, R, p, T, gamma, work."""
    m, wide = max(a, b), bits(2 * (a + b + 2))
    if op == "mul":
        row, R, p, T = "mul.natural", a + b, wide, 8 * wide
        g = 2 * (a * b + R)
    elif op == "divmod" and yzero:
        row, R, p, T, g = "divmod.zero", 3, wide, 0, 1
    elif op == "divmod" and a < b:
        row, R, p, T = "divmod.short", a + 4, wide, 8 * wide
        g = 2 * R
    elif op == "divmod":
        B, K = b + 1, a - b + 1
        row, R, p, T = "divmod.funded", a + 4, wide, B + 8 * wide
        g = 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
    elif op == "shl":
        row, R = "shl.natural", a + _amounts(b)[1]
        p = bits(2 * (R + 2))
        T, g = 4 * p, b + 1 + R
    elif op == "shr":
        row, p = "shr.natural", bits(2 * (a + 2))
        T = 4 * p
        if b <= bits(a):
            R = max(1, a - _amounts(b)[0])
            g = b + R
        else:
            R, g = 1, 1
    elif op in ("and", "or", "xor"):
        row, R, p = op + ".natural", (min(a, b) if op == "and" else m), wide
        T, g = 4 * p, R + 1
    else:
        raise ValueError(op)
    return dict(row=row, R=R, p=p, T=T, gamma=g, work=a + b + R + T + g)


def s_pieces(op, a, b):
    """S of a sized row, as inclusive pieces in ascending order."""
    lo, m = min(a, b), max(a, b)

    def two(u, v):
        return [(u, u)] if u == v else [(u, u), (v, v)]
    if op == "mul":
        return two(1, m) if lo == 1 else two(a + b - 1, a + b)
    if op == "divmod":
        return [(a + 4, a + 4)] if b == 1 else [(5, a + 4)]
    if op == "shl":
        L, U = _amounts(b)
        if a >= 2:
            return [(a + L, a + U)]
        return [(1, 2)] if b == 1 else [(1, 1), (1 + L, 1 + U)]
    if op == "shr":
        if b > bits(a):
            return [(1, 1)]
        L, U = _amounts(b)
        return [(max(1, a - U), max(1, a - L))]
    if op == "and":
        return [(a, a)] if a == b else [(1, lo)]
    if op == "or":
        return [(m, m)]
    return [(m, m)] if a != b else [(1, max(1, a - 1))]


def _value(op, x, y):
    """(value, number of cells formed)."""
    if op == "divmod":
        if y == 0:
            return [0, x], 3                       # head and two slots, no digit formed
        q, r = divmod(x, y)
        return [q, r], 3 + bits(q) + bits(r)
    if op == "mul":
        v = x * y
    elif op == "shl":
        v = x << y if x else 0
    elif op == "shr":
        v = x >> y
    elif op == "and":
        v = x & y
    elif op == "or":
        v = x | y
    else:
        v = x ^ y
    return v, bits(v)


def _ranges(row, op, x, y, a, b, c, value):
    if op == "mul":
        return ([[1, 0, a - 1, "column"], [2, 0, b - 1, "column"]],
                [[1, 0, min(a, c) - 1, "column"], [2, 0, min(b, c) - 1, "column"]])
    if row == "divmod.zero":
        return None, None
    if row == "divmod.short":
        return None, [[1, a - 1, 0, "remainder-emission"]]
    if row == "divmod.funded":
        rs = [[1, a - 1, 0, "dividend"], [2, b - 1, 0, "compare"]]
        if value[0] > 0:
            rs.append([2, 0, b - 1, "subtract"])
        return rs, [list(r) for r in rs]
    if op == "shl":
        size = [[2, b - 1, 0, "amount"]]
        if a == 1:
            size.append([1, 0, 0, "zero-test"])
        return size, ([[1, 0, a - 1, "copy"]] if x else [])
    if op == "shr":
        if b > bits(a):
            return None, []
        return [[2, b - 1, 0, "amount"]], ([[1, y, a - 1, "copy"]] if y < a else [])
    t = min(a, b) if op == "and" else max(a, b)
    size, stage = [], []
    for k, v in ((1, a), (2, b)):
        if min(t, v) >= c:
            size.append([k, min(t, v) - 1, c - 1, "column"])
        stage.append([k, 0, min(c, v) - 1, "column"])
    return size, stage


def model(op, x, y):
    if op == "shl" and x and y > LIMIT:
        raise ValueError("left shift too long for this model; refusal() handles it")
    a, b = bits(x), bits(y)
    out = price(op, a, b, y == 0)
    value, c = _value(op, x, y)
    out.update(cons=c, value=value, S=None, S_members=None)
    if out["row"] not in PAIRED:
        ps = s_pieces(op, a, b)
        out["S"] = [ps[0][0], ps[-1][1]]
        if out["S"][1] - out["S"][0] <= 2000:
            out["S_members"] = [n for u, v in ps for n in range(u, v + 1)]
    out["size"], out["stage"] = _ranges(out["row"], op, x, y, a, b, c, value)
    return out


def wrong(op, hx, hy):
    if op not in OPS:
        raise ValueError(op)
    return dict(row=op + ".wrong-kind", work=hx + hy + 1, cons=0)


def refusal(op, x, y, W, C):
    a, b = bits(x), bits(y)

    def stop(axis, phase, req, deficits, S=None, D=None, cls=None, certified=False):
        return dict(axis=axis, phase=phase, requested=req, deficits=deficits,
                    S=S, D=D, classification=cls, certified=certified)

    def work_stop(w):
        """Refused WorkCheck of a sized row; w is None if certified."""
        ps = s_pieces(op, a, b)          # at most 2**b here, never 2**y
        S = [ps[0][0], ps[-1][1]]
        D = [max(0, S[0] - C), max(0, S[1] - C)]
        cls = "sufficient" if D[1] == 0 else "short" if D[0] > 0 else "undetermined"
        d = D[0] if D[0] == D[1] else None
        if w is None:
            return stop("work", "WorkCheck", [None, None], [None, d], S, D, cls, True)
        s = S[0] if S[0] == S[1] else None
        return stop("work", "WorkCheck", [w, s], [w - W, d], S, D, cls)

    if op == "shl" and b >= bits(W) + 2:
        return work_stop(None)
    pr = price(op, a, b, y == 0)
    w = pr["work"]
    if pr["row"] in PAIRED:
        c = _value(op, x, y)[1]
        if w <= W and c <= C:
            return None
        return stop("work" if w > W else "construction", "PairCheck", [w, c],
                    [max(0, w - W), max(0, c - C)])
    if w > W:
        return work_stop(w)
    c = _value(op, x, y)[1]              # y <= R <= W for a paid shl
    if c > C:
        return stop("construction", "ConstructionCheck", [w, c], [0, c - C])
    return None


def page_c(op, x, y):
    """The page's column c, for comparison only."""
    a, b = bits(x), bits(y)
    if op == "divmod":
        if y == 0:
            return 3
        return a + 4 if a < b else 3 + bits(x // y) + bits(x % y)
    if op == "shl":
        return a + y if x else 1
    if op == "shr":
        return max(1, a - y) if b <= bits(a) else 1
    return bits({"mul": x * y, "and": x & y, "or": x | y, "xor": x ^ y}[op])


def _schedule(n, d):
    """Section 1 of DIVISION-PRICE.md, both passes: (q, r, reserved, digits read in one pass)."""
    a, b = bits(n), bits(d)
    B, K = b + 1, a - b + 1
    acts, passes = 0, []
    for _ in range(2):
        s, q, reads = 0, 0, set()
        for i in range(B - 1, -1, -1):
            acts += 1
            if i <= b - 2:
                s |= (n >> (i + K) & 1) << i
                reads.add((1, i + K))
        for k in range(K - 1, -1, -1):
            acts += 3 * B + 1
            s = 2 * s + (n >> k & 1)
            reads.add((1, k))
            assert s < 1 << B
            reads |= {(2, i) for i in range(b)}
            if s >= d:
                s -= d
                q |= 1 << k
        acts += b
        passes.append((q, s, frozenset(reads)))
    assert passes[0] == passes[1]
    return passes[0][:2] + (acts + 3, passes[0][2])


def selftest():
    seen, declared, n = {}, {}, 0
    for op in OPS:
        for x in range(64):
            for y in range(64):
                m, a, b = model(op, x, y), bits(x), bits(y)
                n += 1
                c = m["cons"]
                assert c == page_c(op, x, y) <= m["R"], (op, x, y)
                assert m["work"] == a + b + m["R"] + m["T"] + m["gamma"]
                for r in (m["size"] or []) + (m["stage"] or []):
                    assert 0 <= min(r[1:3]) and max(r[1:3]) < (a, b)[r[0] - 1], (op, x, y, r)
                if m["row"] in PAIRED:
                    assert m["S"] is None
                else:
                    assert m["S"][0] <= c <= m["S"][1]
                    if m["S_members"] is not None:
                        assert c in m["S_members"], (op, x, y)
                    if max(a, b) <= 5:
                        key = (m["row"], a, b)
                        seen.setdefault(key, set()).add(c)
                        declared[key] = m["S_members"]
                if m["row"] == "divmod.funded":
                    q, r, N, reads = _schedule(x, y)
                    assert [q, r] == m["value"] and N == m["gamma"]
                    assert reads == {(o, i) for o, f, l, _ in m["size"]
                                     for i in range(min(f, l), max(f, l) + 1)}
                # refusals, at the edge and far below it
                w = m["work"]
                assert refusal(op, x, y, w, c) is None
                e = refusal(op, x, y, w - 1, c)
                assert e["axis"] == "work" and (e["certified"] or e["deficits"][0] == 1)
                e = refusal(op, x, y, w, c - 1)
                assert e["axis"] == "construction" and e["deficits"] == [0, 1]
                assert e["requested"] == [w, c]
                for W in range(0, 6):   # the least price of all is 6 (0 divmod 0)
                    e = refusal(op, x, y, W, 2)
                    assert e["axis"] == "work"
                    if e["certified"]:
                        assert w > 1 << (b - 1) > W
    extra = 0
    for key, got in seen.items():
        missing = set(declared[key]) - got
        if key[0] == "divmod.funded" and key[2] >= 2:
            extra += bool(missing)
        else:
            assert not missing, (key, missing)
    # numbers printed on the pages
    for op, x, y, wc in (("mul", 2, 2, (56, 3)), ("mul", 3, 3, (56, 4)), ("divmod", 7, 1, (96, 7)),
                         ("divmod", 7, 3, (100, 6)), ("divmod", 7, 7, (100, 5)),
                         ("divmod", 1208925819614629174706179, 8, (2756, 83))):
        m = model(op, x, y)
        assert (m["work"], m["cons"]) == wc, (op, x, y, m)
    for a, b, N, w in ((1, 1, 23, 64), (100, 100, 1013, 1490), (100, 50, 15913, 16290),
                       (100, 1, 1409, 1680), (1000, 999, 16005, 20104)):
        q = price("divmod", a, b, False)
        assert (q["gamma"], q["work"]) == (N, w)
    e, f = refusal("shl", 1, 4, 1, 0), refusal("shl", 1, 4, 2, 0)
    assert e["certified"] and not f["certified"] and f["axis"] == "work"
    e = refusal("shl", 5, 10**300, 10**9, 10)
    assert e["certified"] and e["classification"] == "short" and e["requested"] == [None, None]
    print("ok:", n, "operand pairs;", len(seen), "sized (row, a, b) classes;",
          extra, "divmod.funded classes with non-occurring members of S (allowed)")


if __name__ == "__main__":
    selftest()

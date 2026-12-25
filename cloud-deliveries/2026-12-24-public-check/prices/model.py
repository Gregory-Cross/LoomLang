"""The seven operations of edition 4, written from EDITION.md, MEMBERS.md and DIVISION-PRICE.md. The descriptor had been read before, the source of the evaluator had not.
event(op, x, y, W, C, refs) gives what the page says of one event with W and C left: requested, deficits, phase, fragments."""

def bits(n): return max(1, n.bit_length())

def price(op, x, y, terms=False):
    a, b = bits(x), bits(y); m = max(a, b); P = bits(2 * (a + b + 2))
    u = 2 ** b - 1; l = 0 if b == 1 else 2 ** (b - 1)
    if op == "mul": row, R, p, T, g, c = "mul.natural", a + b, P, a + b + 8 * P, a * b + 2 * (a + b), bits(x * y)
    elif op == "divmod":
        if y == 0: row, R, p, T, g, c = "divmod.zero", 3, P, 0, 1, 3
        elif a < b: row, R, p, T, g, c = "divmod.short", a + 4, P, 8 * P, a + 4, a + 4
        else:
            B, K = b + 1, a - b + 1; R = a + 4
            row, p, T, g, c = "divmod.funded", P, B + K + 8 * P, B + K * (B + 1) + b + R, 3 + bits(x // y) + bits(x % y)
    elif op == "shl":
        if x == 0: row, R, p, T, g, c = "shl.zero", 1, bits(6), 4 * bits(6), 1, 1
        else: row, R = "shl.natural", a + u; p = bits(2 * (R + 2)); T, g, c = 4 * p, b + R, a + y
    elif op == "shr":
        row, p = "shr.natural", bits(2 * (a + 2)); T = 4 * p
        if b <= bits(a): R = max(1, a - l); g, c = b + R, max(1, a - y)
        else: R, g, c = 1, 1, 1
    else:
        row = op + ".natural"; R = min(a, b) if op == "and" else m; p, T, g = P, 4 * P, R + 1
        c = bits({"and": x & y, "or": x | y, "xor": x ^ y}[op])
    return dict(row=row, a=a, b=b, R=R, p=p, T=T, g=g, w=a + b + R + T + g, c=c)

def S(row, a, b):
    m = max(a, b); u = 2 ** b - 1; l = 0 if b == 1 else 2 ** (b - 1)
    if row == "mul.natural": return "set", sorted({1, m} if min(a, b) == 1 else {a + b - 1, a + b})
    if row == "divmod.funded": return "interval", [a + 4, a + 4] if b == 1 else [max(5, a - b + 4), a + 4]
    if row == "shl.natural": return "interval", [a + l, a + u]
    if row == "shr.natural": return "interval", [max(1, a - u), max(1, a - l)] if b <= bits(a) else [1, 1]
    if row == "and.natural": return ("set", [a]) if a == b else ("interval", [1, min(a, b)])
    if row == "or.natural": return "set", [m]
    if row == "xor.natural": return ("set", [m]) if a != b else ("interval", [1, max(1, a - 1)])

def shown(kind, v): return {"kind": "set", "members": sorted(set(v))} if kind == "set" else {"kind": "interval", "lower": v[0], "upper": v[1]}

EXPR = {"mul": "bits(left*right)", "divmod": "3+bits(quotient)+bits(remainder)", "shl": "bits(left<<right)", "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}

def ranges(row, a, b, x, y, c, refs):
    r = lambda pos, first, last, sweep: {"first": first, "last": last, "position": pos, "reference": refs[pos - 1], "sweep": sweep}
    if row == "mul.natural": return [r(1, 0, a - 1, "column"), r(2, 0, b - 1, "column")], []
    if row == "divmod.funded": return [r(1, a - 1, 0, "dividend"), r(2, 0, b - 1, "divisor")], []
    if row == "divmod.short": return None, [r(1, a - 1, 0, "remainder-emission")]
    if row == "shl.zero": return None, []
    if row == "shl.natural": return [r(2, b - 1, 0, "amount")], [r(1, 0, a - 1, "copy")]
    if row == "shr.natural": return ([r(2, b - 1, 0, "amount")] if b <= bits(a) else None), ([r(1, y, a - 1, "copy")] if y < a else [])
    t = min(a, b) if row == "and.natural" else max(a, b)
    return ([r(i, min(t, v) - 1, c - 1, "column") for i, v in ((1, a), (2, b)) if min(t, v) >= c],
            [r(i, 0, min(c, v) - 1, "column") for i, v in ((1, a), (2, b))])

def event(op, x, y, W, C, refs, site=("d", "n")):
    q = price(op, x, y); row, a, b, w, c = q["row"], q["a"], q["b"], q["w"], q["c"]
    where = {"definition": site[0], "occurrence": site[1], "site": ".".join(site), "visit": 1}
    sized = row not in ("divmod.zero", "divmod.short", "shl.zero"); far = row == "shr.natural" and b > bits(a)
    cert = row == "shl.natural" and b >= bits(W) + 2
    e4 = {"a": a, "b": b, "alpha": a + b, "route": row}
    if not cert: e4.update(R=q["R"], T=q["T"], gamma=q["g"], p=q["p"])
    if op == "divmod":
        e4["divisor_classification"] = {"classification": "positive" if y else "zero", "method": "validated-width" if b >= 2 else "zero-mark", "reference": refs[1]}
        if y: e4["K"] = max(1, a - b + 1)
    quote = {"phase": "Quote", "e4_price": e4, "requested": [None, None] if cert else [w, None if sized else c],
             "operand_headers": [{"access": "operand-header", "contribution": v, "kind": "natural", "phase": "Quote", "position": i + 1, "reference": refs[i], "width": v} for i, v in enumerate((a, b))]}
    if far: quote["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
    F = [quote]; size, emit = ranges(row, a, b, x, y, c, refs) if row != "divmod.zero" else (None, None)
    if not sized:
        F.append({"phase": "PairCheck", "work_affordable": w <= W, "construction_affordable": c <= C})
        if w > W or c > C: return dict(requested=[w, c], deficits=[max(0, w - W), max(0, c - C)], phase="PairCheck", fragments=F)
    else:
        if w > W:
            kind, s = S(row, a, b); d = [max(0, v - C) for v in s]; top, low = max(d), min(d)
            only = s[0] if len(set(s)) == 1 else None; donly = d[0] if len(set(d)) == 1 else None
            Sx, Dx, least = shown(kind, s), shown(kind, d), low
            sym = dict(where, operands=refs, price_row=row, profile="a4-pair")
            if cert:
                ends = [{"power": b - 1, "plus": a, "minus": 0}, {"power": b, "plus": a, "minus": 1}]
                image = [0 if 2 ** e["power"] + e["plus"] <= e["minus"] + C else dict(e, minus=e["minus"] + C) for e in ends]
                Sx = {"kind": "interval", "lower": ends[0], "upper": ends[1]}; Dx = {"kind": "interval", "lower": image[0], "upper": image[1]}; least = image[0]
            ev = {"possible_widths": Sx, "deficit_image": Dx, "exact_width": only, "exact_deficit": donly, "minimum": least,
                  "classification": "sufficient" if top == 0 else "short" if low > 0 else "undetermined", "symbolic_deficit": dict(sym, C=C, expression="max(0,%s-C)" % EXPR[op])}
            check = {"phase": "WorkCheck", "affordable": False, "size_pass": "unreached", "width_evidence": ev}
            if cert: check["work_certificate"] = {"available": W, "power": b - 1, "row": row, "width": b, "symbolic_deficit": dict(sym, W=W, expression="a+b+R+T+gamma-W")}
            return dict(requested=[None, None] if cert else [w, only], deficits=[None if cert else w - W, donly], phase="WorkCheck", fragments=F + [check])
        F += [{"phase": "WorkCheck", "affordable": True}, {"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]}]
        widths = {"quotient": bits(x // y), "remainder": bits(x % y)} if row == "divmod.funded" else None
        if not far: F.append(dict({"phase": "SizePass", "construction": c, "digit_ranges": size}, **({"widths": widths} if widths else {})))
        if c > C:
            F += [{"phase": "ConstructionCheck", "affordable": False, "deficit": c - C}, {"phase": "Release", "pair": [w, 0]}]
            return dict(requested=[w, c], deficits=[0, c - C], phase="ConstructionCheck", fragments=F)
    F.append(dict({"phase": "FullHold", "pair": [w, c], "unreserved": [W - w, C - c]}, **({"replaces": [w, 0]} if sized else {})))
    new = lambda k: ["formed", k]; dig = lambda n: format(n, "b")
    if row == "divmod.zero":
        z = ["canonical", "natural-zero"]
        st = {"construction": 3, "header": {"arity": 2, "kind": "tuple"}, "reference": new(1), "slots": [z, refs[0]], "slot_origins": [{"reference": z, "source": "descriptor-canonical-zero"}, {"reference": refs[0], "source": "obtained-dividend"}]}
    elif op == "divmod":
        qr = divmod(x, y)
        st = {"construction": c, "digit_ranges": emit, "header": {"arity": 2, "kind": "tuple"}, "reference": new(3), "slots": [new(1), new(2)], "widths": {"quotient": bits(qr[0]), "remainder": bits(qr[1])},
              "natural_stages": [{"binary_digits": dig(n), "natural": n, "reference": new(k + 1), "role": role, "width": bits(n)} for k, (n, role) in enumerate(zip(qr, ("quotient", "remainder")))]}
    else:
        n = {"mul": lambda: x * y, "shl": lambda: x << y, "shr": lambda: x >> y, "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y}[op]()
        st = {"binary_digits": dig(n), "digit_ranges": emit, "natural": n, "reference": new(1), "width": bits(n)}
    me = {"activation": 1, "commit_ordinal": 4, **where}
    F += [dict(st, phase="Stage"), {"phase": "Commit", "debit": [w, c], "paid_event": me, "publication": st}]
    return dict(requested=[w, c], deficits=[0, 0], phase="Commit", fragments=F)

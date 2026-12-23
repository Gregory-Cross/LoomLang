#!/usr/bin/env python3
"""Blind reading of E4 (EDITION.md, MEMBERS.md): one event of a binary operation.
JSON lines on stdin -> JSON lines on stdout.  "?" = data not available,
"unknown" = a number whose formula is not in the text (work of add, sub, compare)."""
import json, sys
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

ZERO = ["canonical", "natural-zero"]
UNK = "unknown"
NEW = {"mul", "divmod", "shl", "shr", "and", "or", "xor"}
OLDROUTE = {"add": "natural-add", "sub": "natural-sub", "compare": "natural-compare"}
KIND = {"add": "constructed-sum", "sub": "constructed-difference", "compare": "order-case",
        "mul": "constructed-product", "divmod": "formed-tuple", "shl": "constructed-shift",
        "shr": "constructed-shift", "and": "constructed-bits", "or": "constructed-bits",
        "xor": "constructed-bits"}
EXPR = {"add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)",
        "divmod": "3+bits(quotient)+bits(remainder)", "shl": "bits(left<<right)",
        "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)",
        "xor": "bits(left^right)"}
SHIFT_LIMIT = 1 << 26   # this build's limit: longest number formed by shl


def bits(n):
    return n.bit_length() or 1


def paid():
    return {"activation": "?", "commit_ordinal": "?", "definition": "?", "occurrence": "?",
            "site": "?", "visit": "?"}


def rng(ref, k, first, last, sweep):
    return {"first": first, "last": last, "position": k, "reference": ref[k - 1], "sweep": sweep}


# ---- S and D -------------------------------------------------------------
def sset(*m):
    return ("set", sorted(set(m)))


def possible(op, a, b):
    """S for the plain (not certified) case."""
    m = max(a, b)
    if op == "add":
        return sset(a + 1) if a == b and a >= 2 else sset(m, m + 1)
    if op == "sub":
        if a < b:
            return ("interval", 1, 1)
        if a == b:
            return ("interval", 1, max(1, a - 1))
        if a == b + 1:
            return ("interval", 1, a)
        return sset(a - 1, a)
    if op == "mul":
        return sset(1, m) if min(a, b) == 1 else sset(a + b - 1, a + b)
    if op == "divmod":
        return ("interval", a + 4, a + 4) if b == 1 else ("interval", 5, a + 4)
    if op in ("shl", "shr"):
        U = 2 ** b - 1
        L = 0 if b == 1 else 2 ** (b - 1)
        if op == "shl":
            if a >= 2:
                return ("interval", a + L, a + U)
            if b == 1:
                return ("interval", 1, 2)
            return ("point-interval", 1, 1 + L, 1 + U)
        if b > bits(a):
            return ("interval", 1, 1)
        return ("interval", max(1, a - U), max(1, a - L))
    if op == "and":
        return sset(a) if a == b else ("interval", 1, min(a, b))
    if op == "or":
        return sset(m)
    return sset(m) if a != b else ("interval", 1, max(1, a - 1))   # xor


def certified_S(a, b):
    lo = {"minus": 0, "plus": a, "power": b - 1}
    up = {"minus": 1, "plus": a, "power": b}
    return ("interval", lo, up) if a >= 2 else ("point-interval", 1, lo, up)


def img(e, C):
    if isinstance(e, dict):
        if 2 ** e["power"] + e["plus"] <= e["minus"] + C:
            return 0
        return {"minus": e["minus"] + C, "plus": e["plus"], "power": e["power"]}
    return max(0, e - C)


def image(S, C):
    if S[0] == "set":
        return ("set", sorted({max(0, s - C) for s in S[1]}))
    D = (S[0],) + tuple(img(e, C) for e in S[1:])
    if D[0] == "point-interval" and D[1] == 0 and D[2] == 0:
        return ("interval", 0, D[3])
    return D


def val(e):
    return 2 ** e["power"] + e["plus"] - e["minus"] if isinstance(e, dict) else e


def ends(S):
    if S[0] == "set":
        return S[1][0], S[1][-1]
    return S[1], S[-1]


def sole(S):
    lo, hi = ends(S)
    lo, hi = val(lo), val(hi)
    return lo if lo == hi else None


def show(S):
    if S[0] == "set":
        return {"kind": "set", "members": S[1]}
    if S[0] == "interval":
        return {"kind": "interval", "lower": S[1], "upper": S[2]}
    return {"kind": "point-interval", "point": S[1], "lower": S[2], "upper": S[3]}


def evidence(op, S, D, C, ref):
    lo, hi = ends(D)
    cl = "sufficient" if val(hi) == 0 else "short" if val(lo) > 0 else "undetermined"
    return {"classification": cl, "deficit_image": show(D), "exact_deficit": sole(D),
            "exact_width": sole(S), "minimum": lo, "possible_widths": show(S),
            "symbolic_deficit": {
                "C": C, "definition": "?", "expression": "max(0," + EXPR[op] + "-C)",
                "occurrence": "?", "operands": ref,
                "price_row": op if op in ("add", "sub") else
                "divmod.funded" if op == "divmod" else op + ".natural",
                "profile": "a4-pair", "site": "?", "visit": "?"}}


# ---- the event -----------------------------------------------------------
def natural(op, x, y, a, b, W, ref):
    """-> kind of row, row, w, known w for the branch, price member, extra Quote members"""
    m = max(a, b)
    if op in ("add", "sub", "compare"):
        # p and (add, sub) gamma are not in the text.  The estimate only picks the branch.
        p = bits(2 * (a + b + 2))
        if op == "compare":
            R, g = 3, (1 + 2 * m if a == b else 1)
            pr = {"R": 3, "T": UNK, "a": a, "alpha": a + b, "b": b, "gamma": g, "m": m,
                  "p": UNK, "route": "natural-compare"}
            return "paired", None, a + b + R + 4 * p + g, {"b8_price": pr}
        R = m + 1 if op == "add" else a
        g = 2 * (m + 1)
        pr = {"R": R, "T": UNK, "left_width": a, "m": m, "p": UNK, "right_width": b, "work": UNK}
        return "sized", op + ".natural", a + b + R + 4 * p + g, {"natural_%s_price" % op: pr}
    pr = {"a": a, "alpha": a + b, "b": b}
    extra = {}
    kind, row = "sized", op + ".natural"
    p = bits(2 * (a + b + 2))
    if op == "mul":
        R = a + b
        T, g = 8 * p, 2 * (a * b + R)
    elif op == "divmod":
        zero = b == 1 and y == 0
        pr["divisor_classification"] = {"classification": "zero" if zero else "positive",
                                        "method": "validated-width" if b >= 2 else "zero-mark",
                                        "reference": ref[1]}
        if zero:
            kind, row, R, T, g = "paired", "divmod.zero", 3, 0, 1
        else:
            K, B, R = max(1, a - b + 1), b + 1, a + 4
            pr["K"], pr["L"] = K, min(a, b)
            if a < b:
                kind, row, T, g = "paired", "divmod.short", 8 * p, 2 * R
            else:
                row, T = "divmod.funded", b + 1 + 8 * p
                g = 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
    elif op == "shl":
        if b >= bits(W) + 2:
            pr["route"] = row
            return "certified", row, None, {"e4_price": pr}
        R = a + 2 ** b - 1
        p = bits(2 * (R + 2))
        T, g = 4 * p, b + 1 + R
    elif op == "shr":
        p = bits(2 * (a + 2))
        T = 4 * p
        if b > bits(a):
            R, g = 1, 1
            extra["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
        else:
            R = max(1, a - (0 if b == 1 else 2 ** (b - 1)))
            g = b + R
    else:
        R = min(a, b) if op == "and" else m
        T, g = 4 * p, 2 * (m + 1)
    pr.update(R=R, T=T, gamma=g, p=p, route=row)
    extra["e4_price"] = pr
    return kind, row, a + b + R + T + g, extra


def result(op, x, y, a, b):
    if op == "add":
        return x + y
    if op == "sub":
        return max(0, x - y)
    if op == "mul":
        return x * y
    if op == "shl":
        return 0 if x == 0 else x << y
    if op == "shr":
        return 0 if y >= a else x >> y
    return x & y if op == "and" else x | y if op == "or" else x ^ y


def size_ranges(op, a, b, c, q, ref):
    if op in ("add", "sub", "mul"):
        return [rng(ref, 1, 0, a - 1, "column"), rng(ref, 2, 0, b - 1, "column")]
    if op == "divmod":
        r = [rng(ref, 1, a - 1, 0, "dividend"), rng(ref, 2, b - 1, 0, "compare")]
        if q > 0:
            r.append(rng(ref, 2, 0, b - 1, "subtract"))
        return r
    if op in ("shl", "shr"):
        r = [rng(ref, 2, b - 1, 0, "amount")]
        if op == "shl" and a == 1:
            r.append(rng(ref, 1, 0, 0, "zero-test"))
        return r
    t = min(a, b) if op == "and" else max(a, b)
    return [rng(ref, k, min(t, v) - 1, c - 1, "column") for k, v in ((1, a), (2, b)) if min(t, v) >= c]


def emit_ranges(op, x, y, a, b, c, q, ref):
    if op in ("add", "sub", "divmod"):
        return size_ranges(op, a, b, c, q, ref)
    if op == "shl":
        return [] if x == 0 else [rng(ref, 1, 0, a - 1, "copy")]
    if op == "shr":
        return [] if y >= a else [rng(ref, 1, y, a - 1, "copy")]
    return [rng(ref, 1, 0, min(a, c) - 1, "column"), rng(ref, 2, 0, min(b, c) - 1, "column")]


def run(d):
    op, stop, W, C = d["op"], d.get("stop"), d["W"], d["C"]
    ref, num, head = [], [], []
    for k, s in ((1, d["x"]), (2, d["y"])):
        if s == "tuple":
            v, r, h = None, "e", {"kind": "tuple", "contribution": 1}
        elif s == "none":
            v, r, h = None, "none", {"kind": "case", "contribution": 1}
        else:
            v = int(s)
            r = ZERO if v == 0 else "xy"[k - 1]
            h = {"kind": "natural", "contribution": bits(v), "width": bits(v)}
        h.update(access="operand-header", phase="Quote", position=k, reference=r)
        ref.append(r); num.append(v); head.append(h)
    out = {"attempted_debit": None, "deficits": None, "requested": None, "fragments": [],
           "phase": "HostStop", "holds_reached": [], "holds_released": [], "primitive": None,
           "settled": [W, C], "terminal_kind": "stopped-before", "value": None}
    if stop == "before-quote":
        return out
    x, y = num
    unre = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
    out["primitive"] = unre
    F = out["fragments"]
    quote = {"phase": "Quote", "operand_headers": head}
    F.append(quote)
    wrong = x is None or y is None
    known = True
    q = r_ = res = None
    if wrong:
        con = [h["contribution"] for h in head]
        w, c, kind, row = sum(con) + 1, 0, "work", op + ".wrong-kind"
        quote[{"add": "wrong_kind_add_price", "sub": "wrong_kind_sub_price",
               "compare": "b8_price"}.get(op, "e4_price")] = {
            "R": 0, "T": 0, "alpha": sum(con), "contributions": con, "gamma": 1,
            "route": row if op in NEW else "wrong-kind"}
        a = b = None
    else:
        a, b = bits(x), bits(y)
        kind, row, w, more = natural(op, x, y, a, b, W, ref)
        quote.update(more)
        known = op in NEW
        if kind == "paired":
            c = {"divmod.zero": 3, "divmod.short": a + 4}.get(row, 2)
    ww = w if known else UNK           # the work as shown
    cert = kind == "certified"
    left = "unknown" if not known else None if cert else W - w
    sized = cert or kind == "sized"
    quote["requested"] = [None, None] if cert else [ww, None if sized else c]
    ok = not cert and w <= W

    if kind == "paired":
        F.append({"phase": "PairCheck", "work_affordable": ok, "construction_affordable": c <= C})
        out["requested"] = [ww, c]
        if not ok or c > C:
            out.update(phase="PairCheck", terminal_kind="refused",
                       deficits=[0 if ok else (w - W if known else UNK), max(0, c - C)])
            return out
    elif not ok:
        chk = {"phase": "WorkCheck", "affordable": False}
        F.append(chk)
        out.update(phase="WorkCheck", terminal_kind="refused")
        over = None if cert else w - W if known else UNK
        if not sized:
            out.update(requested=[ww, 0], deficits=[over, 0])
            return out
        S = certified_S(a, b) if cert else possible(op, a, b)
        D = image(S, C)
        chk["size_pass"] = "unreached"
        chk["width_evidence"] = evidence(op, S, D, C, ref)
        if cert:
            chk["work_certificate"] = {
                "available": W, "power": b - 1, "row": "shl.natural", "width": b,
                "symbolic_deficit": {"W": W, "definition": "?", "expression": "a+b+R+T+gamma-W",
                                     "occurrence": "?", "operands": ref, "price_row": "shl.natural",
                                     "profile": "a4-pair", "site": "?", "visit": "?"}}
        out["requested"] = [None, None] if cert else [ww, sole(S)]
        out["deficits"] = [over, sole(D)]
        return out
    else:
        F.append({"phase": "WorkCheck", "affordable": True})
        out["requested"] = [ww, c] if not sized else None
    if sized:
        if op == "divmod":
            q, r_ = divmod(x, y)
            c = 3 + bits(q) + bits(r_)
        elif op == "shl":
            c = 1 if x == 0 else a + y
        elif op == "shr":
            c = max(1, a - y)
        else:
            res = result(op, x, y, a, b)
            c = bits(res)
        F.append({"phase": "WorkHold", "pair": [ww, 0], "unreserved": [left, C]})
        out["holds_reached"].append([ww, 0])
        out["requested"] = [ww, c]
        if "header_size" not in quote:
            sp = {"phase": "SizePass", "construction": c,
                  "digit_ranges": size_ranges(op, a, b, c, q, ref)}
            if op == "divmod":
                sp["widths"] = {"quotient": bits(q), "remainder": bits(r_)}
            F.append(sp)
        if c > C:
            F.append({"phase": "ConstructionCheck", "affordable": False, "deficit": c - C})
            F.append({"phase": "Release", "pair": [ww, 0]})
            out.update(phase="ConstructionCheck", terminal_kind="refused", deficits=[0, c - C],
                       holds_released=[[ww, 0]])
            return out
    after = [left, C - c]
    full = {"phase": "FullHold", "pair": [ww, c], "unreserved": after}
    if sized:
        full["replaces"] = [ww, 0]
    F.append(full)
    out["holds_reached"].append([ww, c])
    out["deficits"] = [0, 0]
    if stop == "hold":
        F.append({"phase": "HostStop", "after": "hold", "cause": "host", "outstanding": [ww, c]})
        F.append({"phase": "Release", "pair": [ww, c]})
        out.update(holds_released=[[ww, c]], terminal_kind="stopped-hold")
        if op in ("add", "sub") and not wrong:
            out["primitive"] = dict(unre, route=OLDROUTE[op])
        return out

    # Stage and Commit
    f = lambda k: ["formed", k]
    if wrong:
        name, pub, value = "none", {"construction": 0, "reference": "none"}, "none"
    elif op == "compare":
        name = f(1)
        alt = 0 if x < y else 1 if x == y else 2
        if a != b:
            wit = {"digit_ranges": [], "method": "width", "widths": [a, b]}
        else:
            fd = None if x == y else (x ^ y).bit_length() - 1
            wit = {"digit_ranges": [rng(ref, k, a - 1, fd or 0, "compare") for k in (1, 2)],
                   "first_difference": fd, "method": "digits"}
        pub = {"construction": 2, "header": {"alternative": alt, "choice": "order", "count": 3,
                                             "kind": "case"},
               "order_witness": wit,
               "payload_source": {"kind": "admitted-empty-tuple", "reference": "e"},
               "reference": name, "slots": ["e"]}
        value = ["case", "order", 3, alt, ["tuple", []]]
    elif row == "divmod.zero":
        name = f(1)
        pub = {"construction": 3, "header": {"arity": 2, "kind": "tuple"}, "reference": name,
               "slot_origins": [{"reference": ZERO, "source": "descriptor-canonical-zero"},
                                {"reference": ref[0], "source": "obtained-dividend"}],
               "slots": [ZERO, ref[0]]}
        value = ["tuple", ["0", str(x)]]
    elif op == "divmod":
        name = f(3)
        if q is None:
            q, r_ = 0, x
            dr = [rng(ref, 1, a - 1, 0, "remainder-emission")]
        else:
            dr = emit_ranges(op, x, y, a, b, c, q, ref)
        pub = {"construction": c, "digit_ranges": dr, "header": {"arity": 2, "kind": "tuple"},
               "natural_stages": [{"binary_digits": format(v, "b"), "natural": v, "reference": f(k),
                                   "role": ro, "width": bits(v)}
                                  for k, v, ro in ((1, q, "quotient"), (2, r_, "remainder"))],
               "reference": name, "slots": [f(1), f(2)],
               "widths": {"quotient": bits(q), "remainder": bits(r_)}}
        value = ["tuple", [str(q), str(r_)]]
    else:
        name = f(1)
        if op == "shl" and c > SHIFT_LIMIT:
            return {"incomplete": "build limit: result longer than 2^26 digits"}
        if res is None:
            res = result(op, x, y, a, b)
        pub = {"binary_digits": format(res, "b"),
               "digit_ranges": emit_ranges(op, x, y, a, b, c, q, ref),
               "natural": res, "reference": name, "width": bits(res)}
        value = str(res)
    F.append(dict(pub, phase="Stage"))
    F.append({"phase": "Commit", "debit": [ww, c], "paid_event": paid(), "publication": pub})
    prim = {"result_source": {"kind": "admitted-none" if wrong else KIND[op], "reference": name},
            "route": row if op in NEW else "wrong-kind" if wrong else OLDROUTE[op]}
    if op != "compare" or wrong:
        prim["position_check"] = "unreached"
    out.update(attempted_debit=[ww, c], settled=after, phase="Commit", primitive=prim, value=value,
               terminal_kind="stopped-commit" if stop == "commit" else "commit")
    return out


def main():
    enc = json.JSONEncoder(sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                           check_circular=False).encode
    w = sys.stdout.write
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        if line.strip():
            w(enc(run(json.loads(line))) + "\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Second computation of the priced binary operations of a4-pair, from the text
(E4 EDITION.md, MEMBERS.md, DIVISION-PRICE.md; ADD, SUB, COMPARE for the old rows).
Operands: a Python int >= 0, or 'tuple' / 'case' / 'compound' (contribution 1)."""
import copy
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

BITWISE = ("and", "or", "xor")
SEVEN = ("mul", "divmod", "shl", "shr") + BITWISE
OPS = ("add", "sub", "compare") + SEVEN
COMPOUND = ("tuple", "case", "compound")
AFTER = (None, "before-quote", "hold", "commit")
EXPRESSION = {
    "add": "bits(left+right)", "sub": "bits(max(left-right,0))",
    "mul": "bits(left*right)", "divmod": "3+bits(quotient)+bits(remainder)",
    "shl": "bits(left<<right)", "shr": "bits(left>>right)",
    "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}
SOURCE_KIND = {
    "add": "constructed-sum", "sub": "constructed-difference", "compare": "order-case",
    "mul": "constructed-product", "divmod": "formed-tuple", "shl": "constructed-shift",
    "shr": "constructed-shift", "and": "constructed-bits", "or": "constructed-bits",
    "xor": "constructed-bits"}


def bits(n):
    return n.bit_length() if n else 1


def is_number(v):
    if isinstance(v, bool) or not (isinstance(v, int) or v in COMPOUND):
        raise ValueError("operand %r" % (v,))
    if isinstance(v, int) and v < 0:
        raise ValueError("negative operand")
    return isinstance(v, int)


# ---------------------------------------------------------------- 1. the quote
def quote(op, a, b, x_is_zero, y_is_zero, W, bitwise="R+1"):
    """a, b: widths, or a compound marker for an operand that is no number.
    x_is_zero is never used by a price (headers at width one hide it from S)."""
    if op not in OPS:
        raise ValueError(op)
    if bitwise not in ("R+1", "2(m+1)"):
        raise ValueError(bitwise)
    q = dict(op=op, route=None, group=None, wrong_kind=False, certified=False, far=False,
             a=None, b=None, alpha=None, R=None, p=None, T=None, gamma=None, w=None,
             K=None, L=None, c=None, contributions=None)
    if not (is_number(a) and is_number(b)):
        h = [v if is_number(v) else 1 for v in (a, b)]
        q.update(route=op + ".wrong-kind", group="work-only", wrong_kind=True,
                 contributions=h, alpha=sum(h), R=0, T=0, gamma=1, w=sum(h) + 1, c=0)
        return q
    m = max(a, b)
    alpha = a + b
    q.update(a=a, b=b, alpha=alpha, contributions=[a, b], group="sized", route=op + ".natural")
    p = bits(2 * (alpha + 2))
    fields = 4
    extra = 0
    if op == "add":
        R, gamma = m + 1, 2 * (m + 1)
    elif op == "sub":
        R, gamma = a, 2 * (m + 1)
    elif op == "compare":
        R, gamma = 3, (1 + 2 * m if a == b else 1)
        q.update(group="paired", c=2)
    elif op == "mul":
        R, fields = a + b, 8
        gamma = 2 * (a * b + R)
    elif op == "divmod":
        if b == 1 and y_is_zero:
            R, fields, gamma = 3, 0, 1
            q.update(route="divmod.zero", group="paired", c=3)
        else:
            R, fields = a + 4, 8
            q.update(K=max(1, a - b + 1), L=min(a, b))
            if a < b:
                gamma = 2 * R
                q.update(route="divmod.short", group="paired", c=a + 4)
            else:
                B, K = b + 1, a - b + 1
                extra = B
                gamma = 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
                q.update(route="divmod.funded")
    elif op == "shl":
        if b >= bits(W) + 2:
            q.update(certified=True)
            return q
        R = a + (2 ** b - 1)
        p = bits(2 * (R + 2))
        gamma = b + 1 + R
    elif op == "shr":
        p = bits(2 * (a + 2))
        if b > bits(a):
            R, gamma = 1, 1
            q.update(far=True, c=1)
        else:
            low = 0 if b == 1 else 2 ** (b - 1)
            R = max(1, a - low)
            gamma = b + R
    else:
        R = min(a, b) if op == "and" else m
        gamma = R + 1 if bitwise == "R+1" else 2 * (m + 1)
    T = extra + fields * p
    q.update(R=R, p=p, T=T, gamma=gamma, w=alpha + R + T + gamma)
    return q


# ------------------------------------------------------------ S, D, the widths
def value_of(e):
    return 2 ** e["power"] + e["plus"] - e["minus"] if isinstance(e, dict) else e


def width_set(q):
    """S as written. Ends are plain numbers, or powers on a certified stop."""
    op, a, b = q["op"], q["a"], q["b"]
    m, n = max(a, b), min(a, b)

    def aset(*xs):
        return {"kind": "set", "members": sorted(set(xs))}

    def interval(lo, hi):
        return {"kind": "interval", "lower": lo, "upper": hi}

    if op == "add":
        return aset(a + 1) if a == b and a >= 2 else aset(m, m + 1)
    if op == "sub":
        if a < b:
            return interval(1, 1)
        if a == b:
            return interval(1, max(1, a - 1))
        return interval(1, a) if a == b + 1 else aset(a - 1, a)
    if op == "mul":
        return aset(1, m) if n == 1 else aset(a + b - 1, a + b)
    if op == "divmod":
        return interval(a + 4, a + 4) if b == 1 else interval(5, a + 4)
    if op == "shl":
        if q["certified"]:
            lo = {"minus": 0, "plus": a, "power": b - 1}
            hi = {"minus": 1, "plus": a, "power": b}
        elif b == 1:
            lo, hi = a, a + 1
        else:
            lo, hi = a + 2 ** (b - 1), a + 2 ** b - 1
        if a >= 2:
            return interval(lo, hi)
        if b == 1:
            return interval(1, 2)
        return {"kind": "point-interval", "point": 1, "lower": lo, "upper": hi}
    if op == "shr":
        if q["far"]:
            return interval(1, 1)
        low = 0 if b == 1 else 2 ** (b - 1)
        return interval(max(1, a - (2 ** b - 1)), max(1, a - low))
    if op == "and":
        return aset(a) if a == b else interval(1, n)
    if op == "or":
        return aset(m)
    if op == "xor":
        return aset(m) if a != b else interval(1, max(1, a - 1))
    raise ValueError(op)


def image(S, C):
    def f(e):
        if not isinstance(e, dict):
            return max(0, e - C)
        if 2 ** e["power"] + e["plus"] <= e["minus"] + C:
            return 0
        return {"minus": e["minus"] + C, "plus": e["plus"], "power": e["power"]}

    if S["kind"] == "set":
        return {"kind": "set", "members": sorted({f(s) for s in S["members"]})}
    D = {k: (v if k == "kind" else f(v)) for k, v in S.items()}
    if D["kind"] == "point-interval" and D["point"] == 0 and value_of(D["lower"]) == 0:
        D = {"kind": "interval", "lower": 0, "upper": D["upper"]}
    return D


def ends(X):
    """The numbers of least and greatest element."""
    if X["kind"] == "set":
        return X["members"][0], X["members"][-1]
    lo = X["point"] if X["kind"] == "point-interval" else value_of(X["lower"])
    return lo, value_of(X["upper"])


def sole(X):
    lo, hi = ends(X)
    return lo if lo == hi else None


def contains(X, n):
    if X["kind"] == "set":
        return n in X["members"]
    if X["kind"] == "point-interval" and n == X["point"]:
        return True
    return value_of(X["lower"]) <= n <= value_of(X["upper"])


def width_evidence(q, C):
    S = width_set(q)
    D = image(S, C)
    lo, hi = ends(D)
    minimum = (D["members"][0] if D["kind"] == "set" else
               D["point"] if D["kind"] == "point-interval" else D["lower"])
    return {"classification": "sufficient" if hi == 0 else "short" if lo > 0 else "undetermined",
            "deficit_image": D, "exact_deficit": sole(D), "exact_width": sole(S),
            "minimum": minimum, "possible_widths": S}


# ----------------------------------------------------------- result and digits
def measured(op, x, y):
    """c and, for a division, the two widths; for the shifts without the value."""
    a = bits(x)
    if op == "shl":
        return (a + y if x else 1), None
    if op == "shr":
        return max(1, a - y), None
    if op == "compare":
        return 2, None
    v = result(op, x, y)
    if op == "divmod":
        if y == 0:
            return 3, None
        widths = {"quotient": bits(v[0]), "remainder": bits(v[1])}
        return 3 + widths["quotient"] + widths["remainder"], widths
    return bits(v), None


def result(op, x, y):
    if op == "add":
        return x + y
    if op == "sub":
        return max(0, x - y)
    if op == "mul":
        return x * y
    if op == "divmod":
        return divmod(x, y) if y else (0, x)
    if op == "shl":
        return x << y if x else 0
    if op == "shr":
        return x >> y if y < bits(x) else 0
    if op == "and":
        return x & y
    if op == "or":
        return x | y
    if op == "xor":
        return x ^ y
    if op == "compare":
        return 0 if x < y else 1 if x == y else 2
    raise ValueError(op)


def rng(position, first, last, sweep):
    return {"position": position, "first": first, "last": last, "sweep": sweep}


def size_ranges(op, x, y, c):
    a, b = bits(x), bits(y)
    if op in ("add", "sub", "mul"):
        return [rng(1, 0, a - 1, "column"), rng(2, 0, b - 1, "column")]
    if op == "divmod":
        out = [rng(1, a - 1, 0, "dividend"), rng(2, b - 1, 0, "compare")]
        return out + ([rng(2, 0, b - 1, "subtract")] if x >= y else [])
    if op == "shl":
        return [rng(2, b - 1, 0, "amount")] + ([rng(1, 0, 0, "zero-test")] if a == 1 else [])
    if op == "shr":
        return [rng(2, b - 1, 0, "amount")]
    t = min(a, b) if op == "and" else max(a, b)
    return [rng(k, min(t, v) - 1, c - 1, "column")
            for k, v in ((1, a), (2, b)) if min(t, v) >= c]


def stage_ranges(q, x, y, c):
    """None: no member digit_ranges in Stage. For compare: of order_witness."""
    op, a, b = q["op"], q["a"], q["b"]
    if q["wrong_kind"] or q["route"] == "divmod.zero":
        return None
    if op in ("add", "sub") or q["route"] == "divmod.funded":
        return size_ranges(op, x, y, c)
    if op in ("mul",) + BITWISE:
        return [rng(1, 0, min(a, c) - 1, "column"), rng(2, 0, min(b, c) - 1, "column")]
    if q["route"] == "divmod.short":
        return [rng(1, a - 1, 0, "remainder-emission")]
    if op == "shl":
        return [rng(1, 0, a - 1, "copy")] if x else []
    if op == "shr":
        return [rng(1, y, a - 1, "copy")] if y < a else []
    if op == "compare":
        if a != b:
            return []
        last = first_difference(x, y) or 0
        return [rng(1, a - 1, last, "compare"), rng(2, a - 1, last, "compare")]
    raise ValueError(op)


def first_difference(x, y):
    return (x ^ y).bit_length() - 1 if x != y else None


# ---------------------------------------------------------------- 2. the event
def event(op, x, y, W, C, after=None, bitwise="R+1"):
    if after not in AFTER:
        raise ValueError(after)
    numbers = is_number(x), is_number(y)
    q = quote(op, bits(x) if numbers[0] else x, bits(y) if numbers[1] else y,
              numbers[0] and x == 0, numbers[1] and y == 0, W, bitwise)
    e = dict(op=op, route=q["route"], group=q["group"], quote=q, after=after,
             phases=[], requested_quote=None, requested=None, deficits=None,
             e4_price=None, price_member=None, price=None,
             width_evidence=None, possible_widths=None, deficit_image=None,
             classification=None, minimum=None, exact_width=None, exact_deficit=None,
             work_certificate=None, header_size=False, divisor=None,
             construction=None, widths=None, size_ranges=None, stage_ranges=None,
             holds_reached=[], holds_released=[], holds_consumed=[], debit=[0, 0],
             balances_before=[W, C], balances_after=[W, C], committed=False,
             phase=None, stop=None, outstanding_at_stop=None, scheduled_stage=None,
             value=None, formed=0, formed_order=[], zero_slot=False,
             primitive_route="unreached", primitive_source="unreached")
    if after == "before-quote":
        e.update(phase="HostStop", stop="host", outstanding_at_stop=[0, 0])
        return e
    sized, w = q["group"] == "sized", q["w"]
    e["phases"].append("Quote")
    # price as written
    if q["wrong_kind"]:
        price = {k: q[k] for k in ("R", "T", "alpha", "contributions", "gamma")}
        price["route"] = q["route"] if op in SEVEN else "wrong-kind"
        member = {"add": "wrong_kind_add_price", "sub": "wrong_kind_sub_price",
                  "compare": "b8_price"}.get(op, "e4_price")
    elif op in ("add", "sub"):
        member = "natural_%s_price" % op
        price = {"R": q["R"], "T": q["T"], "left_width": q["a"], "right_width": q["b"],
                 "m": max(q["a"], q["b"]), "p": q["p"], "work": w}
    else:
        member = "b8_price" if op == "compare" else "e4_price"
        keys = ["a", "alpha", "b"] + ([] if q["certified"] else ["R", "T", "gamma", "p"])
        if q["K"] is not None:
            keys += ["K", "L"]
        price = {k: q[k] for k in keys}
        price["route"] = q["route"]
        if op == "compare":
            price.update(route="natural-compare", m=max(q["a"], q["b"]))
        if op == "divmod":
            price["divisor_classification"] = e["divisor"] = {
                "classification": "zero" if y == 0 else "positive",
                "method": "validated-width" if q["b"] >= 2 else "zero-mark"}
    e.update(price_member=member, price=price, e4_price=price if op in SEVEN else None,
             header_size=q["far"],
             requested_quote=[None, None] if q["certified"] else [w, None] if sized else [w, q["c"]])
    if q["certified"]:
        e["work_certificate"] = {"available": W, "power": q["b"] - 1,
                                 "row": "shl.natural", "width": q["b"]}
    # the first check
    check = "PairCheck" if q["group"] == "paired" else "WorkCheck"
    e["phases"].append(check)
    if q["certified"] or w > W or (check == "PairCheck" and q["c"] > C):
        e["phase"] = check
        e["stop"] = "work" if q["certified"] or w > W else "construction"
        if sized:
            ev = width_evidence(q, C)
            e.update(ev, width_evidence=ev)
            e["requested"] = [None, None] if q["certified"] else [w, ev["exact_width"]]
            e["deficits"] = [None if q["certified"] else w - W, ev["exact_deficit"]]
        else:
            e["requested"] = [w, q["c"]]
            e["deficits"] = [max(0, w - W), max(0, q["c"] - C)]
        return e
    if q["wrong_kind"]:
        c, widths = 0, None
    else:
        c, widths = measured(op, x, y)
    e.update(construction=c, widths=widths, requested=[w, c])
    if sized:
        e["phases"].append("WorkHold")
        e["holds_reached"].append([w, 0])
        if not q["far"]:
            e["phases"].append("SizePass")
            e["size_ranges"] = size_ranges(op, x, y, c)
        if c > C:
            e["phases"] += ["ConstructionCheck", "Release"]
            e.update(phase="ConstructionCheck", stop="construction", deficits=[0, c - C],
                     holds_released=[[w, 0]])
            return e
    e["phases"].append("FullHold")
    e["holds_reached"].append([w, c])
    e["deficits"] = [0, 0]
    if after == "hold":
        e["phases"] += ["HostStop", "Release"]
        e.update(phase="HostStop", stop="host", holds_released=[[w, c]],
                 outstanding_at_stop=[w, c], scheduled_stage="after_full_hold")
        if op in ("add", "sub") and not q["wrong_kind"]:
            e["primitive_route"] = "natural-" + op
        return e
    e["phases"] += ["Stage", "Commit"]
    e.update(phase="Commit", committed=True, debit=[w, c], holds_consumed=[[w, c]],
             balances_after=[W - w, C - c], stage_ranges=stage_ranges(q, x, y, c),
             primitive_source="admitted-none" if q["wrong_kind"] else SOURCE_KIND[op],
             primitive_route=q["route"] if op in SEVEN else
             "wrong-kind" if q["wrong_kind"] else "natural-" + op)
    if not q["wrong_kind"]:
        e["value"] = result(op, x, y)
        if q["route"] in ("divmod.short", "divmod.funded"):
            e["formed_order"] = ["quotient", "remainder", "tuple"]
        elif q["route"] == "divmod.zero":
            e.update(formed_order=["tuple"], zero_slot=True)
        else:
            e["formed_order"] = ["case" if op == "compare" else "number"]
        e["formed"] = len(e["formed_order"])
    if after == "commit":
        e.update(stop="host", outstanding_at_stop=[0, 0], scheduled_stage="after_commit")
    return e


# -------------------------------------------------------------- 3. the checker
class Want:
    """A member whose exact value the event alone does not fix."""
    def __init__(self, text, test):
        self.text, self.test = text, test

    def __repr__(self):
        return "<" + self.text + ">"


def is_nat(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


ANYTHING = Want("present", lambda v: True)
NAT = Want("number", is_nat)
TEXT = Want("text", lambda v: isinstance(v, str))
LIST = Want("list", lambda v: isinstance(v, list))
FORMED = Want('["formed",k]', lambda v: isinstance(v, list) and len(v) == 2 and v[0] == "formed"
              and is_nat(v[1]) and v[1] >= 1)
NONE_REF = Want("the admitted none", lambda v: isinstance(v, str) or v == ["builtin", "none"])
EMPTY_REF = Want("the empty tuple",
                 lambda v: isinstance(v, str) or v == ["builtin", "empty-tuple"])
KIND = Want("tuple or case", lambda v: v in ("tuple", "case"))
ZERO_REF = ["canonical", "natural-zero"]


def differences(got, want, path=""):
    if isinstance(want, Want):
        return [] if want.test(got) else ["%s: got %r, want %r" % (path, got, want)]
    if isinstance(want, dict) and isinstance(got, dict):
        out = []
        for k in sorted(set(got) | set(want)):
            here = path + "." + k if path else k
            if k not in got:
                out.append("%s: missing, want %r" % (here, want[k]))
            elif k not in want:
                out.append("%s: not a member here, got %r" % (here, got[k]))
            else:
                out += differences(got[k], want[k], here)
        return out
    if isinstance(want, list) and isinstance(got, list):
        out = []
        if len(got) != len(want):
            out.append("%s: %d items, want %d" % (path, len(got), len(want)))
        for i, (g, t) in enumerate(zip(got, want)):
            out += differences(g, t, "%s[%d]" % (path, i))
        return out
    if type(got) is not type(want) or got != want:
        return ["%s: got %r, want %r" % (path, got, want)]
    return []


def natural_text(n):
    return format(n, "b")


def expected_line(e, x, y, ctx):
    """The whole private-event line. ctx has the members the event does not fix:
    definition, occurrence, visit, activation, committed_prefix_before, initial, cause,
    refs (two), base (first formed number or None), latest (debit of the last commit)."""
    op, q, (W, C) = e["op"], e["quote"], e["balances_before"]
    w, c = q["w"], e["construction"]
    refs, d, o = ctx["refs"], ctx["definition"], ctx["occurrence"]
    place = {"definition": d, "occurrence": o, "site": d + "." + o}
    at = dict(place, visit=ctx["visit"])
    before = ctx["committed_prefix_before"]
    prefix_after = before + 1 if e["committed"] else before
    total = [i - s for i, s in zip(ctx["initial"], e["balances_after"])]
    paid = dict(at, activation=ctx["activation"], commit_ordinal=before + 1)

    def ranges(rs):
        return [dict(r, reference=refs[r["position"] - 1]) for r in rs]

    def new(i):
        return ["formed", ctx["base"] + i] if ctx["base"] is not None else FORMED

    def quote_fragment():
        price = copy.deepcopy(e["price"])
        if "divisor_classification" in price:
            price["divisor_classification"]["reference"] = refs[1]
        headers = []
        for i, v in enumerate((x, y)):
            h = {"access": "operand-header", "phase": "Quote", "position": i + 1,
                 "reference": refs[i], "contribution": q["contributions"][i]}
            if is_number(v):
                h.update(kind="natural", width=bits(v))
            else:
                h["kind"] = KIND if v == "compound" else v
            headers.append(h)
        f = {"phase": "Quote", "requested": e["requested_quote"], "operand_headers": headers,
             e["price_member"]: price}
        if e["header_size"]:
            f["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
        return f

    def check_fragment(name):
        if name == "PairCheck":
            return {"phase": name, "work_affordable": w <= W,
                    "construction_affordable": q["c"] <= C}
        refused = e["phase"] == "WorkCheck"
        f = {"phase": name, "affordable": not refused}
        if refused and e["group"] == "sized":
            row = op if op in ("add", "sub") else e["route"]
            symbolic = dict(at, operands=refs, profile="a4-pair", price_row=row)
            f["size_pass"] = "unreached"
            f["width_evidence"] = dict(e["width_evidence"], symbolic_deficit=dict(
                symbolic, C=C, expression="max(0,%s-C)" % EXPRESSION[op]))
            if e["work_certificate"]:
                f["work_certificate"] = dict(e["work_certificate"], symbolic_deficit=dict(
                    symbolic, W=W, expression="a+b+R+T+gamma-W"))
        return f

    def publication():
        if q["wrong_kind"]:
            return {"construction": 0, "reference": NONE_REF}
        v = e["value"]
        if op == "compare":
            if q["a"] != q["b"]:
                witness = {"method": "width", "widths": [q["a"], q["b"]], "digit_ranges": []}
            else:
                witness = {"method": "digits", "first_difference": first_difference(x, y),
                           "digit_ranges": ranges(e["stage_ranges"])}
            return {"construction": 2, "reference": new(0), "slots": [ctx["empty"]],
                    "payload_source": {"kind": "admitted-empty-tuple", "reference": ctx["empty"]},
                    "order_witness": witness,
                    "header": {"kind": "case", "choice": "order", "count": 3, "alternative": v}}
        if op == "divmod":
            f = {"construction": c, "header": {"kind": "tuple", "arity": 2},
                 "reference": new(e["formed"] - 1)}
            if e["zero_slot"]:
                f["slots"] = [ZERO_REF, refs[0]]
                f["slot_origins"] = [
                    {"reference": ZERO_REF, "source": "descriptor-canonical-zero"},
                    {"reference": refs[0], "source": "obtained-dividend"}]
            else:
                f["slots"] = [new(0), new(1)]
                f["widths"] = e["widths"]
                f["digit_ranges"] = ranges(e["stage_ranges"])
                f["natural_stages"] = [
                    {"binary_digits": natural_text(n), "natural": n, "reference": new(i),
                     "role": role, "width": bits(n)}
                    for i, (role, n) in enumerate(zip(("quotient", "remainder"), v))]
            return f
        return {"binary_digits": natural_text(v), "natural": v, "width": bits(v),
                "reference": new(0), "digit_ranges": ranges(e["stage_ranges"])}

    def fragment(name):
        if name == "Quote":
            return quote_fragment()
        if name in ("PairCheck", "WorkCheck"):
            return check_fragment(name)
        f = {"phase": name}
        if name == "WorkHold":
            f.update(pair=[w, 0], unreserved=[W - w, C])
        elif name == "SizePass":
            f.update(construction=c, digit_ranges=ranges(e["size_ranges"]))
            if e["route"] == "divmod.funded":
                f["widths"] = e["widths"]
        elif name == "ConstructionCheck":
            f.update(affordable=False, deficit=c - C)
        elif name == "FullHold":
            f.update(pair=[w, c], unreserved=[W - w, C - c])
            if e["group"] == "sized":
                f["replaces"] = [w, 0]
        elif name == "HostStop":
            f.update(after="hold", cause=ctx["cause"], outstanding=[w, c])
        elif name == "Release":
            f["pair"] = e["holds_released"][0]
        elif name == "Stage":
            f.update(publication())
        elif name == "Commit":
            f.update(debit=[w, c], paid_event=paid, publication=publication())
        return f

    terminal = {}
    if e["committed"]:
        terminal["commit"] = paid
    if e["stop"] == "host":
        s = dict(at, after=e["after"], cause=ctx["cause"], committed_pair=total,
                 committed_prefix=prefix_after, outstanding_at_stop=e["outstanding_at_stop"],
                 phase="HostStop")
        if e["scheduled_stage"]:
            s["scheduled_stage"] = e["scheduled_stage"]
        terminal["stop"] = s
    elif e["stop"]:
        terminal["stop"] = dict(at, axis=e["stop"], limiting_scope="serial-root",
                                phase=e["phase"])
    line = {
        "activation": ctx["activation"], "attempted_debit": e["debit"] if e["committed"] else None,
        "balances_before": [W, C], "batch": TEXT, "committed_pair": total,
        "committed_prefix_after": prefix_after, "committed_prefix_before": before,
        "debit_attempted": e["committed"], "deficits": e["deficits"], "definition": d,
        "event": op, "event_debit": e["debit"], "fragments": [fragment(n) for n in e["phases"]],
        "held_account": [], "holds_consumed": e["holds_consumed"],
        "holds_reached": e["holds_reached"], "holds_released": e["holds_released"],
        "initial": ctx["initial"], "kind": "private-event",
        "latest_debit": e["debit"] if e["committed"] else ctx["latest"],
        "observer": Want("observer", lambda v: v in ("ordinary", "linked-exact")),
        "occurrence": o, "outstanding": [0, 0], "pending_arguments": LIST, "phase": e["phase"],
        "request_prefix": [], "requested": e["requested"], "settled": e["balances_after"],
        "site": place["site"], "source": ANYTHING, "start": TEXT, "start_context": ANYTHING,
        "terminal": terminal, "trail_prefix": [], "visit": ctx["visit"]}
    if e["after"] == "before-quote":
        line["pending_loops"] = []
    else:
        source = e["primitive_source"]
        if e["committed"]:
            source = {"kind": source, "reference": publication()["reference"]}
        line["primitive"] = {"result_source": source, "route": e["primitive_route"]}
        if not (op == "compare" and e["committed"] and not q["wrong_kind"]):
            line["primitive"]["position_check"] = "unreached"
    return line


def check_event(line, operands, W, C, after=None, bitwise="R+1", first_formed=None):
    """Differences between a parsed private-event line and this model ([]: none).
    first_formed: number of the first name this event forms, if the caller counts them;
    else it is taken from the line and only count and order are checked."""
    x, y = operands
    op = line.get("event")
    if op not in OPS:
        return ["event: %r is no binary operation" % (op,)]
    e = event(op, x, y, W, C, after, bitwise)
    out = []
    source = line.get("source")
    items = source.get("operands") if isinstance(source, dict) else None
    if not (isinstance(items, list) and len(items) == 2 and set(source) == {"operands"}
            and all(isinstance(i, dict) for i in items)):
        return ["source: want exactly two operands, got %r" % (source,)]
    refs = [i.get("reference") for i in items]
    for k, (item, v) in enumerate(zip(items, (x, y))):
        supplier = "origin" if "origin" in item else "paid_event"
        out += differences(item, {"position": k + 1, "reference": ANYTHING, "site": ANYTHING,
                                  supplier: ANYTHING}, "source.operands[%d]" % k)
        r = refs[k]
        fine = (isinstance(r, str) or FORMED.test(r) or
                (is_number(v) and r == ZERO_REF) or
                (not is_number(v) and r in (["builtin", "none"], ["builtin", "empty-tuple"])))
        if not fine or (r == ZERO_REF and v != 0) or (v == 0 and isinstance(r, str)):
            out.append("source.operands[%d].reference: %r cannot name %r" % (k, r, v))
    if refs[0] == refs[1] and x != y and "compound" not in (x, y):
        out.append("source.operands: one name for two values")
    numbers = {k: line.get(k) for k in ("visit", "activation", "committed_prefix_before")}
    initial = line.get("initial")
    if not all(is_nat(v) for v in numbers.values()) or not (
            isinstance(initial, list) and len(initial) == 2 and all(map(is_nat, initial))):
        return out + ["visit, activation, committed_prefix_before or initial: not numbers"]
    if not (isinstance(line.get("definition"), str) and isinstance(line.get("occurrence"), str)):
        return out + ["definition or occurrence: no text"]
    written = line.get("fragments")
    frags = {f["phase"]: f for f in (written if isinstance(written, list) else [])
             if isinstance(f, dict) and isinstance(f.get("phase"), str)}
    stage = frags.get("Stage", {})
    base = first_formed
    if base is None and FORMED.test(stage.get("reference")):
        base = stage["reference"][1] - e["formed"] + 1
        if e["formed"] and base < 1:
            out.append("fragments: %d names formed before %r" % (e["formed"] - 1, stage["reference"]))
    # the schedule names the visit and the cause
    cause = TEXT
    sc = line.get("start_context")
    schedule = sc.get("schedule") if isinstance(sc, dict) else None
    if after is not None:
        if schedule is not None:
            out += differences(schedule, {"after": after, "cause": TEXT, "selection": [
                line["definition"], line["occurrence"], line["visit"]]}, "start_context.schedule")
        if isinstance(schedule, dict) and isinstance(schedule.get("cause"), str):
            cause = schedule["cause"]
    before = numbers["committed_prefix_before"]
    empty = EMPTY_REF
    slots = stage.get("slots")
    if op == "compare" and isinstance(slots, list) and slots and EMPTY_REF.test(slots[0]):
        empty = slots[0]
    want = expected_line(e, x, y, dict(
        numbers, definition=line["definition"], occurrence=line["occurrence"], initial=initial,
        cause=cause, refs=refs, base=base, empty=empty,
        latest=[0, 0] if before == 0 else Want("pair", lambda v: isinstance(v, list)
                                               and len(v) == 2 and all(map(is_nat, v)))))
    if e["committed"] and e["quote"]["wrong_kind"]:
        # the one admitted none: the same name in Stage, publication and primitive
        name = stage.get("reference")
        def inner(v, *path):
            for k in path:
                v = v.get(k) if isinstance(v, dict) else None
            return v
        for where, v in (
                ("publication", inner(frags, "Commit", "publication", "reference")),
                ("primitive", inner(line, "primitive", "result_source", "reference"))):
            if v != name:
                out.append("%s: result %r, but Stage has %r" % (where, v, name))
    # lists that are there only if they have an item
    for k in ("pending_construction", "pending_primitives"):
        if after == "before-quote" and k == "pending_primitives":
            want[k] = LIST
        elif k in line:
            want[k] = Want("a list with an item", lambda v: isinstance(v, list) and len(v) > 0)
    return out + differences(line, want)


# ------------------------------------------------------------- 4. the self-test
def scheduled_steps(op, x, y):
    """Steps of both passes that are carried out, by walking the schedule; None: not countable
    from the texts (the inner steps of a multiplication)."""
    a, b = bits(x), bits(y)
    if op in ("add", "sub"):                       # columns, sizing and emission
        return 2 * (max(a, b) + 1)
    if op == "shl":
        return b + (a == 1) + (y + a if x else 1)
    if op == "shr":
        return (b if b <= bits(a) else 0) + (a - y if y < a else 1)
    if op in BITWISE:
        t, f = (min(a, b) if op == "and" else max(a, b)), {
            "and": lambda i, j: i & j, "or": lambda i, j: i | j, "xor": lambda i, j: i ^ j}[op]
        n = 0
        for i in range(t - 1, -1, -1):
            n += 1
            if f(x >> i & 1, y >> i & 1):
                break
        return n + i + 1
    if op == "divmod" and y and a >= b:
        B, K, n = b + 1, a - b + 1, 0
        for _ in range(2):
            s, quotient, n = x >> K, 0, n + B
            assert s < y
            for k in range(K - 1, -1, -1):
                s = 2 * s + (x >> k & 1)
                assert s < 2 ** B
                n += 2 * B + 1
                quotient *= 2
                if s >= y:
                    s, quotient, n = s - y, quotient + 1, n + B
            assert (quotient, s) == divmod(x, y)
            n += b
        return n + 3
    return None


def blank_context(e, x, y):
    cr = {"none": ["builtin", "none"], "empty": ["builtin", "empty-tuple"]}
    refs = [ZERO_REF if v == 0 else "n%d" % v if is_number(v) else "c-" + v for v in (x, y)]
    return dict(definition="main", occurrence="r", visit=1, activation=1, committed_prefix_before=3,
                initial=[e["balances_before"][0] + 3, e["balances_before"][1]], cause="cut",
                refs=refs, base=5, latest=[1, 0], empty=cr["empty"])


def synthetic_line(e, x, y):
    import json
    ctx = blank_context(e, x, y)
    line = expected_line(e, x, y, ctx)

    def fill(v):
        if isinstance(v, Want):
            return ["builtin", "none"] if v is NONE_REF else "tuple" if v is KIND else [] if v is LIST else "t"
        if isinstance(v, dict):
            return {k: fill(z) for k, z in v.items()}
        return [fill(z) for z in v] if isinstance(v, list) else v

    line = fill(line)
    line["observer"] = "ordinary"
    line["source"] = {"operands": [{"position": i + 1, "reference": ctx["refs"][i],
                                    "paid_event": {}, "site": {}} for i in (0, 1)]}
    line["start_context"] = {"schedule": "no-external-interruption" if e["after"] is None else
                             {"after": e["after"], "cause": "cut", "selection": ["main", "r", 1]}}
    if e["after"] == "before-quote":
        line["pending_primitives"] = []
    return json.loads(json.dumps(line))


def leaves(v, path=()):
    if isinstance(v, (dict, list)) and v:
        for k in (v if isinstance(v, dict) else range(len(v))):
            yield from leaves(v[k], path + (k,))
    else:
        yield path, v


def selftest():
    big_W, big_C = 10 ** 9, 10 ** 9
    outcomes = {}
    seen = {}
    N = 40
    for op in OPS:
        for x in range(N):
            for y in range(N):
                for variant in ("2(m+1)", "R+1") if op in BITWISE else ("R+1",):
                    q = quote(op, bits(x), bits(y), x == 0, y == 0, big_W, variant)
                    assert q["w"] == q["alpha"] + q["R"] + q["T"] + q["gamma"]
                    c, _ = measured(op, x, y)
                    v = result(op, x, y)
                    if op not in ("divmod", "compare"):
                        assert c == bits(v)
                    assert c <= q["R"], (op, x, y)
                    n = scheduled_steps(op, x, y)
                    if n is not None:
                        assert n <= q["gamma"], (op, x, y, n, q["gamma"])
                        if op in BITWISE and variant == "R+1":
                            assert n <= q["R"] + 1
                            seen.setdefault((op, "tight"), 0)
                            seen[(op, "tight")] += n == q["gamma"]
                if op == "divmod" and y and x >= y and bits(x) >= bits(y):
                    B, K = q["b"] + 1, q["K"]
                    ones = bin(x // y).count("1")
                    assert n == q["gamma"] - 2 * B * (K - ones) and q["gamma"] == 6*K*B + 2*K + 4*B + 1
                if q["group"] == "sized":
                    S = width_set(q)
                    assert contains(S, c), (op, x, y, S, c)
                    seen.setdefault((op, q["a"], q["b"]), (S, set()))[1].add(c)
                    assert S == width_set(q) and ends(S)[1] <= q["R"]
                    rs = size_ranges(op, x, y, c) + (stage_ranges(q, x, y, c) or [])
                    for r in rs:
                        lim = bits((x, y)[r["position"] - 1])
                        assert 0 <= r["first"] < lim and 0 <= r["last"] < lim
                e = event(op, x, y, q["w"], c)
                assert e["committed"] and e["balances_after"] == [0, 0]
                a_w = event(op, x, y, q["w"] - 1, c)
                a_c = event(op, x, y, q["w"], c - 1)
                assert a_w["stop"] == "work" and a_c["stop"] == "construction"
                assert a_w["balances_after"] == [q["w"] - 1, c] and a_c["debit"] == [0, 0]
                for z in (e, a_w, a_c):
                    outcomes[(op, z["phase"])] = outcomes.get((op, z["phase"]), 0) + 1
    # S is exactly the set of attained widths, except the enclosure of a division
    for key, val in seen.items():
        if len(key) == 3 and max(key[1:]) <= 5 and key[0] != "divmod":
            S, got = val
            if key[0] == "shl" and key[2] > 5:
                continue
            assert all(contains(S, k) for k in got)
            lo, hi = ends(S)
            assert got == {k for k in range(lo, hi + 1) if contains(S, k)}, (key, S, got)
    # figures printed in the texts
    for a, b, w in ((1, 1, 64), (100, 100, 1490), (100, 50, 16290), (100, 1, 1680), (1000, 999, 20104)):
        assert quote("divmod", a, b, False, False, 0)["w"] == w
    v7 = 1208925819614629174706179
    for x, y, w, c in ((7, 1, 96, 7), (7, 3, 100, 6), (7, 7, 100, 5), (v7, 8, 2756, 83)):
        assert event("divmod", x, y, w, c)["balances_after"] == [0, 0]
    for x, y, w in ((2, 5, 31), (0, 0, 23), (5, 5, 37), (15, 4, 41), (31, 2, 44), (2, 0, 27)):
        assert event("sub", x, y, w, 9)["debit"][0] == w
    s7 = event("sub", 5, 5, 36, 1)
    assert s7["classification"] == "undetermined" and s7["deficit_image"] == \
        {"kind": "interval", "lower": 0, "upper": 1} and s7["requested"] == [37, None]
    # certified stop
    assert event("shl", 1, 4, 1, 0)["quote"]["certified"] and not event("shl", 1, 4, 2, 0)["quote"]["certified"]
    k = event("shl", 1, 4, 1, 5)
    assert k["possible_widths"] == {"kind": "point-interval", "point": 1,
        "lower": {"minus": 0, "plus": 1, "power": 2}, "upper": {"minus": 1, "plus": 1, "power": 3}}
    assert k["deficit_image"] == {"kind": "interval", "lower": 0,
        "upper": {"minus": 6, "plus": 1, "power": 3}} and k["classification"] == "undetermined"
    assert k["requested"] == [None, None] and k["deficits"] == [None, None] and k["minimum"] == 0
    assert event("shl", 1, 4, 1, 8)["deficits"] == [None, 0]
    huge = event("shl", 3, 2 ** 5000, 10, 10)
    assert huge["classification"] == "short" and huge["minimum"] == {"minus": 10, "plus": 2, "power": 5000}
    for W in range(70):                            # certificate is sound; numeric image agrees
        for y in (0, 1, 3, 4, 8, 16, 32, 64, 128, 255):
            for x in (0, 1, 2, 5):
                full = quote("shl", bits(x), bits(y), x == 0, y == 0, 2 ** 40)
                q = quote("shl", bits(x), bits(y), x == 0, y == 0, W)
                if q["certified"]:
                    assert full["w"] > 2 ** (bits(y) - 1) > W
                for C in (0, 1, 2, 5, 9, 17, 300):
                    p1, p2 = width_evidence(q, C), width_evidence(full, C)
                    for m in ("classification", "exact_deficit", "exact_width"):
                        assert p1[m] == p2[m]
                    assert ends(p1["deficit_image"]) == ends(p2["deficit_image"])
                    assert value_of(p1["minimum"]) == p2["minimum"]
    # the bitwise change, by hand: 6 and 3: a=3 b=2 p=bits(14)=4, w=5+2+16+3; old gamma 8
    assert event("and", 6, 3, 99, 9)["debit"] == [26, 2]
    assert event("and", 6, 3, 99, 9, bitwise="2(m+1)")["debit"] == [31, 2]
    # checker: accepts its own line, notices every changed, dropped and added leaf
    planted = 0
    samples = [("mul", 5, 0), ("divmod", 7, 3), ("divmod", 7, 0), ("divmod", 1, 6), ("shl", 1, 2),
               ("shr", 9, 2), ("shr", 2, 9), ("and", 6, 3), ("or", 6, 3), ("xor", 6, 6), ("xor", 6, 3),
               ("add", 3, 2), ("sub", 9, 2), ("compare", 5, 7), ("compare", 5, 1), ("mul", "tuple", 3),
               ("add", 2, "case")]
    unfixed = {("batch",), ("start",), ("observer",), ("latest_debit", 0), ("latest_debit", 1),
               ("definition",), ("occurrence",), ("pending_arguments",)}
    for op, x, y in samples:
        w = event(op, x, y, big_W, big_C)["debit"]
        for W, C, after in ((w[0], w[1], None), (w[0] - 1, 0, None), (w[0], 0, None), (1, 1, None),
                            (w[0], w[1], "hold"), (w[0], w[1], "commit"), (0, 0, "before-quote")):
            e = event(op, x, y, W, C, after)
            line = synthetic_line(e, x, y)
            d = check_event(line, (x, y), W, C, after, first_formed=5)
            assert d == [], (op, x, y, W, C, after, d)
            assert check_event(line, (x, y), W, C, after) == []
            for path, old in leaves(line):
                if path in unfixed or path[0] in ("source", "start_context", "pending_primitives"):
                    continue
                if path == ("activation",) and not e["committed"]:
                    continue                       # stands only once in such a line
                bad = copy.deepcopy(line)
                at = bad
                for step in path[:-1]:
                    at = at[step]
                at[path[-1]] = (not old if isinstance(old, bool) else old + 1 if isinstance(old, int)
                                else 1 if not isinstance(old, str) else old + "?")
                planted += 1
                assert check_event(bad, (x, y), W, C, after, first_formed=5), (op, path, old)
                if isinstance(at, dict):
                    del at[path[-1]]
                    assert check_event(bad, (x, y), W, C, after, first_formed=5), (op, path)
                    planted += 1
    print("outcomes by phase:", ", ".join("%s %s %d" % (o, p, n) for (o, p), n in sorted(outcomes.items())))
    print("pairs where a bitwise schedule uses all of R+1:",
          {o: seen[(o, "tight")] for o in BITWISE}, "of", N * N)
    print("planted faults noticed by check_event: %d" % planted)
    print("selftest: ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        selftest()
    else:
        sys.exit("usage: python3 model.py selftest")

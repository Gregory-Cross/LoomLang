"""Write starts/OP/NAME.json and checks.json. Run: python3 -B make_cases.py [--check]

The operands and the kind of grant are chosen here by hand. The amounts come from pages.py, which knows only the pages. A start is an
M2-offer-1 document as in compiler/m2/editions/E3, with the PROPOSED profile a4-pair. --check compares with what is on disk and writes nothing.
"""
import hashlib
import json
from pathlib import Path
import sys

from pages import AND, DIVMOD, MUL, NONE, OPS, OR, SHL, SHR, XOR, event, natural, run, shown

HERE = Path(__file__).resolve().parent
EMPTY, CASE = ("tuple",), ("case", "a", 1, 7)
P = lambda k: 2 ** k
# operands, then the grants: F funds exactly, W, C and WC take one from the named allowance. Z gives no construction at all.
PAIRS = {
    MUL: [((0, 0), "F"), ((0, 5), "F W Z"), ((5, 0), "F"), ((1, 5), "F W C"), ((1, 1), "F W"), ((2, 3), "F W C WC"), ((3, 3), "F"), ((6, 13), "F C"),
          ((5, 5), "F W"), ((P(32) - 1, P(32) - 1), "F W C"), ((P(31), P(33)), "F"), ((P(64), P(64) - 1), "F WC"), ((P(95) + 1, 3), "F"), ((P(100) - 1, P(70) - 1), "F C")],
    DIVMOD: [((7, 0), "F W C WC"), ((0, 0), "F"), ((P(70), 0), "F"), ((7, 8), "F W C WC"), ((0, 1), "F"), ((0, 9), "F"), ((7, 1), "F W C"), ((7, 3), "F W C Z"), ((7, 7), "F"),
             ((8, 7), "F W"), ((P(32), P(32) - 1), "F"), ((P(64) - 1, P(32)), "F W"), ((P(96) - 1, P(64) - 1), "F C"), ((P(127), P(95) + 1), "F"), ((P(80) + 3, 8), "F")],
    SHL: [((0, 0), "F W"), ((1, 0), "F"), ((0, 1), "F"), ((1, 1), "F C"), ((5, 0), "F W C"), ((5, 1), "F"), ((5, 3), "F W C WC"), ((0, 9), "F W Z"), ((1, 31), "F"), ((1, 32), "F C"),
          ((1, 63), "F W"), ((P(32) - 1, 33), "F"), ((P(40) + 5, 64), "F"), ((0, P(64)), "K"), ((1, P(64)), "K"), ((6, P(200)), "K")],
    SHR: [((0, 0), "F W"), ((0, 1), "F"), ((1, 1), "F"), ((5, 0), "F C"), ((5, 1), "F W C WC"), ((5, 3), "F Z"), ((5, 4), "F W C"), ((40, 3), "F W"), ((P(32), 32), "F"),
          ((P(64) - 1, 31), "F C"), ((P(64) - 1, 32), "F"), ((P(90) + P(33), 33), "F W"), ((P(90), 90), "F"), ((P(90), 91), "F"), ((9, P(64)), "F W")],
    AND: [((0, 0), "F"), ((6, 3), "F W C WC"), ((3, 6), "F"), ((7, 7), "F W"), ((4, 3), "F W Z"), ((8, P(70)), "F"), ((P(32) - 1, P(32)), "F"), ((P(64) - 1, P(63)), "F C"), ((P(65) + 1, P(64) + 1), "F W"),
          ((int("5" * 24, 16), int("a" * 24, 16)), "F W"), ((P(96) - 1, 1), "F C")],
    OR: [((0, 0), "F"), ((6, 3), "F W C WC Z"), ((3, 6), "F"), ((0, 7), "F"), ((7, 0), "F"), ((7, 7), "F W"), ((8, P(70)), "F W"), ((P(32) - 1, P(32)), "F C"),
         ((int("5" * 24, 16), int("a" * 24, 16)), "F W C"), ((P(96) - 1, 1), "F"), ((P(31), P(31) - 1), "F")],
    XOR: [((0, 0), "F W"), ((1, 1), "F"), ((6, 3), "F W C WC"), ((3, 6), "F"), ((7, 7), "F W C"), ((8, 9), "F W"), ((P(32), P(32) + 1), "F"), ((P(70), P(70)), "F"), ((8, P(70)), "F W"),
          ((P(64) - 1, P(63)), "F C"), ((P(96) - 1, 1), "F")]}
WRONG = [("tuple-5", EMPTY, 5, "F W"), ("5-none", 5, NONE, "F W"), ("case-tuple", CASE, EMPTY, "F")]


def text(v): return str(v) if natural(v) and v < 1000 else "%dbit" % v.bit_length() if natural(v) else v[0]
def raw(document): return (json.dumps(document, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def pool_of(values):
    """Labels for the values, in order; equal content has one label. The empty tuple and none are always there, as in E3's price starts."""
    pool, names = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}, {EMPTY: "e", NONE: "none"}

    def add(v):
        if v not in names:
            if natural(v):
                names[v] = "v%d" % v if v < 1000 else "w%d" % sum(k.startswith("w") for k in pool)
                pool[names[v]] = v if v < P(53) else ["natural", v.bit_length(), "".join(str(v >> i & 1) for i in range(v.bit_length()))]
            else:
                below = add(v[3])
                names[v] = "x"
                pool["x"] = ["case", v[1], 2, v[2], below]
        return names[v]
    for v in values:
        add(v)
    return pool, names


def start(name, root, sites, pool, offered, W, C, more={}, schedule="no-external-interruption", select=None):
    return dict(batch="E4", start=name, context=dict(admission="A0", admission_map="M" + name, build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"),
                export="b", program="P" + name, schedule=schedule, scope="serial-root"), pool=pool, builtin_pool=["e", "none"], admissions=dict(h0=offered), offered=["h0"],
                grant=dict(W=W, C=C), declarations=[["a", 2]], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites=sites), **more)),
                selection=select or ["d", root, 1])


def simple(op, name, x, y, W, C, **more):
    """op(literal x, literal y), behind three paid events. The same value twice is the same written site twice, so that both slots alias."""
    pool, names = pool_of([5, x, y])
    sites = dict(n0=["prim", op, ["n1", "n1" if x == y else "n2"]], n1=["literal", names[x]])
    if x != y:
        sites["n2"] = ["literal", names[y]]
    return start(name, "n0", sites, pool, "v5", W + 3, C, **more)


def singles(op):
    for (x, y), kinds in PAIRS[op]:
        stem = "%s-%s-%s" % (op, text(x), text(y))
        for kind in kinds.split():
            if kind == "K":                            # SHIFT.md: a certified excess
                yield simple(op, stem + "-K", x, y, 1000000, 5)
                continue
            w, c = event(op, x, y, 10 ** 60, 10 ** 60)["request"]
            yield simple(op, stem + "-" + kind, x, y, w - ("W" in kind), 0 if kind == "Z" else c - ("C" in kind))
    for word, x, y, kinds in WRONG:
        w = event(op, x, y, 10 ** 9, 0)["request"][0]
        for kind in kinds.split():
            yield simple(op, "%s-%s-%s" % (op, word, kind), x, y, w - (kind == "W"), 0)
    x, y = {MUL: (6, 13), DIVMOD: (7, 3), SHL: (5, 3), SHR: (40, 3)}.get(op, (6, 3))
    w, c = event(op, x, y, 10 ** 9, 10 ** 9)["request"]
    for after in ("before-quote", "hold", "commit"):
        yield simple(op, "%s-stop-%s" % (op, after), x, y, w, c, schedule=dict(selection=["d", "n0", 1], after=after, cause="memory guard"))


def programs():
    """Whole programs: what the set applications write, and the places where the rows meet the rest of the edition."""
    L, IN = lambda k: ["literal", k], ["local", "d.p"]
    pool = lambda *vs: pool_of(vs)[0]
    big = dict(W=100000, C=100000)
    # Bit v of the set p: and(shr(p, v), 1).
    member = lambda v: dict(n0=["prim", AND, ["n1", "n2"]], n1=["prim", SHR, ["s", "v"]], n2=L("v1"), s=IN, v=L("v%d" % v))
    yield start("member-yes", "n0", member(5), pool(1, 5, 44), "v44", **big)
    yield start("member-no", "n0", member(4), pool(1, 4, 44), "v44", **big)
    # The set without its least member, p AND (p - 1), and that member as a set, p XOR (p AND (p - 1)).
    rest = dict(n1=["prim", AND, ["s", "m"]], m=["prim", "sub", ["s2", "o"]], s=IN, s2=IN, o=L("v1"))
    yield start("drop-least", "n1", rest, pool(1, 44), "v44", **big)
    yield start("least", "n0", dict(rest, n0=["prim", XOR, ["t", "n1"]], t=IN), pool(1, 44), "v44", **big)
    yield start("insert", "n0", dict(n0=["prim", OR, ["s", "n1"]], n1=["prim", SHL, ["o", "v"]], s=IN, o=L("v1"), v=L("v4")), pool(1, 4, 44), "v44", **big)
    # A disjointness test: is p AND 19 zero? The comparison's answer is order.1.
    yield start("disjoint", "n0", dict(n0=["prim", "compare", ["n1", "z"]], n1=["prim", AND, ["s", "t"]], s=IN, t=L("v19"), z=L("v0")), pool(0, 19, 44), "v44", **big)
    # The parts of a division. The tuple is taken apart by get.
    for part, k in (("quotient", 0), ("remainder", 1)):
        yield start("divmod-" + part, "l", dict(l=["let", "n0", "g"], g=["get", "r", "k"], r=["local", "d.l"], k=L("v%d" % k), n0=["prim", DIVMOD, ["x", "y"]], x=IN, y=L("v7")),
                    pool(k, 7, 44), "v44", select=["d", "n0", 1], **big)
    yield start("divmod-short-in-a-program", "l", dict(l=["let", "n0", "g"], g=["tuple", ["r", "r2"]], r=["local", "d.l"], r2=["local", "d.l"], n0=["prim", DIVMOD, ["x", "y"]], x=IN, y=L("v8")),
                pool(7, 8), "v7", W=72, C=10, select=["d", "n0", 1])  # as G28 of batch 8, one unit short at the second read
    # A divisor zero that the run computed. With and without a zero in the catalogue (OPEN-POINTS.md, point 2).
    computed = dict(n0=["prim", DIVMOD, ["x", "n1"]], n1=["prim", "sub", ["y", "z"]], x=IN, y=L("v5"), z=L("v5"))
    yield start("computed-zero-divisor", "n0", computed, pool(5, 7), "v7", **big)
    yield start("computed-zero-divisor-seeded", "n0", computed, pool(0, 5, 7), "v7", **big)
    yield start("computed-one-divisor", "n0", dict(computed, z=L("v4")), pool(4, 5, 7), "v7", **big)
    # Horner: ((p * 10) + 3) mod 7. Then a call and a repeated site.
    yield start("horner", "n0", dict(n0=["prim", DIVMOD, ["n1", "q"]], n1=["prim", "add", ["n2", "t"]], n2=["prim", MUL, ["x", "b"]], x=IN, b=L("v10"), t=L("v3"), q=L("v7")),
                pool(3, 7, 10, 44), "v44", **big)
    square = dict(f=dict(parameters=["x"], root="s", sites=dict(s=["prim", MUL, ["a", "a"]], a=["local", "f.x"])))
    yield start("fourth-power", "n0", dict(n0=["call", "f", ["n1"]], n1=["call", "f", ["n2"]], n2=IN), pool(13), "v13", more=square, select=["f", "s", 2], **big)
    # The work refusal of an outer operation keeps what the inner one paid.
    yield start("inner-paid-outer-refused", "n0", member(5), pool(1, 5, 44), "v44", W=62, C=9)
    yield start("divmod-of-a-case", "n0", dict(n0=["prim", DIVMOD, ["n1", "o"]], n1=["prim", "compare", ["x", "o2"]], x=IN, o=L("v1"), o2=L("v1")), pool(1, 44), "v44", **big)
    # The answer of mul is a natural: a wrong kind only appears above a none.
    yield start("none-goes-up", "n0", dict(n0=["prim", MUL, ["n1", "o"]], n1=["prim", SHL, ["x", "t"]], x=IN, t=L("e"), o=L("v1")), pool(1, 44), "v44", **big)


def plain(v): return json.loads(json.dumps(v))


def expectation(name, document):
    got = run(document)
    last = got["last"]
    keep = {k: last[k] for k in ("site", "row", "price", "request", "certificate", "S", "D", "minimum", "status", "deficits", "phase", "debit", "reads") if last.get(k) is not None}
    return plain(dict(outcome=got["outcome"], count=got["count"], paid=got["paid"], linked=got["linked"], result=shown(got["result"]), last=keep))


def everything():
    files, checks = {}, {}
    for folder, made in [(op, singles(op)) for op in OPS] + [("programs", programs())]:
        for document in made:
            name = document["start"]
            assert name not in checks, name
            data = raw(document)
            files["starts/%s/%s.json" % (folder, name)] = data
            checks[name] = dict(file="starts/%s/%s.json" % (folder, name), sha256=hashlib.sha256(data).hexdigest(), **expectation(name, document))
    files["checks.json"] = (json.dumps(dict(status="PROPOSED. Desk expectations from the pages, no run of a compiled program", examples=checks), sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode()
    return files, checks


if __name__ == "__main__":
    files, checks = everything()
    for name, data in files.items():
        path = HERE / name
        if "--check" in sys.argv:
            assert path.read_bytes() == data, name
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    count = {}
    for row in checks.values():
        folder = row["file"].split("/")[1]
        count.setdefault(folder, {}).setdefault(row["outcome"], 0)
        count[folder][row["outcome"]] += 1
    for folder, by in count.items():
        print("%-9s %3d" % (folder, sum(by.values())), dict(sorted(by.items())))
    print("%-9s %3d" % ("all", len(checks)), "agree with the files" if "--check" in sys.argv else "written")

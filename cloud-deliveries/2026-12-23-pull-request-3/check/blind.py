"""Documents for the faults that the pull request's own tests don't see (plant.py, blind-*, seen-* and also-*). Due answers worked out by hand.

  python3 -I -B blind.py [PROGRAM...]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, thirty as x

x.tests.clear()
two = lambda op, *more: {"o": ["prim", op, ["l", "r"]], "l": x.P, "r": x.L("y")}
n = 1 << 4999                                                 # 5000 digits; p = bits(2(5000+5000+2)) = 15
x.t("order of long numbers", two("compare"), n + 2, x.ok("order.2(\u27e8\u27e9)", 3 + 10000 + 3 + 60 + 1 + 10000, 2), 99999, pool={"y": n + 1})
x.t("borrow of long numbers", two("sub", 1), n, x.ok(n - 1, 3 + 5001 + 5000 + 56 + 10002, 4999), 99999, 9999, pool={"y": 1})      # p = bits(10006) = 14
chain = {"c0": ["tuple", []], "c1": ["case", "a", 2, 0, "c0"], **{"c%d" % i: ["case", "a", 2, 1, "c%d" % (i - 1)] for i in range(2, 9)}, "one": 1, "two": 2}
pat = ["var", "v"]
for _ in range(8):
    pat = ["con", "a", 1, [pat]]
x.t("a pattern of eight constructors", {"d": x.CALL, "f": x.R([([pat], "m"), ([["var", "v"]], "n")], {"m": x.L("one"), "n": x.L("two")})}, ["tuple", []], x.ok(2, 4), pool={k: v for k, v in chain.items() if k != "c0"} | {}, decl=[["a", 2]], admissions={"h": "c8"})
x.tests[-1][1]["pool"]["c1"][4] = "x"
x.t("field 64", {"o": ["get", "l", "r"], "l": x.P, "r": x.L("i64")}, ["tuple", ["i%d" % i for i in range(66)]], x.ok(64, 3 + 9), pool={"i%d" % i: i for i in range(66)})
heads = [([["con", "a", 0, [["con", "a", 0, []]]]], "n%d" % i) for i in range(10)] + [([["var", "v"]], "k")]
x.t("the variable of rule ten", {"d": x.CALL, "f": x.R(heads, {**{"n%d" % i: x.L("x") for i in range(10)}, "k": ["local", "f.r10.v"]})}, 7, x.ok(7, 4), decl=[["a", 2]])


def by_file(program=None):
    """The same document as a FILE argument, without a line feed at its end, and from standard input."""
    with tempfile.TemporaryDirectory() as f:
        t = x.text(x.tests[3][1])
        open(f + "/s.json", "wb").write(t)
        return c.read_rust(*c.call([program or c.RUST, f + "/s.json"], b"")) == c.rust(t, program=program)


if __name__ == "__main__":
    for p in sys.argv[1:] or [c.RUST]:
        print(p.split("/")[-1], "misses:", [t[0] for t, _ in x.broken(p)] + ([] if by_file(p) else ["a FILE argument"]))
    if not sys.argv[1:]:
        print("the reference misses:", [t[0] for t, _ in x.broken(None, c.reference)], "of", len(x.tests))

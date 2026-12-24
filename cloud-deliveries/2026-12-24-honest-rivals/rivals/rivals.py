"""Plain programs for the twelve jobs of dot 0599, written from its list of jobs (JOBS.md) alone, before its programs were opened.
R3[job] / R4[job] = list of (name, program, form of the input). Forms: num, tup (as in JOBS.md); chain, tree, bitmap (other shapes).
Two free things are used throughout: rules and case_of cost nothing; get(⟨yes⟩, x) asks 'x = 0?' for 2 + bits(x) instead of a comparison."""
from loomkit import Case, program
C = {"bits": 3, "list": 2, "small": 3, "dig": 11, "tree": 3, "bit": 2}
call = lambda *a: ("call", *a); lit = lambda v: ("lit", v); get = lambda t, i: ("get", t, i)
END = Case("bits", 0, ()); Z = lambda x: ("bits", 1, x); O = lambda x: ("bits", 2, x); E = ("bits", 0)
mz = lambda x: ("mk", "bits", 1, x); mo = lambda x: ("mk", "bits", 2, x)
NONE = ("option", 0)
def chain(bits):
    c = END
    for b in reversed(bits): c = Case("bits", 1 + b, c)
    return c
def bitsof(x, k=None): return [(x >> i) & 1 for i in range(k or max(1, x.bit_length()))]
def linked(xs):
    c = ()
    for x in reversed(xs): c = (x, c)
    return c
def tree(bits):          # leaf tree.0 / tree.1 for a bit, tree.2(⟨left, right⟩); depth is that of the position's digits
    if len(bits) == 1: return Case("tree", bits[0], ())
    h = len(bits) // 2; return Case("tree", 2, (tree(bits[:h]), tree(bits[h:])))
def iszero(x, yes, no): return ("of", get(lit((Case("option", 1, ()),)), x), "option", {1: yes}, no)
def isone(x, yes, no): return ("of", get(lit((0, Case("option", 1, ()))), x), "option", {1: yes}, no)   # x >= 1
def cmp(a, b, lt, eq, gt): return ("of", ("compare", a, b), "order", {0: lt, 1: eq, 2: gt})
def less(a, b, lt, ge): return ("of", ("compare", a, b), "order", {0: lt}, ge)
S01 = lit((Case("small", 1, ()), Case("small", 2, ())))     # get(S01, r): small.1 for 0, small.2 for 1, none above
P = lambda d: program(d, C)
P0, P1, P2 = get("p", 0), get("p", 1), get("p", 2)

# ---- making another form of the input (edition 3), used by the composed programs
CONV = {  # number -> chain of digits, lowest first; the digits come out highest first
 "tobits": (["x"], call("pw", "x", 1, lit(()))),
 "pw": (["x", "p", "L"], less("x", "p", call("down", get("L", 0), get("L", 1), "x", lit(END)), call("pw", "x", ("add", "p", "p"), ("tup", "p", "L")))),
 "down": [([NONE, "r", "x", "acc"], "acc"),
          (["p", "r", "x", "acc"], less("x", "p", call("down", get("r", 0), get("r", 1), "x", mz("acc")), call("down", get("r", 0), get("r", 1), ("sub", "x", "p"), mo("acc"))))]}
CONVHI = {  # number -> chain, highest first
 "tohi": (["x"], call("rev", call("tobits", "x"), lit(END))),
 "rev": [([E, "a"], "a"), ([Z("x"), "a"], call("rev", "x", mz("a"))), ([O("x"), "a"], call("rev", "x", mo("a")))], **CONV}
TONUM = {  # chain, highest first -> number
 "tonum": [([E, "s"], "s"), ([Z("x"), "s"], call("tonum", "x", ("add", "s", "s"))), ([O("x"), "s"], call("tonum", "x", ("add", ("add", "s", "s"), 1)))]}
TUPCH = {  # tuple of 0/1 -> chain; the last entry becomes the first digit
 "tupch": (["t"], call("tc", "t", 0, get("t", 0), lit(END))),
 "tc": [(["t", "i", NONE, "a"], "a"), (["t", "i", "x", "a"], ("let", "j", ("add", "i", 1), call("tc", "t", "j", get("t", "j"), iszero("x", mz("a"), mo("a")))))]}
TUPLI = {  # tuple -> linked pairs, turned round
 "tupli": (["t"], call("tl", "t", 0, get("t", 0), lit(()))),
 "tl": [(["t", "i", NONE, "a"], "a"), (["t", "i", "x", "a"], ("let", "j", ("add", "i", 1), call("tl", "t", "j", get("t", "j"), ("tup", "x", "a"))))]}
CONVERTERS = {"number to chain": P({"main": (["p"], call("tobits", "p")), **CONV}), "tuple to chain": P({"main": (["p"], call("tupch", "p")), **TUPCH}),
              "tuple to linked": P({"main": (["p"], call("tupli", "p")), **TUPLI}), "chain to number": P({"main": (["p"], call("tonum", "p", 0)), **TONUM})}
R3, R4 = {}, {}
def both(job, *rows): R3.setdefault(job, []).extend(rows); R4.setdefault(job, []).extend(rows)

# 1 gcd(a, b), a, b >= 1
R3["gcd"] = [("double and subtract", P({
 "main": (["p"], ("let", "a", P0, ("let", "b", P1, call("g", "a", "b")))),
 "g": (["a", "b"], cmp("a", "b", call("big", "b", "a"), "a", call("big", "a", "b"))),
 "big": (["a", "b"], isone("b", 1, call("up", "a", "b", "b"))),                                          # a > b
 "up": (["a", "b", "d"], ("let", "e", ("add", "d", "d"), cmp("a", "e", call("g", ("sub", "a", "d"), "b"), "b", call("up", "a", "b", "e"))))}), "num")]
R4["gcd"] = [("Euclid", P({
 "main": (["p"], ("let", "b", P1, call("h", lit(Case("option", 0, ())), P0, "b"))),
 "h": [([("small", 1), "a", "b"], "a"), ([("small", 2), "a", "b"], 1),                                   # b = 0, b = 1
       (["n", "a", "b"], ("let", "r", get(("divmod", "a", "b"), 1), call("h", get(S01, "r"), "b", "r")))]}), "num")]

# 2 b^e mod m, b < m, m >= 2
TIMESB = {"times": [([E, "x", "m", "s"], "s"),                                                            # digits of b, highest first
                    ([Z("d"), "x", "m", "s"], call("times", "d", "x", "m", call("red", ("add", "s", "s"), "m"))),
                    ([O("d"), "x", "m", "s"], call("times", "d", "x", "m", call("red", ("add", ("add", "s", "s"), "x"), "m")))],
          "red": (["x", "m"], less("x", "m", "x", call("red", ("sub", "x", "m"), "m")))}
R3["powmod"] = [("e times b", P({
 "main": (["p"], call("loop", P1, call("tohi", P0), P2, 1)),
 "loop": (["e", "B", "m", "s"], iszero("e", "s", call("loop", ("sub", "e", 1), "B", "m", call("top", "B", "s", "m")))),
 "top": [([O("d"), "x", "m"], call("times", "d", "x", "m", "x")), ([Z("d"), "x", "m"], 0), ([E, "x", "m"], 0)], **TIMESB, **CONVHI}), "num"),
 # squares; every number is a chain. lowest digit first, but e and the multiplier highest first
 ("squares on chains", P({
 "main": (["p"], call("pow", get("p", 1), get("p", 0), get("p", 2), lit(chain([1])))),
 "pow": [([E, "b", "m", "s"], call("tonum", call("rev", "s", lit(END)), 0)),
         ([Z("e"), "b", "m", "s"], call("pow", "e", "b", "m", call("sq", "s", "m"))),
         ([O("e"), "b", "m", "s"], call("pow", "e", "b", "m", call("mul", call("rev", "b", lit(END)), call("sq", "s", "m"), "m", lit(END))))],
 "sq": (["s", "m"], call("mul", call("rev", "s", lit(END)), "s", "m", lit(END))),
 "mul": [([E, "y", "m", "a"], "a"), ([Z("x"), "y", "m", "a"], call("mul", "x", "y", "m", call("red", call("dbl", "a"), "m"))),
         ([O("x"), "y", "m", "a"], call("mul", "x", "y", "m", call("red", call("add0", mz("a"), "y"), "m")))],
 "dbl": [([E], lit(END)), (["a"], mz("a"))],
 "add0": [([E, "b"], "b"), (["a", E], "a"), ([Z("a"), Z("b")], mz(call("add0", "a", "b"))), ([Z("a"), O("b")], mo(call("add0", "a", "b"))),
          ([O("a"), Z("b")], mo(call("add0", "a", "b"))), ([O("a"), O("b")], mz(call("add1", "a", "b")))],
 "add1": [([E, E], lit(chain([1]))), ([E, Z("b")], mo("b")), ([E, O("b")], mz(call("add1", lit(END), "b"))), ([Z("a"), E], mo("a")), ([O("a"), E], mz(call("add1", "a", lit(END)))),
          ([Z("a"), Z("b")], mo(call("add0", "a", "b"))), ([Z("a"), O("b")], mz(call("add1", "a", "b"))),
          ([O("a"), Z("b")], mz(call("add1", "a", "b"))), ([O("a"), O("b")], mo(call("add1", "a", "b")))],
 "red": (["x", "m"], call("pick", call("ge", "x", "m", lit(Case("truth", 1, ()))), "x", "m")),
 "pick": [([("truth", 1), "x", "m"], call("red", call("s0", "x", "m"), "m")), (["t", "x", "m"], "x")],
 "ge": [([E, E, "t"], "t"), ([E, Z("b"), "t"], call("ge", lit(END), "b", "t")), ([E, O("b"), "t"], lit(Case("truth", 0, ()))),   # leading zeros may stand in x
        ([Z("a"), E, "t"], call("ge", "a", lit(END), "t")), ([O("a"), E, "t"], lit(Case("truth", 1, ()))),
        ([Z("a"), Z("b"), "t"], call("ge", "a", "b", "t")), ([O("a"), O("b"), "t"], call("ge", "a", "b", "t")),
        ([Z("a"), O("b"), "t"], call("ge", "a", "b", lit(Case("truth", 0, ())))), ([O("a"), Z("b"), "t"], call("ge", "a", "b", lit(Case("truth", 1, ()))))],
 "s0": [(["a", E], "a"), ([Z("a"), Z("b")], call("z", call("s0", "a", "b"))), ([O("a"), O("b")], call("z", call("s0", "a", "b"))),
        ([O("a"), Z("b")], mo(call("s0", "a", "b"))), ([Z("a"), O("b")], mo(call("s1", "a", "b")))],
 "s1": [([O("a"), E], call("z", "a")), ([Z("a"), E], mo(call("s1", "a", lit(END)))), ([O("a"), Z("b")], call("z", call("s0", "a", "b"))), ([Z("a"), O("b")], call("z", call("s1", "a", "b"))),
        ([Z("a"), Z("b")], mo(call("s1", "a", "b"))), ([O("a"), O("b")], mo(call("s1", "a", "b")))],
 "z": [([E], lit(END)), (["a"], mz("a"))],
 **TONUM, "rev": CONVHI["rev"]}), "chain")]
R4["powmod"] = [("square and multiply", P({
 "main": (["p"], ("let", "e", P1, call("h", get(S01, "e"), "e", P0, P2))),
 "h": [([("small", 1), "e", "b", "m"], 1), ([("small", 2), "e", "b", "m"], "b"),
       (["n", "e", "b", "m"], ("let", "q", ("shr", "e", 1), ("let", "x", call("h", get(S01, "q"), "q", "b", "m"), call("fin", get(S01, ("and", "e", 1)), ("mul", "x", "x"), "b", "m"))))],
 "fin": [([("small", 1), "y", "b", "m"], get(("divmod", "y", "m"), 1)), (["n", "y", "b", "m"], get(("divmod", ("mul", "y", "b"), "m"), 1))]}), "num")]

# 3 the root of N, rounded down
R3["isqrt"] = [("take away 1, 3, 5", P({
 "main": (["p"], call("go", ("add", "p", 1), 1, 0)),                                                      # y = N + 1 - r^2, d = 2r + 1
 "go": (["y", "d", "r"], ("let", "z", ("sub", "y", "d"), iszero("z", "r", call("go", "z", ("add", "d", 2), ("add", "r", 1)))))}), "num"),
 ("digits of base 4", P({                                                                                 # powers of 4 up, digits down, rem and root by doubling
 "main": (["p"], call("pw", "p", 1, lit(()))),
 "pw": (["x", "p", "L"], less("x", "p", call("down", get("L", 0), get("L", 1), "x", 0, 0), ("let", "d", ("add", "p", "p"), call("pw", "x", ("add", "d", "d"), ("tup", ("tup", "p", "d"), "L"))))),
 "down": [([NONE, "l", "x", "rem", "t"], call("half", "t")),                                              # t: the root twice, as ⟨root, 2 root⟩ is carried below
          (["c", "l", "x", "rem", "t"], less("x", get("c", 1), call("d2", "c", "l", "x", 0, "rem", "t"), call("d2", "c", "l", ("sub", "x", get("c", 1)), 2, "rem", "t")))],
 "d2": (["c", "l", "x", "d", "rem", "t"], less("x", get("c", 0), call("root", "l", "x", call("four", "rem", "d"), "t"), call("root", "l", ("sub", "x", get("c", 0)), call("four", "rem", ("add", "d", 1)), "t"))),
 "four": (["r", "d"], ("let", "s", ("add", "r", "r"), ("add", ("add", "s", "s"), "d"))),
 "root": (["l", "x", "rem", "t"], ("let", "u", ("add", "t", "t"), ("let", "v", ("add", ("add", "u", "u"), 1),                 # t = root so far
          less("rem", "v", call("down", get("l", 0), get("l", 1), "x", "rem", "u"), call("down", get("l", 0), get("l", 1), "x", ("sub", "rem", "v"), ("add", "u", 1)))))),
 "half": (["t"], "t")}), "num")]
ROOT16 = lit(tuple(__import__("math").isqrt(i) for i in range(16)))
R4["isqrt"] = [("two digits at a time", P({
 "main": (["p"], call("r", "p", get(ROOT16, "p"))),
 "r": [(["N", NONE], ("let", "M", ("shr", "N", 2), ("let", "s", call("r", "M", get(ROOT16, "M")), ("let", "t", ("add", ("add", "s", "s"), 1), less("N", ("mul", "t", "t"), ("sub", "t", 1), "t"))))),
       (["N", "v"], "v")]}), "num"),
 ("one step of Newton for four digits", P({
 "main": (["p"], ("let", "s", call("r", "p", get(ROOT16, "p")), less("p", ("mul", "s", "s"), ("sub", "s", 1), "s"))),
 "r": [(["N", NONE], ("let", "M", ("shr", "N", 4), ("let", "y", ("shl", ("add", call("r", "M", get(ROOT16, "M")), 1), 2), ("shr", ("add", "y", get(("divmod", "N", "y"), 0)), 1)))),
       (["N", "v"], "v")]}), "num")]

# 4 decimal digits, lowest first, as linked pairs ending in ⟨⟩
dg = lambda i: Case("dig", i, ())
R3["digits10"] = [("tens by doubling", P({
 "main": (["p"], call("pw", "p", 1, lit(()))),
 "pw": (["x", "p", "L"], less("x", "p", call("dn", "L", "x", lit(())), ("let", "b", ("add", "p", "p"), ("let", "c", ("add", "b", "b"), ("let", "d", ("add", "c", "c"),
        call("pw", "x", ("add", "d", "b"), ("tup", "p", "b", "c", "d", "L"))))))),
 "dn": (["L", "x", "a"], call("k8", get("L", 3), "L", "x", "a")),
 "k8": [([NONE, "L", "x", "a"], "a"), (["q", "L", "x", "a"], less("x", "q", call("k4", "L", "x", "a"), call("k1", "L", ("sub", "x", "q"), lit(8), "a")))],
 "k4": (["L", "x", "a"], ("let", "q", get("L", 2), less("x", "q", call("k2", "L", "x", 0, "a"), call("k2", "L", ("sub", "x", "q"), 4, "a")))),
 "k2": (["L", "x", "s", "a"], ("let", "q", get("L", 1), less("x", "q", call("k1", "L", "x", "s", "a"), call("k1", "L", ("sub", "x", "q"), get(lit((2, 0, 0, 0, 6)), "s"), "a")))),
 "k1": (["L", "x", "s", "a"], ("let", "q", get("L", 0), less("x", "q", call("dn", get("L", 4), "x", ("tup", "s", "a")), call("dn", get("L", 4), ("sub", "x", "q"), ("tup", get(lit((1, 0, 3, 0, 5, 0, 7, 0, 9)), "s"), "a")))))}), "num"),
 ("double the decimal digits", P({      # input: binary digits, highest first. x -> 2x + carry on decimal digits by rules
 "main": (["p"], call("go", "p", lit(Case("list", 0, ())))),
 "go": [([E, "a"], call("out", "a")), ([Z("x"), "a"], call("go", "x", call("t0", "a"))), ([O("x"), "a"], call("go", "x", call("t1", "a")))],
 **{f"t{c}": [([("list", 0)], lit(Case("list", 0, ()) if c == 0 else Case("list", 1, (1, Case("list", 0, ()))))), ([("list", 1, "n")], call("u%d" % c, get(lit(tuple(Case("dig", i, ()) for i in range(10))), get("n", 0)), get("n", 1)))] for c in (0, 1)},
 **{f"u{c}": [([("dig", i), "r"], ("mk", "list", 1, ("tup", (2 * i + c) % 10, call("t%d" % ((2 * i + c) // 10), "r")))) for i in range(10)] for c in (0, 1)},
 "out": [([("list", 0)], lit(())), ([("list", 1, "n")], ("tup", get("n", 0), call("out", get("n", 1))))]}), "chain-hi"),
 ("double the decimal digits, case digits", P({   # the same with a digit as the label of a case: d.i(rest), d.10 the end; the last walk writes numbers
 "main": (["p"], call("go", "p", lit(dg(10)))),
 "go": [([E, "a"], call("out", "a")), ([Z("x"), "a"], call("go", "x", call("t0", "a"))), ([O("x"), "a"], call("go", "x", call("t1", "a")))],
 **{f"t{c}": [([("dig", i, "r")], ("mk", "dig", (2 * i + c) % 10, call("t%d" % ((2 * i + c) // 10), "r"))) for i in range(10)] + [([("dig", 10)], lit(dg(10) if c == 0 else Case("dig", 1, dg(10))))] for c in (0, 1)},
 "out": [([("dig", i, "r")], ("tup", i, call("out", "r"))) for i in range(10)] + [([("dig", 10)], lit(()))]}), "chain-hi")]
R4["digits10"] = [("divide by ten", P({
 "main": (["p"], call("go", "p")),
 "go": (["x"], ("let", "d", ("divmod", "x", 10), ("tup", get("d", 1), ("let", "q", get("d", 0), iszero("q", lit(()), call("go", "q"))))))}), "num")]
# 5 count the ones; 6 parity
low8 = {"c%d" % k: [([E, "h"], ("add", "h", k) if k else "h"), ([Z("x"), "h"], call("c%d" % k, "x", "h")), ([O("x"), "h"], call("c%d" % (k + 1), "x", "h") if k < 7 else call("c0", "x", ("add", "h", 8)))] for k in range(8)}
ONES3 = ("a state for the last three digits of the count", P({"main": (["p"], call("c0", "p", 0)), **low8}), "chain")
both("ones", ONES3)
PAR3 = ("two states", P({"main": (["p"], call("ev", "p")), "ev": [([E], 0), ([Z("x")], call("ev", "x")), ([O("x")], call("od", "x"))], "od": [([E], 1), ([Z("x")], call("od", "x")), ([O("x")], call("ev", "x"))]}), "chain")
both("parity", PAR3)
POP16 = lit(tuple(i.bit_count() for i in range(16))); PAR16 = lit(tuple(i.bit_count() & 1 for i in range(16)))
# a word of n digits, n a power of two >= 4, as ⟨x, n/2⟩ halved until four digits are left
R4["ones"] += [("halves, then a table of 16", P({"main": (["p"], call("go", get("p", 0), get("p", 1))),
 "go": (["x", "w"], call("t", get(POP16, "x"), "x", "w")),
 "t": [([NONE, "x", "w"], ("let", "d", ("divmod", "x", ("shl", 1, "w")), ("let", "v", ("shr", "w", 1), ("add", call("go", get("d", 0), "v"), call("go", get("d", 1), "v"))))), (["k", "x", "w"], "k")]}), "num+"),
 ("sixteen at a time", P({"main": (["p"], call("go", get("p", 0), 0)),
 "go": (["x", "s"], ("let", "d", ("divmod", "x", 16), ("let", "q", get("d", 0), ("let", "z", ("add", "s", get(POP16, get("d", 1))), iszero("q", "z", call("go", "q", "z"))))))}), "num+")]
R4["parity"] += [("fold in halves", P({"main": (["p"], call("go", get("p", 0), get("p", 1))),
 "go": (["x", "w"], call("t", get(PAR16, "x"), "x", "w")),
 "t": [([NONE, "x", "w"], ("let", "d", ("divmod", "x", ("shl", 1, "w")), call("go", ("xor", get("d", 0), get("d", 1)), ("shr", "w", 1)))), (["k", "x", "w"], "k")]}), "num+")]

# 7 read the bit at p and set it. tree: the word as a tree, p as its digits, highest first; the answer holds a tree again
T0, T1 = Case("tree", 0, ()), Case("tree", 1, ())
SET = {"set": [([("tree", 0), E], lit(T1)), ([("tree", 1), E], lit(T1)), ([("tree", 2, "n"), Z("d")], ("mk", "tree", 2, ("tup", call("set", get("n", 0), "d"), get("n", 1)))), ([("tree", 2, "n"), O("d")], ("mk", "tree", 2, ("tup", get("n", 0), call("set", get("n", 1), "d"))))],
       "bit": [([("tree", 0), E], 0), ([("tree", 1), E], 1), ([("tree", 2, "n"), Z("d")], call("bit", get("n", 0), "d")), ([("tree", 2, "n"), O("d")], call("bit", get("n", 1), "d"))]}
TS = ("a tree, one path new", P({"main": (["p"], ("let", "t", P0, ("let", "d", P1, call("done", call("bit", "t", "d"), "t", "d")))),
 "done": (["b", "t", "d"], ("tup", "b", iszero("b", call("set", "t", "d"), "t"))), **SET}), "tree")
both("testset", TS)
R3["testset"].append(("powers from the top", P({     # ⟨x, p⟩, both numbers: 2^p, then take the higher digits off
 "main": (["p"], call("mk", P0, P1, 1)),
 "mk": (["x", "p", "q"], iszero("p", call("up", "x", "q", ("add", "q", "q"), lit(())), call("mk", "x", ("sub", "p", 1), ("add", "q", "q")))),
 "up": (["x", "q", "r", "L"], less("x", "r", call("dn", get("L", 0), get("L", 1), "x", "x", "q"), call("up", "x", "q", ("add", "r", "r"), ("tup", "r", "L")))),
 "dn": [([NONE, "l", "y", "x", "q"], less("y", "q", ("tup", 0, ("add", "x", "q")), ("tup", 1, "x"))),
        (["r", "l", "y", "x", "q"], less("y", "r", call("dn", get("l", 0), get("l", 1), "y", "x", "q"), call("dn", get("l", 0), get("l", 1), ("sub", "y", "r"), "x", "q")))]}), "num"))
R4["testset"].append(("one shift, one and", P({
 "main": (["p"], ("let", "x", P0, ("let", "q", ("shl", 1, P1), iszero(("and", "x", "q"), ("tup", 0, ("add", "x", "q")), ("tup", 1, "x"))))) }), "num"))
R4["testset"].append(("one shift, one and, one or", P({
 "main": (["p"], ("let", "x", P0, ("let", "q", ("shl", 1, P1), iszero(("and", "x", "q"), ("tup", 0, ("or", "x", "q")), ("tup", 1, "x"))))) }), "num"))

# 8 is q in the set?
both("member", ("the set as a tuple of 0 and 1", P({"main": (["p"], get(P0, P1))}), "bitmap"),
 ("a walk through the list", P({"main": (["p"], ("let", "l", P0, call("w", get("l", 0), get("l", 1), P1))),
  "w": [([NONE, "l", "q"], 0), (["x", "l", "q"], ("of", ("compare", "x", "q"), "order", {1: 1}, call("w", get("l", 0), get("l", 1), "q")))]}), "linked"))
R4["member"].append(("shift down", P({"main": (["p"], ("and", ("shr", P0, P1), 1))}), "num"))

# 9 turn a list round (linked pairs in, linked pairs out)
both("reverse", ("one fold", P({"main": (["p"], call("r", get("p", 0), get("p", 1), lit(()))),
 "r": [([NONE, "l", "a"], "a"), (["x", "l", "a"], call("r", get("l", 0), get("l", 1), ("tup", "x", "a")))]}), "linked"),
 ("one fold over a tuple", P({"main": (["p"], call("tupli", "p")), **TUPLI}), "tup"))
# 10 the largest
both("max", ("one comparison each", P({"main": (["p"], call("m", get("p", 1), get("p", 0))), "m": (["l", "s"], call("n", get("l", 0), get("l", 1), "s")),
 "n": [([NONE, "l", "s"], "s"), (["x", "l", "s"], call("n", get("l", 0), get("l", 1), less("s", "x", "x", "s")))]}), "linked"),
 ("the same over a tuple", P({"main": (["p"], call("n", "p", 1, get("p", 1), get("p", 0))),
 "n": [(["t", "i", NONE, "s"], "s"), (["t", "i", "x", "s"], ("let", "j", ("add", "i", 1), call("n", "t", "j", get("t", "j"), less("s", "x", "x", "s"))))]}), "tup"))
# 11 dot product. The second vector's entries as chains, lowest digit first: one sum for each place, joined at the end
R3["dot"] = [("a sum for each place", P({"main": (["p"], call("w", P0, P1, lit(()))),
 "w": (["a", "b", "s"], call("v", get("a", 0), get("a", 1), "b", "s")),
 "v": [([NONE, "a", "b", "s"], call("j", get("s", 0), get("s", 1))), (["x", "a", "b", "s"], call("w", "a", get("b", 1), call("add", get("b", 0), "x", "s")))],
 "add": [([E, "x", "s"], "s"), ([Z("d"), "x", "s"], call("nx", get("s", 0), get("s", 1), "d", "x")), ([O("d"), "x", "s"], call("ny", get("s", 0), get("s", 1), "d", "x"))],
 "nx": [([NONE, "t", "d", "x"], ("tup", 0, call("add", "d", "x", lit(())))), (["u", "t", "d", "x"], ("tup", "u", call("add", "d", "x", "t")))],
 "ny": [([NONE, "t", "d", "x"], ("tup", "x", call("add", "d", "x", lit(())))), (["u", "t", "d", "x"], ("tup", ("add", "u", "x"), call("add", "d", "x", "t")))],
 "j": [([NONE, "t"], 0), (["u", "t"], call("k", "u", call("j", get("t", 0), get("t", 1))))], "k": (["u", "v"], iszero("v", "u", ("add", "u", ("add", "v", "v"))))}), "linked+chain"),
 ("add x as often as y says", P({"main": (["p"], ("let", "a", P0, ("let", "b", P1, call("w", "a", "b", 0, get("a", 0), get("b", 0), 0)))),
 "w": [(["a", "b", "i", NONE, "y", "s"], "s"), (["a", "b", "i", "x", "y", "s"], ("let", "j", ("add", "i", 1), call("w", "a", "b", "j", get("a", "j"), get("b", "j"), call("t", "x", "y", "s"))))],
 "t": (["x", "y", "s"], iszero("y", "s", call("t", "x", ("sub", "y", 1), ("add", "s", "x"))))}), "tup")]
R4["dot"] = [("a product each, linked", P({"main": (["p"], ("let", "a", P0, call("w", get("a", 0), get("a", 1), P1, 0))),
 "w": [([NONE, "a", "b", "s"], "s"), (["x", "a", "b", "s"], call("w", get("a", 0), get("a", 1), get("b", 1), ("add", "s", ("mul", "x", get("b", 0)))))]}), "linked2"),
 ("a product each, tuples", P({"main": (["p"], ("let", "a", P0, ("let", "b", P1, call("w", "a", "b", 0, get("a", 0), 0)))),
 "w": [(["a", "b", "i", NONE, "s"], "s"), (["a", "b", "i", "x", "s"], ("let", "j", ("add", "i", 1), call("w", "a", "b", "j", get("a", "j"), ("add", "s", ("mul", "x", get("b", "i"))))))]}), "tup")]
# 12 which of two words of equal length comes first: 0 less, 1 equal, 2 greater
both("lex", ("walk both chains", P({"main": (["p"], call("c", P0, P1)), "c": [([Z("a"), Z("b")], call("c", "a", "b")), ([O("a"), O("b")], call("c", "a", "b")), ([Z("a"), O("b")], 0), ([O("a"), Z("b")], 2), ([E, E], 1)]}), "chain-hi"),
 ("one comparison", P({"main": (["p"], ("of", ("compare", P0, P1), "order", {0: 0, 1: 1, 2: 2}))}), "num"))

# ---- second round, still before A's programs were opened: jobs where a number is a chain, and the tuple forms of JOBS.md
GE = {"ge": [([E, E, "t"], "t"), ([E, Z("b"), "t"], call("ge", lit(END), "b", "t")), ([E, O("b"), "t"], lit(Case("truth", 0, ()))),
        ([Z("a"), E, "t"], call("ge", "a", lit(END), "t")), ([O("a"), E, "t"], lit(Case("truth", 1, ()))),
        ([Z("a"), Z("b"), "t"], call("ge", "a", "b", "t")), ([O("a"), O("b"), "t"], call("ge", "a", "b", "t")),
        ([Z("a"), O("b"), "t"], call("ge", "a", "b", lit(Case("truth", 0, ())))), ([O("a"), Z("b"), "t"], call("ge", "a", "b", lit(Case("truth", 1, ()))))]}
SUB = {"s0": [(["a", E], "a"), ([Z("a"), Z("b")], call("z", call("s0", "a", "b"))), ([O("a"), O("b")], call("z", call("s0", "a", "b"))),
        ([O("a"), Z("b")], mo(call("s0", "a", "b"))), ([Z("a"), O("b")], mo(call("s1", "a", "b")))],
 "s1": [([O("a"), E], call("z", "a")), ([Z("a"), E], mo(call("s1", "a", lit(END)))), ([O("a"), Z("b")], call("z", call("s0", "a", "b"))), ([Z("a"), O("b")], call("z", call("s1", "a", "b"))),
        ([Z("a"), Z("b")], mo(call("s1", "a", "b"))), ([O("a"), O("b")], mo(call("s1", "a", "b")))],
 "z": [([E], lit(END)), (["a"], mz("a"))]}
YES1 = lit(Case("truth", 1, ()))
# gcd: twos come off for nothing; two odd numbers: the smaller from the larger. p carries the common twos
R3["gcd"].append(("odd parts, on chains", P({"main": (["p"], call("g", P0, P1, 1)),
 "g": [([Z("a"), Z("b"), "p"], call("g", "a", "b", ("add", "p", "p"))), ([Z("a"), "b", "p"], call("g", "a", "b", "p")), (["a", Z("b"), "p"], call("g", "a", "b", "p")),
       ([O(E), "b", "p"], "p"), (["a", O(E), "p"], "p"), (["a", "b", "p"], call("h", call("ge", "a", "b", YES1), "a", "b", "p"))],
 "h": [([("truth", 1), "a", "b", "p"], call("k", call("s0", "a", "b"), "b", "p")), (["t", "a", "b", "p"], call("k", call("s0", "b", "a"), "a", "p"))],
 "k": [([E, "b", "p"], call("v", "b", "p")), (["a", "b", "p"], call("g", "a", "b", "p"))],
 "v": [([E, "p"], 0), ([Z("a"), "p"], call("v", "a", ("add", "p", "p"))), ([O(E), "p"], "p"), ([O("a"), "p"], ("add", "p", call("v", "a", ("add", "p", "p"))))], **GE, **SUB}), "chain"))
ROOT = {"root": (["t", "a", "n"], call("pick", call("ge", "a", "n", YES1), "a", "n", "t")),
 "pick": [([("truth", 1), "a", "n", "t"], ("tup", call("s0", "a", "n"), mo("t"))), (["f", "a", "n", "t"], ("tup", "a", mz("t")))], **GE, **SUB, "tonum": TONUM["tonum"], "rev": CONVHI["rev"]}
SQ = lambda dd, r: call("root", get(r, 1), dd(get(r, 0)), mo(mz(get(r, 1))))
R3["isqrt"] += [("by hand on chains", P({"main": (["p"], call("go", "p", lit((END, END)))),              # digits highest first, an even number of them
 "go": [([E, "r"], call("tonum", call("rev", get("r", 1), lit(END)), 0)), ([Z(Z("x")), "r"], call("go", "x", SQ(lambda q: mz(mz(q)), "r"))), ([Z(O("x")), "r"], call("go", "x", SQ(lambda q: mo(mz(q)), "r"))),
        ([O(Z("x")), "r"], call("go", "x", SQ(lambda q: mz(mo(q)), "r"))), ([O(O("x")), "r"], call("go", "x", SQ(lambda q: mo(mo(q)), "r")))], **ROOT}), "chain"),
 ("digits of base 4, the rest by hand on chains", P({
 "main": (["p"], call("pw", "p", 1, lit(()))),
 "pw": (["x", "p", "L"], less("x", "p", call("down", get("L", 0), get("L", 1), "x", lit((END, END))), ("let", "d", ("add", "p", "p"), call("pw", "x", ("add", "d", "d"), ("tup", ("tup", "p", "d"), "L"))))),
 "down": [([NONE, "l", "x", "r"], call("tonum", call("rev", get("r", 1), lit(END)), 0)),
          (["c", "l", "x", "r"], ("let", "q", get("c", 1), less("x", "q", call("lo0", get("c", 0), "l", "x", "r"), call("lo1", get("c", 0), "l", ("sub", "x", "q"), "r"))))],
 "lo0": (["q", "l", "x", "r"], less("x", "q", call("down", get("l", 0), get("l", 1), "x", SQ(lambda q: mz(mz(q)), "r")), call("down", get("l", 0), get("l", 1), ("sub", "x", "q"), SQ(lambda q: mo(mz(q)), "r")))),
 "lo1": (["q", "l", "x", "r"], less("x", "q", call("down", get("l", 0), get("l", 1), "x", SQ(lambda q: mz(mo(q)), "r")), call("down", get("l", 0), get("l", 1), ("sub", "x", "q"), SQ(lambda q: mo(mo(q)), "r")))), **ROOT}), "num")]
DBL = {**{f"t{c}": [([("dig", i, "r")], ("mk", "dig", (2 * i + c) % 10, call("t%d" % ((2 * i + c) // 10), "r"))) for i in range(10)] + [([("dig", 10)], lit(dg(10) if c == 0 else Case("dig", 1, dg(10))))] for c in (0, 1)},
 "out": [([("dig", i, "r")], ("tup", i, call("out", "r"))) for i in range(10)] + [([("dig", 10)], lit(()))]}
R3["digits10"].append(("binary digits off, decimal digits doubled", P({"main": (["p"], call("pw", "p", 1, lit(()))),
 "pw": (["x", "p", "L"], less("x", "p", call("down", get("L", 0), get("L", 1), "x", lit(dg(10))), call("pw", "x", ("add", "p", "p"), ("tup", "p", "L")))),
 "down": [([NONE, "r", "x", "a"], call("out", "a")), (["p", "r", "x", "a"], less("x", "p", call("down", get("r", 0), get("r", 1), "x", call("t0", "a")), call("down", get("r", 0), get("r", 1), ("sub", "x", "p"), call("t1", "a"))))], **DBL}), "num"))
# over a tuple: the position costs an addition for each entry
B01 = lit((Case("bit", 0, ()), Case("bit", 1, ())))
def nxt(f, *a): return ("let", "j", ("add", "i", 1), call(f, "t", "j", get(B01, get("t", "j")), *a))       # beyond the end get gives none, and get at none gives none
both("ones", ("over a tuple", P({"main": (["p"], call("c0", "p", 0, get(B01, get("p", 0)), 0)),
 **{"c%d" % k: [(["t", "i", ("bit", 0), "h"], nxt("c%d" % k, "h")), (["t", "i", ("bit", 1), "h"], nxt("c%d" % (k + 1), "h") if k < 7 else nxt("c0", ("add", "h", 8))), (["t", "i", "x", "h"], ("add", "h", k) if k else "h")] for k in range(8)}}), "tup"))
both("parity", ("over a tuple", P({"main": (["p"], call("ev", "p", 0, get(B01, get("p", 0)))),
 "ev": [(["t", "i", ("bit", 0)], nxt("ev")), (["t", "i", ("bit", 1)], nxt("od")), (["t", "i", "x"], 0)], "od": [(["t", "i", ("bit", 0)], nxt("od")), (["t", "i", ("bit", 1)], nxt("ev")), (["t", "i", "x"], 1)]}), "tup"))
both("lex", ("over two tuples", P({"main": (["p"], ("let", "a", P0, ("let", "b", P1, call("c", "a", "b", 0, get(B01, get("a", 0)), get(B01, get("b", 0)))))),
 "c": [(["a", "b", "i", ("bit", 0), ("bit", 1)], 0), (["a", "b", "i", ("bit", 1), ("bit", 0)], 2), (["a", "b", "i", NONE, "y"], 1),
       (["a", "b", "i", "x", "y"], ("let", "j", ("add", "i", 1), call("c", "a", "b", "j", get(B01, get("a", "j")), get(B01, get("b", "j")))))]}), "tup"))
both("member", ("over a tuple", P({"main": (["p"], ("let", "s", P0, call("w", "s", 0, get("s", 0), P1))),
  "w": [(["s", "i", NONE, "q"], 0), (["s", "i", "x", "q"], ("of", ("compare", "x", "q"), "order", {1: 1}, ("let", "j", ("add", "i", 1), call("w", "s", "j", get("s", "j"), "q"))))]}), "tup"))
hor = lambda x, b: iszero(b, ("add", x, x), ("add", ("add", x, x), 1))
both("testset", ("from the bits, number out", P({"main": (["p"], ("let", "t", P0, call("hi", "t", P1, ("sub", ("len", "t"), 1), 0))),     # highest digit first, 1 at place p
 "hi": (["t", "p", "i", "x"], ("of", ("compare", "i", "p"), "order", {2: call("hi", "t", "p", ("sub", "i", 1), hor("x", get("t", "i")))}, ("tup", get("t", "p"), call("lo", "t", "p", ("add", ("add", "x", "x"), 1))))),
 "lo": (["t", "i", "x"], iszero("i", "x", ("let", "j", ("sub", "i", 1), call("lo", "t", "j", hor("x", get("t", "j"))))))}), "tup"))
# NOT GENERAL: base 3 and modulus 17 written into the rules. One state for each of the 16 powers; the digits of e, highest first, are the input
FSM = P({"main": (["p"], call("s1", "p")), **{f"s{x}": [([E], x), ([Z("e")], call(f"s{x*x%17}", "e")), ([O("e")], call(f"s{3*x*x%17}", "e"))] for x in sorted(pow(3, k, 17) for k in range(16))}})
SPECIAL = {"powmod": [("sixteen states, for 3 and 17 only", FSM, "chain-e")]}

# ---- added after A's programs were read: only converters, no new rival
CONVERTERS["tuple to number"] = P({"main": (["p"], call("t", "p", ("sub", ("len", "p"), 1), get("p", ("sub", ("len", "p"), 1)))),
 "t": (["p", "i", "s"], iszero("i", "s", ("let", "j", ("sub", "i", 1), call("t", "p", "j", hor("s", get("p", "j"))))))})
CONVERTERS["tuple to number, highest first"] = P({"main": (["p"], call("t", "p", 1, get("p", 1), get("p", 0))),
 "t": [(["p", "i", NONE, "s"], "s"), (["p", "i", "x", "s"], ("let", "j", ("add", "i", 1), call("t", "p", "j", get("p", "j"), hor("s", "x"))))]})
CONVERTERS["tuple of members to number, edition 4"] = P({"main": (["p"], call("t", "p", 0, get("p", 0), 0)),
 "t": [(["p", "i", NONE, "s"], "s"), (["p", "i", "x", "s"], ("let", "j", ("add", "i", 1), call("t", "p", "j", get("p", "j"), ("add", "s", ("shl", 1, "x")))))]})
CONVERTERS["tuple to tree"] = P({"main": (["p"], call("h", "p", 1, ("len", "p"), lit(()))),                      # a power of two of entries
 "h": (["t", "q", "n", "L"], less("q", "n", call("h", "t", ("add", "q", "q"), "n", ("tup", "q", "L")), call("b", "t", 0, get("L", 0), get("L", 1)))),
 "b": [(["t", "i", NONE, "l"], get(lit((T0, T1)), get("t", "i"))), (["t", "i", "q", "l"], ("mk", "tree", 2, ("tup", call("b", "t", "i", get("l", 0), get("l", 1)), call("b", "t", ("add", "i", "q"), get("l", 0), get("l", 1)))))]})
CONVERTERS["number to chain, highest first"] = P({"main": (["p"], call("tohi", "p")), **CONVHI})

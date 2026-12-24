"""Does a comparator network sort every input? Three programs with the input and the answers of dot 0600:
⟨n, ⟨⟨i,j⟩, …⟩⟩ -> sorting.0(⟨⟩) yes | sorting.1(x) no, input x (digit i of x on wire i) comes out unsorted | truth.0(⟨⟩) not a network.
CASES  edition 3: a wire holds 0, 1 or 'free'; two free wires that meet are split into 'smaller one 0, larger one free' and 'both 1'.
MASKS  edition 4, no number longer than 2n digits: the same splitting, the wires as pairs of digits of one number.
LONG   edition 4, numbers of 2^n digits like 0600, but the shorter program I could find.
The wires stand in a tree with four branches at each fork; the places of a comparator are turned into two ways through it once."""
from loomkit import Case, program
C = {"q": 5, "wire": 3, "act": 3, "sorting": 2, "end": 4, "go": 2}
call = lambda *a: ("call", *a); lit = lambda v: ("lit", v); get = lambda t, i: ("get", t, i); tup = lambda *a: ("tup", *a); mk = lambda c, i, x: ("mk", c, i, x)
let = lambda *a: ("let", a[0], a[1], a[2] if len(a) == 3 else let(*a[2:]))
NONE = ("option", 0); W0, W1 = Case("wire", 0, ()), Case("wire", 1, ()); BAD = lit(Case("truth", 0, ())); YES = lit(Case("sorting", 0, ()))
Q = lambda k, x: Case("q", k, x); QE = Q(4, ())
def cmp(a, b, d, other): return ("of", ("compare", a, b), "order", d, other)
def less(a, b, y, n): return cmp(a, b, {0: y}, n)
def iszero(x, y, n): return ("of", get(lit((Case("option", 1, ()),)), x), "option", {1: y}, n)
READ = {  # the input: powers of 4 below n, the list of comparators as ways, checked: i < j < n
 "main": (["p"], cmp(("len", "p"), 2, {1: let("n", get("p", 0), "net", get("p", 1), cmp("n", "n", {1: call("up", "n", "net", 1, lit(()))}, BAD))}, BAD)),
 "up": (["n", "net", "q", "L"], less("q", "n", let("d", ("add", "q", "q"), call("up", "n", "net", ("add", "d", "d"), tup("q", "L"))), call("rd", "n", "net", "L", ("len", "net"), lit(())))),
 "rd": (["n", "net", "L", "k", "out"], call("row", "k", "n", "net", "L", "out")),
 "row": [([NONE, "n", "net", "L", "out"], BAD), (["k", "n", "net", "L", "out"], iszero("k", call("begin", "n", "L", "out"), let("j", ("sub", "k", 1), "r", get("net", "j"), cmp(("len", "r"), 2,
        {1: let("a", get("r", 0), "b", get("r", 1), less("a", "b", less("b", "n", call("rd", "n", "net", "L", "j", tup(call("way", "a", "L"), call("way", "b", "L"), "out")), BAD), BAD))}, BAD))))],
 "way": (["i", "L"], call("w0", "i", get("L", 0), get("L", 1))),
}
# way: the digits of i to base 4, highest first; the last one from a table
READ["w0"] = [(["i", NONE, "l"], lit(QE)), (["i", "q", "l"], call("d", get("l", 0), "i", "q", "l"))]
READ["d"] = [([NONE, "i", "q", "l"], get(lit(tuple(Q(k, QE) for k in range(4))), "i")),
             (["r", "i", "q", "l"], less("i", "q", mk("q", 0, call("way", "i", "l")), let("x", ("sub", "i", "q"), less("x", "q", mk("q", 1, call("way", "x", "l")), let("y", ("sub", "x", "q"), less("y", "q", mk("q", 2, call("way", "y", "l")), mk("q", 3, call("way", ("sub", "y", "q"), "l"))))))))]
q = lambda k, x: ("q", k, x); qe = ("q", 4)
def four(f): return tup(*(f(k) for k in range(4)))
TREE = {
 "one": [(["t", qe, "a"], "a")] + [(["t", q(k, "p"), "a"], four(lambda m: call("one", get("t", k), "p", "a") if m == k else get("t", m))) for k in range(4)],
 "two": [(["t", q(k, "p"), q(m, "r"), "a", "b"], four(lambda z: call("two", get("t", k), "p", "r", "a", "b") if z == k == m else call("one", get("t", k), "p", "a") if z == k else call("one", get("t", m), "r", "b") if z == m else get("t", z))) for k in range(4) for m in range(k, 4)],
}
def LOOK(ends): return ends + [(["x", "y", q(k, "p"), q(m, "r")], call("look", get("x", k), get("y", m), "p", "r")) for k in range(4) for m in range(4)]
POW = {"num": [([NONE, "l", "s"], "s"), (["i", "l", "s"], call("num", get("l", 0), get("l", 1), call("pw", "i", 1, "s")))],     # the sum of the 2^i
       "pw": (["i", "p", "s"], iszero("i", ("add", "s", "p"), call("pw", ("sub", "i", 1), ("add", "p", "p"), "s")))}
w0, w1, wf = ("wire", 0), ("wire", 1), lambda x: ("wire", 2, x); e = lambda k, *x: ("end", k, *x)
CASES = {**READ, **TREE, **POW,
 "begin": (["n", "L", "net"], call("run", call("fill", 0, "n", get("L", 0), get("L", 1)), "net", lit(()))),
 "fill": [(["i", "n", NONE, "l"], less("i", "n", mk("wire", 2, "i"), lit(W1))),
          (["i", "n", "q", "l"], let("r", get("l", 0), "m", get("l", 1), "a", ("add", "i", "q"), "b", ("add", "a", "q"), tup(call("fill", "i", "n", "r", "m"), call("fill", "a", "n", "r", "m"), call("fill", "b", "n", "r", "m"), call("fill", ("add", "b", "q"), "n", "r", "m"))))],
 "run": (["t", "net", "o"], call("st", get("net", 0), get("net", 1), "t", "net", "o")),
 "st": [([NONE, "r", "t", "net", "o"], call("fin", call("walk", "t", lit(Case("end", 0, ()))), "o")), (["p", "r", "t", "net", "o"], call("do", call("look", "t", "t", "p", "r"), "p", "r", "t", get("net", 2), "o"))],
 "look": LOOK([([w0, "y", qe, qe], lit(Case("act", 0, ()))), (["x", w1, qe, qe], lit(Case("act", 0, ()))), ([wf("i"), wf("j"), qe, qe], mk("act", 2, tup("i", "j"))), (["x", "y", qe, qe], mk("act", 1, tup("y", "x")))]),
 "do": [([("act", 0), "p", "r", "t", "net", "o"], call("run", "t", "net", "o")),
        ([("act", 1, "c"), "p", "r", "t", "net", "o"], call("run", call("two", "t", "p", "r", get("c", 0), get("c", 1)), "net", "o")),
        ([("act", 2, "c"), "p", "r", "t", "net", "o"], call("then", call("run", call("one", "t", "p", lit(W0)), "net", "o"), "p", "r", "t", "net", "c", "o"))],
 "then": [([("sorting", 0), "p", "r", "t", "net", "c", "o"], call("run", call("two", "t", "p", "r", lit(W1), lit(W1)), "net", tup(get("c", 0), tup(get("c", 1), "o")))), (["no", "p", "r", "t", "net", "c", "o"], "no")],
 # from wire 0 on: end.0 only zeros so far; end.1(i) then a free one; end.2 then ones; end.3(list) unsorted if the free wires in the list are 1
 "walk": [([w0, e(0)], lit(Case("end", 0, ()))), ([w1, e(3, "x")], mk("end", 3, "x")), ([w1, "s"], lit(Case("end", 2, ()))), ([wf("i"), e(0)], mk("end", 1, "i")), (["x", e(3, "y")], mk("end", 3, "y")),
          ([w0, e(1, "i")], mk("end", 3, tup("i", lit(())))), ([wf("j"), e(1, "i")], mk("end", 3, tup("i", lit(())))), ([w0, e(2)], lit(Case("end", 3, ()))), ([wf("j"), e(2)], lit(Case("end", 3, ()))),
          (["t", "s"], call("walk", get("t", 3), call("walk", get("t", 2), call("walk", get("t", 1), call("walk", get("t", 0), "s")))))],
 "fin": [([e(3, "l"), "o"], mk("sorting", 1, let("s", call("num", get("l", 0), get("l", 1), 0), call("num", get("o", 0), get("o", 1), "s")))), (["s", "o"], YES)],
}
# LONG: the leaves are columns, digit x of column i is digit i of x
LONG = {**READ, **TREE,
 "begin": (["n", "L", "net"], let("N", ("shl", 1, "n"), "t", call("run", call("fill", 0, "n", "N", get("L", 0), get("L", 1)), "net"), call("fin", call("walk", "t", 0), "N"))),
 "fill": [(["i", "n", "N", NONE, "l"], less("i", "n", let("h", ("shl", 1, "i"), "c", ("shl", ("sub", ("shl", 1, "h"), 1), "h"), call("rep", "c", ("add", "h", "h"), "N")), lit(()))),
          (["i", "n", "N", "q", "l"], let("r", get("l", 0), "m", get("l", 1), "a", ("add", "i", "q"), "b", ("add", "a", "q"), tup(call("fill", "i", "n", "N", "r", "m"), call("fill", "a", "n", "N", "r", "m"), call("fill", "b", "n", "N", "r", "m"), call("fill", ("add", "b", "q"), "n", "N", "r", "m"))))],
 "rep": (["v", "s", "N"], less("s", "N", call("rep", ("or", "v", ("shl", "v", "s")), ("add", "s", "s"), "N"), "v")),
 "run": (["t", "net"], call("st", get("net", 0), get("net", 1), "t", "net")),
 "st": [([NONE, "r", "t", "net"], "t"), (["p", "r", "t", "net"], let("c", call("look", "t", "t", "p", "r"), "x", get("c", 0), "y", get("c", 1), call("run", call("two", "t", "p", "r", ("and", "x", "y"), ("or", "x", "y")), get("net", 2))))],
 "look": LOOK([(["x", "y", qe, qe], tup("x", "y"))]),
 # the column before must lie inside this one; go.0(column) goes on, go.1(places) holds bad inputs
 "walk": (["t", "s"], call("wk", get("t", 0), "t", "s")),
 "wk": [([NONE, "t", "s"], call("leaf", ("len", "t"), "t", "s")), (["x", "t", "s"], call("n3", call("n2", call("n1", call("walk", "x", "s"), get("t", 1)), get("t", 2)), get("t", 3)))],
 **{f"n{k}": [([("go", 1, "b"), "t"], mk("go", 1, "b")), ([("go", 0, "s"), "t"], call("walk", "t", "s"))] for k in (1, 2, 3)},
 "leaf": [([NONE, "t", "s"], let("o", ("or", "s", "t"), cmp("o", "t", {1: mk("go", 0, "t")}, mk("go", 1, ("xor", "o", "t"))))), (["z", "t", "s"], mk("go", 0, "s"))],
 "fin": [([("go", 1, "b"), "N"], mk("sorting", 1, call("find", "b", "N", 0))), (["s", "N"], YES)],
 "find": (["m", "w", "lo"], cmp("w", 1, {1: "lo"}, let("h", ("shr", "w", 1), "z", ("and", "m", ("sub", ("shl", 1, "h"), 1)), iszero("z", call("find", ("shr", "m", "h"), "h", ("add", "lo", "h")), call("find", "z", "h", "lo"))))),
}
# MASKS: two digits for each wire: 00 zero, 01 free, 11 one. A comparator is ⟨2i, 2j, ⟨u, 2u, 3u, 4^i⟩, rest⟩ with u = 4^i + 4^j; every change is one xor
READ4 = {**{k: v for k, v in READ.items() if k in ("main",)},
 "up": (["n", "net", "q", "L"], let("T", ("shl", 1, ("add", "n", "n")), call("rd", "n", "net", "T", ("len", "net"), tup(lit(Case("option", 0, ())), "T")))), "rd": READ["rd"], "row": [READ["row"][0], (["k", "n", "net", "L", "out"], iszero("k", call("run", get(("divmod", "L", 3), 0), "out", lit(())), let("j", ("sub", "k", 1), "r", get("net", "j"), cmp(("len", "r"), 2,
        {1: let("a", get("r", 0), "b", get("r", 1), less("a", "b", less("b", "n", let("c", ("add", "a", "a"), "d", ("add", "b", "b"), "v", ("shl", 1, "c"), "u", ("add", "v", ("shl", 1, "d")), "w", ("add", "u", "u"),
            call("rd", "n", "net", "L", "j", tup("c", "d", tup("u", "w", ("add", "u", "w"), "v"), "out"))), BAD), BAD))}, BAD))))]}
def acts(a, b): return 9 if a == 0 or b == 3 else 5 if a == b == 1 else {(3, 0): 2, (3, 1): 1, (1, 0): 0}[(a, b)]
AT = tuple(tuple(Case("act", 0, ()) if acts(a, b) == 9 else Case("act", 2, ()) if acts(a, b) == 5 else Case("act", 1, acts(a, b)) for b in (0, 1, 0, 3)) if a != 2 else () for a in range(4))
MASKS = {**READ4,
 
 "run": (["s", "net", "o"], call("st", get("net", 0), "s", "net", "o")),            # o: the comparators that exchanged, to go back from a bad output
 "st": [([NONE, "s", "net", "o"], call("fin", "s", "o", get("net", 1))), (["c", "s", "net", "o"], call("do", get(get(lit(AT), ("and", ("shr", "s", "c"), 3)), ("and", ("shr", "s", get("net", 1)), 3)), "s", "net", "o"))],
 "do": [([("act", 0), "s", "net", "o"], call("run", "s", get("net", 3), "o")), ([("act", 1, "k"), "s", "net", "o"], call("run", ("xor", "s", get(get("net", 2), "k")), get("net", 3), tup("net", "o"))),
        (["a", "s", "net", "o"], call("then", call("run", ("sub", "s", get(get("net", 2), 3)), get("net", 3), "o"), "s", "net", "o"))],
 "then": [([("sorting", 0), "s", "net", "o"], call("run", ("xor", "s", get(get("net", 2), 1)), get("net", 3), "o")), (["no", "s", "net", "o"], "no")],
 # y = 4^n - s is 4^k or 3 * 4^k exactly if zeros come first, then at most one free wire, then ones. l: the place of the first wire that isn't 0
 "fin": (["s", "o", "T"], let("y", ("sub", "T", "s"), "z", ("and", "y", ("sub", "y", 1)), iszero("z", YES, let("l", ("xor", "y", "z"), cmp("y", ("add", "l", ("add", "l", "l")), {1: YES},
        mk("sorting", 1, call("sq", call("back", get("o", 0), get("o", 1), ("or", "l", ("and", ("shr", "s", 1), get(("divmod", "T", 3), 0)))), 1, 0))))))),
 "back": [([NONE, "o", "x"], "x"), (["net", "o", "x"], let("u", get(get("net", 2), 0), "a", ("and", "x", "u"), call("back", get("o", 0), get("o", 1), iszero("a", "x", cmp("a", "u", {1: "x"}, ("xor", "x", "u"))))))],
 "sq": (["x", "p", "s"], iszero("x", "s", let("d", ("divmod", "x", 4), call("sq", get("d", 0), ("add", "p", "p"), iszero(get("d", 1), "s", ("add", "s", "p")))))),
}
def doc(d): return program(d, C)

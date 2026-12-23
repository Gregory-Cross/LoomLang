"""The reader's twelve programs, and four long loops: the page's count by alive.py against the evaluator.

python3 -B twelve.py EVALUATOR. Each at L large, just enough and one short. The reader's numbers by hand stand beside."""
import sys
from concurrent.futures import ProcessPoolExecutor
from against import differs, record
from alive import Run
from write import program

S = lambda v: ("#", "option", 1, v)
E = ("t",)
inc = (("y",), ("add", "y", 1))
T = [
    ({"main": (("x",), ("add", ("call", "f", "x"), ("call", "f", ("call", "f", "x")))), "f": inc}, 3, 13),
    ({"main": (("x",), ("t", ("call", "p", "x"), ("let", "t", ("call", "p", "x"), ("call", "q", "t")), ("call", "q", ("call", "p", "x")))),
      "p": (("a",), ("t", "a", "a")), "q": (("b",), ("len", "b"))}, 5, 15),
    ({"main": (("x",), ("get", ("call", "sw", "x"), ("call", "k", "x"))), "sw": (("p",), ("t", ("get", "p", 1), ("get", "p", 0))),
      "k": (("p",), ("of", ("compare", ("get", "p", 0), ("get", "p", 1)), "order", {0: ("l", 0)}, 1))}, (6, 9), 9),
    ({"main": (("x",), ("both", "add", ("both", "add", ("call", "f", "x")))), "f": inc}, 0, 9),
    ({"main": (("x",), ("t", ("add", "x", 1), ("of", ("call", "wrap", "x"), "option", {1: ("b", ("t", ("call", "g", "b"), "b"))}, 0))),
      "wrap": (("y",), ("c", "option", 1, ("t", "y", "y"))), "g": (("p",), ("len", "p"))}, 4, 15),
    ({"main": (("x",), ("t", ("add", "x", "x"), ("call", "un", ("t", "x"), ("c", "option", 0, E)))),
      "un": [([("option", 1, "v"), "w"], "v"), (["a", ("option", 1, "u")], "u")]}, 1, 11),
    ({"main": (("x",), ("call", "go", "x", E)),
      "go": [([("option", 1, "v"), "acc"], ("call", "go", "v", ("t", "v", ("len", "acc")))), (["z", "acc"], "acc")]}, S(S(0)), 12),
    ({"main": (("x",), ("call", "sum", "x")),
      "sum": (("n",), ("of", ("compare", "n", 0), "order", {1: ("e", 0)}, ("add", "n", ("call", "sum", ("sub", "n", 1)))))}, 3, 18),
    ({"main": (("x",), ("let", "a", ("t", ("add", "x", 1), ("len", "x")), ("let", "b", ("get", "a", 0),
                        ("t", "b", ("get", "a", 5), ("both", "add", "a"), ("sub", "x", "b")))))}, 6, 13),
    ({"main": (("x",), ("call", "f", "x", "x")),
      "f": (("n", "k"), ("let", "d", ("sub", "n", 1), ("of", ("compare", "d", 0), "order", {1: ("e", ("t", "d", "k"))}, ("call", "f", "d", ("add", "k", "d")))))}, 3, 12),
    ({"main": (("x",), ("call", "k3", ("t", "x"), ("let", "u", ("add", "x", "x"), ("call", "k3", "x", "u", "u")), ("call", "k3", ("t", "x", "x"), "x", E))),
      "k3": (("a", "b", "c"), ("t", "b", ("call", "id", "c"))), "id": (("z",), "z")}, 1, 21),
    ({"main": (("x",), ("call", "ev", ("c", "option", 1, ("c", "option", 1, "x")))),
      "ev": [([("option", 1, "v")], ("call", "od", "v")), (["z"], ("c", "truth", 1, "z"))],
      "od": [([("option", 1, "v")], ("call", "ev", "v")), (["z"], ("c", "truth", 0, "z"))]}, 0, 15),
]
zero = lambda n, end, rest: ("of", ("compare", n, 0), "order", {1: ("e", end)}, rest)
LONG = [   # name, program, input
    ("a jump that keeps a pair", {"main": (("x",), ("call", "f", "x", "x")), "f": (("n", "a"), zero("n", "a", ("call", "f", ("sub", "n", 1), ("t", "n", 7))))}, 1000),
    ("a division in each turn", {"main": (("x",), ("call", "f", "x", 1)), "f": (("n", "a"), zero("n", "a", ("let", "q", ("divmod", ("mul", "a", "n"), 97), ("call", "f", ("sub", "n", 1), ("add", ("get", "q", 0), ("get", "q", 1))))))}, 800),
    ("a list that grows", {"main": (("x",), ("call", "f", "x", ("v", ()))), "f": (("n", "a"), zero("n", ("len", "a"), ("call", "f", ("sub", "n", 1), ("t", "n", "a"))))}, 400),
    ("two in turn", {"main": (("x",), ("call", "a", "x")), "a": (("n",), zero("n", "n", ("call", "b", ("shr", "n", 1)))), "b": (("n",), zero("n", ("t", "n"), ("call", "a", ("sub", "n", 1))))}, 2**40),
]



def one(k):
    defs, x, hand = T[k] if k < len(T) else (*LONG[k - len(T)][1:], None)
    a = Run(program(defs, x)).run()
    out = []
    for L in (10**9, a.largest, a.largest - 1):
        doc = program(defs, x, L)
        code, rows, said = record(sys.argv[1], doc)
        out.append(differs(doc, rows, Run(doc).run()) if rows else said)
    ok = not any(out) and hand in (None, a.largest)
    return ok, " ".join(map(str, ["equal" if ok else "DIFFERENT", k + 1 if hand else LONG[k - len(T)][0], "| largest_alive", a.largest, "| by hand", hand or "-",
                                  "| events", len(a.events), *[o[:200] for o in out if o]]))


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: out = list(pool.map(one, range(len(T) + len(LONG))))
    for _, line in out: print(line)
    sys.exit(not all(ok for ok, _ in out))

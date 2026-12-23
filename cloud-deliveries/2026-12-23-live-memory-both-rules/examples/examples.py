"""The numbers of OWNER.md: N, the smallest L under which each program finishes, under both rules. examples.py SCOPE LAST"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "checks")); sys.dont_write_bytecode = True
from run import run, start


class D:                     # writes a definition from nested tuples; ("let", name, init, body) binds, "name" reads
    def __init__(self, d, params): self.d, self.sites, self.params = d, {}, params
    def new(self): n = f"n{len(self.sites)}"; self.sites[n] = None; return n
    def put(self, e, env):
        n = self.new(); sub = lambda x, more={}: self.put(x, env | more)
        if isinstance(e, str): f = ["local", env[e]] if e in env else ["literal", e]
        elif e[0] == "let": f = ["let", sub(e[2]), sub(e[3], {e[1]: f"{self.d}.{n}"})]
        elif e[0] == "case_of": f = ["case_of", sub(e[1]), e[2], [[j, sub(b, {x: f"{self.d}.{n}.b{i}"})] for i, (j, x, b) in enumerate(e[3])], sub(e[4]) if e[4] is not None else None]
        elif e[0] == "call": f = ["call", e[1], [sub(x) for x in e[2:]]]
        elif e[0] == "tuple": f = ["tuple", [sub(x) for x in e[1:]]]
        elif e[0] in ("add", "sub", "compare"): f = ["prim", e[0], [sub(e[1]), sub(e[2])]]
        elif e[0] == "length": f = ["length", sub(e[1])]
        self.sites[n] = f; return n
def define(d, params, body):
    x = D(d, params); root = x.put(body, {p: f"{d}.{p}" for p in params}); return {"parameters": params, "root": root, "sites": x.sites}


def zero(x, yes, no): return ("case_of", ("compare", x, "zero"), "order", [(1, "_", yes)], no)
def need(image, x, defs):
    doc = lambda W, C, L: start({"zero": 0, "one": 1, "two": 2, "x": x}, "x", defs, {"W": W, "C": C, "L": L})
    a = run(image, doc(10**8, 10**8, 10**8)); w, c = (sum(e[3][i] for e in a["events"]) for i in (0, 1)); n = a["largest"]
    assert run(image, doc(w, c, n))["end"] == a["end"] and run(image, doc(w, c, n - 1))["end"][:2] == ["refused", "live"]
    return a["end"][1], w, c, n


X = 2**63
main = lambda body: {"main": define("main", ["x"], body)}
def twenty(e): return ("tuple", *[e] * 20)
ROWS = [
 ("four sums, each named", X, main(("let", "a", ("add", "x", "zero"), ("let", "b", ("add", "a", "zero"), ("let", "c", ("add", "b", "zero"), ("let", "d", ("add", "c", "zero"), "d")))))),
 ("four sums, no names", X, main(("add", ("add", ("add", ("add", "x", "zero"), "zero"), "zero"), "zero"))),
 ("a name never read again", X, main(("let", "a", ("add", "x", "zero"), ("add", "x", "one")))),
 ("the same with one more read at the end", X, main(("let", "a", ("add", "x", "zero"), ("let", "b", ("add", "x", "one"), "a")))),
]
for n in (10, 100):
    ROWS.append((f"recursion with a list of 20, depth {n}", n, main(("call", "f", "x")) | {"f": define("f", ["n"], zero("n", "zero", ("let", "t", twenty("n"), ("add", ("length", "t"), ("call", "f", ("sub", "n", "one"))))))}))
for n in (100, 1000):
    ROWS.append((f"loop that adds 1 to {n}", n, main(("call", "f", "x", "zero")) | {"f": define("f", ["n", "s"], zero("n", "s", ("call", "f", ("sub", "n", "one"), ("add", "s", "n"))))}))
even = lambda other, end: zero("n", end, ("call", other, ("sub", "n", "one")))
ROWS.append(("even and odd in turns, 100", 100, main(("call", "even", "x")) | {"even": define("even", ["n"], even("odd", "one")), "odd": define("odd", ["n"], even("even", "zero"))}))
ROWS.append(("one definition with a flag, 100", 100, main(("call", "f", "x", "one")) | {"f": define("f", ["n", "b"], zero("n", "b", ("call", "f", ("sub", "n", "one"), ("sub", "one", "b"))))}))
rare = ("tuple", *["one"] * 50)
rec = lambda deep: {"f": define("f", ["n"], zero("n", "zero", ("case_of", ("compare", "n", "x0"), "order", [(2, "_", ("length", deep))], ("add", "one", ("call", "f", ("sub", "n", "one"))))))}
fix = lambda d: {"f": d["f"] | {"sites": {k: (["literal", "x"] if v == ["literal", "x0"] else v) for k, v in d["f"]["sites"].items()}}}
ROWS.append(("recursion of depth 100, no rare branch", 100, main(("call", "f", "x")) | fix(rec(("tuple",)))))
ROWS.append(("the same with a branch that is never taken and needs 50 places", 100, main(("call", "f", "x")) | fix(rec(rare))))
print(f"{'program':66} {'W':>7} {'C':>6} {'scope':>6} {'last read':>9}")
for name, x, defs in ROWS:
    (r, w, c, n), (r2, w2, c2, m) = need(sys.argv[1], x, defs), need(sys.argv[2], x, defs); assert (r, w, c) == (r2, w2, c2)
    print(f"{name:66} {w:7} {c:6} {n:6} {m:9}")

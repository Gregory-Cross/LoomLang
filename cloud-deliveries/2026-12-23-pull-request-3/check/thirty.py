"""One small document or more for each of the thirty rules in RULES-LIST.md. The due answers were worked out by hand from the page.

  python3 -I -B thirty.py [PROGRAM...]     without a program: LOOM_RUST, and LOOM_REFERENCE beside it. With programs: which rules each breaks.
"""
import concurrent.futures as cf, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c

NONE = "option.0(\u27e8\u27e9)"
D = lambda root, s, ps=("p",): {"parameters": list(ps), "root": root, "sites": s}
R = lambda rules, s, ps=("q",): {"parameters": list(ps), "rules": [{"patterns": h, "body": b} for h, b in rules], "sites": s}
L = lambda x: ["literal", x]
P = ["local", "d.p"]
CALL = D("o", {"o": ["call", "f", ["i"]], "i": P})            # pays entry 1, read 1, call 1
tests = []


def t(rule, defs, x, due, w=1000, k=1000, pool=None, decl=(), obs="ordinary", **more):
    """x is the input's pool entry; the pool also has what `pool` says."""
    if "o" in defs:
        defs = {"d": D("o", defs)}
    d = {"admissions": {"h": "x"}, "batch": "t", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B",
         "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P",
         "schedule": more.pop("schedule", "no-external-interruption"), "scope": "serial-root"}, "declarations": list(decl), "grant": {"W": w, "C": k},
         "offered": ["h"], "pool": {"x": x, **(pool or {})}, "program": {"definitions": defs, "entry": "d"}, "selection": ["d", "o", 1], "start": "s", **more}
    tests.append((rule, d, obs, due))


ok = lambda v, w, k=0: ("run", "result", w, k, v)
cut = lambda axis, w, k=0: ("run", axis, w, k, None)
fail = lambda f, args, w, k=0: ("run", "failure", w, k, {"held": [], "payload": {"arguments": args, "definition": f}})
two = lambda op, a=P, b=P: {"o": ["prim", op, ["l", "r"]], "l": a, "r": b}
E, B = ["tuple", []], ["case", "a", 2, 1, "e"]
A2 = [["a", 2]]
T3 = {"x": 0}
# 1-4: p(1,1)=bits 8=4, p(2,1)=bits 10=4, p(3,1)=bits 12=4, p(3,3)=bits 16=5, p(4,1)=bits 14=4
t(1, two("add"), 0, ok(0, 3 + 24, 1))                         # 1+1+2+16+4, and 0 has one digit
t(2, two("add"), 7, ok(14, 3 + 38, 4))                        # 3+3+4+20+8
t(2, two("add", P, L("u")), 7, ok(8, 3 + 32, 4), pool={"u": 1})      # 3+1+4+16+8
t(3, two("sub", P, L("u")), 7, ok(6, 3 + 31, 3), pool={"u": 1})      # 3+1+3+16+8
t(3, two("sub", L("u"), P), 7, ok(0, 3 + 29, 1), pool={"u": 1})      # 1+3+1+16+8
t(4, two("compare", P, L("u")), 7, ok("order.2(\u27e8\u27e9)", 3 + 24, 2), pool={"u": 1})      # 3+1+3+16+1
t(4, two("compare"), 7, ok("order.1(\u27e8\u27e9)", 3 + 36, 2))      # 3+3+3+20+1+6
t(4, two("compare", L("u"), P), 7, ok("order.0(\u27e8\u27e9)", 3 + 36, 2), pool={"u": 6})
t(5, two("add", P, L("e")), 7, ok(NONE, 3 + 5), pool={"e": E})       # 3+1+1
t(5, two("compare", L("y"), L("e")), 7, ok(NONE, 3 + 3), pool={"e": E, "y": ["tuple", ["x", "x", "x"]]})
get = lambda i: {"o": ["get", "l", "r"], "l": P, "r": L(i)}
big = {"n%d" % i: i for i in range(9)}
T9 = ["tuple", ["n%d" % i for i in range(9)]]
t(6, get("n5"), T9, ok(5, 3 + 5), pool=big)                   # 2+3
t(6, get("n0"), T9, ok(0, 3 + 3), pool=big)
t(7, get("n9"), T9, ok(NONE, 3 + 6), pool={**big, "n9": 9})   # 1+4+1
t(7, get("n1"), ["tuple", ["n0"]], ok(NONE, 3 + 3), pool={"n0": 0, "n1": 1})
t(7, get("n9"), 7, ok(NONE, 3 + 8), pool={"n9": 9})           # 3+4+1
t(8, get("n5"), T9, cut("work", 3), w=3 + 4, pool=big)
t(8, get("n9"), T9, cut("work", 3), w=3 + 5, pool={**big, "n9": 9})
length = {"o": ["length", "l"], "l": P}
t(9, length, E, ok(0, 2 + 2, 1))
t(9, length, T9, ok(9, 2 + 5, 4), pool=big)
t(9, length, 7, ok(NONE, 2 + 4))
t(10, {"o": ["tuple", ["a", "b"]], "a": P, "b": P}, 7, ok("\u27e87,7\u27e9", 3 + 9, 3))      # 6+2+1
t(10, {"o": ["tuple", []]}, 7, ok("\u27e8\u27e9", 1 + 1, 1))
t(11, {"o": ["case", "a", 1, "l"], "l": P}, 7, ok("a.1(7)", 2 + 5, 2), decl=A2)
t(11, {"o": ["case", "a", 1, "l"], "l": P}, E, ok("a.1(\u27e8\u27e9)", 2 + 3, 2), decl=A2)
t(12, {"o": ["let", "i", "b"], "i": P, "b": ["tuple", ["r", "s"]], "r": ["local", "d.o"], "s": ["local", "d.o"]}, 1, ok("\u27e81,1\u27e9", 4 + 5, 3))
t(12, {"d": CALL, "f": D("k", {"k": ["local", "f.q"]}, ["q"])}, 7, ok(7, 4))
t(13, {"o": ["tuple", ["a"]], "a": P}, 7, cut("work", 2), w=2 + 4, k=0)      # the tuple asks for (5,2)
t(13, {"o": ["tuple", ["a"]], "a": P}, 7, cut("construction", 2), w=2 + 5, k=1)
t(14, two("add"), 7, cut("work", 3), w=3 + 37, k=0)
t(14, two("add"), 7, cut("construction", 3), w=3 + 38, k=3)
t(14, two("add"), 7, ok(14, 41, 4), w=41, k=4)
F = R([([["con", "a", 0, []]], "m")], {"m": L("x")})
G = R([([["con", "a", 1, []]], "m")], {"m": L("x")})
t(15, {"d": D("o", {"o": ["prim", "add", ["a", "b"]], "a": ["call", "f", ["a1"]], "a1": P, "b": ["call", "g", ["b1"]], "b1": P}), "f": F, "g": G}, 7, fail("f", [7], 3), decl=A2)
t(15, {"d": D("o", {"o": ["tuple", ["a", "b"]], "a": P, "b": ["call", "g", ["b1"]], "b1": P}), "g": G}, 7, fail("g", [7], 4), decl=A2)
an = lambda arms, rest: {"o": ["case_of", "s", "a", arms, rest], "s": P, "m": L("one"), "n": L("two")}
nums = {"one": 1, "two": 2, "e": E}
t(16, an([[0, "m"]], "n"), B, ok(2, 3), pool=nums, decl=A2)
t(16, an([[0, "m"]], "n"), 7, ok(NONE, 2), pool=nums, decl=A2)
t(16, an([[1, "m"], [0, "n"]], None), B, ok(1, 3), pool=nums, decl=A2)
t(16, an([[0, "m"]], "n"), ["case", "b", 2, 1, "e"], ok(NONE, 2), pool=nums, decl=[*A2, ["b", 2]])
bare = {"c": ["case_of", "s", "a", [], "e"], "s": P, "e": P}
t(17, {"d": D("o", {"o": ["tuple", ["c"]], **bare})}, 7, ok("\u27e8" + NONE + "\u27e9", 2 + 3, 2), decl=A2)
t(17, {"d": D("o", {"o": ["call", "f", ["c"]], **bare}), "f": D("k", {"k": ["local", "f.q"]}, ["q"])}, 7, ok(NONE, 4), decl=A2)
t(17, {"d": D("o", {"o": ["case_of", "c", "option", [[0, "m"]], "n"], **bare, "m": L("x"), "n": P})}, 7, ok(7, 3), decl=A2)
two_steps = R([([["con", "a", 0, [["con", "a", 0, [["var", "v"]]]]]], "k"), ([["con", "a", 1, [["var", "v"]]]], "j"), ([["var", "v"]], "m")],
              {"k": ["local", "f.r0.v"], "j": ["call", "f", ["j1"]], "j1": ["local", "f.r1.v"], "m": L("e")})
t(18, {"d": CALL, "f": two_steps}, ["case", "a", 2, 1, "y"], ok(3, 6), pool={"y": ["case", "a", 2, 0, "z"], "z": ["case", "a", 2, 0, "three"], "three": 3, "e": E}, decl=A2)
t(19, {"d": CALL, "f": R([([["con", "a", 1, []]], "m"), ([["var", "v"]], "n")], {"m": L("one"), "n": L("two")})}, ["case", "a", 2, 1, "one"], ok(2, 4), pool={"one": 1, "two": 2}, decl=A2)
t(19, {"d": CALL, "f": R([([["con", "a", 1, []]], "m"), ([["var", "v"]], "n")], {"m": L("one"), "n": L("two")})}, B, ok(1, 4), pool=nums, decl=A2)
t(20, {"d": D("o", {"o": ["length", "a"], "a": ["tuple", ["b"]], "b": ["call", "f", ["i", "j"]], "i": P, "j": L("one")}), "f": R([([["con", "a", 0, []], ["var", "v"]], "m")], {"m": P[:1] + ["f.r0.v"]}, ["q", "r"])},
  7, fail("f", [7, 1], 4), pool={"one": 1}, decl=A2)
arm = {"r0": ["case_of", "s", "a", [[1, "b"]], "n"], "s": ["local", "f.r1.v"], "b": ["local", "f.r0.b0"], "n": L("one"), "k": ["local", "f.r0.b0"]}
rules = [([["con", "a", 0, [["var", "b0"]]]], "k"), ([["var", "v"]], "r0")]
t(21, {"d": CALL, "f": R(rules, arm)}, ["case", "a", 2, 1, "five"], ok(5, 5), pool={"five": 5, "one": 1}, decl=A2)
t(21, {"d": CALL, "f": R(rules, arm)}, ["case", "a", 2, 0, "five"], ok(5, 4), pool={"five": 5, "one": 1}, decl=A2)
DOC = ("refused", "document", None)
t(21, {"d": CALL, "f": R([([["var", "b0"]], "r0")], {**{k: arm[k] for k in ("r0", "b", "n")}, "s": ["local", "f.r0.b0"]})}, B, DOC, pool=nums, decl=A2)
t(22, {"o": ["prim", "add", ["l", "l"]], "l": P}, 7, ok(14, 41, 4))
t(22, {"o": ["get", "l", "l"], "l": P}, 7, DOC)
t(22, {"o": ["tuple", ["l", "l"]], "l": P}, 7, DOC)
t(23, {"d": CALL, "f": R([([["var", "v"]], "m")], {"m": ["local", "f.q"]})}, 7, DOC)
t(23, {"d": CALL, "f": R([([["var", "v"]], "m")], {"m": ["local", "f.v"]})}, 7, DOC)
t(23, {"o": ["let", "i", "b"], "i": ["local", "d.o"], "b": P}, 7, DOC)
t(23, {"o": ["case_of", "s", "a", [[0, "m"]], "n"], "s": P, "m": P, "n": ["local", "d.o.b0"]}, 7, DOC, decl=A2)
rep = lambda cause: ("report", cause)
many = lambda n: ("refused", "grounds", n)
t(24, {"o": P}, 7, rep("missing-required-grant"), grant={})
t(24, {"o": P}, 7, rep("missing-required-grant"), grant={"W": 5})
t(24, {"o": P}, 7, cut("work", 0), w=0, k=0)
t(24, {"o": P}, 7, DOC, grant=None)
t(25, {"o": P}, 7, many(3), decl=[["option", 2], ["option", 2]])
t(25, {"o": ["case", "b", 7, "l"], "l": P}, 7, rep("duplicate-choice-declaration"), decl=[["b", 1], ["b", 2]])
ghost = {"g": ["case", "ghost", 1, 1, "x"]}
t(26, {"o": ["literal", "g"]}, 7, many(2), pool=ghost)
t(26, {"o": ["literal", "y"]}, 7, many(6), pool={**ghost, "y": ["tuple", ["g", "g", "g"]]})
t(26, {"o": P}, 7, many(4), pool=ghost, builtin_pool=["g", "g"])
t(27, {"o": ["case_of", "s", "a", [[3, "m"], [3, "n"]], None], "s": P, "m": P, "n": P}, 7, many(4), decl=A2)      # a repeat, two ranges, coverage
t(27, {"o": ["case_of", "s", "z", [], None], "s": P}, 7, ok(NONE, 2), decl=[["z", 0]])
let = {"o": ["let", "i", "b"], "i": P, "b": P}
t(28, let, 7, ok(7, 3), selection=["d", "o", 0])
t(28, let, 7, many(2), obs="linked-exact", selection=["d", "o", 0])
t(28, {"d": CALL, "f": D("k", {"k": ["local", "f.q"]}, ["q"])}, 7, rep("structural-selection"), obs="linked-exact", selection=["f", "entry", 1])
bad = {"o": ["length", "l"], "l": ["let", "i", "c"], "i": P, "c": ["case_of", "s", "a", [], "e"], "s": P, "e": P}
SCREEN = ("refused", "operand", None)
t(29, bad, 7, SCREEN, w=0, decl=A2)
dead = {"m": L("x"), "n": ["length", "c"], "c": ["case_of", "s", "a", [], "e"], "s": L("x"), "e": L("x")}
sure, one = [["var", "v"]], [["con", "a", 0, []]]
t(29, {"d": CALL, "f": R([(sure, "m"), (one, "n")], dead)}, 7, ok(7, 4), decl=A2)
t(29, {"d": CALL, "f": R([(one, "n"), (sure, "m")], dead)}, 7, SCREEN, decl=A2)
t(29, bad, 7, rep("missing-required-grant"), decl=A2, grant={"W": 1})
stop = lambda after, s="o", v=1: {"selection": ["d", s, v], "after": after, "cause": "c"}
halt = lambda w, k: ("run", "interrupted", w, k, "c")
t(30, two("add"), 7, halt(3, 0), w=3, k=0, schedule=stop("before-quote"))
t(30, two("add"), 7, halt(3, 0), w=41, k=4, schedule=stop("hold"))
t(30, two("add"), 7, cut("construction", 3), w=41, k=3, schedule=stop("hold"))
t(30, two("add"), 7, halt(41, 4), w=41, k=4, schedule=stop("commit"))
t(30, two("add"), 7, ok(14, 41, 4), schedule=stop("commit", v=2))
t(30, let, 7, DOC, schedule=stop("hold"))
t(30, two("add"), 7, DOC, schedule=stop("hold", v=0))
t(30, {"o": P}, 7, halt(0, 0), w=0, k=0, schedule=stop("before-quote", "entry"))


def good(answer, due):
    a = ("report", answer[1]["cause"]) if answer[0] == "report" else answer[:5] if answer[0] == "run" else answer
    return json.dumps(a) == json.dumps(due)


def text(d):
    return c.pack({k: v for k, v in d.items() if not (k == "grant" and v is None)})


def broken(program, ask=c.rust):
    with cf.ThreadPoolExecutor(4) as pool:
        found = pool.map(lambda x: ask(text(x[1]), x[2], *([program] if program else [])), tests)
        return [(x, a) for x, a in zip(tests, found) if not good(a, x[3])]


if __name__ == "__main__":
    assert {x[0] for x in tests} == set(range(1, 31))
    if sys.argv[1:]:
        for p in sys.argv[1:]:
            print(p.split("/")[-1], "breaks the rules", sorted({x[0] for x, _ in broken(p)}))
        sys.exit()
    ours, theirs = broken(None), broken(None, c.reference)
    print("%d documents for 30 rules; this evaluator misses %d, the reference %d" % (len(tests), len(ours), len(theirs)))
    for x, a in ours + theirs:
        print(x[0], text(x[1]).decode()[:900], "\n due", x[3], "\n got", str(a)[:300])
    sys.exit(bool(ours or theirs))

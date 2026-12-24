"""The four programs of the task, in several ways. Each entry of PROGRAMS: name -> (defs, choices, input(n), answer(n))."""
import random
from kit import K, L, UNIT
CH = {"list": 2}
NIL = K("list", 0, UNIT)
ZERO = L((K("option", 1, UNIT),))          # get(ZERO, i) is option.1 exactly for i = 0, otherwise none: a cheap test
def cons(x, xs): return ("case", "list", 1, ("tup", x, xs))
def iszero(i, yes, no): return ("of", ("get", ZERO, i), "option", {1: ("_", yes)}, no)
def match(xs, nil, cell, body): return ("of", xs, "list", {0: ("_", nil), 1: (cell, body)}, None)
def hd(c): return ("get", c, L(0))
def tl(c): return ("get", c, L(1))
def deep(xs, end=NIL):
    out = end
    for x in reversed(xs): out = K("list", 1, (x, out))
    return out

# 1 build 1..n and add it up
upto = (("i", "acc"), iszero("i", "acc", ("call", "upto", ("sub", "i", L(1)), cons("i", "acc"))))
total = (("xs", "s"), match("xs", "s", "c", ("call", "total", tl("c"), ("add", "s", hd("c")))))
SUM = {"main": (("n",), ("call", "total", ("call", "upto", "n", L(NIL)), L(0))), "upto": upto, "total": total}

# 2 reverse a list
rev = (("xs", "acc"), match("xs", "acc", "c", ("call", "rev", tl("c"), cons(hd("c"), "acc"))))
REVERSE = {"main": (("xs",), ("call", "rev", "xs", L(NIL))), "rev": rev}

# 3 a table of n zeros, changed at n places, then read at n places; the answer is the sum of what was read.
# Input: <n, writes, reads>; writes is a list of <position,value>, reads a list of positions.
def table_input(n):
    r = random.Random(n); w = list(range(n)); r.shuffle(w); q = list(range(n)); r.shuffle(q)
    return (n, deep([(p, k + 1) for k, p in enumerate(w)]), deep(q))
def table_answer(n): return n * (n + 1) // 2
def table(make, more):
    return {"main": (("x",), ("call", "reads", ("call", "writes", make(("get", "x", L(0))), ("get", "x", L(1))), ("get", "x", L(2)), L(0))),
            "writes": (("t", "ws"), match("ws", "t", "c", ("let", "w", hd("c"),
                 ("call", "writes", ("call", "change", "t", ("get", "w", L(0)), ("get", "w", L(1))), tl("c"))))),
            "reads": (("t", "qs", "s"), match("qs", "s", "c",
                 ("call", "reads", "t", tl("c"), ("add", "s", ("call", "read", "t", hd("c")))))), **more}
# 3a as a list
TAB_LIST = table(lambda n: ("call", "zeros", n, L(NIL)), {
    "zeros": (("i", "acc"), iszero("i", "acc", ("call", "zeros", ("sub", "i", L(1)), cons(L(0), "acc")))),
    "read": (("t", "i"), match("t", L(0), "c", iszero("i", hd("c"), ("call", "read", tl("c"), ("sub", "i", L(1)))))),
    "back": (("skipped", "t"), match("skipped", "t", "c", ("call", "back", tl("c"), cons(hd("c"), "t")))),
    "change": (("t", "i", "v"), ("call", "walk", "t", "i", "v", L(NIL))),
    "walk": (("t", "i", "v", "skipped"), match("t", "t", "c", iszero("i", ("call", "back", "skipped", cons("v", tl("c"))),
             ("call", "walk", tl("c"), ("sub", "i", L(1)), "v", cons(hd("c"), "skipped")))))})
# 3b a search tree over the positions: tree.0(v) is a leaf, tree.1(<m, left, right>) has the positions below m on the left.
# Built bottom up from n leaves: a row of <least position, tree> is halved until one is left.
def node(m, a, b): return ("case", "tree", 1, ("tup", m, a, b))
TREE_OPS = {
    "read": (("t", "i"), ("of", "t", "tree", {0: ("v", "v"), 1: ("c", ("of", ("cmp", "i", ("get", "c", L(0))), "order",
             {0: ("_", ("call", "read", ("get", "c", L(1)), "i"))}, ("call", "read", ("get", "c", L(2)), "i")))}, None)),
    # going down with the way back on a list, so that no call waits: side.0(c) came from the left of c
    "change": (("t", "i", "v"), ("call", "down", "t", "i", "v", L(NIL))),
    "down": (("t", "i", "v", "way"), ("of", "t", "tree", {0: ("_", ("call", "up", ("case", "tree", 0, "v"), "way")),
             1: ("c", ("of", ("cmp", "i", ("get", "c", L(0))), "order",
             {0: ("_", ("call", "down", ("get", "c", L(1)), "i", "v", cons(("case", "side", 0, "c"), "way")))},
             ("call", "down", ("get", "c", L(2)), "i", "v", cons(("case", "side", 1, "c"), "way"))))}, None)),
    "up": (("t", "way"), match("way", "t", "w", ("call", "up", ("of", hd("w"), "side", {
             0: ("c", node(("get", "c", L(0)), "t", ("get", "c", L(2)))),
             1: ("c", node(("get", "c", L(0)), ("get", "c", L(1)), "t"))}, None), tl("w"))))}
def direct(ops):  # the same change with calls that wait: cheaper, but its record is longer
    d = {k: v for k, v in ops.items() if k == "read"}
    d["change"] = (("t", "i", "v"), ("of", "t", "tree", {0: ("_", ("case", "tree", 0, "v")), 1: ("c", ("of", ("cmp", "i", ("get", "c", L(0))), "order",
        {0: ("_", node(("get", "c", L(0)), ("call", "change", ("get", "c", L(1)), "i", "v"), ("get", "c", L(2))))},
        node(("get", "c", L(0)), ("get", "c", L(1)), ("call", "change", ("get", "c", L(2)), "i", "v"))))}, None))
    return d
TREE_BUILD = {
    "zeros": (("i", "acc"), iszero("i", "acc", ("let", "k", ("sub", "i", L(1)), ("call", "zeros", "k", cons(("tup", "k", L(K("tree", 0, 0))), "acc"))))),
    "grow": (("row",), match("row", L(K("tree", 0, 0)), "c", match(tl("c"), ("get", hd("c"), L(1)), "_", ("call", "grow", ("call", "rev", ("call", "halve", "row", L(NIL)), L(NIL)))))),
    "halve": (("row", "acc"), match("row", "acc", "c", ("let", "a", hd("c"), match(tl("c"), cons("a", "acc"), "d", ("let", "b", hd("d"),
        ("call", "halve", tl("d"), cons(("tup", ("get", "a", L(0)), node(("get", "b", L(0)), ("get", "a", L(1)), ("get", "b", L(1)))), "acc"))))))),
    "rev": rev}
TCH = {"list": 2, "tree": 2, "side": 2}
GROW = lambda n: ("call", "grow", ("call", "zeros", n, L(NIL)))
TAB_TREE = table(GROW, {**TREE_OPS, **TREE_BUILD})
TAB_TREE2 = table(GROW, {**direct(TREE_OPS), **TREE_BUILD})

# 3c the same tree without a stored least position. The way to a position is looked up in a constant of the program:
# WAYS holds for each position below 2^k the list of its turns. The program's text grows with 2^k and serves no more.
def ways(k):
    level = [NIL]
    for _ in range(k): level = [K("list", 1, (K("side", b, UNIT), p)) for b in (0, 1) for p in level]
    return tuple(level)
def pair_node(a, b): return ("case", "tree", 1, ("tup", a, b))
def turn(p, left, right): return ("of", hd(p), "side", {0: ("_", left), 1: ("_", right)}, None)
def ways_table(n):
    k = max(1, (n - 1).bit_length())
    zero = K("tree", 0, 0)
    for _ in range(k): zero = K("tree", 1, (zero, zero))
    return table(lambda _: L(zero), {
        "read": (("t", "i"), ("call", "seek", "t", ("get", L(ways(k)), "i"))),
        "seek": (("t", "p"), ("of", "t", "tree", {0: ("v", "v"), 1: ("c", match("p", L(0), "q",
                ("call", "seek", turn("q", ("get", "c", L(0)), ("get", "c", L(1))), tl("q"))))}, None)),
        "change": (("t", "i", "v"), ("call", "put", "t", ("get", L(ways(k)), "i"), "v")),
        "put": (("t", "p", "v"), ("of", "t", "tree", {0: ("_", ("case", "tree", 0, "v")), 1: ("c", match("p", "t", "q",
                turn("q", pair_node(("call", "put", ("get", "c", L(0)), tl("q"), "v"), ("get", "c", L(1))),
                          pair_node(("get", "c", L(0)), ("call", "put", ("get", "c", L(1)), tl("q"), "v")))))}, None))})

# 4 sort a tuple of n numbers. The runs wait in a row whose k-th place holds none or a run of 2^k numbers, as in
# counting in binary, so that no length is ever compared. A merge turns the direction, so up/down alternate by place.
def merge(name, first):  # takes the number for which cmp(a,b) is not `first`'s rival: 'up' lists take the smaller
    take_a = ("call", name, tl("a"), "ys", cons("x", "acc")); take_b = ("call", name, "xs", tl("b"), cons("y", "acc"))
    return (("xs", "ys", "acc"), match("xs", ("call", "rev", "ys", "acc"), "a", match("ys", ("call", "rev", "xs", "acc"), "b",
        ("let", "x", hd("a"), ("let", "y", hd("b"), ("of", ("cmp", "x", "y"), "order", {first: ("_", take_a)}, take_b))))))
def opt(x): return ("case", "option", 1, x)
def insert(me, other, mg):
    return (("run", "row"), match("row", cons(opt("run"), L(NIL)), "c", ("of", hd("c"), "option", {
        0: ("_", cons(opt("run"), tl("c"))),
        1: ("r", cons(L(K("option", 0, UNIT)), ("call", other, ("call", mg, "r", "run", L(NIL)), tl("c"))))}, None)))
def collect(me, other, mg):  # have: what was gathered so far, in the direction of this place; the result goes up
    turned = lambda e: ("call", "rev", e, L(NIL))
    return (("row", "have"), match("row", "have" if me == "colU" else turned("have"), "c",
        ("call", other, tl("c"), ("of", hd("c"), "option", {0: ("_", turned("have")), 1: ("r", ("call", mg, "r", "have", L(NIL)))}, None))))
SORT = {"main": (("t",), ("call", "colU", ("call", "fill", "t", ("len", "t"), L(NIL)), L(NIL))),
        "fill": (("t", "i", "row"), iszero("i", "row", ("let", "k", ("sub", "i", L(1)),
             ("call", "fill", "t", "k", ("call", "insU", cons(("get", "t", "k"), L(NIL)), "row"))))),
        "insU": insert("insU", "insD", "mUp"), "insD": insert("insD", "insU", "mDown"),
        "mUp": merge("mUp", 0), "mDown": merge("mDown", 2), "rev": rev,
        "colU": collect("colU", "colD", "mUp"), "colD": collect("colD", "colU", "mDown")}
def sort_input(n): r = random.Random(n); return tuple(r.randrange(n * n) for _ in range(n))
def rng(n): return list(range(1, n + 1))

PROGRAMS = {
  "sum-list": (SUM, CH, lambda n: n, lambda n: n * (n + 1) // 2),
  "reverse-list": (REVERSE, CH, lambda n: deep(rng(n)), lambda n: deep(rng(n)[::-1])),
  "table-list": (TAB_LIST, CH, table_input, table_answer),
  "table-tree": (TAB_TREE, TCH, table_input, table_answer),
  "table-tree-waiting": (TAB_TREE2, TCH, table_input, table_answer),
  "table-tree-ways": (ways_table, TCH, table_input, table_answer),
  "sort-merge": (SORT, CH, sort_input, lambda n: deep(sorted(sort_input(n)))),
}
def show(v):
    out, st = [], [v]
    while st:
        x = st.pop()
        if type(x) is str: out.append(x)
        elif type(x) is int: out.append(str(x))
        elif type(x) is K: out.append(f"{x.choice}.{x.j}("); st += [")", x.value]
        else:
            out.append("⟨"); st.append("⟩")
            for k in range(len(x) - 1, -1, -1):
                st.append(x[k])
                if k: st.append(",")
    return "".join(out)

# ---- with put (profile x-put-pair)
def put(t, i, v): return ("put", t, i, v)
EMPTY = L(())
UP = L(1)
def push(t, v): return put(t, ("len", t), v)          # one more member at the end
TAB_PUT = table(lambda n: ("call", "zeros", n, EMPTY), {"zeros": (("i", "t"), iszero("i", "t", ("call", "zeros", ("sub", "i", L(1)), push("t", L(0)))))})
TAB_PUT["writes"] = (("t", "ws"), match("ws", "t", "c", ("let", "w", hd("c"), ("call", "writes", put("t", ("get", "w", L(0)), ("get", "w", L(1))), tl("c")))))
TAB_PUT["reads"] = (("t", "qs", "s"), match("qs", "s", "c", ("call", "reads", "t", tl("c"), ("add", "s", ("get", "t", hd("c"))))))
SUM_PUT = {"main": (("n",), ("call", "total", ("call", "upto", L(0), "n", EMPTY), "n", L(0))),
  "upto": (("i", "n", "t"), ("of", ("cmp", "i", "n"), "order", {0: ("_", ("let", "k", ("add", "i", UP), ("call", "upto", "k", "n", put("t", "i", "k"))))}, "t")),
  "total": (("t", "i", "s"), iszero("i", "s", ("let", "k", ("sub", "i", L(1)), ("call", "total", "t", "k", ("add", "s", ("get", "t", "k"))))))}
REV_PUT = {"main": (("t",), ("call", "rev", "t", ("len", "t"), EMPTY)),
  "rev": (("t", "i", "out"), iszero("i", "out", ("let", "j", ("sub", "i", L(1)), ("call", "rev", "t", "j", push("out", ("get", "t", "j"))))))}
WITH_PUT = {
  "sum-put": (SUM_PUT, CH, lambda n: n, lambda n: n * (n + 1) // 2),
  "reverse-put": (REV_PUT, CH, lambda n: tuple(rng(n)), lambda n: tuple(rng(n)[::-1])),
  "table-put": (TAB_PUT, CH, table_input, table_answer),
}

"""The author's programs, written again as expressions, and the reviewer's own."""
from mini import *
L, T, l = lambda v: ("lit", v), lambda *a: ("tup", list(a)), lambda n: ("loc", n)
NIL = case("list", 0)
def cons(a, b): return ("case", "list", 1, T(a, b))
def lst(s):
    r = NIL
    for i in reversed(s): r = case("list", 1, (i, r))
    return r
walk_list = {"d": (["s"], ("of", l("s"), "list", [(0, "e", L(NIL)), (1, "q", cons(("get", l("q"), L(0)), ("call", "d", [("get", l("q"), L(1))])))], None))}
walk_mask = {"d": (["x"], ("of", ("compare", l("x"), L(0)), "order", [(1, "e", L(NIL))],
    ("let", "t", ("sub", l("x"), L(1)), ("let", "i", ("sub", ("width", ("xor", l("x"), l("t"))), L(1)),
     cons(l("i"), ("call", "d", [("and", l("x"), l("t"))]))))))}
old_b = {"d": (["p"], ("call", "b", [l("p"), L(0)])),
         "b": (["p", "j"], ("of", ("compare", ("and", l("p"), L(1)), L(0)), "order",
               [(1, "e", ("call", "b", [("shr", l("p"), L(1)), ("add", l("j"), L(1))]))], l("j")))}
low_x = {"d": (["x"], ("let", "t", ("sub", l("x"), L(1)), ("sub", ("width", ("xor", l("x"), l("t"))), L(1))))}
low_s = {"d": (["x"], ("let", "t", ("sub", l("x"), L(1)), ("sub", ("width", ("and", l("x"), ("xor", l("x"), l("t")))), L(1))))}
low_d = {"d": (["x"], ("low", l("x")))}
# Edition 3 today: the width by doubling. go(x,t,k): t = 2^k, k >= 1; return k at the first x < t.
width_loop = {"d": (["x"], ("call", "go", [l("x"), L(2), L(1)])),
              "go": (["x", "t", "k"], ("of", ("compare", l("x"), l("t")), "order", [(0, "e", l("k"))],
                     ("call", "go", [l("x"), ("add", l("t"), l("t")), ("add", l("k"), L(1))])))}
# Edition 3 today: a mask of n digits walked by a table of 2^n entries. Entry x is k.<members>(tuple of the labels). New cells are formed.
def table_walk(n):
    tab = []
    for x in range(2 ** n):
        s = tuple(i for i in range(n) if x >> i & 1); tab.append(case("k", len(s), s))
    def arm(k):
        e = L(NIL)
        for j in reversed(range(k)): e = cons(("get", l("q"), L(j)), e)
        return (k, "q", e)
    return {"d": (["x"], ("of", ("get", L(tuple(tab)), l("x")), "k", [arm(k) for k in range(n + 1)] , None if n == 8 else L(NIL)))}

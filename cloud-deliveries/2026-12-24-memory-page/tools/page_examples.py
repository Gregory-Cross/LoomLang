"""Every example of the mended PAGE.md: its numbers are read from the page, the program is written here. python3 -B page_examples.py PAGE.md"""
import re, sys
import blind, ocaml, side
from write import program
o = lambda v: ("#", "option", 1, v); O = lambda e: ("c", "option", 1, e); T = lambda *e: ("t", *e); C = lambda f, *e: ("call", f, *e)
i = {"i": (("y",), "y")}; g = {"g": (("y",), ("add", "y", 1))}; m = lambda e, more={}: {"main": (("x",), e), **more}; X = T("x")
go = {"go": [((("option", 1, "v"), "w"), C("go", "v", T("v"))), (("a", "z"), "z")]}
E = [("`⟨⟨x⟩,⟨x⟩⟩`: 1", m(T(X, X)), 7), ("`case o(x) of", m(("of", O("x"), "option", {1: ("p", T("p"))}, 0)), 7), ("`k(⟨x⟩)`, `k(y) = ⟨⟩`", m(C("k", X), {"k": (("y",), T())}), 7),
 ("`g(x)`, g by the one rule", m(C("g", "x"), {"g": [(("y",), C("h", "y"))], "h": (("z",), "z")}), 7), ("`⟨let a = ⟨x⟩ in 0, ⟨x⟩⟩`", m(T(("let", "a", X, 0), X)), 7),
 ("`case x of o(v)", m(("of", "x", "option", {1: ("v", C("i", "v"))}, 0), i), o(7)), ("`⟨⟨x⟩,x⟩[0]`", m(("get", T(X, "x"), 0)), 7),
 ("`k(⟨x⟩)`, by the one rule", m(C("k", X), {"k": [((("option", 1, "v"),), "v")]}), 7), ("`let t = ⟨x,x⟩ in ⟨t,t⟩`", m(("let", "t", T("x", "x"), T("t", "t"))), 7),
 ("`x compare x`", m(("compare", "x", "x")), 7), ("A written `⟨⟩` is formed", m(T()), 7), ("the 0 of 0 shifted left", m(("shl", 0, "x")), 7), ("`(x divmod 2)[0]`", m(("get", ("divmod", "x", 2), 0)), 7),
 ("`⟨x divmod 0, x[0]⟩`", m(T(("divmod", "x", 0), ("get", "x", 0))), 7), ("`let d = (x+1) divmod 0", m(("let", "d", ("divmod", ("add", "x", 1), 0), T())), 7),
 ("`⟨g(x),g(x)⟩`", m(T(C("g", "x"), C("g", "x")), g), 3), ("`g(x)+g(x)`", m(("both", "add", C("g", "x")), g), 3), ("`⟨x,⟨x,i(x)⟩⟩`", m(T("x", T("x", C("i", "x"))), i), 7),
 ("`let a = x in let b = x in x`", m(("let", "a", "x", ("let", "b", "x", "x"))), 7), ("With `i(x)` as its last part", m(("let", "a", "x", ("let", "b", "x", C("i", "x"))), i), 7),
 ("`go(x,x)`, by the rules", m(C("go", "x", "x"), go), o(o(7))), ("`length(⟨x⟩)`", m(("len", X)), 7)]
page, bad = open(sys.argv[1], encoding="utf-8").read(), 0
for key, p, x in E:
    assert page.count(key) == 1, key
    want = re.search(r": (1(?:, \d+\+\d+)*)(?![\d+])", page[page.index(key):])[1].replace("1", "0+1", 1).split(", ")
    d = program(p, x, L=10 ** 6); got = [["%d+%d" % (v + c, k) for v, c, k, _ in f(d)["checks"]] for f in (blind.run, side.a, side.c, ocaml.run)]
    if any(q != want for q in got): bad += 1; print("DIFFERENT", key, want, got)
print(len(E), "examples of the page,", bad, "different")

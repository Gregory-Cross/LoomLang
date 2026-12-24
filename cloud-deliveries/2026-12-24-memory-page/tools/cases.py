import json
import blind, ocaml, side
from write import program
o = lambda v: ("#", "option", 1, v); T = lambda *e: ("t", *e); C = lambda f, *e: ("call", f, *e)
P = {"a": ({"main": (("x",), ("let", "t", T("x"), T(C("i", "t"), "t"))), "i": (("y",), "y")}, 7, 99),
 "b": ({"main": (("x",), C("p", "x", T("x"))), "p": [((("option", 1, "v"), "w"), C("q", "v", "w")), (("a", "z"), "z")], "q": (("a", "b"), C("p", "a", T("b")))}, o(o(7)), 99),
 "c": ({"main": (("x",), ("let", "d", ("divmod", "x", 2), T(("get", "d", 1), "d")))}, 7, 99),
 "d": ({"main": (("x",), ("add", ("shl", 0, "x"), 1))}, 7, 2),
 "e": ({"main": (("x",), ("let", "t", T("x"), C("k", "t", T("t")))), "k": [((("option", 1, "v"), "w"), "v")]}, 7, 99)}
for n, (p, x, L) in P.items():
    d = program(p, x, L=L); r = ocaml.run(d); b = blind.run(d)
    assert r["checks"] == json.loads(json.dumps(b["checks"]))
    print(n, ["%d+%d" % (v + c, g) for v, c, g, _ in r["checks"]], r["largest_alive"], json.dumps(r["end"]))

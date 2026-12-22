"""Small programs whose names can be resolved wrongly and still stay in scope, with the right answer worked out by hand.

Two resolvers that agree can share a mistake. So each is tested against these answers, not against the other. TREES has,
for each kind of name, a program, its resolved tree and its result. The twin differs in one written name, and so in one
place of the tree and in the result. No answer here was taken from a program. REFUSED has names with no meaning or two.

Pool: n = 5, m = 7, z = 0. A tree is that of P2-2; for P2-1 the form ("root", r) is r alone. Sites are in written order.
"""

BOTH, E3 = ("P2-1", "P2-2"), ("P2-2",)


def local(name):
    return ["local", name]


def plain(parameters, root, **sites):
    return dict(parameters=parameters, root=root, sites=sites)


def ruled(parameters, rules, **sites):
    return dict(parameters=parameters, rules=[dict(patterns=p, body=b) for p, b in rules], sites=sites)


def var(x):
    return ["var", x]


N, M = ["literal", "n"], ["literal", "m"]
P = local("d.p")
CALL_F = plain(["p"], "s", s=["call", "f", ["u"]], u=P)
CALL_F_TREE = ("d", ("p",), ("root", 0), (("s", ("call", 1, (1,))), ("u", ("local", "param", 0))))
A = ("var", "x")

# kind, versions, declarations, input, entry, definitions, tree (entry, definitions), result,
# and the twin: where the program changes and to what, where the tree changes and to what, the result. Or None.
TREES = (
    ("a parameter or a let", BOTH, [], "5", "d",
     dict(d=plain(["p"], "s", s=["let", "i", "b"], i=["tuple", []], b=P)),
     (0, (("d", ("p",), ("root", 0), (("s", ("let", 1, 2)), ("i", ("tuple", ())), ("b", ("local", "param", 0)))),)),
     "5",
     (("d", "sites", "b"), local("d.s"), (1, 0, 3, 2, 1), ("local", "let", 0), "()")),
    ("one of two parameters", BOTH, [], "5", "d",
     dict(d=plain(["p"], "s", s=["call", "f", ["u", "v"]], u=P, v=M), f=plain(["q", "r"], "t", t=local("f.q"))),
     (0, (("d", ("p",), ("root", 0), (("s", ("call", 1, (1, 2))), ("u", ("local", "param", 0)), ("v", ("literal", "m")))),
          ("f", ("q", "r"), ("root", 0), (("t", ("local", "param", 0)),)))),
     "5",
     (("f", "sites", "t"), local("f.r"), (1, 1, 3, 0, 1), ("local", "param", 1), "7")),
    ("a let inside a let", BOTH, [], "5", "d",
     dict(d=plain(["p"], "s", b=local("d.s"), t=["let", "c", "b"], s=["let", "a", "t"], a=N, c=M)),
     (0, (("d", ("p",), ("root", 2), (("b", ("local", "let", 2)), ("t", ("let", 4, 0)), ("s", ("let", 3, 1)),
                                      ("a", ("literal", "n")), ("c", ("literal", "m")))),)),
     "5",
     (("d", "sites", "b"), local("d.t"), (1, 0, 3, 0, 1), ("local", "let", 1), "7")),
    ("a called definition", BOTH, [], "5", "d",
     dict(g=plain(["q"], "t", t=M), d=plain(["p"], "s", s=["call", "f", ["u"]], u=P), f=plain(["q"], "t", t=local("f.q"))),
     (1, (("g", ("q",), ("root", 0), (("t", ("literal", "m")),)),
          ("d", ("p",), ("root", 0), (("s", ("call", 2, (1,))), ("u", ("local", "param", 0)))),
          ("f", ("q",), ("root", 0), (("t", ("local", "param", 0)),)))),
     "5",
     (("d", "sites", "s"), ["call", "g", ["u"]], (1, 1, 3, 0, 1), ("call", 0, (1,)), "7")),
    ("the entry", BOTH, [], "5", "d",
     dict(e=plain(["p"], "t", t=M), d=plain(["p"], "s", s=P)),
     (1, (("e", ("p",), ("root", 0), (("t", ("literal", "m")),)), ("d", ("p",), ("root", 0), (("s", ("local", "param", 0)),)))),
     "5",
     ((), "e", (0,), 0, "7")),
    ("the order of fields", BOTH, [], "5", "d",
     dict(d=plain(["p"], "s", s=["get", "t", "i"], t=["tuple", ["u", "v"]], u=P, v=M, i=["literal", "z"])),
     (0, (("d", ("p",), ("root", 0), (("s", ("get", 1, 4)), ("t", ("tuple", (2, 3))), ("u", ("local", "param", 0)),
                                      ("v", ("literal", "m")), ("i", ("literal", "z")))),)),
     "5",
     (("d", "sites", "t"), ["tuple", ["v", "u"]], (1, 0, 3, 1, 1), ("tuple", (3, 2)), "7")),
    ("a literal", BOTH, [], "5", "d",
     dict(d=plain(["p"], "s", s=N)),
     (0, (("d", ("p",), ("root", 0), (("s", ("literal", "n")),)),)),
     "5",
     (("d", "sites", "s"), M, (1, 0, 3, 0, 1), ("literal", "m"), "7")),
    ("the sides of a comparison", E3, [], "5", "d",
     dict(d=plain(["p"], "s", s=["prim", "compare", ["u", "v"]], u=P, v=M)),
     (0, (("d", ("p",), ("root", 0), (("s", ("compare", 1, 2)), ("u", ("local", "param", 0)), ("v", ("literal", "m")))),)),
     "order.0(())",
     (("d", "sites", "s"), ["prim", "compare", ["v", "u"]], (1, 0, 3, 0, 1), ("compare", 2, 1), "order.2(())")),
    ("one site on both sides", E3, [], "5", "d",
     dict(d=plain(["p"], "s", s=["prim", "compare", ["u", "u"]], u=P)),
     (0, (("d", ("p",), ("root", 0), (("s", ("compare", 1, 1)), ("u", ("local", "param", 0)))),)),
     "order.1(())", None),
    ("the choice of a constructor", E3, [["a", 1], ["b", 1]], "5", "d",
     dict(d=plain(["p"], "s", s=["case", "a", 0, "u"], u=P)),
     (0, (("d", ("p",), ("root", 0), (("s", ("case", "a", 0, 1)), ("u", ("local", "param", 0)))),)),
     "a.0(5)",
     (("d", "sites", "s"), ["case", "b", 0, "u"], (1, 0, 3, 0, 1), ("case", "b", 0, 1), "b.0(5)")),
    ("the number of a constructor", E3, [["a", 2]], "5", "d",
     dict(d=plain(["p"], "s", s=["case", "a", 0, "u"], u=P)),
     (0, (("d", ("p",), ("root", 0), (("s", ("case", "a", 0, 1)), ("u", ("local", "param", 0)))),)),
     "a.0(5)",
     (("d", "sites", "s"), ["case", "a", 1, "u"], (1, 0, 3, 0, 1), ("case", "a", 1, 1), "a.1(5)")),
    ("the choice of an analysis", E3, [["a", 1], ["b", 1]], "a.0(5)", "d",
     dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[0, "v"]], "w"], u=P, v=N, w=M)),
     (0, (("d", ("p",), ("root", 0), (("s", ("case_of", 1, "a", ((0, 2),), (3,))), ("u", ("local", "param", 0)),
                                      ("v", ("literal", "n")), ("w", ("literal", "m")))),)),
     "5",
     (("d", "sites", "s"), ["case_of", "u", "b", [[0, "v"]], "w"], (1, 0, 3, 0, 1), ("case_of", 1, "b", ((0, 2),), (3,)),
      "none: the subject is outside b")),
    ("the arm of an inner or an outer analysis", E3, [["a", 1]], "a.0(a.0(5))", "d",
     dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[0, "t"]], "w"], u=P, t=["case_of", "c", "a", [[0, "v"]], "x"],
                  c=local("d.s.b0"), v=local("d.s.b0"), x=M, w=M)),
     (0, (("d", ("p",), ("root", 0), (("s", ("case_of", 1, "a", ((0, 2),), (6,))), ("u", ("local", "param", 0)),
                                      ("t", ("case_of", 3, "a", ((0, 4),), (5,))), ("c", ("local", "arm", 0, 0)),
                                      ("v", ("local", "arm", 0, 0)), ("x", ("literal", "m")), ("w", ("literal", "m")))),)),
     "a.0(5)",
     (("d", "sites", "v"), local("d.t.b0"), (1, 0, 3, 4, 1), ("local", "arm", 2, 0), "5")),
    ("an arm by its place, not its number", E3, [["a", 2]], "a.0(5)", "d",
     dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[1, "g"], [0, "v"]], None], u=P, g=M, v=local("d.s.b1"))),
     (0, (("d", ("p",), ("root", 0), (("s", ("case_of", 1, "a", ((1, 2), (0, 3)), ())), ("u", ("local", "param", 0)),
                                      ("g", ("literal", "m")), ("v", ("local", "arm", 0, 1)))),)),
     "5",
     (("d", "sites", "v"), P, (1, 0, 3, 3, 1), ("local", "param", 0), "a.0(5)")),
    ("a rule variable by its place", E3, [], "5", "d",
     dict(d=plain(["p"], "s", s=["call", "f", ["u", "v"]], u=P, v=M),
          f=ruled(["q", "r"], [([var("x"), var("y")], "t")], t=local("f.r0.x"))),
     (0, (("d", ("p",), ("root", 0), (("s", ("call", 1, (1, 2))), ("u", ("local", "param", 0)), ("v", ("literal", "m")))),
          ("f", ("q", "r"), ("rules", (((A, ("var", "y")), 0),)), (("t", ("local", "rule", 0, 0)),)))),
     "5",
     (("f", "sites", "t"), local("f.r0.y"), (1, 1, 3, 0, 1), ("local", "rule", 0, 1), "7")),
    ("a rule variable inside patterns", E3, [["a", 1], ["b", 1]], "a.0(b.0(5))", "d",
     dict(d=plain(["p"], "s", s=["call", "f", ["v", "u"]], u=P, v=M),
          f=ruled(["q", "r"], [([var("y"), ["con", "a", 0, [["con", "b", 0, [var("x")]]]]], "t")], t=local("f.r0.x"))),
     (0, (("d", ("p",), ("root", 0), (("s", ("call", 1, (2, 1))), ("u", ("local", "param", 0)), ("v", ("literal", "m")))),
          ("f", ("q", "r"), ("rules", (((("var", "y"), ("con", "a", 0, (("con", "b", 0, (A,)),))), 0),)),
           (("t", ("local", "rule", 0, 1)),)))),
     "5",
     (("f", "sites", "t"), local("f.r0.y"), (1, 1, 3, 0, 1), ("local", "rule", 0, 0), "7")),
    ("one variable name in two rules", E3, [["a", 1]], "5", "d",
     dict(d=CALL_F, f=ruled(["q"], [([["con", "a", 0, [var("x")]]], "g"), ([var("x")], "t")], t=local("f.r1.x"), g=local("f.r0.x"))),
     (0, (CALL_F_TREE,
          ("f", ("q",), ("rules", (((("con", "a", 0, (A,)),), 1), ((A,), 0))),
           (("t", ("local", "rule", 1, 0)), ("g", ("local", "rule", 0, 0)))))),
     "5", None),
    ("the choice in a pattern", E3, [["a", 1], ["b", 1]], "a.0(5)", "d",
     dict(d=CALL_F, f=ruled(["q"], [([["con", "a", 0, [var("x")]]], "t")], t=local("f.r0.x"))),
     (0, (CALL_F_TREE, ("f", ("q",), ("rules", (((("con", "a", 0, (A,)),), 0),)), (("t", ("local", "rule", 0, 0)),)))),
     "5",
     (("f", "rules", 0, "patterns", 0), ["con", "b", 0, [var("x")]], (1, 1, 2, 1, 0, 0, 0), ("con", "b", 0, (A,)),
      "none: an unmatched call")),
    ("a rule variable with the name of a parameter", E3, [], "5", "d",
     dict(d=CALL_F, f=ruled(["q"], [([var("q")], "t")], t=local("f.r0.q"))),
     (0, (CALL_F_TREE, ("f", ("q",), ("rules", (((("var", "q"),), 0),)), (("t", ("local", "rule", 0, 0)),)))),
     "5", None),
    # f.r0.b0 is a rule variable's name here and an arm's name in the next program. The scope decides.
    ("r0.b0, a rule variable", E3, [["a", 2]], "a.1(5)", "d",
     dict(d=CALL_F, f=ruled(["q"], [([var("b0")], "r0")], r0=["case_of", "u", "a", [[0, "v"]], "w"], u=local("f.r0.b0"),
                            v=M, w=local("f.r0.b0"))),
     (0, (CALL_F_TREE,
          ("f", ("q",), ("rules", (((("var", "b0"),), 0),)),
           (("r0", ("case_of", 1, "a", ((0, 2),), (3,))), ("u", ("local", "rule", 0, 0)), ("v", ("literal", "m")),
            ("w", ("local", "rule", 0, 0)))))),
     "a.1(5)", None),
    ("r0.b0, an arm", E3, [["a", 1]], "a.0(5)", "d",
     dict(d=plain(["p"], "r0", r0=["case_of", "u", "a", [[0, "v"]], None], u=P, v=local("d.r0.b0"))),
     (0, (("d", ("p",), ("root", 0), (("r0", ("case_of", 1, "a", ((0, 2),), ())), ("u", ("local", "param", 0)),
                                      ("v", ("local", "arm", 0, 0)))),)),
     "5",
     (("d", "sites", "v"), P, (1, 0, 3, 2, 1), ("local", "param", 0), "a.0(5)")),
)

ID = plain(["p"], "s", s=P)
REFUSED = (
    ("a let read in its own initializer", BOTH, dict(d=plain(["p"], "s", s=["let", "i", "b"], i=local("d.s"), b=P))),
    ("a parameter of another definition", BOTH, dict(d=CALL_F, f=plain(["q"], "t", t=P))),
    ("another definition's parameter with the name of its own", BOTH, dict(d=CALL_F, f=plain(["p"], "t", t=P))),
    ("a name that nothing binds", BOTH, dict(d=plain(["p"], "s", s=local("d.q")))),
    ("a name without its definition", BOTH, dict(d=plain(["p"], "s", s=local("p")))),
    ("an unknown definition", BOTH, dict(d=CALL_F)),
    ("a call with too few arguments", BOTH, dict(d=CALL_F, f=plain(["q", "r"], "t", t=N))),
    ("a call without arguments", BOTH, dict(d=plain(["p"], "s", s=["call", "f", []]), f=plain([], "t", t=N))),
    ("a site under two parents", BOTH, dict(d=plain(["p"], "s", s=["tuple", ["u", "u"]], u=P))),
    ("a site under itself", BOTH, dict(d=plain(["p"], "s", s=["tuple", ["s"]]))),
    ("a site that nothing reaches", BOTH, dict(d=plain(["p"], "s", s=P, u=N))),
    ("a missing child", BOTH, dict(d=plain(["p"], "s", s=["length", "u"]))),
    ("a site named as a parameter", BOTH, dict(d=plain(["p"], "s", s=["length", "p"], p=P))),
    ("a site named entry", BOTH, dict(d=plain(["p"], "entry", entry=P))),
    ("a name with a dot", BOTH, dict(d={**ID, "sites": {"s": ["tuple", ["u.v"]], "u.v": N}})),
    ("two parameters of one name", BOTH, dict(d=ID, f=plain(["q", "q"], "t", t=N))),
    ("an entry with two parameters", BOTH, dict(d=plain(["p", "q"], "s", s=P))),
    ("E3's prim in E2", ("P2-1",), dict(d=plain(["p"], "s", s=["prim", "add", ["u", "v"]], u=P, v=N))),
    ("E3's analysis in E2", ("P2-1",), dict(d=plain(["p"], "s", s=["case_of", "u", "a", [], None], u=P))),
    ("E3's rules in E2", ("P2-1",), dict(d=ID, f=ruled(["q"], []))),
    ("E2's add in E3", E3, dict(d=plain(["p"], "s", s=["add", "u", "v"], u=P, v=N))),
    ("an unknown primitive", E3, dict(d=plain(["p"], "s", s=["prim", "divmod", ["u", "v"]], u=P, v=N))),
    ("a shared side with a second parent", E3,
     dict(d=plain(["p"], "s", s=["tuple", ["t", "u"]], t=["prim", "add", ["u", "u"]], u=P))),
    ("an arm read in the subject", E3, dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[0, "v"]], None], u=local("d.s.b0"), v=N))),
    ("an arm read in the else", E3, dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[0, "v"]], "w"], u=P, v=N, w=local("d.s.b0")))),
    ("an arm read in another arm", E3,
     dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[0, "v"], [1, "w"]], None], u=P, v=N, w=local("d.s.b0")))),
    ("an arm by its number", E3, dict(d=plain(["p"], "s", s=["case_of", "u", "a", [[1, "v"]], None], u=P, v=local("d.s.b1")))),
    ("a parameter in a ruled body", E3, dict(d=ID, f=ruled(["q"], [([var("x")], "t")], t=local("f.q")))),
    ("a variable of another rule", E3, dict(d=ID, f=ruled(["q"], [([var("x")], "g"), ([var("y")], "t")], g=N, t=local("f.r0.x")))),
    ("r0.b0 with both meanings in scope", E3,
     dict(d=ID, f=ruled(["q"], [([var("b0")], "r0")], r0=["case_of", "u", "a", [[0, "v"]], None], u=N, v=local("f.r0.b0")))),
    ("a body under two rules", E3, dict(d=ID, f=ruled(["q"], [([var("x")], "t"), ([var("x")], "t")], t=N))),
    ("a constructor pattern with two parts", E3, dict(d=ID, f=ruled(["q"], [([["con", "a", 0, [var("x"), var("y")]]], "t")], t=N))),
    ("an entry with rules", E3, dict(d=ruled(["p"], [([var("x")], "t")], t=N))),
)
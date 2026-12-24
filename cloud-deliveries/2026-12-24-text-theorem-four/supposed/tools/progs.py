"""My programs with calls. DOCS: name -> (document, inputs to try)."""
import own
L = lambda n: ["local", n]
O = ["literal", "one"]
def doc(defs, x=3):
    d = own.doc({k: dict(parameters=p, root=r, sites=s) for k, (p, r, s) in defs.items()}, dict(one=1, zero=0, two=2, e=["tuple", []]), x)
    d["selection"] = ["main", "entry", 1]; return d
less = lambda f, v="n": {"t": ["prim", "compare", ["t1", "t2"]], "t1": L(f + "." + v), "t2": O}
dec = lambda f, v="n": {"m": ["prim", "sub", ["m1", "m2"]], "m1": L(f + "." + v), "m2": O}
A = {}
A["mutual"] = doc(dict(
    main=(["x"], "r", {"r": ["call", "even", ["a", "b"]], "a": L("main.x"), "b": O}),
    even=(["n", "s"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less("even"), "z": L("even.s"), "j": ["call", "odd", ["w", "m"]], **dec("even"),
          "w": ["prim", "add", ["w1", "w2"]], "w1": L("even.s"), "w2": O}),
    odd=(["s", "n"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less("odd"), "z": L("odd.s"), "j": ["tuple", ["c", "u"]], "c": ["call", "even", ["m", "v"]], **dec("odd"),
         "v": L("odd.s"), "u": L("odd.n")})))
A["sum"] = doc(dict(  # recursion that isn't in last place
    main=(["x"], "r", {"r": ["call", "f", ["a"]], "a": L("main.x")}),
    f=(["n"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less("f"), "z": ["literal", "zero"], "j": ["prim", "add", ["c", "u"]], "c": ["call", "f", ["m"]], **dec("f"), "u": L("f.n")})))
A["ackish"] = doc(dict(  # a jump whose argument is a call of the same definition
    main=(["x"], "r", {"r": ["call", "f", ["a", "o"]], "a": L("main.x"), "o": O}),
    f=(["n", "acc"], "k", {"k": ["case_of", "t", "order", [[1, "z"], [0, "y"]], "j"], **less("f"), "z": L("f.acc"), "y": L("f.acc"), "j": ["call", "f", ["m", "w"]], **dec("f"),
        "w": ["prim", "add", ["w1", "w2"]], "w1": ["call", "f", ["u", "v"]], "u": O, "v": L("f.acc"), "w2": O})))
A["swap"] = doc(dict(  # a jump of three arguments that turns them round
    main=(["x"], "r", {"r": ["call", "f", ["a", "b", "c"]], "a": L("main.x"), "b": O, "c": ["literal", "two"]}),
    f=(["n", "p", "q"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less("f"), "z": ["tuple", ["z1", "z2"]], "z1": L("f.p"), "z2": L("f.q"),
        "j": ["call", "f", ["m", "j1", "j2"]], **dec("f"), "j1": L("f.q"), "j2": L("f.p")})))
A["letjump"] = doc(dict(  # a jump with variables of a let and of an arm still there, and a jump on each of two paths
    main=(["x"], "r", {"r": ["let", "q", "s"], "q": ["call", "f", ["a", "b"]], "a": L("main.x"), "b": O, "s": ["tuple", ["s1", "s2"]], "s1": L("main.r"), "s2": L("main.r")}),
    f=(["n", "p"], "g", {"g": ["let", "m", "k"], **dec("f"), "k": ["case_of", "t", "order", [[0, "z"], [1, "i"]], "j"], **less("f"), "z": L("f.p"),
        "i": ["call", "f", ["i1", "i2"]], "i1": L("f.g"), "i2": L("f.k.b1"), "j": ["let", "h", "l"], "h": ["prim", "add", ["h1", "h2"]], "h1": L("f.p"), "h2": L("f.n"),
        "l": ["call", "f", ["l1", "l2"]], "l1": L("f.g"), "l2": L("f.j")})))
A["inner"] = doc(dict(  # calls in arguments of calls, a choice in an argument, and a choice whose subject and arm are calls
    main=(["x"], "r", {"r": ["call", "g", ["a", "b", "c"]], "a": ["call", "f", ["a1"]], "a1": ["call", "f", ["a2"]], "a2": L("main.x"), "b": ["case_of", "b1", "order", [[0, "b2"], [1, "b7"], [2, "b3"]], None],
        "b1": ["prim", "compare", ["b4", "b5"]], "b4": L("main.x"), "b5": ["literal", "two"], "b2": ["call", "f", ["b6"]], "b6": O, "b7": O, "b3": L("main.b.b2"), "c": L("main.x")}),
    f=(["q"], "r", {"r": ["prim", "add", ["a", "b"]], "a": L("f.q"), "b": ["literal", "two"]}),
    g=(["p", "q", "s"], "r", {"r": ["case_of", "t", "order", [[0, "u"]], "v"], "t": ["prim", "compare", ["t1", "t2"]], "t1": L("g.p"), "t2": ["call", "f", ["t3"]], "t3": L("g.s"),
        "u": ["tuple", ["u1", "u2"]], "u1": L("g.q"), "u2": L("g.r.b0"), "v": ["call", "f", ["v1"]], "v1": L("g.p")})))
A["entryjumps"] = doc(dict(
    main=(["n"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less("main"), "z": O, "j": ["call", "main", ["m"]], **dec("main")})))
A["entrycalls"] = doc(dict(  # `root` and `definition_0`; the second jumps too
    main=(["n"], "k", {"k": ["case_of", "t", "order", [[0, "z"], [1, "i"]], "j"], **less("main"), "z": O, "i": ["prim", "add", ["i1", "i2"]], "i1": ["call", "main", ["i3"]], "i3": ["literal", "zero"], "i2": O,
        "j": ["call", "main", ["m"]], **dec("main")})))
A["nestself"] = doc(dict(  # f(f(f(n-1))) with the outermost in last place, the others as arguments of their own kind
    main=(["x"], "r", {"r": ["call", "f", ["a"]], "a": L("main.x")}),
    f=(["n"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less("f"), "z": ["literal", "zero"], "j": ["call", "f", ["c"]], "c": ["call", "f", ["d"]], "d": ["call", "f", ["m"]], **dec("f")})))
A["plain"] = doc(dict(  # multi.py: no choice, so no spare cell
    main=(["x"], "r", {"r": ["call", "f", ["a", "c"]], "a": L("main.x"), "c": ["call", "g", ["o"]], "o": O}),
    f=(["n", "acc"], "k", {"k": ["let", "q", "z"], "q": ["call", "g", ["n1"]], "n1": L("f.n"), "z": ["prim", "add", ["z1", "z2"]], "z1": L("f.k"), "z2": L("f.acc")}),
    g=(["m"], "k", {"k": ["prim", "add", ["a", "a"]], "a": L("g.m")})))
A["fours"] = doc(dict(  # four arguments, let and call among them, with values that differ
    main=(["x"], "r", {"r": ["call", "h", ["a", "b", "c", "d"]], "a": L("main.x"), "b": ["let", "b1", "b2"], "b1": O, "b2": ["call", "g", ["b3", "b4"]], "b3": L("main.b"), "b4": L("main.x"), "c": ["literal", "two"], "d": ["call", "g", ["d1", "d2"]], "d1": L("main.x"), "d2": O}),
    g=(["m", "o"], "k", {"k": ["tuple", ["a", "b"]], "a": L("g.o"), "b": L("g.m")}),
    h=(["p", "q", "s", "t"], "k", {"k": ["tuple", ["a", "b", "c", "d", "e"]], "a": L("h.t"), "b": L("h.s"), "c": L("h.q"), "d": L("h.p"), "e": ["call", "g", ["e1", "e2"]], "e1": L("h.q"), "e2": L("h.p")})))
def deep(n, tail=False):
    """a chain of n definitions below the entry, the last one a loop by jumps if tail"""
    D = dict(main=(["x"], "r", {"r": ["call", "f1", ["a"]], "a": L("main.x")}))
    for k in range(1, n + 1):
        f = "f%d" % k
        D[f] = (["n"], "r", {"r": ["call", "f%d" % (k + 1), ["a"]], "a": L(f + ".n")}) if k < n else (["n"], "k", {"k": ["case_of", "t", "order", [[0, "z"]], "j"], **less(f), "z": O, "j": ["call", f, ["m"]], **dec(f)}) if tail else (["n"], "r", {"r": L(f + ".n")})
    return doc(D)

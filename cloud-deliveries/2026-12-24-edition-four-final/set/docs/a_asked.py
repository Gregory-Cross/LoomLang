# What the card asks for by name. (The three about the depth of calls stand in c_compiled.py.)
P, L = ["local", "d.p"], (lambda x: ["literal", x])
prim = lambda op, x, y: ["prim", op, [x, y]]
R = ("d", "r", 1)

doc("equal-value-formed-twice", "two products with equal contents are two values with two names, and are equal all the same (E4-c)",
    {"r": ["tuple", ["m", "n", "c"]], "m": prim("mul", "a", "a"), "n": prim("mul", "a2", "a2"), "c": prim("compare", "m2", "n2"),
     "m2": prim("mul", "a3", "a3"), "n2": prim("mul", "a4", "a4"), "a": P, "a2": P, "a3": P, "a4": P}, {"x": 3}, paid())

doc("zero-computed-beside-zero-of-pool", "a formed zero and the standing zero in one tuple, then compared: two names, one number (E4-c)",
    {"r": ["tuple", ["s", "z", "c"]], "s": prim("shr", "a", "b"), "z": L("z"), "c": prim("compare", "s2", "z2"), "s2": prim("xor", "a2", "a3"), "z2": L("z"), "a": P, "b": P, "a2": P, "a3": P},
    {"x": 3, "z": 0}, paid())

doc("number-compared-with-itself", "one site in both places of `compare`: read twice, two visits, order.1, both ranges down to 0 (E4-b)",
    {"r": prim("compare", "a", "a"), "a": P}, {"x": 5}, paid())

doc("formed-compared-with-itself", "one site that forms, in both places of `compare`: two values, equal contents (E4-b, E4-c)",
    {"r": prim("compare", "m", "m"), "m": prim("or", "a", "a"), "a": P}, {"x": 5}, paid())

for n, used in (("empty-tuple-used-as-constant", True), ("empty-tuple-in-pool-not-used", False)):
    doc(n, "the empty tuple stands in the pool and " + ("a literal names it: every payload of a comparison has its label" if used else "nothing uses it: the built-in one keeps its own name, also as payload of a comparison and in the admitted none") + " (E4-c)",
        {"r": ["tuple", ["c", "e", "w"]], "c": prim("compare", "a", "b"), "e": L("e") if used else L("y"), "w": prim("mul", "a2", "t"), "t": ["tuple", ["b2"]], "a": P, "b": L("y"), "a2": P, "b2": P}, {"x": 5, "y": 6, "e": ["tuple", []]}, paid())

F = lambda body, lit: {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 0, [["var", "v"]]]], "body": "x"}, {"patterns": [["var", "w"]], "body": "y"}], "sites": {"x": ["local", "f.r0.v"], "y": lit}}
doc("rules-that-nobody-calls", "a definition with rules that no site calls: it adds no line, but its literal uses the pool's none, which gives the admitted none its label (E4-c)",
    pool={"x": 5, "n": ["case", "option", 2, 0, "e"], "e": ["tuple", []]}, want=paid(),
    definitions={"d": {"parameters": ["p"], "root": "r", "sites": {"r": prim("mul", "a", "t"), "a": P, "t": ["tuple", ["b"]], "b": P}}, "f": F("x", L("n"))})

doc("rule-that-is-never-tried", "a called definition whose first rule fits, so its second rule, which would fit too, is never tried (E3-c, rules in order)",
    pool={"x": 5, "y": 3}, want=paid(),
    definitions={"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["c"]], "c": ["case", "option", 1, "a"], "a": P}},
                 "f": {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "x"}, {"patterns": [["var", "w"]], "body": "y"}], "sites": {"x": prim("mul", "l", "k"), "l": ["local", "f.r0.v"], "k": L("y"), "y": ["local", "f.r1.w"]}}})

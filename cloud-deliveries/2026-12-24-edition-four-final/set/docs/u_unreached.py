# Places of program.ml that no document of the three collections reached, and that a document of a4-pair can reach. The list of all 1242 is ../results/unreached.tsv;
# what each document was seen to fail with is ../results/unreached-closed.tsv.
P, L = ["local", "d.p"], (lambda x: ["literal", x])
MAIN = lambda sites: {"parameters": ["p"], "root": "r", "sites": sites}
RULE = lambda sites: {"parameters": ["q"], "rules": [{"patterns": [["var", "v"]], "body": "x"}], "sites": sites}
V = ["local", "f.r0.v"]
def at_a(d): d.update(selection=["d", "a", 1])      # the root is an analysis, which nobody may select

doc("analysis-of-choice-declared-twice", "a name with no unique resolution gives an analysis no ground of its own: only the second declaration is one, so there is a report (E3-d)",
    {"r": ["case_of", "a", "c", [], None], "a": P}, {"x": 5}, declarations=[["c", 2], ["c", 2]], change=at_a)

doc("branch-twice-of-choice-declared-twice", "a repeated branch number needs no count: with the second declaration these are two grounds, so no line (E3-d)",
    {"r": ["case_of", "a", "c", [[0, "y"], [0, "z"]], None], "a": P, "y": L("x"), "z": L("x")}, {"x": 5}, declarations=[["c", 2], ["c", 2]], change=at_a, exit=2)

doc("argument-is-a-let", "the argument of a call is a let: its body's last event is the one that supplies it (E3-c)",
    pool={"x": 5}, want=paid(),
    definitions={"d": MAIN({"r": ["call", "f", ["l"]], "l": ["let", "a", "b"], "a": P, "b": ["local", "d.l"]}), "f": {"parameters": ["q"], "root": "x", "sites": {"x": ["local", "f.q"]}}})

doc("argument-is-an-analysis-without-else", "the argument of a call is an analysis with a branch for each number and no else (E3-c)",
    pool={"x": 5}, want=paid(),
    definitions={"d": MAIN({"r": ["call", "f", ["c"]], "c": ["case_of", "s", "option", [[0, "y"], [1, "z"]], None], "s": ["case", "option", 1, "a"], "a": P, "y": L("x"), "z": ["local", "d.c.b1"]}),
                 "f": {"parameters": ["q"], "root": "x", "sites": {"x": ["local", "f.q"]}}})

for at in ("initializer", "body"):
    n = ["length", "c"]
    doc(f"screen-in-{at}-of-let-of-rule", f"the screen looks into the {at} of a let that is a rule's body: an analysis under `length` there keeps the start from its entry (E3-d, E4-d)",
        pool={"x": 5}, exit=2,
        definitions={"d": MAIN({"r": ["call", "f", ["a"]], "a": P}),
                     "f": RULE({"x": ["let", "i", "b"], "i": n if at == "initializer" else V, "b": n if at == "body" else V, "c": ["case_of", "s", "option", [], "e"], "s": V, "e": V})})

doc("let-in-rule", "a let as the body of a rule: the screen passes it, and the run binds and releases (E3-c, E4-d)",
    pool={"x": 5}, want=paid(),
    definitions={"d": MAIN({"r": ["call", "f", ["a"]], "a": P}), "f": RULE({"x": ["let", "i", "b"], "i": V, "b": ["local", "f.x"]})})

doc("analysis-without-else-in-rule", "an analysis with a branch for each number and no else as the body of a rule (E3-c, E4-d)",
    pool={"x": 5}, want=paid(),
    definitions={"d": MAIN({"r": ["call", "f", ["c"]], "c": ["case", "option", 1, "a"], "a": P}),
                 "f": RULE({"x": ["case_of", "s", "option", [[0, "y"], [1, "z"]], None], "s": V, "y": L("x"), "z": ["local", "f.x.b1"]})})

# Three more places can be reached (lines 334, 1393, 1428), but no fault there shows in a record: the first spells a place in a message on standard error, and of the other
# two refusals each is made again by a second rule. The documents tried for them (the label ~, a program without definitions, a handle offered twice) were left out.

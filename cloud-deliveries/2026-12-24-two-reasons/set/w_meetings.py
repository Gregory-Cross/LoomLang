# Two reasons to end at one event. Before these documents the set had a planned stop at an event that could not be paid in seven documents only,
# and none with a stop at `commit` that lacks work. A run ends once and a start plans one stop, so each pair needs a document of its own.
# GROUPS: the pieces in which a program treats events. Each has its pairs; what an older document shows is left out and named.
P, L = ["local", "d.p"], (lambda x: ["literal", x]); prim = lambda op, x, y: {"r": ["prim", op, ["a", "b"]], "a": L(x), "b": L(y)}
N = {"n5": 5, "n6": 6, "n1": 1, "n0": 0, "n13": 13, "n3": 3, "n2": 2, "n9": 9, "n1000": 1000, "t": ["tuple", ["n5", "n6"]], "c": ["case", "option", 2, 1, "n5"]}
ROW = {"read": {"r": L("n6")}, "entry": {"r": P}, "tuple": {"r": ["tuple", ["a", "b"]], "a": P, "b": L("n6")}, "case": {"r": ["case", "option", 1, "a"], "a": P},
       "length": {"r": ["length", "a"], "a": L("t")}, "get-outside": {"r": ["get", "a", "b"], "a": L("t"), "b": L("n2")},
       "compare-same": prim("compare", "n5", "n6"), "compare-different": prim("compare", "n5", "n1"), "add": prim("add", "n3", "n1"), "sub": prim("sub", "n5", "n1"),
       "xor": prim("xor", "n5", "n6"), "shl": prim("shl", "n3", "n2"), "shr": prim("shr", "n13", "n1"), "funded": prim("divmod", "n13", "n3"), "short": prim("divmod", "n1", "n2"),
       "zero-shifted": prim("shl", "n0", "n9"), "far": prim("shr", "n5", "n1000"), "certified": prim("shl", "n1", "n1000"),
       "wrong-mul": prim("mul", "t", "n3"), "wrong-sub": prim("sub", "n5", "c"), "wrong-length": {"r": ["length", "a"], "a": P}, "by-zero": prim("divmod", "n9", "n0")}
R = ("d", "r", 1); WORD = {"before": "before-quote", "hold": "hold", "commit": "commit"}
LACK = {"work": (-1, 0, "one unit of work"), "construction": (0, -1, "one unit of construction"), "both": (-1, -1, "one unit of each")}
WHO = {"before": "the stop comes first, and no lack is told", "hold": "the refusal comes first, and the stop has no effect", "commit": "the refusal comes first: nothing is paid"}
def meet(row, *pairs):
    for pair in pairs:
        stop, lack = pair.split("-"); w, c, words = LACK[lack]; s = ROW[row]; at = ("d", "entry", 1) if row == "entry" else R
        pool = {"n5": 5}; todo = [n[1] for n in s.values() if n[0] == "literal"]
        while todo:
            x = todo.pop(0); pool.setdefault(x, N[x]); v = N[x]; todo += v[1] if v != x and isinstance(v, list) and v[0] == "tuple" else [v[4]] if isinstance(v, list) else []
        want = ("exactly", 0, 0) if row == "entry" else left(at, 3, 0) if row == "certified" else beside(at, w, c)
        if row == "certified": words = "work for the least price it can have"
        doc(f"meets-{row}-{stop}-{lack}", f"a stop planned at {WORD[stop]} of an event that lacks {words}: {WHO[stop]} (E4-e, Interruptions)", s, pool, want, stop=(at, WORD[stop], "why"))
FIVE = ("before-both", "hold-work", "hold-construction", "commit-work", "commit-construction")
meet("entry", "hold-work"); meet("read", "commit-work")                                         # before: no-work-but-a-stop-before
meet("tuple", "before-both", "commit-work"); meet("case", "hold-work", "commit-construction")      # hold, construction: tuple-short-at-its-hold
meet("length", *FIVE); meet("get-outside", "before-work", "hold-work", "commit-work")
meet("compare-same", "before-both", "hold-construction", "commit-work"); meet("compare-different", "hold-work", "commit-construction")
meet("add", "before-both", "commit-work"); meet("sub", "hold-work", "commit-construction")         # hold, construction: add-ranges-HC, sub-ranges-HC
meet("xor", "before-both"); meet("shl", "hold-construction"); meet("shr", "commit-work")             # hold, work: refused-for-work-before-its-hold; commit, construction: refused-before-its-commit
meet("funded", *FIVE); meet("far", *FIVE)
meet("zero-shifted", "before-both", "commit-work"); meet("short", "hold-construction"); meet("by-zero", "commit-construction")      # hold, work: stop-div0-late-w
meet("certified", "before-work", "hold-work", "commit-work")
meet("wrong-mul", "before-work"); meet("wrong-sub", "hold-work"); meet("wrong-length", "commit-work")
# A compiler that wants a rule of variables alone can run the first of each two
CALLED = lambda no: {"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["a"]], "a": L("c")}}, "f": {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 1 - no, [["var", "x"]]]], "body": "s"}] + [{"patterns": [["var", "y"]], "body": "t"}] * (not no), "sites": {"s": ["local", "f.r0.x"], **({} if no else {"t": ["local", "f.r1.y"]})}}}
for stop in WORD:
    doc(f"meets-ruled-call-{stop}-work", f"a stop planned at {WORD[stop]} of a call of a definition with rules that lacks its unit of work: {WHO[stop]} (E4-e, Interruptions)", pool={"n5": 5, "c": N["c"]}, want=short_work(R), stop=(R, WORD[stop], "why"), definitions=CALLED(False))
    doc(f"meets-ruled-call-{stop}-no-rule", f"a stop planned at {WORD[stop]} of a call that no rule fits: the stop comes first, no rule is tried, and the projection has no failure (E4-e, Interruptions)", pool={"n5": 5, "c": N["c"]}, want=beside(R, 0, 0), stop=(R, WORD[stop], "why"), definitions=CALLED(True))

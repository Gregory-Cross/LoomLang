# Documents for edition 3 that its frozen set lacks. The builder (tools/build.py) reads this file: load(folder) and make(evaluator of main).
# No allowance is typed in: each says what it is to do, and a first run of the evaluator gives the numbers.
P = ["local", "d.p"]
def put(name, why, sites=None, pool=None, want=("plenty",), stop=None, profile="a3b-pair", select="r", sample=None, **more):
    def change(d): d["batch"] = "E3"; d["selection"] = sample or ["d", select, 1]      # a let has no event, so the sample can't be taken there
    doc(name, why, sites, pool, want, stop, profile=profile, change=change, **more)


def one(p, root="r", **sites): return {"parameters": p.split(), "root": root, "sites": sites}


# ---- 1. Every priced row with every way in which its event can end: the pairs that no document of the frozen set has (tools/matrix3.py counts them).
# call.ordinary can't lack construction, nor can a row with construction 0: they ask for none.
POOL = {"x": 5, "y": 2, "z": 6, "o": 1, "f": 4, "t": ["tuple", ["y", "z"]]}
ROWS = {      # the smallest program whose site r is an event of this row; p is 5
    "compare.same-width": {"r": ["prim", "compare", ["a", "b"]], "b": ["literal", "z"]}, "compare.different-width": {"r": ["prim", "compare", ["a", "b"]], "b": ["literal", "y"]},
    "length.wrong-kind": {"r": ["length", "a"]}, "get.inside": {"r": ["get", "t", "o"], "t": ["literal", "t"], "o": ["literal", "o"], "a": None},
    "get.outside": {"r": ["get", "t", "a"], "t": ["literal", "t"]}, "get.wrong-kind": {"r": ["get", "a", "b"], "b": ["literal", "y"]}}
for op in ("add", "sub", "compare"): ROWS[op + ".wrong-kind"] = {"r": ["prim", op, ["a", "t"]], "t": ["literal", "t"]}
MISSING = """add.wrong-kind before hold commit | sub.wrong-kind work before commit | compare.wrong-kind before hold commit | compare.different-width work construction before commit
compare.same-width hold | get.inside work | get.outside before hold commit | get.wrong-kind work before hold commit | length.wrong-kind before hold commit"""
R1 = ("d", "r", 1)
ENDS = {"work": (short_work(R1), None, "lacks one unit of work"), "construction": (short_construction(R1), None, "lacks one unit of construction"),
        "before": (beside(R1, None, None), "before-quote", "is stopped before its quote"), "hold": (beside(R1, 0, 0), "hold", "is stopped under its hold, with just its price left"),
        "commit": (beside(R1, 0, 0), "commit", "is stopped after its commit, with just its price left")}
def small(s):
    """the sites and the part of the pool that they need"""
    s = {k: v for k, v in {"a": P, **s}.items() if v}; used = {n[1] for n in s.values() if n[0] == "literal"} | {"x"}
    if "t" in used: used |= {"y", "z"}
    return s, {k: v for k, v in POOL.items() if k in used}
for part in MISSING.replace("\n", "|").split("|"):
    row, *ends = part.split(); s, pool = small(ROWS[row])
    for e in ends:
        want, stop, say = ENDS[e]
        for profile in ("a3b-pair", "a3a-pair")[:1 + (e == ends[-1])]:       # the last ending of each row also under the smaller profile
            put(f"row-{row.replace('.', '-')}-{e}" + "-a3a" * (profile == "a3a-pair"), f"{row} {say}", s, pool, want, stop and (R1, stop, "why"), profile)

# ---- 2. The order of the questions at one event: the stop before the quote, then work, then construction, then the stop under the hold (E3-b, E3-e).
FORMS = {"tuple": {"r": ["tuple", ["a"]]}, "case": {"r": ["case", "option", 1, "a"]}, "length": {"r": ["length", "t"], "t": ["literal", "t"], "a": None},
         "compare": ROWS["compare.same-width"], "compare-widths": ROWS["compare.different-width"], "add": {"r": ["prim", "add", ["a", "b"]], "b": ["literal", "y"]}, "sub": {"r": ["prim", "sub", ["a", "b"]], "b": ["literal", "f"]}}      # 5-4 has the least width that the headers allow, so its construction is short before it is measured
for n, f in FORMS.items():
    s, pool = small(f)
    put(f"both-short-{n}", f"{n}: one unit of each is missing, and work is named", s, pool, short_both(R1))
    put(f"hold-lacks-construction-{n}", f"{n}: a stop is ordered under a hold that doesn't come, since construction is short", s, pool, short_construction(R1), (R1, "hold", "why"))
    put(f"hold-lacks-work-{n}", f"{n}: the same with work", s, pool, short_work(R1), (R1, "hold", "why"))
    put(f"before-lacks-both-{n}", f"{n}: the stop before the quote comes before the check of work and of construction", s, pool, short_both(R1), (R1, "before-quote", "why"))
CALL = {"d": one("p", r=["call", "f", ["a"]], a=P), "f": one("q", s=["local", "f.q"], root="s")}
put("before-lacks-work-local", "a read is stopped before its quote although no work is left", {"r": P}, {"x": 5}, short_work(R1), (R1, "before-quote", "why"))
put("before-lacks-work-literal", "the same at a literal", {"r": ["literal", "y"]}, {"x": 5, "y": 2}, short_work(R1), (R1, "before-quote", "why"))
put("before-lacks-work-call", "the same at a call", pool={"x": 5}, want=short_work(R1), stop=(R1, "before-quote", "why"), definitions=CALL)
put("hold-lacks-work-call", "a call without work is refused, though a stop is ordered under its hold", pool={"x": 5}, want=short_work(R1), stop=(R1, "hold", "why"), definitions=CALL)
put("before-lacks-work-get", "the same as before-lacks-work-local, at a get", *small(ROWS["get.inside"]), short_work(R1), (R1, "before-quote", "why"))

# ---- 3. Who paid for a value: an argument through a let, and the none that an analysis gives by itself (E3-c)
ID = one("q", s=["local", "f.q"], root="s")
put("let-as-argument", "the payment of the read in the let's body stands for the argument", pool={"x": 5}, want=paid(), definitions={"d": one("p", r=["call", "f", ["l"]], l=["let", "a", "b"], a=P, b=["local", "d.l"]), "f": ID})
put("let-in-let-as-argument", "the same through two lets, and the inner initializer pays too", pool={"x": 5, "y": 2}, want=paid(),
    definitions={"d": one("p", r=["call", "f", ["l"]], l=["let", "a", "m"], a=P, m=["let", "c", "b"], c=["literal", "y"], b=["local", "d.l"]), "f": ID})
put("sum-in-a-let-as-second-argument", "a sum at the end of a let is the second argument", pool={"x": 5}, want=paid(),
    definitions={"d": one("p", r=["call", "f", ["a", "l"]], a=P, l=["let", "c", "b"], c=P, b=["prim", "add", ["e", "g"]], e=["local", "d.l"], g=["local", "d.l"]), "f": one("q u", s=["tuple", ["v", "w"]], v=["local", "f.q"], w=["local", "f.u"], root="s")})
BARE = {"k": ["case_of", "a", "truth", [[0, "e"], [1, "g"]], None], "a": P, "e": ["literal", "x"], "g": ["literal", "x"]}      # 5 is no case, so the analysis gives none
put("bare-none-in-let", "a let binds the none of an analysis; its read names the binding", {"r": ["let", "k", "b"], "b": ["local", "d.r"], **BARE}, {"x": 5}, paid(), select="b")
put("bare-none-in-let-in-tuple", "the same none goes twice into a tuple", {"r": ["let", "k", "t"], "t": ["tuple", ["b", "c"]], "b": ["local", "d.r"], "c": ["local", "d.r"], **BARE}, {"x": 5}, paid(), select="t")
put("bare-none-in-let-as-argument", "the same none is an argument", pool={"x": 5}, want=paid(), definitions={"d": one("p", r=["let", "k", "c"], c=["call", "f", ["b"]], b=["local", "d.r"], **BARE), "f": ID}, select="c")
put("bare-none-as-argument-with-a-second", "an analysis gives none for an argument and the next one is still to come", pool={"x": 5, "y": 2}, want=paid(),
    definitions={"d": one("p", r=["call", "f", ["k", "b"]], b=["literal", "y"], **BARE), "f": one("q u", s=["local", "f.u"], root="s")})
put("call-as-second-argument", "the first argument waits while the second one's call opens its own places", pool={"x": 5, "y": 2, "o": 1}, want=paid(),
    definitions={"d": one("p", r=["call", "f", ["a", "k"]], a=P, k=["call", "f", ["b", "m"]], b=["literal", "y"], m=["call", "f", ["c", "e"]], c=["literal", "o"], e=P), "f": one("q u", s=["local", "f.u"], root="s")})

# ---- 4. Depth. A compiled program has room for 64 activations that wait for each other, the edition has no such limit (E3-g). d is level 1.
DOWN = {"r": ["case_of", "c", "order", [[2, "go"]], "end"], "c": ["prim", "compare", ["n", "z"]], "n": ["local", "f.left"], "z": ["literal", "z"], "m": ["prim", "sub", ["i", "o"]], "i": ["local", "f.left"], "o": ["literal", "o"]}
START = one("p", r=["call", "f", ["a"]], a=P)
WAIT = one("left", go=["let", "k", "e"], k=["call", "f", ["m"]], e=["local", "f.go"], end=["literal", "z"], **DOWN)      # f calls itself and still reads the answer. In a let no frame stands in the lines, so they stay short
JUMP = one("left", go=["call", "f", ["m"]], end=["literal", "z"], **DOWN)
def ground(x, **more): return {"x": x, "z": 0, "o": 1, **more}
put("self-call-not-in-last-place", "a self-call whose answer is still read in a let: no jump, its activation waits", pool=ground(2), want=paid(), definitions={"d": START, "f": WAIT})
put("self-call-in-last-place", "the same definition with the call in last place: a jump", pool=ground(2), want=paid(), definitions={"d": START, "f": JUMP})
put("levels-64", "64 activations wait for each other at most: the last that a compiled program has room for", pool=ground(62), want=paid(), definitions={"d": START, "f": WAIT})
put("levels-65", "one more: the edition goes on, a compiled program stops itself with the cause stack guard. Incomplete, never a match", pool=ground(63), want=paid(), definitions={"d": START, "f": WAIT})
K64 = ("f", "k", 63)
put("levels-65-lacks-work", "the call at level 64 lacks work: refused before anybody asks for room", pool=ground(63), want=short_work(K64), definitions={"d": START, "f": WAIT})
put("levels-65-before", "an ordered stop before the quote of the call at level 64", pool=ground(63), stop=(K64, "before-quote", "why"), definitions={"d": START, "f": WAIT})
put("levels-65-hold", "an ordered stop under the hold of the call at level 64", pool=ground(63), stop=(K64, "hold", "why"), definitions={"d": START, "f": WAIT})
put("levels-65-hold-stack-guard", "the same with the cause that a compiled program would write by itself", pool=ground(63), stop=(K64, "hold", "stack guard"), definitions={"d": START, "f": WAIT})
put("jump-at-level-64", "at level 64 a call in last place is a jump and needs no room", pool=ground(61), want=paid(),
    definitions={"d": START, "f": one("left", go=["let", "k", "e"], k=["call", "f", ["m"]], e=["local", "f.go"], end=["let", "h", "e2"], h=["call", "g", ["o2"]], o2=["literal", "o"], e2=["local", "f.end"], **DOWN),
                 "g": one("left", **{k: ["local", "g.left"] if v == ["local", "f.left"] else v for k, v in DOWN.items()}, go=["call", "g", ["m"]], end=["literal", "z"])})
put("jumps-64-with-calls", "64 jumps, and between them a call that waits for its answer: the level doesn't grow", pool=ground(64), want=paid(),
    definitions={"d": START, "f": one("left", **{**DOWN, "i": ["call", "g", ["j"]]}, j=["local", "f.left"], go=["call", "f", ["m"]], end=["literal", "z"]), "g": one("q", s=["local", "g.q"], root="s")})

# ---- 5. The cause of an ordered stop is any text, also the one that a compiled program writes for a stop of its own (E3-e, CONFORMANCE.md)
for after in ("before-quote", "hold", "commit"):
    put(f"stack-guard-ordered-at-call-{after}", "a stop ordered at a call with the cause stack guard is this run's proper end", pool={"x": 5}, stop=(R1, after, "stack guard"), definitions=CALL)
put("stack-guard-ordered-at-tuple", "the same at a tuple, where a compiled program never asks for room for a call", {"r": ["tuple", ["a"]], "a": P}, {"x": 5}, stop=(R1, "hold", "stack guard"))
put("stack-guard-ordered-too-late", "a stop with this cause at a visit that never comes changes nothing", pool={"x": 5}, want=paid(), stop=(("d", "r", 2), "hold", "stack guard"), definitions=CALL)

# ---- 6. Equal values, zeros and empty tuples (E3-b, E3-c)
ORDER = ["prim", "compare", ["a", "b"]]
put("number-with-itself", "a number compared with itself, read twice: equal, and all digits are read", {"r": ORDER, "a": P, "b": P}, {"x": 5}, paid())
put("number-with-itself-one-site", "the same with one written site at both places: two visits", {"r": ["prim", "compare", ["a", "a"]], "a": P}, {"x": 5}, paid())
put("number-less-itself", "x - x is a zero that the run forms", {"r": ["prim", "sub", ["a", "b"]], "a": P, "b": P}, {"x": 5}, paid())
put("number-with-its-equal", "a sum compared with a number of the pool with the same digits", {"r": ["prim", "compare", ["s", "b"]], "s": ["prim", "add", ["a", "o"]], "a": P, "o": ["literal", "o"], "b": ["literal", "z"]}, {"x": 5, "o": 1, "z": 6}, paid())
TWICE = {"r": ["let", "one", "l"], "l": ["let", "two", "t"], "t": ["tuple", ["u", "v"]], "u": ["local", "d.r"], "v": ["local", "d.l"]}
for n, f in (("tuple", lambda k: {k: ["tuple", [k + "a"]], k + "a": P}), ("case", lambda k: {k: ["case", "option", 1, k + "a"], k + "a": P}), ("sum", lambda k: {k: ["prim", "add", [k + "a", k + "b"]], k + "a": P, k + "b": P}),
             ("length", lambda k: {k: ["length", k + "a"], k + "a": ["tuple", [k + "b"]], k + "b": P}), ("order", lambda k: {k: ["prim", "compare", [k + "a", k + "b"]], k + "a": P, k + "b": P})):
    put(f"formed-twice-{n}", f"two {n}s with equal contents are two values with two names", {**TWICE, **f("one"), **f("two")}, {"x": 5}, paid(), select="t")
ZEROS = {"r": ["tuple", ["s", "z", "l"]], "s": ["prim", "sub", ["a", "b"]], "a": P, "b": P, "l": ["length", "e"]}
put("computed-zeros-beside-the-pool-zero", "x - x, the pool's zero and the length of the empty tuple: three names", {**ZEROS, "z": ["literal", "n"], "e": ["tuple", []]}, {"x": 5, "n": 0}, paid())
put("computed-zero-under-another-label", "the pool's zero is read by a label that isn't used, and the formed one has its number", {"r": ["prim", "sub", ["a", "b"]], "a": P, "b": P}, {"x": 5, "unused": 0}, paid())
put("zero-with-computed-zero", "the zero of the input compared with a zero that the run forms", {"r": ORDER, "a": P, "b": ["prim", "sub", ["c", "e"]], "c": P, "e": P}, {"n": 0}, paid())
put("empty-tuple-of-the-pool-in-use", "the pool's empty tuple beside one that the run forms, and both in a tuple", {"r": ["tuple", ["a", "b", "c"]], "a": P, "b": ["tuple", []], "c": ["length", "e"], "e": P}, {"e": ["tuple", []]}, paid())
put("empty-tuple-of-the-pool-not-used", "the pool has an empty tuple that nothing reaches; the run forms one, and an order over the built-in one", {"r": ["tuple", ["b", "c"]], "b": ["tuple", []], "c": ["prim", "compare", ["a", "a"]], "a": P}, {"x": 5, "e": ["tuple", []]}, paid())
put("empty-tuple-a3a", "the empty tuple in use and in the pool, under the smaller profile", {"r": ["tuple", ["a", "b"]], "a": ["literal", "e"], "b": ["tuple", []]}, {"x": 5, "e": ["tuple", []]}, paid(), profile="a3a-pair")
RULES = {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "b"}, {"patterns": [["var", "w"]], "body": "c"}], "sites": {"b": ["local", "g.r0.v"], "c": ["local", "g.r1.w"]}}
put("rules-that-nobody-calls", "a definition with rules that nothing calls stands in the manifest and gives no line", pool={"x": 5}, want=paid(), definitions={"d": one("p", r=P), "g": RULES})
put("rules-that-nobody-calls-with-a-call", "the same beside a definition that is called", pool={"x": 5}, want=paid(), definitions={**CALL, "g": RULES})

# ---- 7. Two that faults drawn for the evaluator asked for (the same two stand in edition 4's docs/g_gaps.py)
put("stored-case-number-equals-its-count", "a pool case whose alternative is just its count, below a used tuple: one ground, with its path (E3-d)", {"r": P}, {"x": ["tuple", ["c"]], "c": ["case", "option", 2, 2, "y"], "y": 7})
# The first and last text of each length in UTF-8, and of each rule on the second byte
EDGES = "".join(map(chr, (0x7f, 0x80, 0x7ff, 0x800, 0xd7ff, 0xe000, 0xffff, 0x10000, 0x3ffff, 0x40000, 0x10ffff)))
def edges(d): d["batch"] = "E3" + EDGES; d["context"]["program"] = EDGES
doc("utf8-edges", "strings with the first and the last character of each length in UTF-8 are taken and written as they are", {"r": P}, {EDGES: 5}, paid(), profile="a3b-pair", change=edges)

# ---- 8. Facts of the C runtime that at most three documents of the frozen set test (the runtime's fault list, tools/facts.py of 2026-12-23-text-checker)
put("carry-over-32-digits", "a sum with a carry through digit 31", {"r": ["prim", "add", ["a", "o"]], "a": P, "o": ["literal", "o"]}, {"x": 2 ** 32 - 1, "o": 1}, paid())
put("borrow-over-32-digits", "a difference with a borrow through digit 31", {"r": ["prim", "sub", ["a", "o"]], "a": P, "o": ["literal", "o"]}, {"x": 2 ** 32, "o": 1}, paid())
put("jump-with-two-arguments", "a jump hands two arguments on, each from another payment, and the next round reads both", pool=ground(2), want=paid(),
    definitions={"d": one("p", r=["call", "f", ["a", "b"]], a=P, b=["literal", "o"]), "f": one("left so", go=["call", "f", ["m", "t"]], t=["prim", "add", ["s", "u"]], s=["local", "f.so"], u=["local", "f.so"], end=["local", "f.so"], **DOWN)})
put("jump-into-rules", "a definition with rules calls itself in last place: the head of the next round takes an argument that the round before paid for", pool={"x": ["case", "option", 2, 1, "n"], "n": ["case", "option", 2, 1, "z"], "z": 0}, want=paid(),
    definitions={"d": one("p", r=["call", "g", ["a"]], a=P), "g": {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "b"}, {"patterns": [["var", "w"]], "body": "c"}],
                 "sites": {"b": ["call", "g", ["e"]], "e": ["local", "g.r0.v"], "c": ["local", "g.r1.w"]}}})
put("call-that-ends-in-a-bare-none", "a called body ends in the none of an analysis: for the caller the call has paid for it, and no origin stays (E3-c)", pool={"x": 5}, want=paid(),
    definitions={"d": one("p", r=["tuple", ["k"]], k=["call", "f", ["a"]], a=P), "f": one("q", s=["case_of", "b", "truth", [[0, "e"], [1, "g"]], None], b=["local", "f.q"], e=["local", "f.q"], g=["local", "f.q"], root="s")})
put("none-of-the-input", "the input is a none of the pool, and an operation of a wrong kind gives the same none", {"r": ["tuple", ["a", "l"]], "a": P, "l": ["length", "b"], "b": P}, {"n": ["case", "option", 2, 0, "e"], "e": ["tuple", []]}, paid())
put("analysis-at-one-site-for-both-operands", "one analysis, in a let, stands at both places of a sum: two visits", {"r": ["prim", "add", ["l", "l"]], "l": ["let", "k", "b"], "b": ["local", "d.l"], "k": ["case_of", "a", "option", [[1, "v"]], "e"], "a": P, "v": ["local", "d.k.b0"], "e": ["literal", "n"]}, {"x": ["case", "option", 2, 1, "n"], "n": 3}, paid())
put("sample-of-the-second-visit", "the sample is taken at the second visit of a site that is reached three times", pool=ground(3), want=paid(), definitions={"d": START, "f": JUMP}, sample=["f", "m", 2])

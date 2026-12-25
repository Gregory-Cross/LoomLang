"""The starts for what no start of the set notices. Each row: name, the trials of mis.py that it is for, why, the start, and the answer worked out by hand:
exit, how the run ends, and what is left of [W, C] at the end under linked-exact, where the entry is selected unless the row says otherwise. W is 1000 and C 100 if not said."""
E2 = (2, None, None)                                     # refused: exit 2, no line
def start(name, sites, root="r", x=5, pool=(), W=1000, C=100, defs=(), stop=None, select=None, context=(), **top):
    pool = {"x": x, **dict(pool)} if x is not None else dict(pool)
    d = dict(batch="GAPS", start=name, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P",
             schedule=dict(selection=stop[0], after=stop[1], cause="why") if stop else "no-external-interruption", scope="serial-root"), pool=pool, admissions=dict(h="x"), offered=["h"], builtin_pool=[],
             grant=dict(W=W, C=C), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites=sites), **dict(defs))), selection=select or ["d", "entry", 1])
    d["context"].update(dict(context)); d.update(top)
    return d
P, L = ["local", "d.p"], lambda l: ["literal", l]
READ = dict(r=P)
def ruled(rules, sites, *parameters): return dict(parameters=list(parameters), rules=[dict(patterns=p, body=b) for p, b in rules], sites=sites)
VAR = lambda v: ["var", v]
EMPTY = {"e": ["tuple", []]}
OUT = lambda t: ("result", t)
def rows():
    # ---- the reader
    yield "true-as-a-cause", "14", "`true` is no text, though it is JSON", start("a", READ, context=dict(schedule=dict(selection=["d", "r", 1], after="hold", cause=True))), E2
    for m, k in (("admission", "36a"), ("admission_map", "36b"), ("program", "36d")): yield "number-as-" + m, k, "each of the context's four texts is a text", start("a", READ, context={m: 5}), E2
    yield "number-as-batch", "36e", "batch is a text", start("a", READ, batch=5), E2
    yield "number-as-start", "36e", "start is a text", start(5, READ), E2
    yield "same-case-other-count", "41b", "a.0 of 2 and a.0 of 3 differ in contents, and neither is used", start("a", READ, pool=dict(EMPTY, v=["case", "a", 2, 0, "e"], w=["case", "a", 3, 0, "e"])), (0, OUT(5), [998, 100])
    yield "equal-cases", "41d", "two labels hold the same case", start("a", READ, pool=dict(EMPTY, v=["case", "a", 2, 0, "e"], w=["case", "a", 2, 0, "e"])), E2
    yield "selected-visit-of-65-digits", "48a 48b", "a visit is a number of any size; this one never comes", start("a", READ, select=["d", "r", 2 ** 64]), (0, OUT(5), [998, 100])
    yield "entry-as-parameter-of-rules", "50c", "no parameter is called entry, in a definition by rules either", start("a", READ, defs=dict(f=ruled([([VAR("v")], "b")], dict(b=["local", "f.r0.v"]), "entry"))), E2
    yield "parameter-twice-with-rules", "53b", "nor are two alike there", start("a", READ, defs=dict(f=ruled([([VAR("v"), VAR("w")], "b")], dict(b=["local", "f.r0.v"]), "q", "q"))), E2
    yield "site-as-parameter-of-rules", "54b", "nor has one the name of a site there", start("a", READ, defs=dict(f=ruled([([VAR("v")], "b")], dict(b=["local", "f.r0.v"]), "b"))), E2
    yield "empty-start", "55b", "start may be the empty text", start("", READ), (0, OUT(5), [998, 100])
    yield "empty-texts-of-the-context", "55f", "the four texts may be empty", start("a", READ, context=dict(admission="", admission_map="", build="", program="")), (0, OUT(5), [998, 100])
    yield "dots-in-label-and-handle", "55h", "a label and a handle may be any text", start("a", dict(r=L("x.y")), x=None, pool={"x.y": 5}, admissions={"h.h": "x.y"}, offered=["h.h"]), (0, OUT(5), [998, 100])
    yield "mark-in-an-unused-case", "57a", "the marks are forbidden in a declared name alone, and what isn't used gives no ground", start("a", READ, pool=dict(EMPTY, v=["case", "a.b", 2, 0, "e"])), (0, OUT(5), [998, 100])
    yield "mark-in-a-written-case", "57b", "an undeclared name with a mark is a ground and no document error", start("a", dict(r=["case", "a.b", 0, "s"], s=P)), (0, ("ground", "undeclared-choice"), None)
    yield "mark-in-an-analysis", "57c", "the same at an analysis", start("a", dict(r=["case_of", "s", "a(b", [], "t"], s=P, t=P)), (0, ("ground", "undeclared-analysis-choice"), None)
    yield "mark-in-a-pattern", "57d", "the same at a pattern", start("a", READ, defs=dict(f=ruled([([["con", "a,b", 0, []]], "b")], dict(b=L("x")), "q"))), (0, ("ground", "undeclared-pattern-choice"), None)
    yield "one-site-twice-in-a-call", "61c", "only the operands of one prim may be one site", start("a", dict(r=["call", "f", ["s", "s"]], s=P), defs=dict(f=dict(parameters=["q", "t"], root="b", sites=dict(b=["local", "f.q"])))), E2
    yield "arm-in-the-subject", "62d", "a branch's binder isn't in scope in the subject", start("a", dict(r=["case_of", "s", "a", [[0, "t"]], None], s=["local", "d.r.b0"], t=P), declarations=[["a", 1]]), E2
    # ---- operations and prices.  1-1: a = b = 1, m = 1, p = bits(8) = 4, w = 1+1+1+16+2*2 = 23; reads leave 22
    yield "one-less-one-without-work", "161b", "S of sub at a = b = 1 is 1..max(1,0), so exactly 1", start("a", dict(r=["prim", "sub", ["s", "s"]], s=P), x=1, W=25, C=0), (0, ("stop", dict(axis="work")), [22, 0])
    # x = 2^1099 has a = 1100. R = 2200, p = bits(4404) = 13, T = 2200+104, gamma = 1210000+4400, w = 2200+2200+2304+1214400 = 1221104, c = bits(2^2198) = 2199; entry and two reads 3
    yield "product-of-2199-digits", "70e 88c 3b 3c", "no result of the set is longer than 1,300 digits", start("a", dict(r=["prim", "mul", ["s", "s"]], s=P), x=2 ** 1099, W=1221107, C=2199), (0, OUT(2 ** 2198), [0, 0])
    # 1 << 1500: a = 1, b = 11, u = 2047, R = 2048, p = bits(4100) = 13, T = 52, gamma = 2059, w = 12+2048+52+2059 = 4171, c = 1501; three events before
    yield "shift-by-1500", "75g", "an amount above 1,024", start("a", dict(r=["prim", "shl", ["s", "t"]], s=P, t=L("y")), x=1, pool=dict(y=1500), W=4174, C=1501), (0, OUT(2 ** 1500), [0, 0])
    # b = 130, W at the event 2^129, so bits(W)+2 = 132 > b: priced. R = 1+2^130-1 = 2^130, p = bits(2^131+4) = 132, w = 1+130+2^130+528+130+2^130 = 2^131+789, refused
    yield "price-above-128-digits", "83h", "a written price of 132 digits, just above what 128 hold", start("a", dict(r=["prim", "shl", ["s", "t"]], s=P, t=L("y")), x=1, pool=dict(y=2 ** 129), W=2 ** 129 + 3), (0, ("stop", dict(axis="work")), [2 ** 129, 100])
    # five of the nine sized rows, and shl.zero: a stop is ordered under a hold that doesn't come. 2*2: 56. 12 and 10: a=b=4, R=4, p=5, T=20, gamma=5, w=8+4+20+5=37; or, xor the same
    for op, x, y, W, n in (("mul", 2, 2, 56, "277d"), ("and", 12, 10, 37, "277h"), ("or", 12, 10, 37, "277i"), ("xor", 12, 10, 37, "277j"), ("shl", 0, 2, 17 + 3 + 1, "277m")):
        # 0 << 2: a=1, b=2, R=1, p=bits(6)=3, T=12, gamma=1, w=1+2+1+12+1=17. The refusal for construction pays nothing
        W = 17 if op == "shl" else W
        yield f"{op}-hold-lacks-construction", n, "refused for construction, though a stop is ordered under the hold", start("a", dict(r=["prim", op, ["s", "t"]], s=P, t=L("x" if x == y else "y")), x=x, pool={} if x == y else dict(y=y), W=W + 3, C=0, stop=(["d", "r", 1], "hold")), (0, ("stop", dict(axis="construction")), [W, 0])
    # ---- names
    yield "zero-inside-a-case-of-the-pool", "230b", "a case of the pool names its zero by the standing name", start("a", READ, x=["case", "a", 2, 0, "z"], pool=dict(z=0), declarations=[["a", 2]]), (0, OUT("a.0(0)"), [998, 100])
    # 5 with itself: a = b = 3, m = 3, p = bits(16) = 5, w = 3+3+3+20+1+6 = 36, c = 2; entry and two reads 3
    CMP = dict(r=["prim", "compare", ["s", "s"]], s=L("n"))
    yield "empty-tuple-admitted-only", "236c", "a handle that isn't offered is no use, so the empty tuple of the comparison is the built-in one", start("a", dict(r=["prim", "compare", ["s", "s"]], s=P), pool=EMPTY, admissions=dict(h="x", k="e")), (0, OUT("order.1(⟨⟩)"), [961, 98])
    yield "empty-tuple-two-deep", "237 237b", "the empty tuple inside a value inside the offered one is used", start("a", CMP, x=["tuple", ["u"]], pool=dict(EMPTY, u=["tuple", ["e"]], n=5)), (0, OUT("order.1(⟨⟩)"), [961, 98])
    yield "empty-tuple-in-a-used-none", "238", "so is the one inside a none", start("a", CMP, x=["case", "option", 2, 0, "e"], pool=dict(EMPTY, n=5)), (0, OUT("order.1(⟨⟩)"), [961, 98])
    # tuple () (1,1); option.0 of it h=1: (3,2); (5, that) wrong kind: 3+1+1 = 5; the pair: 1+1+2+1 = 5, 3. Entry 1, read 1, () again (1,1): W 1+1+3+1+1+5+5 = 17, C 1+2+1+3 = 7
    yield "written-none-is-no-use", "239b", "a written option.0(⟨⟩) isn't a use of the pool's none", start("a", dict(r=["tuple", ["c", "w"]], c=["case", "option", 0, "k"], k=["tuple", []], w=["prim", "mul", ["a", "q"]], a=P, q=["tuple", []]), pool=dict(EMPTY, n=["case", "option", 2, 0, "e"])), (0, OUT("⟨option.0(⟨⟩),option.0(⟨⟩)⟩"), [983, 93])
    # entry, read, call: 3; then rule 1: 5*() : read 1, () (1,1), wrong kind 5
    yield "none-in-a-pattern-is-no-use", "239c", "a pattern isn't one either", start("a", dict(r=["call", "f", ["s"]], s=P), pool=dict(EMPTY, n=["case", "option", 2, 0, "e"]), defs=dict(f=ruled([([["con", "option", 0, []]], "b"), ([VAR("v")], "w")], dict(b=L("x"), w=["prim", "mul", ["a", "t"]], a=["local", "f.r1.v"], t=["tuple", []]), "q"))), (0, OUT("option.0(⟨⟩)"), [990, 99])
    # ---- the screen
    A = dict(t=["case_of", "u", "option", [], "v"], u=P, v=P)
    for op, n in (("sub", "252e"), ("compare", "252f")): yield f"analysis-in-{op}", n, "the screen covers every operation", start("a", dict(A, r=["prim", op, ["s", "t"]], s=P)), E2
    yield "analysis-as-index-of-get", "252o 252p", "and both operands of get", start("a", dict(A, r=["get", "s", "t"], s=P)), E2
    BAD = dict(A, o=["prim", "add", ["s", "t"]], s=P)
    yield "screen-in-a-subject", "255b", "every site of a reached definition is live: in a subject", start("a", dict(BAD, r=["case_of", "o", "option", [], "z"], z=P)), E2
    yield "screen-in-an-arm", "255c", "in an arm that no run takes", start("a", dict(BAD, r=["case_of", "y", "option", [[1, "o"]], "z"], y=P, z=P)), E2
    yield "screen-in-an-argument", "255d", "in an argument", start("a", dict(BAD, r=["call", "f", ["o"]]), defs=dict(f=dict(parameters=["q"], root="b", sites=dict(b=["local", "f.q"])))), E2
    yield "screen-in-an-operand", "256c", "in the operand of an operand", start("a", dict(BAD, r=["prim", "add", ["o", "z"]], z=P)), E2
    G = dict(b=L("x"), o=["prim", "add", ["s", "t"]], s=L("x"), t=["case_of", "u", "option", [], "v"], u=L("x"), v=L("x"))
    yield "screen-in-the-second-rule", "257c 257d", "the first rule has a variable and a constructor, so the second is live", start("a", dict(r=["call", "f", ["i", "j"]], i=P, j=P), declarations=[["a", 1]], defs=dict(f=ruled([([VAR("k"), ["con", "a", 0, []]], "b"), ([VAR("k"), VAR("l")], "o")], G, "q", "w"))), E2
    # ---- grounds
    B = dict(EMPTY, c=["case", "a", 2, 0, "e"])
    yield "ground-on-two-paths", "265", "one bad case at two places of the offered tuple gives two grounds", start("a", READ, x=["tuple", ["c", "c"]], pool=B), E2
    yield "ground-listed-twice", "264p", "each place in builtin_pool is a root of its own", start("a", READ, pool=B, builtin_pool=["c", "c"]), E2
    yield "out-of-range-and-not-covered", "264e 452", "a number out of range covers nothing: two grounds", start("a", dict(r=["case_of", "s", "a", [[0, "t"], [2, "u"]], None], s=P, t=P, u=P), declarations=[["a", 2]]), E2
    yield "choice-of-none", "264f", "a choice with count 0 is covered without a branch; 5 isn't one of its cases", start("a", dict(r=["case_of", "s", "a", [], None], s=P), declarations=[["a", 0]]), (0, OUT("option.0(⟨⟩)"), [998, 100])
    yield "visit-0-of-nothing", "264j", "visit 0 and an unknown occurrence are two grounds for linked-exact", start("a", READ, select=["d", "nowhere", 0]), E2
    yield "entry-of-another-definition", "264l", "it is known and structural", start("a", READ, defs=dict(f=dict(parameters=["q"], root="b", sites=dict(b=["local", "f.q"]))), select=["f", "entry", 1]), (0, ("ground", "structural-selection"), None)
    # t0 = the empty tuple, t(k) = the pair of t(k-1) with itself: 2^(k+1)-1 visits. 100,000 = 1 + the sizes below, greatest first
    def walk(n):
        pool, left, kids = {"t0": ["tuple", []], **{f"t{k}": ["tuple", [f"t{k - 1}"] * 2] for k in range(1, 16)}}, n - 1, []
        for k in range(15, -1, -1):
            while left >= 2 ** (k + 1) - 1: kids.append(f"t{k}"); left -= 2 ** (k + 1) - 1
        return start("a", dict(r=["get", "s", "t"], s=P, t=L("n")), x=["tuple", kids], pool=dict(pool, n=10 ** 6))
    # the offered walk and the one visit of the literal n: get.outside costs h(t)+h(i)+1 = 1+20+1 = 22, with entry and two reads 25
    yield "100000-visits", "264q", "contract 36: offered and literal roots share 100,000 visits", walk(99999), (0, OUT("option.0(⟨⟩)"), [975, 100])
    yield "100001-visits", "264r", "one more is too many", walk(100000), E2
    # ---- roots, and a name declared twice
    CASE = lambda *c: dict(EMPTY, c=["case", *c, "e"])
    yield "offered-case-of-another-count", "449a", "the count of a stored case is compared with the declared one", start("a", READ, x=["case", "a", 3, 0, "e"], pool=EMPTY, declarations=[["a", 2]]), (0, ("ground", "choice-descriptor-outside-program"), None)
    yield "offered-case-undeclared", "449b", "and there must be one", start("a", READ, x=["case", "a", 2, 0, "e"], pool=EMPTY), (0, ("ground", "choice-descriptor-outside-program"), None)
    yield "listed-case-of-another-count", "449c", "the same at a root of builtin_pool", start("a", READ, pool=CASE("a", 3, 0), builtin_pool=["c"], declarations=[["a", 2]]), (0, ("ground", "choice-descriptor-outside-program"), None)
    yield "listed-case-out-of-range", "449d", "a stored number is compared with the stored count there too", start("a", READ, pool=CASE("a", 2, 2), builtin_pool=["c"], declarations=[["a", 2]]), (0, ("ground", "root-case-number-out-of-range"), None)
    # option.0(5) times itself: wrong kind, 1+1+1; entry and two reads 3
    yield "option-0-of-a-number", "451", "it isn't the admitted none", start("a", dict(r=["prim", "mul", ["s", "s"]], s=P), x=["case", "option", 2, 0, "y"], pool=dict(y=5)), (0, OUT("option.0(⟨⟩)"), [994, 100])
    # ---- one document with every form of a list, changed at one place
    import copy
    def forms(change):
        d = start("a", dict(r=["let", "s", "t"], s=["tuple", ["u", "v"]], u=["length", "w"], w=["literal", "t"], v=["case", "a", 0, "k"], k=P, t=["prim", "add", ["m", "n"]], m=["get", "o", "z"], o=["local", "d.r"], z=["literal", "n"], n=["call", "f", ["q"]], q=["case_of", "j", "a", [[0, "g"]], None], j=["literal", "c"], g=P),
                  pool=dict(n=["natural", 1, "0"], t=["tuple", []], c=["case", "a", 1, 0, "t"]), declarations=[["a", 1]], defs=dict(f=ruled([([["con", "a", 0, [VAR("i")]]], "b"), ([VAR("i")], "c")], dict(b=["local", "f.r0.i"], c=["local", "f.r1.i"]), "q")), stop=(["d", "g", 9], "hold"))
        change(d); return d
    # entry; t (1); its length 1+1 = [2,1]; 5 (1); a.0(5) 3+2 = [5,2]; the pair 1+1+2+1 = [5,3]; its read, 0 and get 2+1 make 5; c, 5 and the call 3; the read of i 1; 0+5: a = 1, b = 3, m = 3, p = bits(12) = 4, w = 4+4+16+8 = 32, c = 3
    yield "every-form", "", "the document that the next ones change", forms(lambda d: 0), (0, OUT(5), [1000 - 1 - 1 - 2 - 1 - 5 - 5 - 5 - 3 - 1 - 32, 100 - 1 - 2 - 3 - 3])
    S = lambda s: lambda d: d["program"]["definitions"]["d"]["sites"][s]
    HEAD = lambda i: lambda d: d["program"]["definitions"]["f"]["rules"][i]["patterns"][0]
    at = [("natural-of-the-pool", lambda d: d["pool"]["n"]), ("tuple-of-the-pool", lambda d: d["pool"]["t"]), ("case-of-the-pool", lambda d: d["pool"]["c"]), ("local", S("o")), ("literal", S("w")), ("let", S("r")), ("call", S("n")), ("tuple", S("s")), ("case", S("v")), ("prim", S("t")),
          ("operands", lambda d: S("t")(d)[2]), ("length", S("u")), ("get", S("m")), ("analysis", S("q")), ("branch", lambda d: S("q")(d)[3][0]), ("variable", HEAD(1)), ("constructor", HEAD(0)), ("declaration", lambda d: d["declarations"][0]), ("selection", lambda d: d["selection"]), ("selection-of-the-schedule", lambda d: d["context"]["schedule"]["selection"])]
    for i, (n, where) in enumerate(at): yield "one-too-many-in-" + n, "447" + chr(97 + i), "a list with one item too many", forms(lambda d: where(d).append(d["program"]["definitions"]["d"]["sites"].setdefault("y", P) and "y" if n == "operands" else 0)), E2
    put = lambda where, i, v: lambda d: where(d).__setitem__(i, v)
    for i, (n, change) in enumerate([("the-choice-of-a-stored-case", put(at[2][1], 1, 7)), ("the-count-of-a-stored-case", put(at[2][1], 2, "1")), ("a-variable", put(HEAD(1), 1, 7)), ("the-choice-of-a-pattern", put(HEAD(0), 1, 7)), ("the-choice-of-a-written-case", put(S("v"), 1, 7)),
                                     ("the-choice-of-an-analysis", put(S("q"), 2, 7)), ("the-definition-of-the-selection", put(at[18][1], 0, 7)), ("the-occurrence-of-the-selection", put(at[18][1], 1, 7)), ("the-visit-of-the-selection", put(at[18][1], 2, "1")), ("a-declared-name", lambda d: d["declarations"].append([7, 1]))]):
        yield "another-kind-at-" + n, "448" + chr(97 + i), "a number where a text is due, or the reverse", forms(change), E2
    for i, (n, change) in enumerate([("the-number-of-a-stored-case", put(at[2][1], 3, "0")), ("the-number-of-a-written-case", put(S("v"), 2, "0")), ("the-number-of-a-pattern", put(HEAD(0), 2, "0")), ("the-number-of-a-branch", put(at[14][1], 0, "0")), ("a-declared-count", lambda d: d.__setitem__("declarations", dict(a=1, b="1"))),
                                     ("the-grant", lambda d: d["grant"].__setitem__("W", "1000")), ("the-cause", lambda d: d["context"]["schedule"].__setitem__("cause", 7)), ("the-visit-of-the-schedule", put(at[19][1], 2, "9")), ("the-fields-of-a-stored-tuple", lambda d: d["pool"].__setitem__("y", ["tuple", "nx"])), ("the-fields-of-a-written-tuple", put(S("s"), 1, "uv")),
                                     ("the-operands", put(S("t"), 2, "mn")), ("the-arguments", put(S("n"), 2, "q")), ("the-parameters", lambda d: d["program"]["definitions"]["d"].__setitem__("parameters", "p")), ("offered", lambda d: d.__setitem__("offered", "h")), ("builtin_pool", lambda d: d.__setitem__("builtin_pool", "t")),
                                     ("the-digits", lambda d: d["pool"].__setitem__("y", ["natural", 2, "21"])), ("the-payload-of-a-stored-case", lambda d: d["pool"].__setitem__("y", ["case", "a", 1, 0, "nowhere"]))]):
        yield "wrong-at-" + n, "453" + chr(97 + i), "a text for a list or a number, a digit 2, a label that isn't there", forms(change), E2
    # ---- the text of a record
    yield "choices-beyond-the-first-plane", "291a", "members are sorted by the bytes of their names, not by UTF-16", start("a", READ, declarations=[["\U0001F600", 1], ["\uE000", 1]]), (0, OUT(5), [998, 100])
    yield "line-separator-in-a-text", "292d", "U+2028 stands as it is", start("a", READ, context=dict(admission="\u2028\u2029")), (0, OUT(5), [998, 100])
    # ---- lines
    yield "stop-before-the-quote-two-deep", "304d", "pending_primitives has the outermost first at a stop before the quote too", start("a", dict(r=["prim", "add", ["s", "m"]], s=P, m=["prim", "mul", ["t", "u"]], t=P, u=P), stop=(["d", "u", 1], "before-quote")), (0, ("stop", dict(cause="why")), [997, 100])
    CALL = dict(r=["call", "f", ["s"]], s=P)
    yield "variables-in-the-first-head", "318c", "some head with variables alone is enough for the manifest", start("a", CALL, declarations=[["a", 1]], defs=dict(f=ruled([([VAR("v")], "b"), ([["con", "a", 0, []]], "c")], dict(b=["local", "f.r0.v"], c=L("x")), "q"))), (0, OUT(5), [996, 100])
    NONE = dict(n=["case_of", "m", "option", [], "k"], m=P, k=P)       # 5 is no case, so the none, bare, for one read
    yield "bare-none-inside-a-pattern", "326", "a variable for the payload of a bare none has argument_origin too", start("a", dict(NONE, r=["call", "f", ["n"]]), defs=dict(f=ruled([([["con", "option", 0, [VAR("v")]]], "b"), ([VAR("w")], "c")], dict(b=["local", "f.r0.v"], c=L("x")), "q"))), (0, OUT("⟨⟩"), [996, 100])
    # entry, read of the case, read of 5; the tuple 1+1+1 = 3, 2
    yield "bare-none-of-an-inner-analysis", "332", "the origin stays that of the inner analysis", start("a", dict(r=["tuple", ["o"]], o=["case_of", "s", "a", [[0, "i"]], None], s=P, i=["case_of", "t", "a", [[0, "k"]], None], t=["local", "d.o.b0"], k=P), x=["case", "a", 1, 0, "y"], pool=dict(y=5), declarations=[["a", 1]]), (0, OUT("⟨option.0(⟨⟩)⟩"), [994, 98])
    yield "bare-none-as-a-completed-argument", "337", "completed has the origin alone, the prepayment both", start("a", dict(NONE, r=["call", "f", ["n", "s"]], s=P), defs=dict(f=dict(parameters=["q", "t"], root="b", sites=dict(b=["local", "f.t"])))), (0, OUT(5), [995, 100])
    # the inner analysis gives the none for one read; it is no case of a, so the outer one gives it again. Then the call and one read
    yield "bare-none-of-a-bare-none", "338", "its payment is the one that goes with the first none, the read of the innermost subject", start("a", dict(NONE, r=["call", "f", ["o"]], o=["case_of", "n", "a", [], "z"], z=P), declarations=[["a", 1]], defs=dict(f=dict(parameters=["q"], root="b", sites=dict(b=["local", "f.q"])))), (0, OUT("option.0(⟨⟩)"), [996, 100])
    # get.outside: h(t)+h(i)+1 = 3; two reads and the entry 3
    yield "index-equals-the-arity", "355a 356", "1 is not below 1: out of range, and the index is read, since bits(1) = bits(1)", start("a", dict(r=["get", "s", "t"], s=P, t=L("i")), x=["tuple", ["y"]], pool=dict(y=5, i=1)), (0, OUT("option.0(⟨⟩)"), [994, 100])
    yield "index-into-the-empty-tuple", "355c", "at arity 0 the index isn't read", start("a", dict(r=["get", "s", "t"], s=P, t=L("i")), x=["tuple", []], pool=dict(i=0)), (0, OUT("option.0(⟨⟩)"), [994, 100])
    yield "length-3", "365b", "the price goes by bits(j): 3 has 2 digits, so [3,2]", start("a", dict(r=["length", "s"], s=P), x=["tuple", ["y", "y", "y"]], pool=dict(y=5)), (0, OUT(3), [995, 98])
    yield "case-of-another-choice-of-the-same-count", "389", "b.0 is no case of a, though both have the count 2", start("a", dict(r=["case_of", "s", "a", [[0, "t"], [1, "u"]], None], s=P, t=P, u=P), x=["case", "b", 2, 0, "y"], pool=dict(y=5), declarations=[["a", 2], ["b", 2]]), (0, OUT("option.0(⟨⟩)"), [998, 100])
    F = dict(f=ruled([([["con", "a", 0, []]], "b"), ([VAR("v")], "c")], dict(b=L("y"), c=["local", "f.r1.v"]), "q"))
    yield "tuple-meets-a-constructor", "398", "a tuple is no case: non-case", start("a", CALL, x=["tuple", ["y"]], pool=dict(y=5), declarations=[["a", 1]], defs=F), (0, OUT("⟨5⟩"), [996, 100])
    yield "payload-is-a-tuple-with-a-field", "399b", "a constructor without child asks for the empty tuple", start("a", CALL, x=["case", "a", 1, 0, "t"], pool=dict(t=["tuple", ["y"]], y=5), declarations=[["a", 1]], defs=F), (0, OUT("a.0(⟨5⟩)"), [996, 100])
    yield "unmatched-in-a-subject", "414", "a call that no rule matches is no stop: no analysis-subject-cut", start("a", dict(CALL, r=["case_of", "c", "option", [], "z"], c=["call", "f", ["s"]], z=P), declarations=[["a", 1]], defs=dict(f=ruled([([["con", "a", 0, []]], "b")], dict(b=L("x")), "q"))), (0, ("failure", [5]), [997, 100])
ROWS = list(rows())
for n, _, _, d, _ in ROWS:
    if d["start"] == "a": d["start"] = n
assert len({r[0] for r in ROWS}) == len(ROWS)

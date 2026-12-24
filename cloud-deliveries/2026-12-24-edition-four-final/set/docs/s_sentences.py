# One document for each sentence of edition 4's page that no document of its set would notice.  seen = the numbers in ../results/sentences.tsv.
def spells(old, new): return lambda s: s.replace(old, new, 1) if s.count(old) else 1 / 0
MAIN = {"parameters": ["p"], "root": "r", "sites": {"r": ["local", "d.p"]}}
def rule(name, body): return {"patterns": [["var", name]], "body": body}
def told(name, no, why, exit=2, pool=None, f=None, main=None, **more):     # f: a second definition, which nobody calls
    more.setdefault("change", None); c = more.pop("change")
    def change(d):
        d["selection"] = ["d", "entry", 1]
        if c: c(d)
    fs = {} if f is None else {"f": f} if "sites" in f else f
    doc(name, why, pool=pool or {"x": 5}, definitions={"d": main or MAIN, **fs}, exit=exit, change=change, seen=no if isinstance(no, tuple) else (no,), **more)
def put(*path, value):
    def c(d):
        for k in path[:-1]: d = d[k]
        d[path[-1]] = value
    return c
def cut(*path):
    def c(d):
        for k in path[:-1]: d = d[k]
        del d[path[-1]]
    return c

# E4-a, other forms that stay rejected
told("refuses-admission-mode", 27, "the member admission_mode, with the text that edition 1 gave it", change=put("admission_mode", value="program-choice-roots"))
told("refuses-rule-mode", 28, "the member rule_mode", change=put("rule_mode", value="guard-free-first-match"))
told("refuses-guard-mode", 29, "the member guard_mode", change=put("guard_mode", value="supplied-membership"))
told("refuses-a-reading", 30, "the member reading", change=put("reading", value="metered"))
told("refuses-a-loop", 31, "the site form for", f={"parameters": ["q"], "root": "l", "sites": {"l": ["for", "a", "b", "c"], "a": ["literal", "x"], "b": ["literal", "x"], "c": ["literal", "x"]}})
told("refuses-a-guarded-call", 33, "a call with a fourth part", f={"parameters": ["q"], "root": "c", "sites": {"c": ["call", "d", ["a"], {}], "a": ["local", "f.q"]}})
told("refuses-a-call-without-arguments", (34, 214), "a call of a definition without parameters", f={"f": {"parameters": [], "root": "a", "sites": {"a": ["literal", "x"]}}, "g": {"parameters": ["q"], "root": "c", "sites": {"c": ["call", "f", []]}}})
told("refuses-a-statement", 35, "the member statement", change=put("statement", value=None))
told("report-place-as-written", 37, "declarations as an object, the faulty name written second and first by its bytes: the report says 1", exit=0, change=put("declarations", value={"z": 1, "option": 1}), text=lambda s: s.replace('{"option":1,"z":1}', '{"z":1,"option":1}', 1))

# E4-a, text and white space
told("refuses-a-byte-order-mark", 82, "the mark before the document", text=lambda s: "\ufeff" + s)
told("refuses-true-as-a-number", 84, "true in the pool: some languages take it for 1 (refuses-true has it where a label is due)", pool={"x": True})
told("refuses-a-sign", 86, "-5 in the pool", text=spells('"x":5', '"x":-5'))
told("refuses-a-fraction", 87, "5.0 in the pool", text=spells('"x":5', '"x":5.0'))
told("refuses-an-exponent", 88, "5e0 in the pool", text=spells('"x":5', '"x":5e0'))
told("refuses-a-backslash", 90, "a letter written with a backslash", text=spells('"build":"B"', '"build":"\\u0042"'))
told("refuses-a-member-twice", (92, 93), "one site written twice, four objects deep", text=spells('"sites":{', '"sites":{"r":["local","d.p"],'))

# E4-a, members
told("refuses-no-declarations", 109, "the member declarations is missing", change=cut("declarations"))
told("refuses-no-builtin-pool", 110, "the member builtin_pool is missing", change=cut("builtin_pool"))
told("refuses-no-selection", 111, "the member selection is missing, for the observer ordinary too", change=cut("selection"))
told("refuses-no-admissions", 112, "the member admissions is missing; it would be a ground if it were taken as empty", change=cut("admissions"))
told("refuses-more-in-context", 113, "a member note of the context", change=put("context", "note", value="n"))
told("refuses-no-build", 114, "the context without build", change=cut("context", "build"))
told("refuses-more-in-descriptors", 115, "a member note of the descriptors", change=put("context", "descriptors", "note", value="n"))
told("refuses-no-hash", 116, "the descriptors without hash", change=cut("context", "descriptors", "hash"))
told("refuses-more-in-program", 117, "a member note of the program", change=put("program", "note", value="n"))
told("refuses-no-entry", 118, "the program without entry", change=cut("program", "entry"))
told("refuses-more-in-definition", 119, "a member note of a definition", f={"parameters": ["q"], "root": "a", "sites": {"a": ["literal", "x"]}, "note": "n"})
told("refuses-no-parameters", 120, "a definition without the member parameters", f={"f": {"root": "a", "sites": {"a": ["literal", "x"]}}})
told("refuses-root-and-rules", 121, "a definition with both", f={"parameters": ["q"], "root": "a", "rules": [], "sites": {"a": ["literal", "x"]}})
told("refuses-no-root-no-rules", 122, "a definition with neither; it would be a ground if it were taken as no rules", f={"parameters": ["q"], "sites": {}})
told("refuses-more-in-rule", 123, "a member note of a rule", f={"parameters": ["q"], "rules": [{**rule("v", "a"), "note": "n"}], "sites": {"a": ["literal", "x"]}})
told("refuses-no-patterns", 124, "a rule without patterns; it would be a ground if it were taken as none", f={"parameters": ["q"], "rules": [{"body": "a"}], "sites": {"a": ["literal", "x"]}})
told("refuses-no-grant", 125, "the member grant is missing: a document error, where an empty one is a ground", change=cut("grant"))
told("refuses-more-in-grant", 126, "a member T of the grant", change=put("grant", "T", value=1))
told("report-no-W", 128, "the grant has only C", exit=0, change=put("grant", value={"C": 5}))
told("report-empty-grant", 129, "the grant has neither: one ground, not two", exit=0, change=put("grant", value={}))
told("refuses-more-in-schedule", 130, "a member note of the schedule", stop=(("d", "r", 1), "commit", "c"), change=put("context", "schedule", "note", value="n"))
told("refuses-no-cause", 131, "a schedule without cause", stop=(("d", "r", 1), "commit", "c"), change=cut("context", "schedule", "cause"))

# E4-a, values
told("refuses-a-number-as-text", 133, "build is 1", change=put("context", "build", value=1))
told("refuses-another-export", 134, 'export is "c"', change=put("context", "export", value="c"))
told("refuses-another-scope", 135, 'scope is "root"', change=put("context", "scope", value="root"))
told("refuses-another-canonical", 136, 'canonical is "K1"', change=put("context", "descriptors", "canonical", value="K1"))
told("refuses-another-hash", 137, 'hash is "H1"', change=put("context", "descriptors", "hash", value="H1"))
told("refuses-a-number-in-quotes", 142, 'a pool value "6"', pool={"x": 5, "y": "6"})
told("refuses-another-width", 143, "2 beside three digits", pool={"x": ["natural", 2, "101"]})
told("refuses-the-digit-2", 144, "a digit that is neither 0 nor 1", pool={"x": ["natural", 2, "12"]})
told("refuses-a-zero-above", 146, "3 with a zero above it", pool={"x": ["natural", 3, "110"]})
told("refuses-no-digits", 149, "0 with no digit", pool={"x": ["natural", 0, ""]})
told("refuses-equal-tuples", 152, "two labels of the empty tuple", pool={"x": 5, "s": ["tuple", []], "t": ["tuple", []]})
told("refuses-a-value-in-itself", 154, "a tuple that contains itself", pool={"x": 5, "t": ["tuple", ["t"]]})
told("refuses-an-unknown-slot", 155, "a slot with a label that the pool lacks", pool={"x": 5, "t": ["tuple", ["y"]]})
told("refuses-an-unknown-admission", 156, "a second handle for a label that the pool lacks", change=put("admissions", "k", value="y"))
told("refuses-two-offered", 157, "two handles are offered", pool={"x": 5, "y": 6}, change=lambda d: (d["admissions"].update(k="y"), d["offered"].append("k")))
told("refuses-none-offered", 158, "no handle is offered", change=put("offered", value=[]))
told("refuses-an-unknown-listed-label", 159, "builtin_pool names a label that the pool lacks", builtin=["y"])
told("refuses-a-grant-in-quotes", 162, 'W is "5"', change=put("grant", value={"W": "5", "C": 5}))
told("reads-declarations-as-object", 163, "an object from choice name to count", exit=0, change=put("declarations", value={"a": 1}))
told("refuses-null-declarations", 165, "declarations is null", change=put("declarations", value=None))
told("refuses-a-selection-of-two", 166, "a selection without a visit", change=put("selection", value=["d", "r"]))

# E4-a, names
def unary(name, p="q", site="a"): return {name: {"parameters": [p], "root": site, "sites": {site: ["local", f"{name}.{p}"]}}}
def ruled(v): return {"parameters": ["q"], "rules": [rule(v, "a")], "sites": {"a": ["local", "f.r0." + v]}}
told("refuses-an-empty-definition-name", 167, "a definition without a name", f=unary(""))
told("refuses-a-dot-in-definition", 168, "a definition f.g", f=unary("f.g"))
told("refuses-an-empty-site-name", 169, "a site without a name", f=unary("f", site=""))
told("refuses-a-dot-in-site", 170, "a site a.b", f=unary("f", site="a.b"))
told("refuses-an-empty-parameter", 171, "a parameter without a name", f=unary("f", p=""))
told("refuses-a-dot-in-parameter", 172, "a parameter q.r", f=unary("f", p="q.r"))
told("refuses-an-empty-variable", 173, "a pattern variable without a name", f=ruled(""))
told("refuses-a-dot-in-variable", 174, "a pattern variable v.w", f=ruled("v.w"))
told("refuses-a-parameter-twice", 179, "two parameters q, and nothing reads them", f={"parameters": ["q", "q"], "root": "a", "sites": {"a": ["literal", "x"]}})
told("refuses-a-site-as-parameter", 180, "a parameter with the name of a site", f=unary("f", p="a"))
told("reads-an-empty-choice-name", 181, "a choice whose name is the empty text", exit=0, declarations=[["", 1]])
told("reads-an-empty-label", 182, "a label that is the empty text", exit=0, pool={"": 5})
told("reads-an-empty-handle", 183, "a handle that is the empty text", exit=0, change=lambda d: d.update(admissions={"": "x"}, offered=[""]))
told("reads-an-empty-batch", 184, "a batch that is the empty text", exit=0, change=put("batch", value=""))
for no, mark, word in ((189, ")", "close-bracket"), (190, ",", "comma"), (191, "\u27e8", "open-angle"), (192, "\u27e9", "close-angle")):
    told(f"refuses-{word}-in-choice", no, f"a declared choice a{mark}", declarations=[["a" + mark, 1]])

# E4-a, trees
LIT = ["literal", "x"]
told("refuses-a-loose-site", 193, "a site that nothing leads to, under a root", f={"parameters": ["q"], "root": "a", "sites": {"a": LIT, "b": LIT}})
told("refuses-a-loose-site-under-rules", 194, "a site that nothing leads to, beside a rule", f={"parameters": ["q"], "rules": [rule("v", "a")], "sites": {"a": LIT, "b": LIT}})
told("refuses-a-child-not-there", 195, "a field that names no site", f={"parameters": ["q"], "root": "a", "sites": {"a": ["tuple", ["b"]]}})
told("refuses-an-entry-without-parameter", 197, "an entry with no parameter", main={"parameters": [], "root": "r", "sites": {"r": LIT}})
told("refuses-an-entry-with-two-parameters", 198, "an entry with two parameters", main={"parameters": ["p", "q"], "root": "r", "sites": {"r": LIT}})
told("refuses-a-shared-rule-body", 200, "two rules with one body", f={"parameters": ["q"], "rules": [rule("v", "a"), rule("w", "a")], "sites": {"a": LIT}})
told("refuses-a-root-below-itself", 201, "a let whose body is the let", f={"parameters": ["q"], "root": "b", "sites": {"a": LIT, "b": ["let", "a", "b"]}})
told("refuses-one-site-twice-in-get", 203, "one site as both operands of a get, which is no prim", f={"parameters": ["q"], "root": "g", "sites": {"g": ["get", "a", "a"], "a": LIT}})
told("refuses-one-site-twice-in-tuple", 204, "one site as two fields", f={"parameters": ["q"], "root": "t", "sites": {"t": ["tuple", ["a", "a"]], "a": LIT}})
told("refuses-an-unbound-local", 205, "a local that names no binder", f={"parameters": ["q"], "root": "a", "sites": {"a": ["local", "f.z"]}})
CASE = lambda one, two, other: ["case_of", "s", "truth", [[0, one]] + ([[1, two]] if two else []), other]
told("refuses-a-local-of-two-binders", 206, "f.r0.b0 is the variable b0 of rule 0 and the first arm at r0", f={"parameters": ["q"], "rules": [rule("b0", "r0")], "sites": {"r0": CASE("a", "b", None), "s": LIT, "a": ["local", "f.r0.b0"], "b": LIT}})
told("refuses-a-let-in-its-initializer", 207, "the first part of a let reads the let", f={"parameters": ["q"], "root": "l", "sites": {"l": ["let", "a", "b"], "a": ["local", "f.l"], "b": LIT}})
told("refuses-an-arm-in-the-else", 208, "the else reads the value of the first arm", f={"parameters": ["q"], "root": "c", "sites": {"c": CASE("a", None, "b"), "s": LIT, "a": LIT, "b": ["local", "f.c.b0"]}})
told("refuses-an-arm-in-another", 209, "the second arm reads the value of the first", f={"parameters": ["q"], "root": "c", "sites": {"c": CASE("a", "b", None), "s": LIT, "a": LIT, "b": ["local", "f.c.b0"]}})
told("refuses-a-variable-of-another-rule", 210, "rule 1 reads the variable of rule 0", f={"parameters": ["q"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "a"}, rule("w", "b")], "sites": {"a": LIT, "b": ["local", "f.r0.v"]}})
told("refuses-a-parameter-in-a-rule", 211, "a rule's body reads the parameter", f={"parameters": ["q"], "rules": [rule("v", "a")], "sites": {"a": ["local", "f.q"]}})
told("refuses-an-unknown-call", 212, "a call of a definition that isn't there", f={"parameters": ["q"], "root": "c", "sites": {"c": ["call", "g", ["a"]], "a": LIT}})
told("refuses-too-few-arguments", 213, "one argument for two parameters", f={"f": {"parameters": ["q", "s"], "root": "a", "sites": {"a": LIT}}, "g": {"parameters": ["q"], "root": "c", "sites": {"c": ["call", "f", ["a"]], "a": LIT}}})
told("refuses-an-unknown-literal", 215, "a literal that the pool lacks", f={"parameters": ["q"], "root": "a", "sites": {"a": ["literal", "y"]}})

# E4-b, S
R = ("d", "r", 1)
A = ["local", "d.p"]
def L(x): return ["literal", x]
def prim(op, x, y): return ["prim", op, [x, y]]
doc("or-of-equal-widths-refused-for-work", "S of `or` is the set {m} also at a = b (E4-b, S and D)", {"r": prim("or", "a", "b"), "a": A, "b": L("y")}, {"x": 5, "y": 6}, short_work(R), seen=(473,))

# E4-i, the second example of the page
doc("example-1-shifted-left-by-9", "the example of E4-i: with W = 3 and C = 1 left the stop is certified, and S and D stand as printed there", {"r": prim("shl", "a", "b"), "a": A, "b": L("y")}, {"x": 1, "y": 9}, left(R, 3, 1), seen=(737,))

# E4-c, names
doc("empty-tuple-listed-only", "the empty tuple of the pool stands in builtin_pool alone: that is a use, so the payload of a comparison has its label (E4-c)", {"r": prim("compare", "a", "a"), "a": A}, {"x": 5, "e": ["tuple", []]}, paid(), builtin=["e"], seen=(588,))
doc("pattern-and-case-are-no-use", "option.0 in a pattern and as a written case, the pool's none and empty tuple unused: the built-in ones keep their names (E4-c)", pool={"x": 5, "e": ["tuple", []], "n": ["case", "option", 2, 0, "e"]}, want=paid(),
    definitions={"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["tuple", ["c", "k"]], "c": prim("compare", "a", "a"), "a": A, "k": ["case", "option", 0, "z"], "z": ["tuple", []]}},
                 "f": {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 0, []]], "body": "b"}, rule("v", "w")], "sites": {"b": L("x"), "w": L("x")}}}, seen=(593, 594))
doc("none-formed-before-a-wrong-kind", "option.0 of an empty tuple is formed, then a wrong kind gives the admitted none: it keeps its own name (E4-c)", {"r": ["tuple", ["k", "w"]], "k": ["case", "option", 0, "z"], "z": ["tuple", []], "w": prim("mul", "a", "t"), "a": A, "t": ["tuple", []]}, {"x": 5}, paid(), seen=(595,))

# E4-d
AN = {"k": ["case_of", "s", "option", [], "o"], "s": A, "o": L("x")}      # an analysis with nothing but an else
told("error-before-ground", 634, "a document error (export) and a ground (the offered handle): the document comes first", change=lambda d: (d["context"].update(export="c"), d.update(offered=["k"])))
told("ground-before-screen", 635, "a ground (no C) and an analysis as operand: the report, no refusal", exit=0, main={"parameters": ["p"], "root": "r", "sites": {"r": prim("mul", "k", "b"), "b": L("x"), **AN}}, change=put("grant", value={"W": 5}))
told("refuses-an-analysis-in-add", 650, "an analysis as operand of `add`", main={"parameters": ["p"], "root": "r", "sites": {"r": prim("add", "k", "b"), "b": L("x"), **AN}})
told("refuses-an-analysis-in-a-branch-not-taken", 658, "the screened product stands in the else, and the subject is no case, so no run comes there", main={"parameters": ["p"], "root": "r", "sites": {"r": ["case_of", "c", "option", [], "m"], "c": A, "m": prim("mul", "k", "b"), "b": L("x"), **AN}})
told("reads-an-analysis-in-a-dead-rule", 659, "the screened product stands in the rule after one with variables only", exit=0, main={"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["a"]], "a": A}},
     f={"parameters": ["q"], "rules": [rule("v", "e"), rule("w", "m")], "sites": {"e": ["local", "f.r0.v"], "m": prim("mul", "k", "b"), "b": L("x"), "k": ["case_of", "s", "option", [], "o"], "s": L("x"), "o": L("x")}})

# E4-e
def stops(at, after, cause="why"): return dict(stop=(at, after, cause))
told("stops-with-an-empty-cause", 667, "a cause that is the empty text", exit=0, **stops(R, "commit", ""))
told("stops-with-a-cause-outside-ASCII", 668, "the record writes the cause as it is", exit=0, **stops(R, "hold", "\u00e9\u2264\U0001d53d /"))
SUM = {"r": prim("mul", "a", "b"), "a": A, "b": L("y")}
doc("refused-for-work-before-its-hold", "a product that the schedule would stop at hold lacks one unit of work: the refusal ends the run (E4-e)", SUM, {"x": 5, "y": 6}, short_work(R), stop=(R, "hold", "why"), seen=(685,))
doc("refused-before-its-commit", "a product that the schedule would stop after its commit lacks one unit of construction: the refusal ends the run (E4-e)", SUM, {"x": 5, "y": 6}, short_construction(R), stop=(R, "commit", "why"), seen=(687,))

# MEMBERS.md: members that have one value in all 552 documents, so a program could write it without looking
def other_names(d): d["context"].update(admission="A2", admission_map="M2", build="B2", program="P2")
told("other-names-in-the-context", (), "admission, admission_map, build and program are not A, M, B, P: start_context has them as written (MEMBERS, `start_context`)", exit=0, change=other_names)
told("report-with-other-names", (), "admission_map and program are not M and P: a report has them as written, in its locus and in its subject (E3-d)", exit=0, change=lambda d: (other_names(d), d.update(offered=["k"])))
TWICE = {"parameters": ["p"], "root": "r", "sites": {"r": ["tuple", ["c", "e"]], "c": ["call", "f", ["a"]], "a": A, "e": ["call", "f", ["b"]], "b": L("y")}}
Q = ["local", "f.q"]
doc("second-visits-in-a-callee", "f is called twice, and calls rules and returns a bare none to a let: activation, visit and definition of those lines are not 1, 1 and d (E3-c)", pool={"x": 5, "y": 6}, want=paid(), definitions={"d": TWICE,
    "f": {"parameters": ["q"], "root": "l", "sites": {"l": ["let", "k", "t"], "k": ["case_of", "s", "option", [], "o"], "s": Q, "o": L("x"), "t": ["tuple", ["m", "g"]], "m": ["local", "f.l"], "g": ["call", "g", ["n"]], "n": Q}},
    "g": {"parameters": ["q"], "rules": [rule("v", "e")], "sites": {"e": ["local", "g.r0.v"]}}})
doc("cut-at-a-second-visit", "the second visit of an analysis in f is cut by a refusal in its subject (E4-e, Interruptions)", pool={"x": 5, "y": 6}, want=short_work(("f", "s", 2)), select=("f", "s", 2), definitions={"d": TWICE,
    "f": {"parameters": ["q"], "root": "r", "sites": {"r": ["case_of", "s", "option", [], "o"], "s": prim("mul", "a", "b"), "a": Q, "b": L("x"), "o": L("x")}}})
doc("certified-at-a-second-visit", "the certified stop of `shl` at the second visit of its site in f (E4-b, The certified stop of `shl`)", pool={"x": 2, "y": 20}, want=left(("f", "r", 2), 3, 0), select=("f", "r", 2), definitions={"d": TWICE,
    "f": {"parameters": ["q"], "root": "r", "sites": {"r": prim("shl", "a", "b"), "a": Q, "b": ["local", "f.q"]}}})

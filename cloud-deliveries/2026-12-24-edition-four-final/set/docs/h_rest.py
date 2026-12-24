# Places of the evaluator that edition 3's documents reach under the name a4-pair and that no document of edition 4 reached (tools/bank_ml.py, "e3as4").
P, L = ["local", "d.p"], (lambda x: ["literal", x]); READ = {"r": P}; X = {"x": 5}
def main(**s): return {"parameters": ["p"], "root": "r", "sites": s}
def ruled(*rules, **s): return {"parameters": ["q"], "rules": [{"patterns": [p], "body": b} for p, b in rules], "sites": s}
V = lambda x: ["var", x]
def no(name, why, change=None, sites=READ, pool=X, **m): doc(name, why, sites, pool, exit=2, change=change, **m)
def at(d, *path, to):
    for k in path[:-1]: d = d[k]
    d[path[-1]] = to

no("refuses-a-program-as-text", "an object is asked for and a text stands there (E4-a)", lambda d: at(d, "program", to="P"))
no("refuses-sites-as-list", "sites are an object, not a list (E4-a)", lambda d: at(d, "program", "definitions", "d", "sites", to=[["r", P]]))
no("refuses-arguments-as-object", "the arguments of a call are a list (E4-a)", sites={"r": ["call", "d", {}]})
no("refuses-an-empty-site-form", "a site without a word for its form (E4-a)", sites={"r": ["let", "a", "b"], "a": P, "b": []})
no("refuses-an-unknown-pattern", "a pattern is `var` or `con` (E4-a)", sites=None, definitions={"d": main(r=P), "f": ruled((["any"], "s"), s=L("x"))})
no("refuses-a-pattern-with-two-children", "a constructor in a pattern has no child or one (E4-a)", sites=None, definitions={"d": main(r=P), "f": ruled((["con", "option", 1, [V("a"), V("b")]], "s"), s=L("x"))})
no("refuses-a-number-as-else", "an else is a site or null (E4-a)", sites={"r": ["case_of", "a", "option", [], 0], "a": P})
no("refuses-an-unknown-pool-form", "a pool entry with another word (E4-a)", pool={"x": 5, "y": ["list", ["x"]]})
no("refuses-a-schedule-as-number", "a schedule is the one text or an object (E4-e)", lambda d: at(d, "context", "schedule", to=0))
no("refuses-another-schedule-text", "the only text of a schedule is no-external-interruption (E4-e)", lambda d: at(d, "context", "schedule", to="none"))
no("refuses-another-moment-of-a-stop", "`after` is before-quote, hold or commit (E4-e)", stop=(("d", "r", 1), "quote", "why"))
no("refuses-a-stop-at-visit-0", "a schedule at a visit 0 is a document error (E4-e)", stop=(("d", "r", 0), "hold", "why"))
no("refuses-a-stop-in-no-definition", "a schedule at a definition that isn't there (E4-e)", stop=(("e", "r", 1), "hold", "why"))
no("refuses-a-stop-at-no-site", "a schedule at a site that isn't there (E4-e)", stop=(("d", "s", 1), "hold", "why"))
no("refuses-a-stop-at-a-let", "a schedule at a site that has no event (E4-e)", stop=(("d", "r", 1), "hold", "why"), sites={"r": ["let", "a", "b"], "a": P, "b": ["local", "d.r"]})
no("refuses-a-stop-at-another-entry", "a schedule at the entry of a definition that is called: only the program's entry has that event (E4-e)", stop=(("f", "entry", 1), "hold", "why"), sites=None, definitions={"d": main(r=["call", "f", ["a"]], a=P), "f": {"parameters": ["q"], "root": "s", "sites": {"s": ["local", "f.q"]}}})
no("refuses-an-unknown-entry", "the entry names no definition (E4-a)", lambda d: at(d, "program", "entry", to="e"))
no("refuses-a-mark-in-a-listed-choice", "a declared choice name with a mark of the printed form (E4-a)", lambda d: at(d, "declarations", to=[["a.b", 1]]))
no("refuses-a-mark-in-a-mapped-choice", "a declared choice name with a mark of the printed form, with declarations as an object (E4-a)", lambda d: at(d, "declarations", to={"a(b": 1}))
doc("case-of-a-choice-declared-twice", "a constructor whose name has no unique resolution adds no ground of its own (E3-d)", {"r": ["case", "c", 7, "a"], "a": P}, X, declarations=[["c", 2], ["c", 2]])
doc("stored-case-of-a-choice-declared-twice", "a value whose choice has no unique resolution adds no ground of its own, since its number is below its own count (E3-d)", READ, {"x": ["case", "c", 2, 1, "y"], "y": 5}, declarations=[["c", 2], ["c", 2]])

for n, sites in (("length-of-a-case", {"r": ["length", "c"]}), ("get-from-a-case", {"r": ["get", "c", "a"]}), ("get-at-a-case", {"r": ["get", "t", "c"], "t": ["tuple", ["b"]], "b": P})):
    s = {**sites, "c": ["case", "option", 1, "e"], "e": P}; s.update({"a": P} if "a" in str(sites) else {})
    s = {k: v for k, v in s.items() if k != "a" or n == "get-from-a-case"}
    doc(n, "an operand that is a case counts 1 and is called a case in its header (E3-b, E4-b)", s, X, paid())
CALL = lambda c: main(r=["call", "f", ["c"]], c=c, a=P)
doc("pattern-without-child-meets-a-payload", "option.0 without a child asks for the empty tuple; the payload 5 isn't one, so the next rule is tried (E3-c)", pool=X, want=paid(), definitions={"d": CALL(["case", "option", 0, "a"]), "f": ruled((["con", "option", 0, []], "s"), (V("w"), "t"), s=L("x"), t=["local", "f.r1.w"])})
doc("pattern-without-child-meets-the-empty-tuple", "a pattern option.0 without a child fits when the payload is the empty tuple (E3-c)", pool=X, want=paid(), definitions={"d": main(r=["call", "f", ["c"]], c=["case", "option", 0, "a"], a=["tuple", []]), "f": ruled((["con", "option", 0, []], "s"), (V("w"), "t"), s=L("x"), t=["local", "f.r1.w"])})
BARE = ["case_of", "a", "option", [], "e"]      # 5 is no option, so this gives the admitted none, without a payment
doc("bare-none-meets-a-rule", "a none without a payment as the argument of rules: the variable keeps its origin (E3-c)", pool=X, want=paid(), definitions={"d": main(r=["call", "f", ["c"]], c=BARE, a=P, e=P), "f": ruled((V("w"), "s"), s=["local", "f.r0.w"])})
doc("bare-none-is-analysed", "a none without a payment as the subject of an analysis (E3-b, choice.analysis)", {"r": ["case_of", "c", "option", [[0, "z"]], "n"], "c": BARE, "a": P, "e": P, "z": ["local", "d.r.b0"], "n": P}, X, paid(), select=("d", "a", 1))
for n, inside in (("tuple", ["tuple", ["m"]]), ("case", ["case", "option", 1, "m"])):
    no(f"screen-under-a-{n}-of-a-rule", f"the screen looks under a {n} in the body of a rule: an analysis as an operand there (E4-d)", sites=None, definitions={"d": main(r=["call", "f", ["a"]], a=P), "f": ruled((V("w"), "s"), s=inside, m=["prim", "mul", ["c", "y"]], c=["case_of", "z", "option", [], "k"], z=["local", "f.r0.w"], k=L("x"), y=L("x"))})

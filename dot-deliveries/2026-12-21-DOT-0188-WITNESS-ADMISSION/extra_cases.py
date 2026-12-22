"""Targeted discriminators constructed after blind hand freeze, before mutation execution."""
from copy import deepcopy
from hand_cases import A, D, M, R, S, add_pool, definition, encoded, entry_sites, locate, rule, ruled, specimen, start


def anal(site="root", selected=None, fallback="fb"):
    return {site: ["case_of", "s", "truth", [] if selected is None else selected, fallback],
            "s": ["local", "e.p"], **({fallback: ["tuple", []]} if fallback is not None else {})}


def b14_sites(p="e.p", root="root"):
    return {root: ["length", "analysis"], "analysis": ["case_of", "subject", "truth", [], "fallback"],
            "subject": ["local", p], "fallback": ["tuple", []]}


def extra():
    d = start()
    yield specimen("D01-wrong-key", d, D("bare-purchase-key"), key="PAPER0188/w/legacy")
    yield specimen("D02-missing-lf", d, D("frame"), raw=encoded(d)[:-1])
    yield specimen("D02-data-after-lf", d, D("frame"), raw=encoded(d) + b" ")
    yield specimen("D04-raw-control", d, D("json-syntax"),
                   raw=encoded(d).replace(b"program-label", b"program-\tlabel"))
    yield specimen("D05-escaped-text", d, D("escaped-input"),
                   raw=encoded(d).replace(b"program-label", b"program-\\u006cabel"))
    yield specimen("D06-negative-zero", d, D("natural-token"),
                   raw=encoded(d).replace(b'"pool":{"n":0}', b'"pool":{"n":-0}'))
    yield specimen("D06-boolean", d, D("boolean-token"),
                   raw=encoded(d).replace(b'"pool":{"n":0}', b'"pool":{"n":true}'))
    yield specimen("D06-leading-zero", d, D("json-syntax"),
                   raw=encoded(d).replace(b'"pool":{"n":0}', b'"pool":{"n":00}'))
    yield specimen("D06-small-exponent", d, D("natural-token"),
                   raw=encoded(d).replace(b'"pool":{"n":0}', b'"pool":{"n":0e0}'))
    yield specimen("D07-lexical-repeat", d, D("duplicate-object-member"),
                   raw=encoded(d).replace(b'"n":0', b'"n":0,"n":1', 1))
    x = deepcopy(d)
    x["context"]["export"] = "a"
    yield specimen("D08-context-domain", x, D("context-domain"))
    for k in ["admission_mode", "rule_mode", "guard_mode", "fixture_key", "result_maps", "reading", "statement"]:
        x = deepcopy(d)
        x[k] = None
        yield specimen("D09-forbid-" + k, x, D("forbidden-field"))
    x = deepcopy(d)
    x["offered"] += ["other"]
    yield specimen("D10-one-handle", x, D("one-offered-handle"))
    x = deepcopy(d)
    x["grant"]["D"] = 0
    yield specimen("D11-third-grant-axis", x, D("grant-shape"))
    x = deepcopy(d)
    del x["grant"]
    yield specimen("D11-missing-grant-object", x, D("required-fields"))
    x = deepcopy(d)
    x["selection"] = ["e", "entry"]
    yield specimen("D12-shape-still-ordinary", x, D("selection-shape"))
    x = deepcopy(d)
    x["builtin_pool"] = ["bad"]
    yield specimen("D14-dangling-reserve", x, D("dangling-builtin"))
    x = deepcopy(d)
    del x["builtin_pool"]
    yield specimen("D14-required-even-empty", x, D("required-fields"))
    yield specimen("D15-undesignated-pool-tag", add_pool(start(), off=["some-tag", 0]), D("pool-entry-form"))
    yield specimen("D16-width-zero", add_pool(start(), off=["natural", 0, ""]), D("binary-width"))
    yield specimen("D16-wrong-digit-count", add_pool(start(), off=["natural", 2, "1"]), D("binary-width"))
    yield specimen("D16-wrong-digit", add_pool(start(), off=["natural", 1, "2"]), D("binary-digit"))
    yield specimen("D16-noncanonical-high", add_pool(start(), off=["natural", 2, "10"]), D("binary-high-digit"))
    yield specimen("D17-dangling-offroot-pool", add_pool(start(), off=["tuple", ["bad"]]), D("dangling-pool"))
    yield specimen("D18-pool-cycle", add_pool(start(), off=["tuple", ["off"]]), D("pool-cycle"))
    yield specimen("D19-text-and-tuple-ordered", add_pool(
        start(), x=1, y=2, first=["tuple", ["x", "y"]], second=["tuple", ["y", "x"]]), A())
    x = deepcopy(d)
    x["declarations"] = [["bad", "2"]]
    yield specimen("D20-count-not-string", x, D("declaration-shape"))
    x = deepcopy(d)
    x["declarations"] = {"é": 2, "e\u0301": 2}
    yield specimen("D20-object-declarations", x, A())
    x = start(profile="a3a-pair", others={
        "unreached": definition(sites={**anal(), "s":["local","unreached.p"], "off": ["tuple", []]}),
    })
    yield specimen("D21-document-before-profile", x, D("disconnected-site"))
    x = deepcopy(d)
    x["context"]["schedule"] = {"selection": ["e", "root", 2], "after": "before-quote",
                                "cause": "test cause", "extra": None}
    yield specimen("D22-schedule-only-listed-keys", x, D("schedule-shape"))
    del x["context"]["schedule"]["extra"]
    x["context"]["schedule"]["after"] = "before"
    yield specimen("D22-unknown-phase", x, D("schedule-shape"))
    x["context"]["schedule"]["after"] = "before-quote"
    yield specimen("D22-positive-unreached-schedule", x, A())
    x = start(entry=entry_sites(anal()))
    x["context"]["schedule"] = {"selection": ["e", "root", 1], "after": "hold", "cause": "paper"}
    yield specimen("D23-structural-schedule", x, D("schedule-target"))

    x = start(entry=definition(root="bad", sites={}))
    yield specimen("W01-unresolved-empty-root", x, D("unknown-root"))
    x = start(entry=definition(root="bad",sites={"root":["local","e.p"]}))
    yield specimen("W01-root-target-is-not-first-site", x, D("unknown-root"))
    x = start(entry=ruled([rule([["var","x"]],"body")], {"body":["tuple", []]}))
    yield specimen("W01-ruled-entry", x, D("plain-unary-entry"))
    x = start(entry=definition(parameters=["root"], sites={"root": ["tuple", []]}))
    yield specimen("W02-parameter-site-collision-even-unused", x, D("parameter-site-collision"))
    x = start(entry=definition(root="bad.dot", sites={"bad.dot": ["tuple", []]}))
    yield specimen("W02-dot-occurrence", x, D("occurrence-name"))
    x = start(entry=entry_sites({"root": ["local", "e.x"]}))
    yield specimen("W03-unbound-local", x, D("local-resolution"))
    x = start(entry=entry_sites(anal(selected=[[0, "yes"]]) | {"yes": ["local", "e.root.b0"]}))
    x["program"]["definitions"]["e"]["sites"]["fb"] = ["local", "e.root.b0"]
    yield specimen("W04-branch-not-visible-in-else", x, D("local-resolution"))
    x = start(others={"f": ruled([rule([["var", "v"]], "body")],
                                 {"body": ["local", "f.q"]})})
    yield specimen("W06-ruled-body-hides-parameter", x, D("local-resolution"))
    x = start(others={"f": ruled([rule([["var","v"]],"b0"), rule([["var","v"]],"b1")],
                                 {"b0": ["local", "f.r0.v"], "b1": ["local", "f.r1.v"]})})
    yield specimen("W06-rule-positions-and-reset", x, A())
    x["program"]["definitions"]["f"]["rules"].reverse()
    yield specimen("W06-rule-position-swap", x, D("local-resolution"))
    x = start(others={"f": definition(sites={"root": ["call", "nowhere", ["arg"]], "arg": ["tuple", []]})})
    yield specimen("W07-unused-call-target-still-resolves", x, D("unknown-call-target"))
    x = start(entry=entry_sites({"root": ["call", "f", ["arg"]], "arg": ["local","e.p"]}),
              others={"f": definition(parameters=["q","r"], sites={"root": ["tuple", []]})})
    yield specimen("W07-positive-but-wrong-arity", x, D("call-arity-mismatch"))
    x = start(entry=entry_sites({"root": ["call", "f", []]}),
              others={"f": definition(parameters=[], sites={"root": ["tuple", []]})})
    yield specimen("W07-nullary-matching-target", x, D("positive-call-arity"))
    yield specimen("W08-unknown-child",
                   start(entry=entry_sites({"root": ["tuple", ["not-written"]]})), D("dangling-child"))
    yield specimen("W08-unknown-literal",
                   start(entry=entry_sites({"root": ["literal", "not-written"]})), D("dangling-literal"))
    yield specimen("W09-cycle",
                   start(entry=entry_sites({"root": ["tuple", ["root"]]})), D("site-cycle"))
    yield specimen("W09-unreached-site",
                   start(entry=entry_sites({"root": ["local", "e.p"], "dead": ["tuple", []]})),
                   D("disconnected-site"))
    yield specimen("W11-reserved-entry-occurrence",
                   start(entry=definition(root="entry", sites={"entry": ["local", "e.p"]})),
                   D("reserved-entry-occurrence"))
    yield specimen("W12-prim-out-of-edition", start(entry=entry_sites({
        "root": ["prim", "divmod", ["a", "a"]], "a": ["local", "e.p"]})), D("primitive-name"))
    yield specimen("W12-prim-has-exactly-two-positions", start(entry=entry_sites({
        "root": ["prim", "compare", ["a", "b", "c"]], "a": ["local", "e.p"],
        "b": ["literal", "n"], "c": ["tuple", []]})), D("primitive-positions"))
    yield specimen("W12-pattern-child-count", start(others={"f": ruled([
        rule([["con", "truth", 1, [["var", "v"], ["var", "w"]]]], "r")],
        {"r": ["tuple", []]})}), D("pattern-payload-arity"))
    x = start(others={"f": ruled([rule([["var", "v"]], "r0"), rule([["var", "v"]], "r1")],
                                 {"r0": ["tuple", []], "r1": ["literal", "missing"]})})
    yield specimen("W13-shadowed-invalid-body", x, D("dangling-literal"))
    x = start(entry=entry_sites({"root": ["tuple", ["x", "y"]], "x": ["local", "e.p"], "y": ["literal", "n"]}))
    yield specimen("W14-object-order-original", x, A())
    x["program"]["definitions"]["e"]["sites"] = dict(reversed(list(x["program"]["definitions"]["e"]["sites"].items())))
    yield specimen("W14-object-order-permuted", x, A())

    for axis in ["W", "C"]:
        x = start()
        del x["grant"][axis]
        yield specimen("G01-one-axis-missing-" + axis, x,
                       R("configuration", "missing-required-grant", locate("export", export="b")))

    x = start()
    x["selection"] = ["e", "root", 0]
    yield specimen("G03-visit-zero-exact-record", x,
                   R("configuration","visit-zero",locate("selection",selection=["e","root",0]),
                     observer="linked-exact"), observer="linked-exact")
    x["selection"] = ["e", "none-such", 1]
    yield specimen("G04-unknown-occurrence-exact-record", x,
                   R("configuration","unknown-occurrence",locate("selection",selection=["e","none-such",1]),
                     observer="linked-exact"), observer="linked-exact")

    x = start()
    x["declarations"] = [["option", 2], ["option", 1]]
    yield specimen("G06-repeated-builtin", x, M(3))
    x["declarations"].pop()
    yield specimen("G06-builtin-single", x,
                   R("admission", "built-in-choice-redeclared", locate("declaration", declaration_position=0),
                     choice="option"))
    x["declarations"] = [["z", 1], ["a", 1], ["z", 1]]
    yield specimen("G06-written-declaration-position", x,
                   R("admission", "duplicate-choice-declaration", locate("declaration", declaration_position=2),
                     choice="z"))

    x = add_pool(start(), c=["case","truth",3,0,"n"])
    x["builtin_pool"] = ["c"]
    yield specimen("G08-stored-count-not-matching", x,
                   R("admission", "choice-descriptor-outside-program", locate("builtin", reference="c"),
                     alternative=0, catalogue_reference="c", choice="truth", count=3, path=["c"]))
    x = add_pool(start(), c=["case","truth",2,2,"n"])
    x["admissions"]["h"] = "c"
    yield specimen("G09-root-input-locus", x,
                   R("admission", "root-case-number-out-of-range", locate("input", handle="h", reference="c"),
                     alternative=2, catalogue_reference="c", choice="truth", count=2, path=["c"]))
    x = add_pool(start(), inside=["case","truth",2,2,"n"], outer=["case","undeclared",1,0,"inside"])
    x["admissions"]["h"] = "outer"
    yield specimen("G09-continue-below-bad-outer", x, M(2))
    x = add_pool(start(), leaf=["case","truth",2,2,"n"], r=["tuple",["leaf","leaf"]])
    x["admissions"]["h"] = "r"
    x["builtin_pool"] = ["leaf"]
    x["program"]["definitions"]["unused"] = definition(sites={"root":["literal","r"]})
    x["grant"] = {}
    x["selection"] = ["absent", "zero", 0]
    yield specimen("G10-disjoint-groups-exact-count", x, M(8), observer="linked-exact",
                   notes="2 input + 2 literal + 1 reserved + 1 grant + 2 selection.")

    x = start(entry=entry_sites({"root":["case","truth",2,"pay"],"pay":["tuple",[]]}))
    yield specimen("G11-constructor-range", x,
                   R("admission","case-number-out-of-range",
                     locate("constructor", definition="e", occurrence="root"),
                     choice="truth", alternative=2,count=2))
    x["program"]["definitions"]["e"]["sites"]["root"][1] = "undeclared"
    yield specimen("G11-constructor-undeclared", x,
                   R("admission","undeclared-choice",locate("constructor",definition="e",occurrence="root"),
                     choice="undeclared",alternative=2))

    x = start(entry=entry_sites(anal(selected=[[2, "b"]]) | {"b":["tuple",[]]}))
    loc = locate("occurrence", definition="e", occurrence="root")
    yield specimen("G13-branch-range", x,
                   R("admission","branch-number-out-of-range",loc,choice="truth",position=0,
                     alternative=2,count=2))
    x = start(entry=entry_sites(anal(selected=[[1, "first"],[1,"second"]]) |
                                {"first":["tuple",[]],"second":["tuple",[]]}))
    yield specimen("G13-duplicate-written-position", x,
                   R("admission","duplicate-branch-number",loc,choice="truth",position=1,
                     alternative=1,count=2))
    x = start(entry=entry_sites(anal(selected=[], fallback=None)))
    yield specimen("G14-incomplete", x, R("admission", "incomplete-case-coverage", loc))
    x["program"]["definitions"]["e"]["sites"]["root"][2] = "none-such"
    yield specimen("G12-analysis-choice-missing", x,
                   R("admission","undeclared-analysis-choice",loc,choice="none-such"))

    x = start(others={"f":ruled([], {})})
    yield specimen("G15-empty-definition", x, R("admission","empty-rule-definition",locate("definition",definition="f")))
    x["context"]["descriptors"]["profile"] = "a3a-pair"
    yield specimen("G19-two-empty-def-grounds", x, M(2))
    x = start(others={"f":ruled([rule([], "r")], {"r":["tuple",[]]})})
    yield specimen("G16-arity-short", x,
                   R("admission","rule-head-arity",locate("rule-head",definition="f",rule=0),
                     expected=1,observed=0))
    x["program"]["definitions"]["f"]["rules"][0]["patterns"] = [
        ["var","v"],["con","truth",2,[["var","v"]]]]
    yield specimen("G16-check-patterns-despite-arity", x, M(3))
    x = start(others={"f":ruled([rule([["con","truth",1,[["con","none-such",0,[]]]]],"r")],{"r":["tuple",[]]})})
    yield specimen("G18-undeclared-nested-pattern", x,
                   R("admission","undeclared-pattern-choice",
                     locate("rule-head",definition="f",rule=0,parameter_position=1,payload_depth=1),
                     choice="none-such"))
    x = start(profile="a3a-pair", others={"f":definition(sites={**anal(), "s":["local","f.p"]})})
    yield specimen("G19-analysis-in-unreached-definition", x,
                   R("profile","missing-operation-row",locate("occurrence",definition="f",occurrence="root"),
                     operation="analysis",profile="a3a-pair"))
    x = start(profile="a3a-pair", others={"f":ruled([rule([["var","v"]],"r")],{"r":["tuple",[]]})})
    yield specimen("G19-empty-price-row-with-no-head-error", x,
                   R("profile","missing-operation-row",locate("definition",definition="f"),
                     operation="rule-selection",profile="a3a-pair"))
    x = start(entry=entry_sites({"root":["case","truth",1,"inner"],
                                "inner":["case","order",2,"arg"],"arg":["local","e.p"]}),profile="a3a-pair")
    yield specimen("G20-nested-case-no-legacy-form-screen", x, A())

    x = start()
    x["grant"] = {}
    x["context"]["schedule"] = {"selection":["e","entry",0],"after":"hold","cause":"paper"}
    yield specimen("R01-shape-before-single-ground", x, D("schedule-visit"))
    x = add_pool(start(), a=["case","truth",2,2,"n"], b=["case","other",1,0,"n"])
    x["program"]["definitions"]["z"] = definition(sites={"root":["literal","a"]})
    x["program"]["definitions"]["a"] = definition(sites={"root":["literal","b"]})
    yield specimen("R04-map-order-no-ground-precedence", x, M(2))
    x["program"]["definitions"] = dict(reversed(list(x["program"]["definitions"].items())))
    yield specimen("R04-map-order-reversed-no-ground-precedence", x, M(2))
    x = add_pool(start(), c=["case","truth",2,2,"n"], z=["tuple",["c"]])
    x["builtin_pool"] = ["z"]
    yield specimen("R04-ordered-path", x,
                   R("admission","root-case-number-out-of-range",locate("builtin",reference="z"),
                     alternative=2,catalogue_reference="c",choice="truth",count=2,path=["z","c"]))

    x = start()
    x["offered"] = ["é"]
    expected = R("admission","unadmitted-handle",locate("handle",admission_map="map-label",offered=["é"]))
    expected["canonical"] = ('{"batch":"PAPER0188","kind":"pre-entry","observer":"ordinary","report":'
                             '{"category":"admission","cause":"unadmitted-handle",'
                             '"detail":"unadmitted-handle","locus":{"admission_map":"map-label",'
                             '"kind":"handle","offered":["é"]},"phase":"pre-entry",'
                             '"subject":{"kind":"program","program":"program-label"}},"start":"w"}\n')
    yield specimen("R06-canonical-utf8-no-escape", x, expected)

    x = start(others={"q":definition(sites=b14_sites("q.p"))})
    yield specimen("S01-uncalled-b14-inactive", x, A())
    x["program"]["definitions"]["f"] = definition(sites={
        "root":["call","q",["a"]],"a":["local","f.p"]})
    x["program"]["definitions"]["e"] = entry_sites({"root":["call","f",["a"]],"a":["local","e.p"]})
    yield specimen("S01-live-call-fixed-point", x, S())
    x = start(entry=entry_sites({"root":["call","f",["a"]],"a":["local","e.p"]}),
              others={"f":ruled([rule([["var","v"]],"first"),rule([["var","v"]],"second")],
                                  {"first":["tuple",[]], **b14_sites("f.r1.v","second")})})
    yield specimen("S02-dead-later-rule-body", x, A())
    x["program"]["definitions"]["f"]["rules"][0]["patterns"] = [["con","truth",0,[["var","v"]]]]
    yield specimen("S02-earlier-conditional-head-no-prediction", x, S())
    x = start(entry=entry_sites({"root": ["call", "f", ["a"]], "a": ["local","e.p"]}),
              others={"f":ruled([rule([["var","v"]],"first")], b14_sites("f.r0.v", "first"))})
    yield specimen("S02-first-unconditional-head-is-live", x, S())
    x = start(entry=entry_sites({
        "root":["case_of","known","truth",[[0,"ok"],[1,"bad"]],None],
        "known":["case","truth",0,"ep"],"ep":["tuple",[]],"ok":["local","e.p"],
        **b14_sites("e.p","bad")}))
    yield specimen("S02-even-predictably-untaken-analysis-branch", x, S())
    x = start(entry=entry_sites({
        "root":["get","l","r"],"l":["local","e.p"],"r":["let","init","body"],
        "init":["literal","n"],**anal("body")}))
    yield specimen("S03-second-operand-through-let", x, S())
    x = start(entry=entry_sites({
        "root":["length","operand"],"operand":["let","b","read"],**anal("b"),
        "read":["local","e.operand"]}))
    yield specimen("S03-do-not-peel-initializer", x, A())
    x = start(entry=entry_sites({
        "root":["length","operand"],"operand":["call","f",["arg"]],"arg":["local","e.p"]}),
        others={"f":definition(sites={**anal(),"s":["local","f.p"]})})
    yield specimen("S03-do-not-look-through-call", x, A())
    x = start(entry=entry_sites({"root":["tuple",["an"]],**anal("an")}))
    yield specimen("S04-case-analysis-as-field", x, A())
    x = start(entry=entry_sites({"root":["call","f",["an"]],**anal("an")}),
              others={"f":definition(sites={"root":["local","f.p"]})})
    yield specimen("S04-case-analysis-as-call-argument", x, A())
    x = start(entry=entry_sites({"root":["case","truth",0,"an"],**anal("an")}))
    yield specimen("S04-case-analysis-as-payload", x, A())
    x = start(entry=definition(root="", parameters=["p"], sites={"":["local",".p"]}))
    x["program"]["entry"] = ""
    x["program"]["definitions"][""] = x["program"]["definitions"].pop("e")
    yield specimen("O03-empty-definition-and-occurrence", x, A())
    x = start(entry=definition(parameters=[""], sites={"root":["local","e."]}))
    yield specimen("O03-empty-parameter-name", x, A())

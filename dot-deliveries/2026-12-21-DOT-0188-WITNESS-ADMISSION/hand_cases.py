"""Small independent paper offers and hand-frozen predictions, not implementation fixtures."""
import json


def definition(root="root", sites=None, parameters=None):
    return {"parameters": ["p"] if parameters is None else parameters,
            "sites": {"root": ["local", "e.p"]} if sites is None else sites, "root": root}


def ruled(rules, sites, parameters=None):
    return {"parameters": ["q"] if parameters is None else parameters,
            "sites": sites, "rules": rules}


def rule(patterns, body):
    return {"patterns": patterns, "body": body}


def start(*, profile="a3b-pair", entry=None, others=None):
    return {
        "batch": "PAPER0188", "start": "w",
        "context": {
            "admission": "admission-label", "admission_map": "map-label",
            "build": "paper-build", "descriptors": {
                "canonical": "paper-descriptor", "hash": "external-binding-assumed", "profile": profile},
            "export": "b", "program": "program-label", "schedule": "no-external-interruption",
            "scope": "serial-root",
        },
        "pool": {"n": 0}, "admissions": {"h": "n"}, "offered": ["h"],
        "grant": {"W": 0, "C": 0}, "declarations": [],
        "program": {"entry": "e", "definitions": {"e": definition() if entry is None else entry,
                                                  **({} if others is None else others)}},
        "selection": ["e", "entry", 1], "builtin_pool": [],
    }


def add_pool(doc, **items):
    doc["pool"].update(items)
    return doc


def entry_sites(sites):
    return definition(sites=sites)


def encoded(doc):
    return (json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def locate(tag, **kw):
    return {"kind": tag, **kw}


def D(code=None):
    expected = {"verdict": "document-error", "exit": 2, "canonical": ""}
    if code is not None:
        expected["model_diagnostic"] = code
    return expected


def A():
    return {"verdict": "accept-to-entry", "exit": None, "canonical": ""}


def S():
    return {"verdict": "post-ground-screen", "exit": 2, "canonical": ""}


def M(n):
    return {"verdict": "multiple-grounds", "exit": 2, "canonical": "", "count": n}


def R(category, cause, loc, observer="ordinary", **extras):
    return {
        "verdict": "pre-entry-report", "exit": 0, "record": {
            "batch": "PAPER0188", "start": "w", "observer": observer, "kind": "pre-entry",
            "report": {
                "category": category, "cause": cause, "detail": cause,
                "phase": "pre-entry", "subject": {"kind": "program", "program": "program-label"},
                "locus": loc, **extras,
            },
        },
    }


def specimen(id_, doc, expected, *, observer="ordinary", key=None, notes="", raw=None):
    return (id_, encoded(doc) if raw is None else raw, observer, key, expected, notes)


def suite():
    d = start()
    yield specimen("H01-zero-grant", d, A(), notes="Both zero fields present. A means reach the entry attempt, not payment.")

    d = start()
    d["grant"] = {}
    r = R("configuration", "missing-required-grant", locate("export", export="b"))
    r["canonical"] = ('{"batch":"PAPER0188","kind":"pre-entry","observer":"ordinary","report":'
                      '{"category":"configuration","cause":"missing-required-grant",'
                      '"detail":"missing-required-grant","locus":{"export":"b","kind":"export"},'
                      '"phase":"pre-entry","subject":{"kind":"program","program":"program-label"}},'
                      '"start":"w"}\n')
    yield specimen("H02-one-grant-ground", d, r, notes="Missing both W and C counts once; exact canonical envelope is fixed.")

    d = start()
    d["grant"] = {}
    d["admissions"]["unused"] = "missing"
    yield specimen("H03-doc-before-ground", d, D("dangling-admission"),
                   notes="Unselected mapping must resolve before grant is counted.")

    d = start()
    d["selection"] = ["absent", "absent", 0]
    yield specimen("H04-ordinary-ignores-selection", d, A(),
                   notes="Syntax valid; nonexistence and zero are ignored by ordinary.")
    yield specimen("H05-linked-two-selection-grounds", d, M(2), observer="linked-exact",
                   notes="Zero and unknown occurrence are independent for linked-exact.")

    d = start()
    d["offered"] = ["hole"]
    yield specimen("H06-offer-unadmitted", d,
                   R("admission", "unadmitted-handle",
                     locate("handle", admission_map="map-label", offered=["hole"])),
                   notes="Offered handle not mapped, so no offered root. Locus retains vector.")

    d = add_pool(start(), bad=["case", "m", 0, 0, "n"], repeat=["tuple", ["bad", "bad"]])
    d["declarations"] = [["m", 1]]
    d["admissions"]["h"] = "repeat"
    d["builtin_pool"] = ["bad"]
    yield specimen("H07-equal-paths-and-independent-faults", d, M(6),
                   notes="Two identical input paths and one reserved path, two grounds per path.")

    d = add_pool(start(), c=["case", "truth", 2, 2, "n"], t=["tuple", ["c"]])
    d["program"]["definitions"]["unused"] = definition(sites={"root": ["literal", "t"]})
    yield specimen("H08-dead-literal-root", d,
                   R("admission", "root-case-number-out-of-range",
                     locate("literal", definition="unused", occurrence="root", reference="t", site="unused.root"),
                     choice="truth", count=2, catalogue_reference="c", alternative=2, path=["t", "c"]),
                   notes="Unused definition still roots literals. Stored and resolved count agree; only ordinal fails.")

    d = add_pool(start(), c=["case", "not-ours", 0, 0, "n"])
    yield specimen("H09-unrooted-bad-tag", d, A(),
                   notes="Globally valid content graph; no rooted tag or ordinal obligation for c.")

    d = add_pool(start(), c=["case", "not-ours", 0, 0, "n"])
    d["builtin_pool"] = ["c"]
    yield specimen("H10-reserved-adds-root", d, M(2),
                   notes="Same pool c now a root. Its missing descriptor and own ordinal are independent.")

    d = start(entry=entry_sites({
        "root": ["case_of", "subj", "m", [[0, "b0"], [0, "b1"]], None],
        "subj": ["local", "e.p"], "b0": ["tuple", []], "b1": ["tuple", []],
    }))
    add_pool(d, bad=["case", "m", 0, 0, "n"])
    d["declarations"] = [["m", 1], ["m", 2]]
    d["admissions"]["h"] = "bad"
    yield specimen("H11-ambiguous-count-but-independent-grounds", d, M(3),
                   notes="Duplicate declaration + duplicate branch + stored range; no undeclared/coverage/count comparison.")

    d = start(entry=entry_sites({
        "root": ["case_of", "subj", "truth", [[2, "b0"], [2, "b1"]], None],
        "subj": ["local", "e.p"], "b0": ["tuple", []], "b1": ["tuple", []],
    }))
    yield specimen("H12-duplicate-range-coverage", d, M(4),
                   notes="Two ranges, one duplicate, one incomplete coverage of 0 and 1; no else.")

    d = start(entry=entry_sites({"root": ["let", "init", "body"],
                                 "init": ["local", "e.root"], "body": ["local", "e.root"]}))
    yield specimen("H13-lexical-binding-before-bind", d, D("local-resolution"),
                   notes="Initializer not in new let binder's scope, even though body is.")

    d["program"]["definitions"]["e"]["sites"]["init"] = ["local", "e.p"]
    yield specimen("H14-lexical-binding-body", d, A(),
                   notes="Initializer references parameter; body references let.")

    f = ruled([rule([["var", "b0"]], "r0")], {
        "r0": ["case_of", "subj", "truth", [[1, "b"]], "fallback"],
        "subj": ["local", "f.r0.b0"], "b": ["local", "f.r0.b0"],
        "fallback": ["local", "f.r0.b0"],
    })
    d = start(others={"f": f})
    yield specimen("H15-cross-kind-display-collision", d, D("local-resolution"),
                   notes="At branch b, arm 0 of analysis r0 and rule 0's b0 have same display, different identities.")

    f["sites"]["b"] = ["tuple", []]
    yield specimen("H16-cross-kind-collision-outside-branch", d, A(),
                   notes="Subject and else read the rule variable only. Collision in a potential display is not blanket ban.")

    d = start(entry=entry_sites({
        "root": ["case_of", "subj", "truth", [[1, "b1"], [0, "b0"]], None],
        "subj": ["local", "e.p"], "b1": ["local", "e.root.b0"], "b0": ["tuple", []],
    }))
    yield specimen("H17-written-position-not-ordinal", d, A(),
                   notes="Case number 1 is first written; b0 binds position zero.")
    d["program"]["definitions"]["e"]["sites"]["root"][3].reverse()
    yield specimen("H18-order-swap-changes-branch", d, D("local-resolution"),
                   notes="After swapping branches the same read is not in scope; object key order is immaterial.")

    d = start(profile="a3a-pair", entry=entry_sites({
        "root": ["prim", "add", ["an", "an"]],
        "an": ["case_of", "s", "truth", [], "other"],
        "s": ["local", "e.p"], "other": ["tuple", []],
    }))
    yield specimen("H19-repeat-prim-written-once", d,
                   R("profile", "missing-operation-row", locate("occurrence", definition="e", occurrence="an"),
                     operation="analysis", profile="a3a-pair"),
                   notes="Allowed duplicated prim child. One written analysis, no B14 before the single report.")

    d["context"]["descriptors"]["profile"] = "a3b-pair"
    yield specimen("H20-b14-live-but-zero-fuel", d, S(),
                   notes="No ground. Live primitive direct operand is analysis despite zero grant.")

    d = start(others={"f": ruled([rule([["var", "v"]], "r0"),
                                  rule([["con", "truth", 2, []]], "r1")],
                                 {"r0": ["tuple", []], "r1": ["tuple", []]})})
    yield specimen("H21-dead-pattern-still-validated", d,
                   R("admission", "pattern-alternative-out-of-range",
                     locate("rule-head", definition="f", rule=1, parameter_position=1, payload_depth=0),
                     choice="truth", alternative=2, count=2),
                   notes="Uncalled definition and shadowed head still validated.")

    d = start(others={"f": ruled([rule([["var", "v"], ["con", "truth", 1, [["var", "v"]]]], "r0")],
                                 {"r0": ["tuple", []]}, parameters=["q", "r"])})
    yield specimen("H22-nested-pattern-coordinate", d,
                   R("admission", "duplicate-pattern-variable",
                     locate("rule-head", definition="f", rule=0, parameter_position=2, payload_depth=1),
                     variable="v"),
                   notes="Earlier parameter binds v. Duplicate at second parameter's payload at depth one.")

    d = start(entry=entry_sites({"root": ["case_of", "s", "", [], None], "s": ["local", "e.p"]}))
    d["declarations"] = [["", 0]]
    yield specimen("H23-zero-choice-empty-spelling", d, A(),
                   notes="Under the literal rules, 0 is natural and empty coverage vacuous; explicit nonempty constraint absent.")

    d = start(entry=entry_sites({"root": ["literal", "bin"]}))
    add_pool(d, bin=["natural", 2, "01"], two=2)
    yield specimen("H24-low-bit-first-and-global-interning", d, D("duplicate-pool-content"),
                   notes="01 is two in low-bit-first representation; unrooted two still duplicates bin.")

    d = start(entry=entry_sites({"root": ["literal", "é"]}))
    add_pool(d, **{"é": 1, "e\u0301": 2})
    yield specimen("H25-exact-spelling-no-unicode-fold", d, A(),
                   notes="NFC and decomposed labels have distinct bytes and values.")

    d = start()
    d["context"]["schedule"] = {"selection": ["e", "entry", 0], "after": "hold", "cause": "paper"}
    yield specimen("H26-schedule-not-observer-selection", d, D("schedule-visit"),
                   notes="Ordinary's ignoring selection semantics does not exempt schedule targets.")

    d = start(entry=entry_sites({"root": ["tuple", ["left", "left"]], "left": ["local", "e.p"]}))
    yield specimen("H27-no-general-sharing", d, D("shared-site"),
                   notes="Two child positions are not a general sharing exception. Only a prim pair can repeat.")

    d = start()
    d["selection"] = ["f", "entry", 1]
    d["program"]["definitions"]["f"] = definition(sites={"root": ["tuple", []]})
    yield specimen("H28-nonentry-entry-is-structural", d,
                   R("admission", "structural-selection", locate("selection", selection=["f", "entry", 1]),
                     observer="linked-exact"), observer="linked-exact",
                   notes="Known definition's virtual entry is structural, not unknown or priced.")


def hand_predictions():
    return [
        {"id": name, "observer": obs, "purchase_key": key, "expected": expected, "derivation": why}
        for name, raw, obs, key, expected, why in suite()
    ]


if __name__ == "__main__":
    print(json.dumps(hand_predictions(), indent=2, ensure_ascii=False))

"""C1, the reader of E3 programs and their offers. Cases by hand from EDITION.md E3-a, E3-d and E3-e, written before the code.
Run: python -B compiler/m2/development/e3_offer.py --emitter       what the emitter takes and refuses. No build
     python -B compiler/m2/development/e3_offer.py NEW_FOLDER      and what the images say. Hold the build and run slots and the memory cap

A case: name, start, observer, answer. The answers:
  ["line", text]    exactly this record, exit 0
  ["count", n]      no record, exit 2, "the start has n pre-entry faults"
  ["bound"]         no record, exit 2, a limit of the walks
  ["error"]         no record: a fault of the document, found by the emitter or, for those in IMAGE, by the image
  ["enter", value]  the run starts and gives this value, or None if it is cut
  ["later", form]   not supported yet, so NOT RUN

The rows root-*, gate-*, decl-*, reserved-* and binary-* have their names from MAP's patch C1. A case root-ROUTE-OUTER-D-S-N has a
declaration of D alternatives and a stored case with count S and number N, inside a tuple or a case.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent / "integration")]
import a1_emit
import a1_offer

L = lambda x: ["literal", x]
P = ["local", "d.p"]


def fn(root, sites, *parameters): return dict(parameters=list(parameters or ("p",)), root=root, sites=sites)
def rules(rows, sites, *parameters): return dict(parameters=list(parameters or ("q",)), rules=[dict(patterns=p, body=b) for p, b in rows], sites=sites)


def doc(d=None, pool=None, declare=None, offer=None, builtin=None, profile="a3a-pair", grant=None, select=("d", "s", 1), schedule="no-external-interruption", **more):
    return dict(batch="C1", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                export="b", program="Pr", schedule=schedule, scope="serial-root"),
                pool=pool if pool is not None else dict(z=0), admissions=dict(h=offer or "z"), offered=["h"], grant=dict(W=1000000, C=1000000) if grant is None else grant,
                declarations=[["a", 2]] if declare is None else declare, program=dict(entry="d", definitions=dict(dict(d=d or fn("s", dict(s=P))), **more)),
                selection=list(select), builtin_pool=builtin or [])


def line(cause, category, locus, observer="ordinary", **extras):
    report = dict(category=category, cause=cause, detail=cause, locus=locus, phase="pre-entry", subject=dict(kind="program", program="Pr"), **extras)
    return ["line", json.dumps(dict(batch="C1", start="S", observer=observer, kind="pre-entry", report=report), sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"]


CASES = []
def case(name, document, answer, observer="ordinary"): CASES.append((name, document, observer, answer))
def both(name, document, answer):
    for o in ("ordinary", "linked-exact"): case(name + (", linked" if o != "ordinary" else ""), document, answer(o) if callable(answer) else answer, o)


# The roots: three routes, two outer entries, declared-stored-number.
READ0 = fn("s", dict(s=L("z")))
for route in ("offer", "dead-literal", "reserved"):
    for outer in ("tuple", "case"):
        for declared, stored, number in ((2, 3, 2), (3, 2, 2), (2, 2, 2)):
            pool = dict(outer=["tuple", ["bad"]] if outer == "tuple" else ["case", "option", 2, 1, "bad"], bad=["case", "a", stored, number, "v"], v=9, z=0)
            d = doc(READ0, pool, [["a", declared]])
            if route == "offer": d["admissions"]["h"], locus = "outer", dict(kind="input", handle="h", reference="outer")
            elif route == "reserved": d["builtin_pool"], locus = ["outer"], dict(kind="builtin", reference="outer")
            else:
                d["program"]["definitions"]["f"] = fn("t", dict(t=L("outer")), "q")
                locus = dict(kind="literal", definition="f", occurrence="t", reference="outer", site="f.t")
            facts = dict(alternative=number, catalogue_reference="bad", choice="a", count=stored, path=["outer", "bad"])
            descriptor, beyond = declared != stored, number >= stored
            both(f"root-{route}-{outer}-{declared}-{stored}-{number}", d, ["count", 2] if descriptor and beyond else (
                lambda o, c="choice-descriptor-outside-program" if descriptor else "root-case-number-out-of-range", l=locus, f=facts: line(c, "admission", l, o, **f)))
# Paths and counts.
BAD = dict(bad=["case", "a", 3, 1, "v"], v=9, z=0)
case("shared-bad-twice", doc(READ0, dict(BAD, t=["tuple", ["bad", "bad"]]), offer="t"), ["count", 2])
case("shared-bad-twice, reserved", doc(READ0, dict(BAD, t=["tuple", ["bad", "bad"]]), builtin=["t"]), ["count", 2])
case("reserved-twice-plus-offer", doc(READ0, dict(BAD, t=["tuple", ["bad", "bad"]]), offer="bad", builtin=["t"]), ["count", 3])
case("one reserved root named twice", doc(READ0, BAD, builtin=["bad", "bad"]), ["count", 2])
case("a bad entry that nothing reaches", doc(READ0, BAD), ["enter", 0])
case("a bad case in a bad case", doc(READ0, dict(BAD, o=["case", "a", 2, 5, "bad"]), offer="o"), ["count", 2])
case("an undeclared name in the pool, number too large", doc(READ0, dict(v=9, z=0, o=["case", "n", 0, 0, "v"]), offer="o"), ["count", 2])
case("an undeclared name in the pool", doc(READ0, dict(v=9, z=0, o=["case", "n", 1, 0, "v"]), offer="o"),
     line("choice-descriptor-outside-program", "admission", dict(kind="input", handle="h", reference="o"), alternative=0, catalogue_reference="o", choice="n", count=1, path=["o"]))
case("a spoiled name in the pool, range alone", doc(READ0, dict(v=9, z=0, o=["case", "a", 7, 7, "v"]), [["a", 2], ["a", 7]], offer="o"), ["count", 2])
case("a spoiled name in the pool, no ground of its own", doc(READ0, dict(v=9, z=0, o=["case", "a", 7, 6, "v"]), [["a", 2], ["a", 7]], offer="o"),
     line("duplicate-choice-declaration", "admission", dict(kind="declaration", declaration_position=1), choice="a"))
case("a built-in name with another count", doc(READ0, dict(v=9, z=0, o=["case", "order", 2, 1, "v"]), offer="o"),
     line("choice-descriptor-outside-program", "admission", dict(kind="input", handle="h", reference="o"), alternative=1, catalogue_reference="o", choice="order", count=2, path=["o"]))
case("a literal twice in one program", doc(fn("s", dict(s=["tuple", ["x", "y"]], x=L("bad"), y=L("bad"))), BAD), ["count", 2])
# The limits: 100,000 passes and 100,001 does not. The literal z costs one step more.
def wide(n, child="v", **more): return dict(more, v=9, z=0, t=["tuple", [child] * n])
case("root-visits-100000", doc(READ0, wide(99998), offer="t"), ["enter", 0])
case("root-visits-100001", doc(READ0, wide(99999), offer="t"), ["bound"])
case("root-visits-100000 with one ground", doc(READ0, dict(wide(99996), **{"t": ["tuple", ["v"] * 99996 + ["bad"]]}, bad=["case", "a", 3, 1, "v"]), offer="t"),
     line("choice-descriptor-outside-program", "admission", dict(kind="input", handle="h", reference="t"), alternative=1, catalogue_reference="bad", choice="a", count=3, path=["t", "bad"]))
many = lambda n: dict({f"n{i}": i for i in range(1, n)}, z=0, t=["tuple", [f"n{i}" for i in range(1, n)]])
case("reserved-labels-100000", doc(READ0, many(100000), builtin=["t"]), ["enter", 0])
case("reserved-labels-100001", doc(READ0, many(100001), builtin=["t"]), ["bound"])
case("reserved-labels are not visits", doc(READ0, dict(many(60000), w=["tuple", ["z"] * 60000]), offer="w", builtin=["t"]), ["enter", 0])
bad = dict(bad=["case", "a", 3, 1, "v"])
case("reserved-grounds-100000", doc(READ0, wide(100000, "bad", **bad), builtin=["t"]), ["count", 100000])
case("reserved-grounds-100001", doc(READ0, wide(100001, "bad", **bad), builtin=["t"]), ["bound"])
case("100000 reserved grounds and one offered", doc(READ0, wide(100000, "bad", **bad), offer="bad", builtin=["t"]), ["count", 100001])
def tower(n): return dict({f"t{i}": ["tuple", [f"t{i-1}", f"t{i-1}"]] for i in range(1, n + 1)}, t0=["case", "a", 3, 1, "v"], v=9, z=0)
case("a tower of 2^16 reserved grounds", doc(READ0, tower(16), builtin=["t16"]), ["count", 65536])
case("a tower of 2^80 reserved grounds", doc(READ0, tower(80), builtin=["t80"]), ["bound"])
case("a tower without a ground", doc(READ0, dict(tower(80), t0=["case", "a", 2, 1, "v"]), builtin=["t80"]), ["enter", 0])
case("a tower that is offered", doc(READ0, dict(tower(80), t0=["case", "a", 2, 1, "v"]), offer="t80"), ["bound"])
# Declarations.
AB = dict(v=0, x=["case", "a", 3, 2, "v"], y=["case", "b", 2, 0, "v"], t=["tuple", ["x", "y"]])
for name, declared in (("decl-ab", [["a", 3], ["b", 2]]), ("decl-ba", [["b", 2], ["a", 3]]), ("decl object", dict(b=2, a=3)), ("decl with more", [["zz", 9], ["b", 2], ["", 1], ["a", 3], ["Z", 0]])):
    both(name + ", offered", doc(pool=AB, declare=declared, offer="t"), ["enter", "⟨a.2(0),b.0(0)⟩"])
TWO = fn("s", dict(s=["tuple", ["x", "y"]], x=["case", "a", 0, "u"], y=["case", "b", 0, "w"], u=P, w=P))
case("decl-ab", doc(TWO, declare=[["a", 2], ["b", 2]]), ["enter", "⟨a.0(0),b.0(0)⟩"])
case("decl-ba", doc(TWO, declare=[["b", 2], ["a", 2]]), ["enter", "⟨a.0(0),b.0(0)⟩"])
case("dead-missing", doc(TWO, declare=[["a", 2], ["b", 2]], f=fn("t", dict(t=["case", "missing", 0, "u"], u=["local", "f.q"]), "q")),
     line("undeclared-choice", "admission", dict(kind="constructor", definition="f", occurrence="t"), choice="missing", alternative=0))
case("redeclare-option", doc(TWO, declare=[["a", 2], ["b", 2], ["option", 2]]), line("built-in-choice-redeclared", "admission", dict(kind="declaration", declaration_position=2), choice="option"))
case("a dead number out of range", doc(f=fn("t", dict(t=["case", "a", 2, "u"], u=["local", "f.q"]), "q")),
     line("case-number-out-of-range", "admission", dict(kind="constructor", definition="f", occurrence="t"), choice="a", alternative=2, count=2))
case("a program's ground and an offer's", doc(declare=[["option", 2]], grant={}), ["count", 2])
case("a mark in a name", doc(declare=[["a.b", 2]]), ["error"])
case("a mark and a report", doc(declare=[["a.b", 2], ["option", 2]]), ["error"])
G = {}
for i, (names, counts) in enumerate((("ba", (3, 2)), ("cab", (4, 3, 2)), ("éAz", (2, 3, 4)), ("Zaz", (5, 1, 2)))):
    declared = [[n * 2, c] for n, c in zip(names, counts)]
    entries = {n: ["case", n, c, c - 1, "v"] for n, c in declared}
    case(f"descriptors out of order {i}", doc(pool=dict(entries, v=1, z=0, t=["tuple", sorted(entries)]), declare=declared, offer="t"),
         ["enter", "⟨" + ",".join(f"{n}.{c-1}(1)" for n, c in sorted(declared)) + "⟩"])
    n, c = declared[-1]
    case(f"descriptors out of order {i}, one wrong", doc(pool=dict(entries, v=1, z=0, t=["tuple", sorted(entries)], **{n: ["case", n, c + 1, 0, "v"]}), declare=declared, offer="t"),
         line("choice-descriptor-outside-program", "admission", dict(kind="input", handle="h", reference="t"), alternative=0, catalogue_reference=n, choice=n, count=c + 1, path=["t", n]))
case("a count beyond a machine word", doc(pool=dict(v=1, z=0, o=["case", "a", 10**30, 5, "v"]), declare=[["a", 10**30]], offer="o"), ["enter", "a.5(1)"])
case("a number beyond a machine word", doc(READ0, dict(v=1, z=0, o=["case", "a", 10**30, 10**30, "v"]), [["a", 10**30]], offer="o"),
     line("root-case-number-out-of-range", "admission", dict(kind="input", handle="h", reference="o"), alternative=10**30, catalogue_reference="o", choice="a", count=10**30, path=["o"]))
# Naturals.
one = lambda e, **more: doc(pool=dict(dict(v=["tuple", []], n=e), **more), offer="n")
both("binary-011", one(["natural", 3, "011"]), ["enter", 6])
case("binary zero", one(["natural", 1, "0"]), ["enter", 0])
case("binary, 100 digits", one(["natural", 100, "0" * 99 + "1"]), ["enter", 2**99])
case("binary, 64 digits", one(["natural", 64, "1" * 64]), ["enter", 2**64 - 1])
for name, e in (("width-disagree", ["natural", 2, "011"]), ("digit-invalid", ["natural", 3, "021"]), ("width-zero", ["natural", 0, ""]), ("a high zero", ["natural", 3, "010"]),
                ("two zeros", ["natural", 2, "00"]), ("a width as text", ["natural", "3", "011"]), ("digits as a number", ["natural", 1, 1]), ("no digits", ["natural", 1]), ("a part more", ["natural", 1, "1", "1"])):
    case(name, one(e), ["error"])
case("one natural in two spellings", one(["natural", 3, "011"], six=6), ["error"])
case("two naturals in two spellings", one(["natural", 3, "011"], six=3), ["enter", 6])
case("zero in two spellings", one(["natural", 1, "0"], six=0), ["error"])
# The gate rows of ROWS-A3A.
case("gate-absent-reserved-list", {k: v for k, v in doc(READ0).items() if k != "builtin_pool"}, ["error"])
case("gate-bad-reserved-label", doc(READ0, builtin=["no"]), ["error"])
GRANT = lambda o: line("missing-required-grant", "configuration", dict(kind="export", export="b"), o)
both("gate-missing-grant-W", doc(READ0, grant=dict(C=1)), GRANT)
both("gate-missing-grant-C", doc(READ0, grant=dict(W=1)), GRANT)
both("gate-empty-grant", doc(READ0, grant={}), GRANT)
case("gate-malformed-selection", doc(READ0, select=("d", "s")), ["error"])
case("gate-malformed-selection, a text", doc(READ0, select=("d", "s", "1")), ["error"])
for k, v in dict(reading="metered", fixture_key="C1/S", statement=None, result_maps={}, admission_mode="program-choice-roots", rule_mode="x", guard_mode="supplied-membership", more=1).items():
    case("gate-" + k, dict(doc(READ0), **{k: v}), ["error"])
case("gate-loop", doc(fn("s", dict(s=["for", "n", "m", "b"], n=P, m=P, b=P))), ["error"])
case("gate-divmod", doc(fn("s", dict(s=["prim", "divmod", ["a", "b"]], a=P, b=P))), ["error"])
case("gate-guards", doc(fn("s", dict(s=["call", "f", ["a"], {}], a=P)), f=fn("t", dict(t=["local", "f.q"]), "q")), ["error"])
UNUSED = rules([([["var", "x"]], "t")], dict(t=["local", "f.r0.x"]))
both("gate-unused-rule", doc(READ0, f=UNUSED), lambda o: line("missing-operation-row", "profile", dict(kind="definition", definition="f"), o, operation="rule-selection", profile="a3a-pair"))
case("gate-unused-rule, a3b", doc(READ0, f=UNUSED, profile="a3b-pair"), ["enter", 0])
ANALYSIS = fn("s", dict(s=["case_of", "u", "option", [[1, "w"]], "x"], u=L("o"), w=["local", "d.s.b0"], x=L("z")))
O = dict(z=0, o=["case", "option", 2, 1, "z"])
both("gate-analysis", doc(ANALYSIS, O), lambda o: ["count", 2] if o != "ordinary" else line("missing-operation-row", "profile", dict(kind="occurrence", definition="d", occurrence="s"), o, operation="analysis", profile="a3a-pair"))
case("gate-analysis, a3b", doc(ANALYSIS, O, profile="a3b-pair"), ["enter", 0])
case("two missing rows", doc(ANALYSIS, O, f=UNUSED), ["count", 2])
# The selection.
SEL = lambda cause, category, triple: line(cause, category, dict(kind="selection", selection=triple), "linked-exact")
LET = fn("s", dict(s=["let", "a", "b"], a=P, b=["local", "d.s"]))
ID = fn("t", dict(t=["local", "f.q"]), "q")
for name, triple, answer in (("visit-zero", ["d", "s", 0], SEL("visit-zero", "configuration", ["d", "s", 0])), ("unknown site", ["d", "no", 1], SEL("unknown-occurrence", "configuration", ["d", "no", 1])),
                             ("unknown definition", ["g", "s", 1], SEL("unknown-occurrence", "configuration", ["g", "s", 1])), ("another entry", ["f", "entry", 1], SEL("structural-selection", "admission", ["f", "entry", 1])),
                             ("unknown and zero", ["g", "s", 0], ["count", 2]), ("the entry", ["d", "entry", 1], ["enter", 0]), ("a site that is never reached", ["f", "t", 1], ["enter", 0]), ("a late visit", ["d", "s", 77], ["enter", 0])):
    d = doc(f=ID, select=triple)
    case("selection, " + name, d, answer, "linked-exact")
    case("selection, " + name + ", ordinary", d, ["enter", 0])
case("a let", doc(LET), ["enter", 0])
case("a rule's site selected", doc(READ0, f=UNUSED, select=("f", "t", 1)), line("missing-operation-row", "profile", dict(kind="definition", definition="f"), "linked-exact", operation="rule-selection", profile="a3a-pair"), "linked-exact")
case("an analysis selected", doc(ANALYSIS, O), ["count", 2], "linked-exact")
case("a let selected beside a ground", doc(LET, declare=[["option", 2]]), ["count", 2], "linked-exact")
case("a case selected beside a ground", doc(TWO, declare=[["a", 2], ["b", 2], ["option", 2]], select=("d", "x", 1)),
     line("built-in-choice-redeclared", "admission", dict(kind="declaration", declaration_position=2), "linked-exact", choice="option"), "linked-exact")
case("an unmapped handle", dict(doc(READ0), offered=["g"]), line("unadmitted-handle", "admission", dict(kind="handle", admission_map="M", offered=["g"])))
case("a mapping to no entry", dict(doc(READ0), admissions=dict(h="z", g="no")), ["error"])
# What runs, and what waits.
case("compare", doc(fn("s", dict(s=["prim", "compare", ["a", "b"]], a=P, b=L("z")))), ["enter", "order.1(⟨⟩)"])
case("less, a3b", doc(fn("s", dict(s=["prim", "compare", ["a", "b"]], a=P, b=L("v"))), dict(z=0, v=9), profile="a3b-pair"), ["enter", "order.0(⟨⟩)"])
case("a case", doc(fn("s", dict(s=["case", "a", 0, "u"], u=P))), ["enter", "a.0(0)"])
WIDE = lambda n: doc(fn("s", dict(s=["case", "a", n, "u"], u=P)), declare=[["a", 10**30]])
case("the largest number of a written case", WIDE(2**64 - 1), ["enter", "a.18446744073709551615(0)"])
case("a written case beyond a machine word", WIDE(2**64), ["later", "a case number beyond a machine word"])  # the evaluator runs it
MAY = "a definition by rules that may not match"
TAGGED = ([["con", "option", 1, [["var", "x"]]]], "t")
ALL = ([["var", "y"]], "u")
RULES = dict(t=["local", "f.r0.x"], u=["local", "f.r1.y"])
case("rules, a3b", doc(fn("s", dict(s=["call", "f", ["a"]], a=P)), f=rules([TAGGED, ALL], RULES), profile="a3b-pair"), ["enter", 0])
case("rules that may not match", doc(fn("s", dict(s=["call", "f", ["a"]], a=P)), f=rules([TAGGED], dict(t=RULES["t"])), profile="a3b-pair"), ["later", MAY])
case("unused rules that may not match", doc(READ0, f=rules([TAGGED], dict(t=RULES["t"])), profile="a3b-pair"), ["later", MAY])
case("one site for both operands", doc(fn("s", dict(s=["prim", "add", ["a", "a"]], a=P))), ["enter", 0])
ADD = fn("s", dict(s=["prim", "add", ["a", "b"]], a=P, b=L("v")))
both("a sum", doc(ADD, dict(z=0, v=9), offer="v"), ["enter", 18])
both("a sum of the wrong kind", doc(ADD, dict(z=0, v=9, o=["case", "a", 2, 1, "z"]), offer="o"), ["enter", "option.0(⟨⟩)"])
both("a difference to zero, zero in the pool", doc(fn("s", dict(s=["prim", "sub", ["a", "b"]], a=P, b=L("v"))), dict(z=0, v=9), offer="v"), ["enter", 0])
both("a difference to zero, no zero", doc(fn("s", dict(s=["prim", "sub", ["a", "b"]], a=P, b=L("v"))), dict(v=9), offer="v"), ["enter", 0])
both("a tuple", doc(fn("s", dict(s=["tuple", ["a", "b"]], a=P, b=L("e"))), dict(z=0, e=["tuple", []])), ["enter", "⟨0,⟨⟩⟩"])
both("a tuple of zeros, twice formed", doc(fn("s", dict(s=["tuple", ["a", "b"]], a=["tuple", ["x"]], b=["tuple", ["y"]], x=P, y=P)), dict(z=0, k=["tuple", ["z"]]), builtin=["k"]), ["enter", "⟨⟨0⟩,⟨0⟩⟩"])
both("length", doc(fn("s", dict(s=["length", "a"], a=P)), dict(z=0, t=["tuple", ["z", "z"]]), offer="t"), ["enter", 2])
both("length of a case", doc(fn("s", dict(s=["length", "a"], a=P)), O, offer="o"), ["enter", "option.0(⟨⟩)"])
both("get", doc(fn("s", dict(s=["get", "a", "b"], a=P, b=L("z"))), dict(z=0, o=["case", "option", 2, 1, "z"], t=["tuple", ["o"]]), offer="t"), ["enter", "option.1(0)"])
both("get outside, none reserved", doc(fn("s", dict(s=["get", "a", "b"], a=P, b=L("v"))), dict(v=9, e=["tuple", []], none=["case", "option", 2, 0, "e"]), offer="e", builtin=["e", "none"]), ["enter", "option.0(⟨⟩)"])
both("none reserved, the empty tuple not named", doc(fn("s", dict(s=["length", "a"], a=P)), dict(v=9, e=["tuple", []], none=["case", "option", 2, 0, "e"]), offer="v", builtin=["none"]), ["enter", "option.0(⟨⟩)"])
CALL = fn("s", dict(s=["call", "f", ["a"]], a=P))
both("a call", doc(CALL, f=ID), ["enter", 0])
both("a call without work", doc(CALL, f=ID, grant=dict(W=2, C=0)), ["enter", None])
case("names that C can't write bare", doc(fn("s,}", {"s,}": ["call", "f g{", ["é??/"]], "é??/": ["local", "d.p%s"]}, "p%s"), select=("d", "é??/", 1), **{"f g{": fn("t'", {"t'": ["local", "f g{.q=1"]}, "q=1")}), ["enter", 0], "linked-exact")
case("empty and odd labels", dict(doc(fn("s", dict(s=L("a,b}"))), {"": 1, "a,b}": 0, "é": ["tuple", [""]]}, builtin=["é", ""]), admissions={"": "é"}, offered=[""]), ["enter", 0])
case("a definition that nothing calls, without parameters", doc(f=dict(parameters=[], root="t", sites=dict(t=["tuple", []]))), ["enter", 0])
ONE_ARM = dict(s=["case_of", "u", "a", [[1, "w"]], "x"], u=L("o"), w=["local", "f.s.b0"], x=L("z"))
for name, f, more in (("", dict(parameters=[], root="s", sites=ONE_ARM), {}), (", by rules", dict(rules([([], "s")], ONE_ARM), parameters=[]), {}),
                      (" that calls another", dict(parameters=[], root="r", sites=dict(ONE_ARM, r=["call", "g", ["s"]])), dict(g=fn("t", dict(t=["local", "g.q"]), "q")))):
    case("an arm in a definition without parameters" + name, doc(READ0, dict(z=0, o=["case", "a", 2, 1, "z"]), [["a", 2]], f=f, profile="a3b-pair", **more), ["enter", 0])
case("the largest number of a case in the pool", doc(pool=dict(v=1, z=0, o=["case", "a", 10**30, 2**64 - 1, "v"]), declare=[["a", 10**30]], offer="o", profile="a3b-pair"), ["enter", "a.18446744073709551615(1)"])
# Scheduled stops: the target is checked. e3_stops.py has the stops themselves.
stop = lambda t, after="hold", **more: dict(dict(selection=list(t), after=after, cause="timer"), **more)
for name, s, answer in (("a stop", stop(("d", "s", 1)), ["enter", None]), ("a stop at the entry", stop(("d", "entry", 1), "commit"), ["enter", None]), ("a stop at another entry", stop(("f", "entry", 1)), ["error"]),
                        ("a stop at no site", stop(("d", "x", 1)), ["error"]), ("a stop at visit zero", stop(("d", "s", 0)), ["error"]), ("a stop after nothing", stop(("d", "s", 1), "after-commit"), ["error"]),
                        ("a stop with more", stop(("d", "s", 1), more=1), ["error"]), ("a stop without a cause", {k: v for k, v in stop(("d", "s", 1)).items() if k != "cause"}, ["error"]), ("a schedule of another word", "other", ["error"])):
    case(name, doc(f=ID, schedule=s), answer)
case("a stop beside a ground", doc(schedule=stop(("d", "s", 1)), grant={}), GRANT("ordinary"))
case("a stop at a let", doc(LET, schedule=stop(("d", "s", 1))), ["error"])
case("a stop at an analysis", doc(ANALYSIS, O, profile="a3b-pair", schedule=stop(("d", "s", 1))), ["error"])
case("a stop at a let beside a ground", doc(LET, schedule=stop(("d", "s", 1)), declare=[["option", 2]]), ["error"])
# One change in a program: the reader refuses each, since the record would not show some of them.
X = fn("s", dict(s=["tuple", ["a", "b", "c", "e", "g", "m"]], a=["case", "a", 1, "a1"], a1=P, b=["case_of", "b1", "option", [[1, "b2"]], "b3"], b1=P, b2=["local", "d.b.b0"], b3=P,
                 c=["let", "c1", "c2"], c1=P, c2=["local", "d.c"], e=["prim", "add", ["e1", "e2"]], e1=L("z"), e2=["length", "e3"], e3=P, g=["get", "g1", "g2"], g1=P, g2=P, m=["call", "f", ["m1"]], m1=P))
V = rules([([["con", "option", 1, [["var", "x"]]]], "t"), ([["con", "option", 0, []]], "u"), ([["var", "y"]], "w")], dict(t=["local", "f.r0.x"], u=["tuple", []], w=["local", "f.r2.y"]))
WHOLE = doc(X, f=V, profile="a3b-pair")
case("the whole program", WHOLE, ["enter", "⟨a.1(0),option.0(⟨⟩),0,option.0(⟨⟩),option.0(⟨⟩),0⟩"])
def change(name, path, value):
    d = json.loads(json.dumps(WHOLE)); at = d["program"]
    for k in path[:-1]: at = at[k]
    if value is KeyError: del at[path[-1]]
    else: at[path[-1]] = value
    case("change: " + name, d, ["error"])
S = ("definitions", "d", "sites"); F = ("definitions", "f"); D = ("definitions", "d")
for name, path, value in (
    ("a member more in the program", ("x",), 1), ("no entry", ("entry",), KeyError), ("the entry is no definition", ("entry",), "g"), ("the entry by rules", ("entry",), "f"), ("the entry is a list", ("entry",), ["d"]),
    ("definitions is a list", ("definitions",), []), ("a definition is a list", ("definitions", "g"), []), ("a member more in a definition", D + ("x",), 1), ("a member more in a ruled definition", F + ("x",), 1),
    ("a root and rules", F + ("root",), "t"), ("neither root nor rules", D + ("root",), KeyError), ("no sites", D + ("sites",), KeyError), ("no parameters", D + ("parameters",), KeyError), ("parameters are a text", D + ("parameters",), "p"),
    ("a parameter is a number", D + ("parameters",), [1]), ("an entry with two parameters", D + ("parameters",), ["p", "q"]), ("an entry without parameters", D + ("parameters",), []), ("a parameter named entry", F + ("parameters",), ["entry"]),
    ("a parameter without a name", F + ("parameters",), [""]), ("a parameter with a dot", F + ("parameters",), ["a.b"]), ("a parameter with a site's name", F + ("parameters",), ["t"]), ("a parameter twice", F + ("parameters",), ["q", "q"]),
    ("rules is an object", F + ("rules",), {}), ("a rule is a list", F + ("rules", 0), []), ("a member more in a rule", F + ("rules", 0, "x"), 1), ("no body", F + ("rules", 0, "body"), KeyError), ("a body that is no site", F + ("rules", 0, "body"), "no"),
    ("a body used twice", F + ("rules", 1, "body"), "t"), ("patterns is an object", F + ("rules", 0, "patterns"), {}), ("a pattern of another word", F + ("rules", 2, "patterns", 0), ["any", "y"]), ("a variable is a number", F + ("rules", 2, "patterns", 0, 1), 1),
    ("a variable without a name", F + ("rules", 2, "patterns", 0, 1), ""), ("a variable with a dot", F + ("rules", 2, "patterns", 0, 1), "a.b"), ("a part more in a variable", F + ("rules", 2, "patterns", 0), ["var", "y", 1]), ("a pattern's number as a text", F + ("rules", 1, "patterns", 0, 2), "0"),
    ("a part more in a pattern", F + ("rules", 1, "patterns", 0), ["con", "option", 0, [], 1]), ("two subpatterns", F + ("rules", 1, "patterns", 0, 3), [["var", "a"], ["var", "b"]]), ("subpatterns is null", F + ("rules", 1, "patterns", 0, 3), None),
    ("a site named entry", S + ("entry",), P), ("a site without a name", S + ("",), P), ("a site with a dot", S + ("x.y",), P), ("a site that nothing reaches", S + ("x",), P), ("a site is an object", S + ("a1",), {}), ("a site is empty", S + ("a1",), []), ("an unknown form", S + ("a1",), ["global", "d.p"]),
    ("sites is a list", D + ("sites",), []), ("a root that is no site", D + ("root",), "no"), ("a root that is a number", D + ("root",), 1),
    ("a part more in a local", S + ("a1",), [*P, 1]), ("a local is a number", S + ("a1", 1), 1), ("a local of another definition", S + ("a1", 1), "f.q"), ("a local that is no binder", S + ("a1", 1), "d.a"), ("a let's own name in its first part", S + ("c1", 1), "d.c"), ("an arm's name in the else", S + ("b3", 1), "d.b.b0"),
    ("an arm's name in the subject", S + ("b1", 1), "d.b.b0"), ("an arm that is not there", S + ("b2", 1), "d.b.b1"), ("a parameter of a ruled definition", F + ("sites", "t", 1), "f.q"), ("another rule's variable", F + ("sites", "t", 1), "f.r2.y"),
    ("a part more in a literal", S + ("e1",), ["literal", "z", 1]), ("a literal is a number", S + ("e1", 1), 0), ("a literal without an entry", S + ("e1", 1), "no"), ("a part more in a let", S + ("c",), ["let", "c1", "c2", "x"]), ("a part less in a let", S + ("c",), ["let", "c1"]),
    ("a call to nobody", S + ("m", 1), "g"), ("a call with no argument", S + ("m", 2), []), ("a call with an argument more", S + ("m", 2), ["m1", "m1"]), ("a call's argument is a text", S + ("m", 2), "m1"), ("a part more in a call", S + ("m",), ["call", "f", ["m1"], 1]),
    ("a tuple with a part more", S + ("s",), [*X["sites"]["s"], 1]), ("a tuple's fields are a text", S + ("s", 1), "a"), ("a field that is no site", S + ("s", 1, 0), "no"), ("a site with two parents", S + ("s", 1, 0), "b"), ("a site in itself", S + ("a", 3), "a"),
    ("a case's number as a text", S + ("a", 2), "1"), ("a case's number is true", S + ("a", 2), True), ("a case's name is a number", S + ("a", 1), 1), ("a part more in a case", S + ("a",), ["case", "a", 1, "a1", 1]),
    ("an arm's number as a text", S + ("b", 3, 0, 0), "1"), ("a part more in an arm", S + ("b", 3, 0), [1, "b2", 1]), ("an arm is an object", S + ("b", 3, 0), {}), ("arms is an object", S + ("b", 3), {}), ("an else is a number", S + ("b", 4), 1), ("a part more in an analysis", S + ("b",), [*X["sites"]["b"], 1]),
    ("a part less in an analysis", S + ("b",), X["sites"]["b"][:4]), ("the operation is a number", S + ("e", 1), 1), ("three operands", S + ("e", 2), ["e1", "e2", "a1"]), ("one operand", S + ("e", 2), ["e1"]), ("a part more in a prim", S + ("e",), ["prim", "add", ["e1", "e2"], 1]),
    ("a sum as E2 writes it", S + ("e",), ["add", "e1", "e2"]), ("a part more in a length", S + ("e2",), ["length", "e3", 1]), ("a part more in a get", S + ("g",), ["get", "g1", "g2", 1]), ("both parts of a get are one site", S + ("g",), ["get", "g1", "g1"])):
    change(name, path, value)
case("an unused parameter twice, not by rules", doc(f=fn("t", dict(t=["tuple", []]), "q", "q")), ["error"])
case("a fault in a dead definition before its row", doc(READ0, f=rules([([["var", "x"]], "t")], dict(t=["local", "f.x"]))), ["error"])
deep = lambda n: [["con", "option", 1, deep(n - 1)]] if n else [["var", "x"]]
case("a pattern at the depth of 64", doc(READ0, f=rules([(deep(28), "t")], dict(t=["local", "f.r0.x"]))), line("missing-operation-row", "profile", dict(kind="definition", definition="f"), operation="rule-selection", profile="a3a-pair"))
case("a pattern beyond the depth of 64", doc(READ0, f=rules([(deep(29), "t")], dict(t=["local", "f.r0.x"]))), ["error"])
last = lambda n: [["con", "option", 1, last(n - 1)]] if n else [["con", "option", 0, []]]
case("a pattern at the depth of 65", doc(READ0, f=rules([(last(28), "t")], dict(t=["tuple", []]))), ["error"])
both("another case over the empty tuple, before none", doc(fn("s", dict(s=["length", "a"], a=P)), dict(v=9, e=["tuple", []], some=["case", "option", 2, 1, "e"], none=["case", "option", 2, 0, "e"]), offer="v", builtin=["some", "none"]), ["enter", "option.0(⟨⟩)"])
case("cases that differ in the count alone, not reached", doc(READ0, dict({f"c{i}": ["case", "a", i, 1, "v"] for i in range(2, 62)}, v=9, z=0)), ["enter", 0])
both("an order in the pool", doc(None, dict(z=0, e=["tuple", []], o=["case", "order", 3, 1, "e"]), offer="o"), ["enter", "order.1(⟨⟩)"])
both("less, with that order in the pool", doc(fn("s", dict(s=["tuple", ["c"]], c=["prim", "compare", ["a", "b"]], a=L("x"), b=L("y"))), dict(x=1, y=2, e=["tuple", []], o=["case", "order", 3, 0, "e"]), offer="o"), ["enter", "⟨order.0(⟨⟩)⟩"])
case("a site named entry that is the root", doc(fn("entry", dict(entry=P))), ["error"])
case("a body of two rules that reads nothing", doc(READ0, f=rules([([["var", "x"]], "t"), ([["var", "y"]], "t")], dict(t=["tuple", []]))), ["error"])
case("a call to a definition with one parameter, two arguments", doc(fn("s", dict(s=["call", "f", ["a", "b"]], a=P, b=P)), f=ID), ["error"])
case("a call to a definition without parameters", doc(fn("s", dict(s=["call", "f", []])), f=dict(parameters=[], root="t", sites=dict(t=["tuple", []]))), ["error"])
case("two variables, one name, one read", doc(READ0, f=rules([([["var", "x"], ["var", "x"]], "t")], dict(t=["local", "f.r0.x"]), "q", "r"), profile="a3b-pair"),
     line("duplicate-pattern-variable", "admission", dict(kind="rule-head", definition="f", rule=0, parameter_position=2, payload_depth=0), variable="x"))
CLASH = fn("s", dict(s=["length", "r0"], r0=["case_of", "u", "option", [[1, "w"]], "x"], u=P, w=["local", "d.r0.b0"], x=P))
case("a branch at a site named r0", doc(CLASH), line("missing-operation-row", "profile", dict(kind="occurrence", definition="d", occurrence="r0"), operation="analysis", profile="a3a-pair"))
case("two binders with one spelling", doc(READ0, f=rules([([["var", "b0"]], "r0")], dict(r0=["case_of", "u", "option", [[1, "w"]], "x"], u=["tuple", []], w=["local", "f.r0.b0"], x=["tuple", []]))), ["error"])
case("one spelling, one binder in scope", doc(READ0, f=rules([([["var", "b0"]], "r0")], dict(r0=["case_of", "u", "option", [[1, "w"]], "x"], u=["tuple", []], w=["tuple", []], x=["local", "f.r0.b0"]))), ["count", 2])


# The faults that lie in the offer alone. The emitter need not see them, and the image must.
ENVELOPE, OFFER = "invalid M1-offer-1 envelope", "image or offer"
IMAGE = {"a high zero": ENVELOPE, "two zeros": ENVELOPE, "gate-malformed-selection": ENVELOPE, "gate-malformed-selection, a text": ENVELOPE,
         "one natural in two spellings": "catalogue: two entries hold one value", "zero in two spellings": "catalogue: two entries hold one value",
         "gate-bad-reserved-label": "catalogue: a reserved label names no entry", "a mapping to no entry": "catalogue: a handle names no entry",
         "a stop at another entry": OFFER, "a stop at no site": OFFER, "a stop at visit zero": OFFER, "a stop after nothing": OFFER,
         "a stop at a let": OFFER, "a stop at an analysis": OFFER, "a stop at a let beside a ground": OFFER}
BOUND = "the walk of the admitted roots reached its bound of 100000 entries"


# SHA-256 over one line "CASE, OBSERVER DIGEST" for each case of a3a-pair that enters and whose value is known, in the order of CASES. Each
# digest is that of the reference evaluator's own standard output for the start, not of ours.
REFERENCE_STREAMS = "a41dac6cfafadae2488450d28c9142f841ae55dec503a916f2f550c8e4f2b639"


def streamed(name, start, answer):
    return answer[0] == "enter" and answer[1] is not None and start["context"]["descriptors"]["profile"] == "a3a-pair"


# One change in an offer whose subject stays. The digest binds the program and the declarations, so these offers are no writer's.
def changed_offers():
    """name, start, bytes of the offer, answer"""
    start = doc(pool=AB, declare=[["a", 3], ["b", 2]], offer="t")
    good = json.loads(a1_emit.prepare(a1_offer.raw(start), "ordinary")[1])
    entered = ["enter", "⟨a.2(0),b.0(0)⟩"]
    # The evaluator runs this one. The image stops as incomplete, with exit 3, and never uses another number.
    for n in (10**25, 2**64):
        beyond = doc(READ0, dict(v=1, z=0, o=["case", "a", 10**30, n, "v"]), [["a", 10**30]], offer="o")
        yield "a case number beyond a machine word, %d" % n, beyond, a1_emit.prepare(a1_offer.raw(beyond), "ordinary")[1], ["limit", "a case number beyond a machine word"]
    for name, change, answer in (
        ("the declarations as an object", dict(declarations=dict(a=3, b=2)), entered), ("another count", dict(declarations=[["a", 4], ["b", 2]]), OFFER),
        ("the declarations exchanged", dict(declarations=[["b", 2], ["a", 3]]), OFFER), ("a declaration less", dict(declarations=[["a", 3]]), OFFER),
        ("a declaration more", dict(declarations=[["a", 3], ["b", 2], ["c", 1]]), OFFER), ("a declaration with another name", dict(declarations=[["a", 3], ["c", 2]]), OFFER),
        ("a declaration of three", dict(declarations=[["a", 3, 1], ["b", 2]]), ENVELOPE), ("a count as a text", dict(declarations=[["a", "3"], ["b", 2]]), ENVELOPE),
        ("an old mode", dict(admission_mode="program-choice-roots"), ENVELOPE), ("a fixture key", dict(fixture_key="C1/S"), ENVELOPE), ("a reading", dict(reading="metered"), ENVELOPE),
        ("a wrong width", dict(pool=dict(good["pool"], n=["natural", 3, "11"])), ENVELOPE), ("a right width", dict(pool=dict(good["pool"], n=["natural", 2, "11"])), entered),
        ("a reserved number", dict(builtin_pool=[1]), ENVELOPE), ("a label reserved twice", dict(builtin_pool=["t", "t"]), entered),
        ("the schedule as a list", dict(context=dict(good["context"], schedule=[])), ENVELOPE), ("another descriptor", dict(context=dict(good["context"], descriptors=dict(good["context"]["descriptors"], canonical="K1"))), OFFER),
        ("another label for the hash", dict(context=dict(good["context"], descriptors=dict(good["context"]["descriptors"], hash="H1"))), OFFER)):
        yield name, start, a1_offer.raw(dict(good, **change)), answer if isinstance(answer, list) else ["refused", answer]
    # The one-change documents of the receiver's test, on an offer of E3. Two of them are sound here: an empty list of declarations,
    # and a case in the pool. All others keep their fault.
    from p2_receive_test import DEMANDS, GOOD, SUBJECT
    text = GOOD.replace(b'"canonical":"K"', b'"canonical":"K0"').replace(b'"hash":"H"', b'"hash":"H0"').replace(b"a2-pair", b"a3a-pair")
    text = text.replace(b'"selection":["d","s",1],', b'"selection":["d","s",1],"builtin_pool":[],')
    start = json.loads(text)
    for member in ("format", "subject", "observer"):
        del start[member]
    start = dict(start, program=dict(entry="d", definitions=dict(d=fn("s", dict(s=P)))))
    digest = a1_offer.subject(start).encode()
    text = text.replace(SUBJECT.encode(), digest)
    if a1_offer.offer(start, digest.decode()) != text or len(DEMANDS) != 68:
        raise AssertionError("the sound offer")
    yield "one change: none", start, text, ["enter", "⟨⟨1,2⟩,⟨1,2⟩⟩"]
    for what, old, new, *_ in DEMANDS:
        old, new = (x.replace(b'"hash":"H"', b'"hash":"H0"').replace(b'["H"]', b'["H0"]').replace(SUBJECT[:16].encode(), digest[:16]).replace(
            SUBJECT[:16].upper().encode(), digest[:16].upper()) for x in (old, new))
        if what == "subject too short":
            old, new = b'"subject":"' + digest[:1], b'"subject":"'
        if text.count(old) != 1:
            raise AssertionError(what)
        sound = what in ("a list of declarations", "a case")
        yield "one change: " + what, start, text.replace(old, new), ["enter", "⟨⟨1,2⟩,⟨1,2⟩⟩"] if sound else ["refused", None]


def contexts():
    """The start_context of three runs, by hand. A zero of the pool has its own name even if nothing reaches it, and the choices are
    in the order of their names, among them the three built in."""
    common = dict(admission="A", admission_map="M", build="B", entry="d", export="b", grant=dict(C=1000000, W=1000000), offered=["h"], program="Pr",
                  schedule="no-external-interruption", scope="serial-root", selection=["d", "s", 1])
    built_in = dict(option=2, order=3, truth=2)
    for name, start, more in (
        ("a zero that nothing reaches", doc(pool=dict(v=5, far=["natural", 1, "0"]), offer="v", declare=[["zz", 9], ["a", 2], ["p", 0]]),
         dict(admitted_input="v", canonical_zero=["canonical", "natural-zero"], choices=dict(built_in, a=2, p=0, zz=9))),
        ("a zero that is offered", doc(declare={}), dict(admitted_input=["canonical", "natural-zero"], canonical_zero=["canonical", "natural-zero"], choices=built_in)),
        ("no zero, a3b", doc(pool=dict(v=5), offer="v", declare=[["é", 10**30]], profile="a3b-pair"),
         dict(admitted_input="v", choices=dict(built_in, é=10**30), meaning_manifest=dict(head_coverage={}, possible_effects=[])))):
        yield name, start, dict(common, descriptors=start["context"]["descriptors"], **more)


def emitted(start, mode="production"):
    """The manifest and None, or None and the refusal. Another kind of error than ValueError goes through: that is no refusal."""
    try:
        return a1_emit.emit(a1_offer.raw(start), mode)[1], None
    except ValueError as e:
        return None, str(e)


def emitter():
    rows = []
    for name, start, observer, answer in CASES:
        made, why = emitted(start)
        if answer[0] == "later":
            ok = why and why.endswith(" not supported yet") and answer[1] in (None, why.removesuffix(" not supported yet"))
        elif answer[0] == "error" and name not in IMAGE:
            # What a changed program is refused for is the reader's to say. The writer of the record refuses some of them too.
            ok = why and why.startswith(("E3 ", "Choice ") if name.startswith(("change: ", "a call to", "an unused", "two binders", "a site named", "a body of")) else "") and not why.endswith(" not supported yet")
        else:
            ok = made
            if made and not made["export"].startswith("none: "):
                ok = made["export"] == a1_offer.subject(start)  # the build's own record and the start's
        rows.append(dict(case=name + ", " + observer, ok=bool(ok), seen=why or made["export"]))
    unused = set(IMAGE) - {name for name, *_ in CASES}
    rows.append(dict(case="the table IMAGE", ok=not unused, seen=sorted(unused)))
    return rows


def judge(name, answer, got):
    code, out, err, live = got
    differ = []
    if (live.get("evidence"), live.get("held_before_close"), live.get("held_by_walk")) != ("ok", 0, 0) or any(
            live.get(a) != live.get(b) for a, b in (("blocks_allocated", "blocks_freed"), ("owners_acquired", "owners_released"), ("pool_acquired", "pool_released_at_close"))):
        differ.append(["account", live])
    kind = answer[0]
    if kind in ("line", "enter"):
        last = json.loads(a1_offer.split(out)[-1]) if out.endswith("\n") else {}
        right = out == answer[1] if kind == "line" else last.get("kind") == "public-projection" and last["projection"].get("result") == answer[1]
        if code or err or not right:
            differ.append([code, err[-300:], out[-500:]])
        return differ
    text = {"count": f"the start has {answer[-1]} pre-entry faults; the pages fix no order among them, so no report is defined", "bound": BOUND,
            "refused": answer[-1], "limit": answer[-1]}.get(kind, IMAGE.get(name))
    if (code, out) != (3 if kind == "limit" else 2, "") or not err.startswith("m1 child: ") or text is not None and err != "m1 child: " + text + "\n":
        differ.append([code, err[-300:], out[-300:]])
    return differ


def images(folder):
    """Every case that has an image, in production, and each that enters also in development. One image serves equal programs."""
    build, _ = a1_offer.workshop(folder)
    jobs = []
    changed = {name: wire for name, _, wire, _ in changed_offers()}
    for name, start, observer, answer in [*CASES, *((name, start, "ordinary", ("context", want)) for name, start, want in contexts()),
                                          *((name, start, "ordinary", answer) for name, start, _, answer in changed_offers())]:
        if emitted(start)[0]:
            jobs += [(name, start, observer, answer, mode) for mode in ("production", "development")[:1 + (answer[0] in ("enter", "context"))]]
    key = lambda job: (json.dumps(emitted(job[1], job[4])[0]["generated"]), job[4])
    plans = {}
    for job in jobs:
        plans.setdefault(key(job), job)
    with ThreadPoolExecutor(3) as pool:
        made = dict(zip(plans, pool.map(lambda job: build("%s %s" % key(job), job[1], job[4], []), plans.values())))

        def run(job):
            name, start, observer, answer, mode = job
            got = a1_offer.child(made[key(job)], changed.get(name) or a1_emit.prepare(a1_offer.raw(start), observer)[1])
            if answer[0] == "context":
                seen = json.loads(a1_offer.split(got[1])[0]).get("start_context") if got[1] else got[2]
                differ = [] if seen == answer[1] and list(seen) == sorted(seen) and list(seen["choices"]) == sorted(seen["choices"]) else [seen]
            else:
                differ = judge(name, answer, got)
            own = name not in changed and streamed(name, start, answer)
            return dict(case=f"{name}, {observer}, {mode}", kind=answer[0], differ=differ,
                        line=f"{name}, {observer} {hashlib.sha256(got[1].encode()).hexdigest()}\n" if own else None)
        rows = list(pool.map(run, jobs))
    for mode in ("production", "development"):
        lines = [r["line"] for r in rows if r.get("line") and r["case"].endswith(", " + mode)]
        same = hashlib.sha256("".join(lines).encode()).hexdigest() == REFERENCE_STREAMS
        rows.append(dict(case="the evaluator's streams, " + mode, kind="streams", differ=[] if same else [len(lines), "another stream"]))
    return rows, len(plans)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--emitter", action="store_true", help="only what the emitter does")
    options = parser.parse_args()
    if options.emitter == bool(options.folder):
        parser.error("either a folder or --emitter")
    if len({(name, observer) for name, _, observer, _ in CASES}) != len(CASES):
        raise AssertionError("two cases with one name")
    writes = emitter()
    rows, count = [], 0
    if options.folder:
        options.folder.mkdir()
        rows, count = images(options.folder)
        (options.folder / "report.json").write_text(json.dumps(dict(rows=rows, writes=writes), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    failed = [r for r in writes if not r["ok"]] + [r for r in rows if r["differ"]]
    for r in failed[:20]:
        print("BAD", ascii(r)[:1200])
    waiting = sum(answer[0] == "later" for *_, answer in CASES)
    print(json.dumps(dict(cases=len(CASES), not_supported_yet_so_not_run=waiting, images=count, runs=dict(Counter(r["kind"] for r in rows)), failed=len(failed))))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

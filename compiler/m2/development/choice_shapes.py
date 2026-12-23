"""A-3, choices: shape cases for choices.py. No build, no image.
Run: python -B compiler/m2/development/choice_shapes.py

The expected grounds have three sources: the report lines of edition E3 in byte-cases.json, a table for the frozen starts
whose program is at fault (GRID), and small documents (SMALL). The last two were written from section E3-d and from
S3 A03, A05, B01 and B03, before choices.py ran."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "compiler/m2/machine"))
import choices
from choices import Analysis, Choice, Ground, Pattern, Rule, grounds, tables

REFERENCE = ROOT / "reference/ocaml"
E3 = ROOT / "compiler/m2/editions/E3"


def ground(cause, locus, category="admission", **extras):
    return Ground(category, cause, locus, extras)


def constructor(occurrence, definition="d0"):
    return dict(kind="constructor", definition=definition, occurrence=occurrence)


def occurrence(occ, definition="d0"):
    return dict(kind="occurrence", definition=definition, occurrence=occ)


def declaration(position):
    return dict(kind="declaration", declaration_position=position)


def head(rule, definition="d1", **place):
    return dict(kind="rule-head", definition=definition, rule=rule, **place)


def definition(name):
    return dict(kind="definition", definition=name)


# The frozen starts of the reference whose program is at fault. Every other one with choices or rules has no ground.
GRID = {
    "B4/G29": [ground("undeclared-choice", constructor("n0"), choice="ch9", alternative=0)],
    "B4/G30": [ground("case-number-out-of-range", constructor("n0"), choice="ch0", alternative=2, count=2)],
    "B6/G10": [ground("undeclared-analysis-choice", occurrence("n2"), choice="ch9")],
    "B6/G11": [ground("branch-number-out-of-range", occurrence("n2"), choice="ch0", position=1, alternative=2, count=2)],
    "B6/G12": [ground("duplicate-branch-number", occurrence("n2"), choice="ch0", position=1, alternative=1, count=2)],
    "B6/G13": [ground("incomplete-case-coverage", occurrence("n2"))],
    "B6/G14": [ground("duplicate-choice-declaration", declaration(1), choice="ch0")],
    "B6/G15": [ground("built-in-choice-redeclared", declaration(0), choice="truth")],
    "B14/G37": [ground("empty-rule-definition", definition("d1"))],
    "B14/G38": [ground("duplicate-pattern-variable", head(0, parameter_position=2, payload_depth=0), variable="x0")],
    "B14/G39": [ground("undeclared-pattern-choice", head(0, parameter_position=1, payload_depth=0), choice="ch2")],
    "B14/G40": [ground("pattern-alternative-out-of-range", head(0, parameter_position=1, payload_depth=0),
                       choice="ch0", alternative=2, count=2)],
    "B14/G41": [ground("rule-head-arity", head(0), expected=1, observed=2)],
}
MIXED = {
    "E3/NoAnalysis": [ground("missing-operation-row", occurrence("n0", "d"), "profile", operation="analysis", profile="a3a-pair")],
    "E3/NoRules": [ground("missing-operation-row", definition("f"), "profile", operation="rule-selection", profile="a3a-pair")],
}


def start(declarations, sites=(), rules=None, parameters=("p",), profile="a3b-pair"):
    """d0 has the sites given, beside its own root. d1 has the rules given."""
    definitions = {"d0": {"parameters": ["p"], "root": "r", "sites": {"r": ["local", "d0.p"], **dict(sites)}}}
    if rules is not None:
        definitions["d1"] = {"parameters": list(parameters), "rules": [{"patterns": p, "body": "b"} for p in rules],
                             "sites": {"b": ["literal", "v0"]}}
    return {"context": {"descriptors": {"profile": profile}}, "declarations": declarations,
            "program": {"entry": "d0", "definitions": definitions}}


def of(choice, arms, otherwise=None):
    return {"a": ["case_of", "s", choice, [[j, f"e{k}"] for k, j in enumerate(arms)], otherwise]}


def var(x):
    return ["var", x]


def con(choice, j, *inner):
    return ["con", choice, j, list(inner)]


BRANCH = occurrence("a")
HUGE = 10 ** 30
SMALL = {
    # Each repetition of a number is one ground, and each occurrence out of range is one, whatever the else.
    "a number out of range twice": (start([["a", 2]], of("a", [2, 2], "e")), [
        ground("branch-number-out-of-range", BRANCH, choice="a", position=0, alternative=2, count=2),
        ground("branch-number-out-of-range", BRANCH, choice="a", position=1, alternative=2, count=2),
        ground("duplicate-branch-number", BRANCH, choice="a", position=1, alternative=2, count=2)]),
    "one number three times": (start([["a", 2]], of("a", [1, 1, 1], "e")), [
        ground("duplicate-branch-number", BRANCH, choice="a", position=k, alternative=1, count=2) for k in (1, 2)]),
    "coverage counts different valid numbers": (start([["a", 2]], of("a", [1, 1])), [
        ground("duplicate-branch-number", BRANCH, choice="a", position=1, alternative=1, count=2),
        ground("incomplete-case-coverage", BRANCH)]),
    "a number out of range covers nothing": (start([["a", 2]], of("a", [0, 2])), [
        ground("branch-number-out-of-range", BRANCH, choice="a", position=1, alternative=2, count=2),
        ground("incomplete-case-coverage", BRANCH)]),
    # Without a resolved choice there is no count, but a repetition needs none.
    "unknown choice, repeated number": (start([], of("z", [0, 0])), [
        ground("undeclared-analysis-choice", BRANCH, choice="z"),
        ground("duplicate-branch-number", BRANCH, choice="z", position=1, alternative=0)]),
    "a name declared twice has no count": (start([["a", 2], ["a", 3]], {**of("a", [7, 7]), "c": ["case", "a", 9, "p"]},
                                                 [[con("a", 9)]]), [
        ground("duplicate-choice-declaration", declaration(1), choice="a"),
        ground("duplicate-branch-number", BRANCH, choice="a", position=1, alternative=7)]),
    "a built-in name declared again has no count": (start([["truth", 5]], of("truth", [4])), [
        ground("built-in-choice-redeclared", declaration(0), choice="truth")]),
    "a built-in name declared twice": (start([["option", 2], ["option", 2]]), [
        ground("built-in-choice-redeclared", declaration(0), choice="option"),
        ground("built-in-choice-redeclared", declaration(1), choice="option"),
        ground("duplicate-choice-declaration", declaration(1), choice="option")]),
    "three declarations of one name": (start([["a", 1], ["b", 1], ["a", 1], ["a", 1]]), [
        ground("duplicate-choice-declaration", declaration(k), choice="a") for k in (2, 3)]),
    # A choice without alternatives: EV-038 permits `z/0`. No number is in range, and nothing is left uncovered.
    "analysis of a choice without alternatives": (start([["z", 0]], of("z", [])), []),
    "the same with an else": (start([["z", 0]], of("z", [], "e")), []),
    "a number of a choice without alternatives": (start([["z", 0]], {**of("z", [0]), "c": ["case", "z", 0, "p"]}, [[con("z", 0)]]), [
        ground("case-number-out-of-range", constructor("c"), choice="z", alternative=0, count=0),
        ground("branch-number-out-of-range", BRANCH, choice="z", position=0, alternative=0, count=0),
        ground("pattern-alternative-out-of-range", head(0, parameter_position=1, payload_depth=0), choice="z", alternative=0, count=0)]),
    # Nothing is allocated by the size of a count or of a number.
    "a count beyond every machine word": (start([["a", HUGE]], {**of("a", [HUGE - 1], "e"), "c": ["case", "a", HUGE, "p"]}), [
        ground("case-number-out-of-range", constructor("c"), choice="a", alternative=HUGE, count=HUGE)]),
    "the same without an else": (start([["a", HUGE]], of("a", [HUGE - 1])), [ground("incomplete-case-coverage", BRANCH)]),
    # Heads. A variable is compared within its head only, and each fault of a head counts by itself.
    "one variable three times": (start([], (), [[var("x"), var("x"), var("x")]], "pqr"), [
        ground("duplicate-pattern-variable", head(0, parameter_position=k, payload_depth=0), variable="x") for k in (2, 3)]),
    "one variable in two heads": (start([], (), [[var("x")], [var("x")]]), []),
    "a nested pattern after a head for everything": (start([["a", 2]], (), [[var("x")], [con("a", 1, con("z", 0, con("a", 2, var("y"))))]]), [
        ground("undeclared-pattern-choice", head(1, parameter_position=1, payload_depth=1), choice="z"),
        ground("pattern-alternative-out-of-range", head(1, parameter_position=1, payload_depth=2), choice="a", alternative=2, count=2)]),
    "a head of wrong length with a fault inside": (start([], (), [[var("x"), con("z", 0, var("x"))]]), [
        ground("rule-head-arity", head(0), expected=1, observed=2),
        ground("undeclared-pattern-choice", head(0, parameter_position=2, payload_depth=0), choice="z"),
        ground("duplicate-pattern-variable", head(0, parameter_position=2, payload_depth=1), variable="x")]),
    # Under a3a-pair the missing rows count beside the other grounds, once for each analysis and each ruled definition.
    "missing rows beside other grounds": (start([], of("z", []), [], profile="a3a-pair"), [
        ground("undeclared-analysis-choice", BRANCH, choice="z"),
        ground("empty-rule-definition", definition("d1")),
        ground("missing-operation-row", BRANCH, "profile", operation="analysis", profile="a3a-pair"),
        ground("missing-operation-row", definition("d1"), "profile", operation="rule-selection", profile="a3a-pair")]),
}

# User choices are numbered from 3 by the bytes of their names. An arm keeps its written place, never its number.
TABLES = start([["b", 2], ["\u00e9", 1], ["Zz", 0], ["a", 4]],
               {**of("b", [1, 0]), "c": ["case", "\u00e9", 0, "p"], "n": ["case", "option", 0, "p"],
                "k": ["case_of", "s", "truth", [], "e"]},
               [[con("a", 3, con("option", 1, var("x"))), con("truth", 0)], [var("x"), var("y")]], "pq")
TABLES_EXPECTED = choices.Tables(
    (Choice("option", 2), Choice("order", 3), Choice("truth", 2), Choice("Zz", 0), Choice("a", 4), Choice("b", 2), Choice("\u00e9", 1)),
    {("d0", "c"): (6, 0), ("d0", "n"): (0, 0)},
    {("d0", "a"): Analysis(5, (1, 0), False), ("d0", "k"): Analysis(2, (), True)},
    {"d1": (Rule("b", (Pattern(((4, 3), (0, 1)), "x"), Pattern(((2, 0),), None))),
            Rule("b", (Pattern((), "x"), Pattern((), "y"))))})


def malformed():
    """Documents that are at fault before any ground is counted."""
    site = lambda item: start([["a", 2]], {"a": item})
    rule = lambda pattern: start([["a", 2]], (), [[pattern]])
    both = start([], (), [[var("x")]])
    both["program"]["definitions"]["d1"]["root"] = "b"
    neither = start([])
    del neither["program"]["definitions"]["d0"]["root"]
    extra = start([], (), [[var("x")]])
    extra["program"]["definitions"]["d1"]["rules"][0]["guard"] = "g"
    return {
        "two subpatterns": rule(con("a", 1, var("x"), var("y"))), "pattern form": rule(["lit", "v0"]),
        "pattern length": rule(["con", "a", 1]), "variable form": rule(["var", 1]), "a root and rules": both,
        "neither root nor rules": neither, "a member beside patterns and body": extra,
        "constructor length": site(["case", "a", 1]), "constructor number": site(["case", "a", -1, "p"]),
        "constructor truth value": site(["case", "a", True, "p"]), "constructor payload": site(["case", "a", 1, ["p"]]),
        "analysis length": site(["case_of", "s", "a", []]), "arm length": site(["case_of", "s", "a", [[0]], "e"]),
        "arm number": site(["case_of", "s", "a", [["0", "x"]], "e"]), "analysis choice": site(["case_of", "s", 3, [], "e"]),
        "else": site(["case_of", "s", "a", [], 0]), "declaration count": start([["a", -1]]), "declaration name": start([[1, 1]]),
        "declaration length": start([["a"]]), "declarations": start("a"),
    }


# The six marks by their numbers, not taken from choices.py: full stop, brackets, comma, and the two angle brackets of a tuple.
MARKS = [chr(c) for c in (0x2E, 0x28, 0x29, 0x2C, 0x27E8, 0x27E9)]
# Signs that look like a mark, or stand near one, or share its bytes. A name may have them.
NEIGHBOURS = [chr(c) for c in (0xFF0E, 0xFF08, 0xFF09, 0xFF0C, 0x3008, 0x3009, 0x2329, 0x232A, 0x27E6, 0x27E7, 0x27EA, 0x27EB,
                               0x3C, 0x3E, 0x201A, 0x2024, 0xB7, 0x3002, 0x3001, 0x3B, 0x3A, 0x5B, 0x5D, 0x7B, 0x7D, 0x2D, 0x2F,
                               0x20, 0x7E8, 0x7E9, 0x1D7E8)]


def declared_names():
    """Which declared names are refused. Both forms of the declarations, and a name that nothing uses."""
    tried = 0
    for profile in ("a3a-pair", "a3b-pair"):
        for mark in MARKS:
            for name in (mark, mark + "ab", "a" + mark + "b", "ab" + mark, "option" + mark + "0"):
                said = f"Choice name {name} has a mark of the printed form, one of {' '.join(MARKS)}"
                for declared in ([["c", 1], [name, 2]], {"c": 1, name: 2}, [["c", 1], ["c", 1], [name, 0]]):
                    for call in (choices.declarations, grounds, tables):
                        if not refused(lambda: call(start(declared, profile=profile)), said):
                            raise AssertionError(f"accepted name: {name!a} by {call.__name__}")
                        tried += 1
        for sign in NEIGHBOURS:
            for name in (sign, sign + "ab", "a" + sign + "b", "ab" + sign):
                item = start([[name, 2]], of(name, [0, 1]), profile=profile)
                if tables(item).choices[3:] != (Choice(name, 2),) or choices.declarations(item) != [[name, 2]]:
                    raise AssertionError(f"lost name: {name!a}")
                tried += 1
        same("the empty name", grounds(start([["", 1]], profile=profile)), [])
    # The built-in choices need no declaration, and to declare one stays a fault with a report.
    if tables(start([])).choices != (Choice("option", 2), Choice("order", 3), Choice("truth", 2)):
        raise AssertionError("built-in choices")
    for name in ("option", "order", "truth"):
        same(name, grounds(start([[name, 2]])), [ground("built-in-choice-redeclared", declaration(0), choice=name)])
    # The rule is for declared names. A name that is only used stays undeclared, which has a report. A wrong form comes first.
    same("an undeclared name with a mark", grounds(start([], {"c": ["case", "a.b", 0, "p"]})), [
        ground("undeclared-choice", constructor("c"), choice="a.b", alternative=0)])
    if not refused(lambda: grounds(start([["a.b", 1], ["c", -1]])), "Choice form of a declaration"):
        raise AssertionError("a wrong form after a name with a mark")
    return tried


def refused(call, stage):
    try:
        call()
    except ValueError as error:
        return str(error).startswith(stage)
    return False


def same(name, found, expected):
    if list(found) != list(expected):
        raise AssertionError(f"{name}: found {found}, expected {expected}")


def frozen():
    """Every frozen start of the reference and of E3, with its key. Two files of the reference have starts of another form."""
    for path in sorted(REFERENCE.glob("b*-program-starts.json")):
        for item in json.loads(path.read_bytes()):
            yield item["batch"] + "/" + item["start"], item
    for path in sorted(p for p in E3.glob("*/*.json") if p.parent.name != "tests"):  # the sealed test set has its own runner
        item = json.loads(path.read_bytes())
        yield item["batch"] + "/" + item["start"], item


def main():
    reached = {}
    # A report line of E3 has the ground, and three members beside it.
    lines = json.loads((E3 / "byte-cases.json").read_bytes())["reports"]
    for item in lines:
        report = json.loads(item["expected_line"])["report"]
        name = item["offer"]["start"]
        for member in ("subject", "phase", "detail"):
            del report[member]
        expected = Ground(report.pop("category"), report.pop("cause"), report.pop("locus"), report)
        found = grounds(item["offer"])
        if expected.cause in choices.CAUSES:
            same(name, found, [expected])
            reached.setdefault(expected.cause, []).append(name)
        else:
            same(name, found, [])
    if len(lines) != 26 or set(reached) != choices.CAUSES:
        raise AssertionError(f"reports of E3: {len(lines)}, causes without one: {choices.CAUSES - set(reached)}")
    known = {**GRID, **MIXED}
    seen = {}
    for name, item in frozen():
        same(name, grounds(item), known.get(name, []))
        seen[name] = seen.get(name, 0) + 1
        for g in grounds(item):
            reached[g.cause].append(name)
        if name not in known:
            tables(item)
    if not all(seen.get(name) == 1 for name in known) or len(seen) < 300:
        raise AssertionError(f"frozen starts seen: {len(seen)}, not once: {[n for n in known if seen.get(n) != 1]}")
    for name, (item, expected) in SMALL.items():
        same(name, grounds(item), expected)
        blocked = any(g.category == "admission" for g in expected)
        if refused(lambda: tables(item), "Choice grounds") != blocked:
            raise AssertionError("tables of a program at fault: " + name)
    if tables(TABLES) != TABLES_EXPECTED:
        raise AssertionError(f"tables: {tables(TABLES)}")
    without_rows = {**TABLES, "context": {"descriptors": {"profile": "a3a-pair"}}}
    if len(grounds(TABLES)) != 0 or len(grounds(without_rows)) != 3 or tables(without_rows) != TABLES_EXPECTED:
        raise AssertionError("a missing row is no fault of the program")
    forms = malformed()
    for name, item in forms.items():
        if not refused(lambda: grounds(item), "Choice form"):
            raise AssertionError("accepted form: " + name)
    tried = declared_names()
    print(f"choice shapes: {len(lines)} reports of E3, {sum(seen.values())} frozen starts, {len(SMALL)} small programs, "
          f"{len(forms)} refused forms, {tried} answers about names: pass")
    if "--reached" in sys.argv:
        for cause, names in sorted(reached.items()):
            print(cause, *names)


if __name__ == "__main__":
    main()

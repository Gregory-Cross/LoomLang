"""A-3, choices: what a program's declarations, constructors, analyses and rule heads say, before any name of a choice is lost.

A choice is a name with a count of alternatives, 0 or more. `grounds` lists every fault of the program for which edition E3
has a report, in the order declarations, constructors, analyses, heads, missing rows. It is data: who prints it adds the
subject, the phase and the detail, and the faults of the offer count beside it. `tables` gives the resolved numbers, and
only for a program without an admission ground. After it nobody needs the name of a choice, except to write a record.

Both read the whole program, also what nothing calls. The reader has already checked the members of the start and that each
site is a list with an operation. A declaration, constructor, analysis, rule or pattern of a wrong form is no ground:
ValueError "Choice form". Neither is a declared name with a mark of the printed form: ValueError "Choice name".
The names of sites and variables are not looked at here."""

from collections import Counter
from dataclasses import dataclass

if __package__:
    from .a1_emit import require
else:
    from a1_emit import require

BUILT_IN = (("option", 2), ("order", 3), ("truth", 2))
# The printed form of a value writes the name of its choice bare. With one of these marks in a name, two values could read alike.
# This serves the printer only and is no principle: quoted names would take the rule away (owner, 2026-12-21).
MARKS = ".(),⟨⟩"
CAUSES = frozenset({
    "built-in-choice-redeclared", "duplicate-choice-declaration", "undeclared-choice", "case-number-out-of-range",
    "undeclared-analysis-choice", "branch-number-out-of-range", "duplicate-branch-number", "incomplete-case-coverage",
    "empty-rule-definition", "rule-head-arity", "duplicate-pattern-variable", "undeclared-pattern-choice",
    "pattern-alternative-out-of-range", "missing-operation-row"})
# This profile reads analyses and rules, but has no row for them.
WITHOUT_ROWS = "a3a-pair"


@dataclass(frozen=True)
class Ground:
    category: str
    cause: str
    locus: dict
    extras: dict


@dataclass(frozen=True)
class Choice:
    name: str
    count: int


@dataclass(frozen=True)
class Analysis:
    choice: int
    alternatives: tuple  # of the arms, in written order: the place in this tuple is the number of the path
    otherwise: bool  # an else is the path after the arms


@dataclass(frozen=True)
class Pattern:
    """A constructor has at most one subpattern, so a pattern is a line of tags. The place of a tag is its payload depth."""
    tags: tuple
    variable: str | None  # at the end of the line. None: the last payload must be the empty tuple


@dataclass(frozen=True)
class Rule:
    body: str
    patterns: tuple


@dataclass(frozen=True)
class Tables:
    choices: tuple  # by number, for the way back from a tag to its name and count
    tags: dict  # (definition, occurrence) of a constructor -> (choice, alternative)
    analyses: dict  # (definition, occurrence) -> Analysis
    heads: dict  # definition -> its rules in written order


# The written forms.

def natural(x):
    return type(x) is int and x >= 0


def listed(x, length):
    return isinstance(x, list) and len(x) == length


def declarations(start):
    """The pairs (name, count) in written order. Only the form of a list can name a choice twice."""
    written = start["declarations"]
    pairs = [list(pair) for pair in written.items()] if isinstance(written, dict) else written
    require(isinstance(pairs, list) and all(listed(p, 2) and isinstance(p[0], str) and natural(p[1]) for p in pairs),
            "Choice form of a declaration")
    for name, _ in pairs:
        require(not any(mark in name for mark in MARKS),
                f"Choice name {name} has a mark of the printed form, one of {' '.join(MARKS)}")
    return pairs


def sites(start, operation):
    """The sites with this operation, in written order: definition, occurrence, item."""
    for name, definition in start["program"]["definitions"].items():
        for occ, item in definition["sites"].items():
            if item[0] == operation:
                yield name, occ, item


def constructors(start):
    for name, occ, item in sites(start, "case"):
        require(len(item) == 4 and isinstance(item[1], str) and natural(item[2]) and isinstance(item[3], str),
                "Choice form of a constructor")
        yield name, occ, item[1], item[2]


def analyses(start):
    for name, occ, item in sites(start, "case_of"):
        require(len(item) == 5 and isinstance(item[1], str) and isinstance(item[2], str) and isinstance(item[3], list)
                and all(listed(arm, 2) and natural(arm[0]) and isinstance(arm[1], str) for arm in item[3])
                and (item[4] is None or isinstance(item[4], str)), "Choice form of an analysis")
        yield name, occ, item[2], [j for j, _ in item[3]], item[4] is not None


def line(pattern):
    """The constructors of a pattern from outside to inside as (choice, alternative), and the variable at its end or None."""
    found = []
    while True:
        if listed(pattern, 2) and pattern[0] == "var" and isinstance(pattern[1], str):
            return found, pattern[1]
        require(listed(pattern, 4) and pattern[0] == "con" and isinstance(pattern[1], str) and natural(pattern[2])
                and isinstance(pattern[3], list) and len(pattern[3]) <= 1, "Choice form of a pattern")
        found.append((pattern[1], pattern[2]))
        if not pattern[3]:
            return found, None
        pattern = pattern[3][0]


def ruled(start):
    """The definitions by rules: name, number of parameters, and for each rule its body and its patterns as lines."""
    for name, definition in start["program"]["definitions"].items():
        require(("root" in definition) != ("rules" in definition), "Choice form of a definition")
        if "rules" in definition:
            rules = definition["rules"]
            require(isinstance(rules, list) and all(isinstance(rule, dict) and set(rule) == {"patterns", "body"}
                    and isinstance(rule["patterns"], list) and isinstance(rule["body"], str) for rule in rules),
                    "Choice form of a rule")
            yield name, len(definition["parameters"]), [(rule["body"], [line(p) for p in rule["patterns"]]) for rule in rules]


# The names of choices.

class Names:
    """What a name denotes. One that is declared twice, or although it is built in, is spoiled: it has no single count."""

    def __init__(self, pairs):
        times = Counter(name for name, _ in pairs)
        built_in = dict(BUILT_IN)
        self.spoiled = {name for name in times if times[name] > 1 or name in built_in}
        user = sorted(((name, count) for name, count in pairs if name not in self.spoiled), key=lambda pair: pair[0].encode("utf-8"))
        self.choices = tuple(Choice(*pair) for pair in (*BUILT_IN, *user))
        self.numbers = {choice.name: index for index, choice in enumerate(self.choices)}

    def undeclared(self, name):
        return name not in self.numbers and name not in self.spoiled

    def count(self, name):
        return None if name in self.spoiled or name not in self.numbers else self.choices[self.numbers[name]].count


def declaration_grounds(pairs):
    built_in = dict(BUILT_IN)
    earlier = set()
    for position, (name, _) in enumerate(pairs):
        for cause, holds in (("built-in-choice-redeclared", name in built_in), ("duplicate-choice-declaration", name in earlier)):
            if holds:
                yield Ground("admission", cause, dict(kind="declaration", declaration_position=position), dict(choice=name))
        earlier.add(name)


def constructor_grounds(start, names):
    for definition, occ, choice, j in constructors(start):
        locus = dict(kind="constructor", definition=definition, occurrence=occ)
        count = names.count(choice)
        if names.undeclared(choice):
            yield Ground("admission", "undeclared-choice", locus, dict(choice=choice, alternative=j))
        elif count is not None and j >= count:
            yield Ground("admission", "case-number-out-of-range", locus, dict(choice=choice, alternative=j, count=count))


def analysis_grounds(start, names):
    """A repeated number needs no count, so it is a ground whatever the choice. The others need one."""
    for definition, occ, choice, alternatives, otherwise in analyses(start):
        locus = dict(kind="occurrence", definition=definition, occurrence=occ)
        count = names.count(choice)
        if names.undeclared(choice):
            yield Ground("admission", "undeclared-analysis-choice", locus, dict(choice=choice))

        def arm(cause, k):
            extras = dict(choice=choice, position=k, alternative=alternatives[k], **({} if count is None else dict(count=count)))
            return Ground("admission", cause, locus, extras)

        if count is not None:
            yield from (arm("branch-number-out-of-range", k) for k, j in enumerate(alternatives) if j >= count)
        met = set()
        for k, j in enumerate(alternatives):
            if j in met:
                yield arm("duplicate-branch-number", k)
            met.add(j)
        if count is not None and not otherwise and sum(j < count for j in met) < count:
            yield Ground("admission", "incomplete-case-coverage", locus, {})


def head_grounds(start, names):
    for definition, parameters, rules in ruled(start):
        if not rules:
            yield Ground("admission", "empty-rule-definition", dict(kind="definition", definition=definition), {})
        for index, (_, patterns) in enumerate(rules):
            locus = dict(kind="rule-head", definition=definition, rule=index)
            if len(patterns) != parameters:
                yield Ground("admission", "rule-head-arity", locus, dict(expected=parameters, observed=len(patterns)))
            bound = set()
            for position, (tags, variable) in enumerate(patterns, 1):
                for depth, (choice, j) in enumerate(tags):
                    place = dict(locus, parameter_position=position, payload_depth=depth)
                    count = names.count(choice)
                    if names.undeclared(choice):
                        yield Ground("admission", "undeclared-pattern-choice", place, dict(choice=choice))
                    elif count is not None and j >= count:
                        yield Ground("admission", "pattern-alternative-out-of-range", place,
                                     dict(choice=choice, alternative=j, count=count))
                if variable in bound:
                    yield Ground("admission", "duplicate-pattern-variable",
                                 dict(locus, parameter_position=position, payload_depth=len(tags)), dict(variable=variable))
                if variable is not None:
                    bound.add(variable)


def row_grounds(start):
    """One for each written analysis and each definition by rules, whether used or not and whatever else is wrong with it."""
    profile = start["context"]["descriptors"]["profile"]
    if profile != WITHOUT_ROWS:
        return
    for definition, occ, *_ in analyses(start):
        yield Ground("profile", "missing-operation-row", dict(kind="occurrence", definition=definition, occurrence=occ),
                     dict(operation="analysis", profile=profile))
    for definition, *_ in ruled(start):
        yield Ground("profile", "missing-operation-row", dict(kind="definition", definition=definition),
                     dict(operation="rule-selection", profile=profile))


def grounds(start):
    pairs = declarations(start)
    names = Names(pairs)
    return (*declaration_grounds(pairs), *constructor_grounds(start, names), *analysis_grounds(start, names),
            *head_grounds(start, names), *row_grounds(start))


def tables(start):
    require(all(ground.category != "admission" for ground in grounds(start)), "Choice grounds")
    names = Names(declarations(start))
    number = names.numbers
    return Tables(
        names.choices,
        {(d, occ): (number[choice], j) for d, occ, choice, j in constructors(start)},
        {(d, occ): Analysis(number[choice], tuple(js), otherwise) for d, occ, choice, js, otherwise in analyses(start)},
        {d: tuple(Rule(body, tuple(Pattern(tuple((number[choice], j) for choice, j in tags), variable) for tags, variable in patterns))
                  for body, patterns in rules) for d, _, rules in ruled(start)})

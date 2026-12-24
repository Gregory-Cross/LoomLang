"""A-3, choices: what a program's declarations, constructors, analyses and rule heads say, before any name of a choice is lost.

First `document` reads the program of a start of E3 whole: its members, names, forms, scopes and trees, also in definitions that
nothing calls. What it refuses is a fault of the document, and no report exists for it: ValueError "E3 ...". The record of the
program doesn't show every such fault, so no digest would find it later (Rev2).

A choice is a name with a count of alternatives, 0 or more. `grounds` lists every fault of the program for which edition E3
has a report, in the order declarations, constructors, analyses, heads, missing rows. It is data: who prints it adds the
subject, the phase and the detail, and the faults of the offer count beside it. `tables` gives the resolved numbers, and
only for a program without an admission ground. After it nobody needs the name of a choice, except to write a record.

Both read the whole program, also what nothing calls, and rely on `document`, or on another reader, for the members of the
start and for sites that are lists with an operation. A declaration, constructor, analysis, rule or pattern of a wrong form is no ground:
ValueError "Choice form". Neither is a declared name with a mark of the printed form: ValueError "Choice name".
The names of sites and variables are not looked at there."""

from collections import Counter
from dataclasses import dataclass

# These stand before the imports: calls.py reads them while it is loaded, and it can be loaded from here.
PRIMS = ("add", "sub", "compare")
# The operations that E4 adds. An operation of a later edition is a fault of the document, as any unknown one.
E4_PRIMS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")

if __package__:
    from . import a2_subject, shared  # here, and not where it is used: by then another module can have the name of this package
    from .a1_emit import require
else:
    import a2_subject
    import shared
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


# The document.

def text(x):
    return isinstance(x, str)


def texts(x):
    return isinstance(x, list) and all(map(text, x))


def named(x):
    """Definitions, sites, parameters and variables may have any name but the empty one, and no dot, which joins two names."""
    return text(x) and bool(x) and "." not in x


FORMS = {  # what follows the operation, in every site
    "local": (text,), "literal": (text,), "let": (text, text), "call": (text, texts), "tuple": (texts,), "length": (text,),
    "get": (text, text), "case": (text, lambda x: natural(x), text),
    "prim": (lambda x: x in PRIMS + E4_PRIMS, lambda x: texts(x) and len(x) == 2),
    "case_of": (text, text, lambda x: isinstance(x, list) and all(listed(arm, 2) and natural(arm[0]) and text(arm[1]) for arm in x),
                lambda x: x is None or text(x))}


def below(item):
    """The child sites in the order of evaluation. Both operands of one prim may be one site, which then is there twice."""
    operation = item[0]
    if operation in ("local", "literal"):
        return []
    if operation == "case_of":
        return [item[1], *(body for _, body in item[3]), *([] if item[4] is None else [item[4]])]
    return item[1] if operation == "tuple" else item[2] if operation in ("call", "prim") else item[3:] if operation == "case" else item[1:]


def walk(name, sites, root, bound, seen):
    """One body: `root` and all below it, each site once. `bound` has the names of the binders around it. A local must mean one binder.

    A let is in scope in its body, and an arm's variable in that arm. Two binders can have one spelling: rule 0's variable b0 is
    r0.b0, and so is the first arm's at a site r0. A local that could read either is refused."""
    scope = Counter(bound)
    waiting = [("enter", root)]
    while waiting:
        action, what = waiting.pop()
        if action != "enter":
            scope[what] += 1 if action == "open" else -1
            continue
        require(what in sites, f"E3 {name}: no site {what}")
        require(what not in seen, f"E3 {name}: site {what} has two parents")
        seen.add(what)
        item = sites[what]
        if item[0] == "local":
            require(scope[item[1]] == 1, f"E3 {name}: {item[1]} is not the name of one binder in scope")
            continue
        steps = []
        for k, child in enumerate(dict.fromkeys(below(item)) if item[0] == "prim" else below(item)):
            binder = (f"{name}.{what}" if item[0] == "let" and k else
                      f"{name}.{what}.b{k-1}" if item[0] == "case_of" and 0 < k <= len(item[3]) else None)
            steps += [("enter", child)] if binder is None else [("open", binder), ("enter", child), ("close", binder)]
        waiting.extend(reversed(steps))


def document(start):
    """The program of a start of E3, by EDITION.md E3-a, E3-c and E3-f."""
    program, pool = start["program"], start["pool"]
    require(isinstance(program, dict) and set(program) == {"entry", "definitions"}, "E3 members of the program")
    entry, definitions = program["entry"], program["definitions"]
    e4 = a2_subject.edition_name(start["context"]["descriptors"]["profile"]) == "E4"
    require(isinstance(definitions, dict) and all(isinstance(d, dict) for d in definitions.values()), "E3 definitions")
    require(isinstance(pool, dict), "E3 pool")
    require(text(entry) and entry in definitions and "root" in definitions[entry], "E3 entry with one body")
    for name, d in definitions.items():
        body = "rules" if "rules" in d else "root"
        require(set(d) == {"parameters", "sites", body}, f"E3 {name}: members of a definition")
        parameters, sites = d["parameters"], d["sites"]
        require(named(name) and texts(parameters) and isinstance(sites, dict) and all(map(named, (*parameters, *sites))),
                f"E3 {name}: names")
        require(len(set(parameters)) == len(parameters) and not {"entry", *sites}.intersection(parameters) and "entry" not in sites,
                f"E3 {name}: two things with one name")
        require(name != entry or len(parameters) == 1, "E3 entry with one parameter")
        for occ, item in sites.items():
            require(isinstance(item, list) and item and text(item[0]) and item[0] in FORMS, f"E3 {name}.{occ}: unknown form")
            shape = FORMS[item[0]]
            require(len(item) == 1 + len(shape) and all(fits(x) for fits, x in zip(shape, item[1:])), f"E3 {name}.{occ}: parts")
            require(item[0] != "prim" or e4 or item[1] in PRIMS, f"E3 {name}.{occ}: parts")
            require(item[0] != "literal" or item[1] in pool, f"E3 {name}.{occ}: a literal without an entry")
        seen = set()
        if body == "root":
            require(text(d["root"]), f"E3 {name}: root")
            walk(name, sites, d["root"], [f"{name}.{p}" for p in parameters], seen)
        else:
            for r, (root, patterns) in enumerate(rules_of(d)):
                variables = {variable for _, variable in patterns} - {None}  # one name in two places of a head is one binder
                require(all(map(named, variables)), f"E3 {name}: names of rule {r}")
                walk(name, sites, root, [f"{name}.r{r}.{x}" for x in variables], seen)
        require(len(seen) == len(sites), f"E3 {name}: a site that nothing reaches")
    for name, d in definitions.items():
        for occ, item in d["sites"].items():
            require(item[0] != "call" or item[1] in definitions and len(item[2]) == len(definitions[item[1]]["parameters"]) > 0,
                    f"E3 {name}.{occ}: a call that fits no definition")


def waiting(start):
    """The forms of a sound program that no patch lowers yet, one text for each. Each patch takes away its own.

    A definition by rules needs a head of variables only, since no patch lowers the failure of a call that matches no head. The evaluator
    takes a case's number of any size, and an image holds it in a machine word: a limit of this tool, as for a case of the pool."""
    definitions = start["program"]["definitions"].values()
    items = [item for d in definitions for item in d["sites"].values()]
    heads = [[patterns for _, patterns in rules_of(d)] for d in definitions if "rules" in d]
    return [word for word, there in (
        ("a definition by rules that may not match", any(all(any(tags for tags, _ in head) for head in rules) for rules in heads)),
        ("a case number beyond a machine word", any(j >= 1 << 64 for item in items for j in (
            [item[2]] if item[0] == "case" else [j for j, _ in item[3]] if item[0] == "case_of" else []))
            or any(j >= 1 << 64 for rules in heads for head in rules for tags, _ in head for _, j in tags)),
        ("so many copies of a shared operand", shared.beyond(definitions))) if there]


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
            yield name, len(definition["parameters"]), rules_of(definition)


def rules_of(definition):
    rules = definition["rules"]
    require(isinstance(rules, list) and all(isinstance(rule, dict) and set(rule) == {"patterns", "body"}
            and isinstance(rule["patterns"], list) and isinstance(rule["body"], str) for rule in rules), "Choice form of a rule")
    return [(rule["body"], [line(p) for p in rule["patterns"]]) for rule in rules]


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

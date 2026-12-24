"""The independent receiver of editions E3 and E4: what do these exact bytes say, and what must the image answer?

Written from editions/E3/EDITION.md (E3-a, E3-d and the schedule of E3-e) and PROGRAM-INPUT.md. A document of E4 is one of E3, and its program
has seven more operations. None of them adds a ground: a wrong operand is an answer of the run. It imports nothing of the
emitter, the image or the reference. The text, the frame and the kinds of answers are those of p2_receive, which keeps
edition E2 to itself. read() takes the frame alone. judge() also takes the program that p2_resolve found in the bought start.
"""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
import re

from p2_receive import (
    CONTEXT, KEPT, TAIL, Enter, OtherRoute, Refusal, Report, Several, _check, _Digits, _members, _Stop, _text, payload,
    pointer, scan, write)
from p2_verify import Answer, SubjectData, ValidatedOffer


PROFILES = ("a3a-pair", "a3b-pair", "a4-pair")
BINARY = ("add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor")  # the last seven in E4 alone, which p2_resolve sees to
BUILT_IN = {"option": "2", "order": "3", "truth": "2"}
MARKS = frozenset(".(),\u27e8\u27e9")  # of the printed form of a value; no declared choice has one in its name
AFTER = ("before-quote", "hold", "commit")
WALK = 100_000  # each of the three limits of E3-d's walk of the roots
WORD = str(2**64 - 1)
# What an image can't do yet, although the edition has it. A start that needs one of these is not sent.
STOP, RULES, SHARED, NUMBER = "scheduled stop", "rules", "shared operand", "a case number beyond a machine word"
_SPOILED = object()  # a name with more than one declaration has no count


@dataclass(frozen=True)
class Offer(Answer):
    """A correct document of E3, and what it says beyond the data that p2_verify compares."""

    validated: ValidatedOffer
    batch: str
    start: str
    offered: tuple[str]
    grant: tuple[tuple[str, str], ...]
    selection: tuple[str, str, str]
    reserved: tuple[str, ...]
    stop: tuple[tuple[str, str, str], str, str] | None  # the target, the boundary and the cause


@dataclass(frozen=True)
class Unsupported(Answer):
    """The document is correct and the run would enter, but no image can do this yet. It is no fault of the document."""

    form: str


def _less(a, b):
    """Two naturals without leading zeros, compared as they are written."""
    return (len(a), a) < (len(b), b)


def _entries(pool):
    for label, value in pool.items():
        if type(value) is _Digits:
            continue
        _check(type(value) is list and value and type(value[0]) is str, "an entry", "pool", label)
        if value[0] == "natural":
            _check(len(value) == 3 and type(value[1]) is _Digits and type(value[2]) is str, "a natural entry", "pool", label)
            digits = value[2]
            _check(digits and not digits.strip("01") and str(len(digits)) == value[1], "digits of that width", "pool", label, 2)
            _check(digits[-1] == "1" or digits == "0", "a high zero", "pool", label, 2)
        elif value[0] == "case":
            _check(len(value) == 5 and type(value[1]) is str and type(value[2]) is _Digits and type(value[3]) is _Digits
                   and type(value[4]) is str, "a case entry", "pool", label)
        else:
            _check(value[0] == "tuple" and len(value) == 2, "an entry", "pool", label)
            _check(type(value[1]) is list, "an array", "pool", label, 1)
            for place, child in enumerate(value[1]):
                if type(child) is not str:
                    _text(child, "pool", label, 1, place)


def _below(value):
    return () if type(value) is _Digits or value[0] == "natural" else value[1] if value[0] == "tuple" else value[4:]


def _number(digits):
    """The natural. Python's own limit on long texts plays no part, and equal halves keep the work below quadratic."""
    if len(digits) <= 4000:
        return int(digits)
    low = len(digits) // 2
    return _number(digits[:-low]) * 10**low + _number(digits[-low:])


def _spelled_alike(pool):
    """The label of a second entry for a natural that also stands there in the other spelling, or None.

    Only a decimal that can have the width of some binary entry is turned into a number.
    """
    binary = {}
    for label, value in pool.items():
        if type(value) is list and value[0] == "natural":
            binary.setdefault(len(value[2]), []).append((label, value[2]))
    widths = sorted(binary)
    order = {label: place for place, label in enumerate(pool)}
    for label, value in pool.items():
        if type(value) is not _Digits:
            continue
        # 10**(n-1) <= x < 10**n, and 3.32 < log2(10) < 3.33. So the width lies between these two.
        n = len(value)
        low, high = max(1, (n - 1) * 332 // 100), n * 333 // 100 + 1
        if bisect_left(widths, low) == bisect_right(widths, high):
            continue
        x = _number(value)
        for other, digits in binary.get(max(1, x.bit_length()), ()):
            if int(digits[::-1], 2) == x:
                return max(label, other, key=order.get)
    return None


def _graph(pool):
    """Every reference has its entry, no entry holds itself, and no two hold one value. One cursor for each open entry."""
    classes, owner, active = {}, set(), set()
    for root in pool:
        if root in classes:
            continue
        work = [[root, 0]]
        active.add(root)
        while work:
            label, cursor = work[-1]
            value = pool[label]
            below = _below(value)
            if cursor < len(below):
                child = below[cursor]
                place = (1, cursor) if value[0] == "tuple" else (4,)
                _check(child in pool, "a reference without an entry", "pool", label, *place)
                _check(child not in active, "an entry that holds itself", "pool", label, *place)
                work[-1][1] += 1
                if child not in classes:
                    active.add(child)
                    work.append([child, 0])
                continue
            head = ("decimal", value) if type(value) is _Digits else tuple(value[:1] if value[0] == "tuple" else value[:4])
            content = (head, tuple(classes[child] for child in below))
            _check(content not in owner, "two entries with one value", "pool", label)
            owner.add(content)
            classes[label] = len(classes)
            active.remove(label)
            work.pop()
    again = _spelled_alike(pool)
    _check(again is None, "two entries with one value", "pool", again)


def _declarations(value):
    """The pairs in written order. A name that is declared twice, or built in, is a ground and no fault of the document."""
    _check(type(value) in (dict, list), "declarations", "declarations")
    pairs = []
    for step, item in value.items() if type(value) is dict else enumerate(value):
        if type(value) is list:
            _check(type(item) is list and len(item) == 2 and type(item[0]) is str, "a declaration", "declarations", step)
            name, count = item
        else:
            name, count = step, item
        _check(type(count) is _Digits, "a natural", "declarations", step)
        _check(not MARKS & set(name), "a mark in the name of a choice", "declarations", step)
        pairs.append((name, str(count)))
    return tuple(pairs)


def _triple(value, *steps):
    _check(type(value) is list, "an array", *steps)
    _check(len(value) == 3, "a triple", *steps, min(len(value), 3))
    _text(value[0], *steps, 0)
    _text(value[1], *steps, 1)
    _check(type(value[2]) is _Digits, "a natural", *steps, 2)
    return value[0], value[1], str(value[2])


def _schedule(value):
    """None for a run that nothing stops, or the target, the boundary and the cause."""
    place = ("context", "schedule")
    if type(value) is str:
        _check(value == "no-external-interruption", "a fixed value", *place)
        return None
    _members(value, {"selection", "after", "cause"}, *place)
    target = _triple(value["selection"], *place, "selection")
    _check(target[2] != "0", "a stop at visit zero", *place, "selection", 2)
    _check(type(value["after"]) is str and value["after"] in AFTER, "a boundary", *place, "after")
    return target, value["after"], _text(value["cause"], *place, "cause")


def _document(frame, value):
    _check(type(value) is dict, "an object")
    profile = value.get("context")
    for name in ("descriptors", "profile"):
        profile = profile.get(name) if type(profile) is dict else None
    if type(profile) is str and profile not in PROFILES:
        return OtherRoute(profile)
    _members(value, KEPT | {"builtin_pool"} | TAIL)
    _check(set(list(value)[-3:]) == TAIL, "the last three members")
    batch, start = _text(value["batch"], "batch"), _text(value["start"], "start")
    context = value["context"]
    _members(context, CONTEXT, "context")
    descriptors = context["descriptors"]
    _members(descriptors, {"canonical", "hash", "profile"}, "context", "descriptors")
    for name in descriptors:
        _text(descriptors[name], "context", "descriptors", name)
    for name, label in (("canonical", "K0"), ("hash", "H0")):
        _check(descriptors[name] == label, "a fixed value", "context", "descriptors", name)
    for name in ("admission", "admission_map", "build", "export", "program", "scope"):
        _text(context[name], "context", name)
    _check(context["export"] == "b", "a fixed value", "context", "export")
    _check(context["scope"] == "serial-root", "a fixed value", "context", "scope")
    stop = _schedule(context["schedule"])
    _check(value["format"] == "M2-offer-1", "the format", "format")
    _check(value["observer"] in ("ordinary", "linked-exact"), "the observer", "observer")
    subject = _text(value["subject"], "subject")
    _check(re.fullmatch("[0-9a-f]{64}", subject), "the subject", "subject")
    pool, mapping, offered, grant = (value[name] for name in ("pool", "admissions", "offered", "grant"))
    _check(type(pool) is dict, "an object", "pool")
    _entries(pool)
    _check(type(mapping) is dict, "an object", "admissions")
    for handle in mapping:
        _text(mapping[handle], "admissions", handle)
    _check(type(offered) is list, "an array", "offered")
    for place, handle in enumerate(offered):
        _text(handle, "offered", place)
    _check(len(offered) == 1, "one offered handle", "offered")
    _check(type(grant) is dict, "an object", "grant")
    for name in grant:
        _check(name in ("W", "C"), "a limit", "grant", name)
        _check(type(grant[name]) is _Digits, "a natural", "grant", name)
    selection = _triple(value["selection"], "selection")
    declarations = _declarations(value["declarations"])
    reserved = value["builtin_pool"]
    _check(type(reserved) is list, "an array", "builtin_pool")
    for place, label in enumerate(reserved):
        _text(label, "builtin_pool", place)
    _graph(pool)
    for handle in mapping:
        _check(mapping[handle] in pool, "a mapping without an entry", "admissions", handle)
    for place, label in enumerate(reserved):
        _check(label in pool, "a reserved label without an entry", "builtin_pool", place)

    def stored(entry):
        if type(entry) is _Digits:
            return "natural", str(entry)
        if entry[0] == "natural":
            return "binary", entry[2]
        if entry[0] == "tuple":
            return "tuple", tuple(entry[1])
        return "case", entry[1], str(entry[2]), str(entry[3]), entry[4]
    data = SubjectData(
        context["program"], profile, context["build"], tuple(descriptors.items()),
        (context["admission"], context["admission_map"]), tuple(mapping.items()),
        tuple((label, stored(entry)) for label, entry in pool.items()), declarations)
    return Offer(ValidatedOffer(frame, data, subject, value["observer"]), batch, start, tuple(offered),
                 tuple((name, str(amount)) for name, amount in grant.items()), selection, tuple(reserved), stop)


def read(frame):
    """An Offer, a Refusal or OtherRoute, from the bytes alone."""
    if type(frame) is not bytes:
        raise TypeError("a frame is bytes")
    try:
        return _document(frame, scan(payload(frame)))
    except _Stop as stopped:
        return stopped.args[0]


class _Grounds:
    """The independent grounds of E3-d: how many, and the first one. Only a single one is ever said."""

    def __init__(self, counts):
        self.counts, self.number, self.first = counts, 0, None

    def add(self, category, cause, kind, locus, **extras):
        if not self.number:
            self.first = dict(category=category, cause=cause, detail=cause, locus=dict(locus, kind=kind), **extras)
        self.number += 1

    def descriptor(self, name, count):
        """Does a stored case name a choice of this program? A name without one count is no ground here."""
        known = self.counts.get(name)
        return known is _SPOILED or known == count


def _choices(declarations, found):
    """The count of each name, or _SPOILED. A second declaration of a built-in name has two faults of its own."""
    counts, declared = dict(BUILT_IN), set()
    for position, (name, count) in enumerate(declarations):
        place = dict(declaration_position=_Digits(position))
        if name in BUILT_IN:
            found.add("admission", "built-in-choice-redeclared", "declaration", place, choice=name)
        if name in declared:
            found.add("admission", "duplicate-choice-declaration", "declaration", place, choice=name)
        declared.add(name)
        counts[name] = _SPOILED if name in counts else count
    return counts


def _roots(offer, definitions, pool, found):
    """Every case on every path from a root. Returns the labels that the roots reach. A passed limit is a fault of the document."""
    reached = set()

    def beyond():
        raise _Stop(Refusal("document", "a limit of the walk of the roots", None, pointer(("pool",))))

    def faults(label):
        value = pool[label]
        if value[0] != "case":
            return ()
        return tuple(cause for cause, holds in (
            ("choice-descriptor-outside-program", not found.descriptor(value[1], value[2])),
            ("root-case-number-out-of-range", not _less(value[3], value[2]))) if holds)

    def say(cause, path, kind, locus):
        _, name, count, number, _ = pool[path[-1]]
        found.add("admission", cause, kind, locus, alternative=_Digits(number), catalogue_reference=path[-1], choice=name,
                  count=_Digits(count), path=list(path))

    def children(label):
        value = pool[label]
        return value[1] if value[0] == "tuple" else value[4:] if value[0] == "case" else ()

    visits = 0

    def walk(root, kind, locus):
        nonlocal visits
        path, cursors = [], []
        label = root
        while True:
            if label is not None:
                visits += 1
                if visits > WALK:
                    beyond()
                reached.add(label)
                path.append(label)
                cursors.append(0)
                for cause in faults(label):
                    say(cause, path, kind, locus)
            below = children(path[-1])
            if cursors[-1] < len(below):
                label = below[cursors[-1]]
                cursors[-1] += 1
                continue
            path.pop()
            cursors.pop()
            label = None
            if not path:
                return

    mapped = dict(offer.validated.data.mapping)
    handle, = offer.offered
    if handle in mapped:
        walk(mapped[handle], "input", dict(handle=handle, reference=mapped[handle]))
    for name, _, _, sites in definitions:
        for site, node in sites:
            if node[0] == "literal":
                walk(node[1], "literal", dict(definition=name, occurrence=site, reference=node[1], site=f"{name}.{site}"))
    # The reserved roots: each label is met once, and the grounds below it are counted for every path.
    grounds = {}

    def meet(label):
        grounds[label] = None
        if len(grounds) > WALK:
            beyond()
        return label, 0

    for root in offer.reserved:
        work = [] if root in grounds else [meet(root)]
        while work:
            label, cursor = work.pop()
            below = children(label)
            while cursor < len(below) and below[cursor] in grounds:
                cursor += 1
            if cursor < len(below):
                work += [(label, cursor + 1), meet(below[cursor])]
                continue
            grounds[label] = min(WALK + 1, len(faults(label)) + sum(grounds[child] for child in below))
    reached |= grounds.keys()
    total = sum(grounds[root] for root in offer.reserved)
    if total > WALK:
        beyond()
    if total == 1:
        root = label = next(root for root in offer.reserved if grounds[root])
        path = [label]
        while not (causes := faults(label)):
            label = next(child for child in children(label) if grounds[child])
            path.append(label)
        say(causes[0], path, "builtin", dict(reference=root))
    else:
        found.number += total
    return reached


def _written(definitions, profile, found):
    """The choices, numbers, branches and heads of the whole program, and the rows that a3a-pair lacks."""
    counts = found.counts

    def alternative(name, number, missing, beyond, kind, place, **more):
        """One written tag of the program: its choice is declared, and its number is below the count."""
        count = counts.get(name)
        if count is None:
            if missing:
                found.add("admission", missing, kind, place, choice=name, **more)
        elif count is not _SPOILED and not _less(number, count):
            found.add("admission", beyond, kind, place, choice=name, **dict(more, alternative=_Digits(number), count=_Digits(count)))

    for name, parameters, (form, body), sites in definitions:
        if form == "rules":
            here = dict(definition=name)
            if profile == "a3a-pair":
                found.add("profile", "missing-operation-row", "definition", here, operation="rule-selection", profile=profile)
            if not body:
                found.add("admission", "empty-rule-definition", "definition", here)
            for rule, (head, _) in enumerate(body):
                place = dict(here, rule=_Digits(rule))
                if len(head) != len(parameters):
                    found.add("admission", "rule-head-arity", "rule-head", place, expected=_Digits(len(parameters)), observed=_Digits(len(head)))
                seen = set()
                for position, pattern in enumerate(head, 1):
                    depth = 0
                    while pattern:
                        at = dict(place, parameter_position=_Digits(position), payload_depth=_Digits(depth))
                        if pattern[0] == "var":
                            if pattern[1] in seen:
                                found.add("admission", "duplicate-pattern-variable", "rule-head", at, variable=pattern[1])
                            seen.add(pattern[1])
                            break
                        _, choice, number, below = pattern
                        alternative(choice, number, "undeclared-pattern-choice", "pattern-alternative-out-of-range", "rule-head", at)
                        pattern, depth = below[0] if below else None, depth + 1
        for site, node in sites:
            place = dict(definition=name, occurrence=site)
            if node[0] == "case":
                alternative(node[1], node[2], "undeclared-choice", "case-number-out-of-range", "constructor", place, alternative=_Digits(node[2]))
            elif node[0] == "case_of":
                _, _, choice, arms, otherwise = node
                if profile == "a3a-pair":
                    found.add("profile", "missing-operation-row", "occurrence", place, operation="analysis", profile=profile)
                count = counts.get(choice)
                if count is None:
                    found.add("admission", "undeclared-analysis-choice", "occurrence", place, choice=choice)
                resolved = type(count) is str
                seen = set()
                for position, (number, _) in enumerate(arms):
                    if number in seen:
                        found.add("admission", "duplicate-branch-number", "occurrence", place, choice=choice, position=_Digits(position),
                                  alternative=_Digits(number), **(dict(count=_Digits(count)) if resolved else {}))
                    seen.add(number)
                    alternative(choice, number, None, "branch-number-out-of-range", "occurrence", place, position=_Digits(position))
                if resolved and not otherwise and str(sum(_less(number, count) for number in seen)) != count:
                    found.add("admission", "incomplete-case-coverage", "occurrence", place)


def _place(definitions, entry, definition, occurrence):
    """What a selected place is: "priced", "structural", or None if the program has none of that name."""
    for position, (name, _, _, sites) in enumerate(definitions):
        if name == definition:
            if occurrence == "entry":
                return "priced" if position == entry else "structural"
            node = dict(sites).get(occurrence)
            return None if node is None else "structural" if node[0] in ("let", "case_of") else "priced"
    return None


def _steps(node):
    """The sites below a site."""
    word = node[0]
    if word in ("literal", "local"):
        return ()
    if word == "tuple":
        return node[1]
    if word == "call":
        return node[2]
    if word == "case":
        return node[3:]
    if word == "case_of":
        return (node[1], *(body for _, body in node[3]), *node[4])
    return node[1:]


def _screened(definitions, entry):
    """B14: an analysis that is an operand of a primitive, also at the end of lets, where a call can reach it. Its site, or None."""
    met, waiting = {entry}, [entry]
    while waiting:
        name, _, (form, body), sites = definitions[waiting.pop()]
        if form == "root":
            below = [body]
        else:
            below = []
            for head, root in body:
                below.append(root)
                if all(pattern[0] == "var" for pattern in head):
                    break
        while below:
            node = sites[below.pop()][1]
            if node[0] == "call" and node[1] not in met:
                met.add(node[1])
                waiting.append(node[1])
            if node[0] in (*BINARY, "get", "length"):
                for operand in node[1:]:
                    while sites[operand][1][0] == "let":
                        operand = sites[operand][1][2]
                    if sites[operand][1][0] == "case_of":
                        return f"{name}.{sites[operand][0]}"
            below += _steps(node)
    return None


def _waits(offer, definitions, pool, reached):
    """What this run would need and no image has yet, or None. The first in this order is said."""
    if offer.stop is not None:
        return STOP
    if any(form == "rules" for _, _, (form, _), _ in definitions):
        return RULES
    nodes = [node for _, _, _, sites in definitions for _, node in sites]
    if any(node[0] in BINARY and node[1] == node[2] for node in nodes):
        return SHARED
    # The image keeps a number of the pool in a word whose largest value means "more", and a written one in a whole word.
    if (any(node[0] == "case" and _less(WORD, node[2]) for node in nodes)
            or any(pool[label][0] == "case" and not _less(pool[label][3], WORD) for label in reached)):
        return NUMBER
    return None


def silent(offer, definitions):
    """Has the program a ground of its own, whatever is offered? Then nothing of it is compiled, and its image only reports."""
    found = _Grounds({})
    found.counts = _choices(offer.validated.data.declarations, found)
    _written(definitions, offer.validated.data.profile, found)
    return found.number > 0


def judge(offer, entry, definitions):
    """Enter, the one Report, the count of Several, Unsupported or a Refusal (E3-d). The program is p2_resolve's P2-2.

    entry is a position. A definition is (name, parameters, ("root", site) or ("rules", ...), ((site, node), ...)).
    """
    data = offer.validated.data
    pool = dict(data.catalogue)
    for name, _, _, sites in definitions:
        for site, node in sites:
            if node[0] == "literal" and node[1] not in pool:
                return Refusal("document", "a literal without an entry", None, pointer(("program", "definitions", name, "sites", site, 1)))
    if offer.stop is not None and _place(definitions, entry, *offer.stop[0][:2]) != "priced":
        return Refusal("document", "a stop at no priced place", None, pointer(("context", "schedule", "selection")))
    found = _Grounds({})
    if {name for name, _ in offer.grant} != {"W", "C"}:
        found.add("configuration", "missing-required-grant", "export", dict(export="b"))
    if offer.offered[0] not in dict(data.mapping):
        found.add("admission", "unadmitted-handle", "handle", dict(admission_map=data.admission[1], offered=list(offer.offered)))
    if offer.validated.observer == "linked-exact":
        definition, occurrence, visit = offer.selection
        locus = dict(selection=[definition, occurrence, _Digits(visit)])
        if visit == "0":
            found.add("configuration", "visit-zero", "selection", locus)
        place = _place(definitions, entry, definition, occurrence)
        if place is None:
            found.add("configuration", "unknown-occurrence", "selection", locus)
        elif place == "structural":
            found.add("admission", "structural-selection", "selection", locus)
    found.counts = _choices(data.declarations, found)
    try:
        reached = _roots(offer, definitions, pool, found)
    except _Stop as stopped:
        return stopped.args[0]
    _written(definitions, data.profile, found)
    if found.number > 1:
        return Several(found.number)
    if found.number:
        report = dict(found.first, phase="pre-entry", subject=dict(kind="program", program=data.program))
        line = dict(batch=offer.batch, start=offer.start, observer=offer.validated.observer, kind="pre-entry", report=report)
        return Report((write(line) + "\n").encode("utf-8"))
    screened = _screened(definitions, entry)
    if screened is not None:
        return Refusal("document", "an analysis as an operand of a primitive: " + screened)
    form = _waits(offer, definitions, pool, reached)
    return Enter() if form is None else Unsupported(form)

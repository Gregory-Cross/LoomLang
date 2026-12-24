"""The independent receiver of edition E2: what do these exact bytes say?

Written from editions/E2/EDITION.md, SPEC-P2 R3 and PROGRAM-INPUT.md. It imports nothing of the emitter, the image or the
reference. read() takes the frame alone. judge() also takes the program that the verifier resolved from the bought start,
because an offer has no program. Work and memory are bounded by the size of the frame, which has a limit.
"""

from dataclasses import dataclass
import re

from p2_verify import Answer, PriorFailure, SubjectData, ValidatedOffer


FRAME_BYTES = 8_000_000  # with the final LF (E2-a 2)
OPEN = 64  # containers open at one time (PROGRAM-INPUT 15)
KEPT = {"batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "selection"}
TAIL = {"format", "subject", "observer"}
CONTEXT = {"admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"}
FIXED = {"export": "b", "schedule": "no-external-interruption", "scope": "serial-root"}
# The forms without a row, for each profile of the edition. The other recognized forms have rows.
LACKS = {"a2-tuple-pair": {"add", "sub", "get", "length", "case"}, "a2-pair": {"case"}}
# Names that PROGRAM-INPUT gives to other routes. They are known, so they are no unknown-profile ground.
ELSEWHERE = {"b2-pair", "b3-pair", "b4-pair", "b8-pair", "b11-pair", "b13-pair", "a1-add-pair", "a3a-pair", "a3b-pair", "a4-pair"}
# An unknown name enables no form beyond those of PROGRAM-INPUT for every profile (E2-d 2).
ENABLED = {"add", "sub", "get", "length"}
CHOICES = {"option": 2, "order": 3, "truth": 2}


@dataclass(frozen=True)
class Refusal(Answer):
    """No document. status is the image's exit for it: 3 for an intake that never ended, else 2.

    offset counts the payload's bytes from zero, or the frame's for stage "frame". pointer is a JSON Pointer.
    """

    stage: str  # frame, text or document
    reason: str
    offset: int | None = None
    pointer: str | None = None
    status: int = 2


@dataclass(frozen=True)
class OtherRoute(Answer):
    """A profile of another edition. This reader gives no verdict on it."""

    profile: str


@dataclass(frozen=True)
class Offer(Answer):
    """A correct document, and what it says beyond the data that p2_verify compares."""

    validated: ValidatedOffer
    batch: str
    start: str
    handle: str
    grant: tuple[tuple[str, str], ...]
    selection: tuple[str, str, str]

    @property
    def grounds(self):
        """The reports that the frame alone establishes. The order is no ranking: with two or more only the count is said."""
        data, found = self.validated.data, []
        if {name for name, _ in self.grant} != {"W", "C"}:
            found.append({"category": "configuration", "detail": "missing-required-grant"})
        if self.handle not in dict(data.mapping):
            found.append({"category": "admission", "detail": "unadmitted-handle"})
        if data.profile not in LACKS:
            found.append({"category": "configuration", "detail": "unknown-profile", "profile": data.profile})
        if self.validated.observer == "linked-exact" and self.selection[2] == "0":
            found.append(self.selected("configuration", "selection-visit-out-of-range"))
        return found

    def selected(self, category, detail):
        definition, occurrence, visit = self.selection
        return {"category": category, "detail": detail, "selection": [definition, occurrence, _Digits(visit)]}


@dataclass(frozen=True)
class Enter(Answer):
    pass


@dataclass(frozen=True)
class Report(Answer):
    line: bytes


@dataclass(frozen=True)
class Several(Answer):
    count: int


class _Stop(Exception):
    pass


class _Digits(str):
    """A natural as written. It is never turned into a number."""


_STRING = re.compile(rb'"([^"\\\x00-\x1f]*)')
_NATURAL = re.compile(rb"0|[1-9][0-9]*")


def write(value):
    """Compact JSON with sorted members. No string of a document holds a byte that needs an escape."""
    if type(value) is dict:
        return "{" + ",".join(f'"{name}":{write(value[name])}' for name in sorted(value)) + "}"
    if type(value) is list:
        return "[" + ",".join(map(write, value)) + "]"
    return str(value) if type(value) is _Digits else f'"{value}"'


def pointer(steps):
    return "".join("/" + str(step).replace("~", "~0").replace("/", "~1") for step in steps)


def scan(data, blanks=b" \t\r"):
    """One JSON value of PROGRAM-INPUT 15, or _Stop at the first byte after which nothing can be right.

    Objects are dicts, arrays lists, naturals _Digits. No recursion: the open containers stand in a list of at most 64.
    """
    skip = re.compile(b"[" + re.escape(blanks) + b"]*").match
    blank = frozenset(blanks)
    size = len(data)
    opened = []  # [container, the child that is pending or just done]

    def stop(reason, offset, inside=True):
        steps = [step for _, step in opened if step is not None] if inside else []
        raise _Stop(Refusal("text", reason, offset, pointer(steps)))

    def string(at):
        """The string that opens at this byte, and the place of its closing quote."""
        raw, end = (match := _STRING.match(data, at))[1], match.end()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            stop("UTF-8", at + 1 + (error.start if error.reason == "invalid start byte" else error.end))
        if data[end:end + 1] != b'"':
            stop("string", end)
        return text, end

    def key(at):
        """From a member's name to the place of its value."""
        opened[-1][1] = None
        if data[at:at + 1] != b'"':
            stop("name", at)
        name, end = string(at)
        opened[-1][1] = name
        if name in opened[-1][0]:
            stop("repeated name", end)
        at = skip(data, end + 1).end()
        if data[at:at + 1] != b":":
            stop("colon", at)
        return skip(data, at + 1).end()

    at = skip(data, 0).end()
    while True:
        byte = data[at:at + 1]
        if byte == b'"':
            value, end = string(at)
            at = end + 1
        elif byte.isdigit():
            match = _NATURAL.match(data, at)
            value, at = _Digits(match[0].decode("ascii")), match.end()
            if value == "0" and data[at:at + 1].isdigit():
                stop("leading zero", at)
        elif byte in (b"[", b"{"):
            if len(opened) == OPEN:
                stop("open containers", at)
            value = [] if byte == b"[" else {}
            inner = at + 1
            if inner < size and data[inner] in blank:
                inner = skip(data, inner).end()
            if data[inner:inner + 1] == (b"]" if byte == b"[" else b"}"):
                at = inner + 1
            else:
                opened.append([value, 0])
                at = inner if byte == b"[" else key(inner)
                continue
        elif byte == b"n":
            for place, wanted in enumerate(b"null"):
                if data[at + place:at + place + 1] != bytes([wanted]):
                    stop("null", at + place)
            value, at = None, at + 4
        else:
            stop("value", at)
        while opened:
            container, step = opened[-1]
            if type(container) is list:
                container.append(value)
            else:
                container[step] = value
            if at < size and data[at] in blank:
                at = skip(data, at).end()
            byte = data[at:at + 1]
            if byte == b",":
                at += 1
                if at < size and data[at] in blank:
                    at = skip(data, at).end()
                if type(container) is list:
                    opened[-1][1] = step + 1
                else:
                    at = key(at)
                break
            if byte != (b"]" if type(container) is list else b"}"):
                stop("separator", at)
            at += 1
            value = container
            opened.pop()
        else:
            at = skip(data, at).end()
            if at != len(data):
                stop("after the root", at)
            return value


def payload(frame):
    """The bytes before the one LF that ends the frame."""
    end = frame.find(b"\n", 0, FRAME_BYTES)
    if end < 0:
        if len(frame) >= FRAME_BYTES:
            raise _Stop(Refusal("frame", "no LF within the limit", FRAME_BYTES - 1, status=3))
        raise _Stop(Refusal("frame", "no LF at the end", len(frame)))
    if end == 0:
        raise _Stop(Refusal("frame", "empty", 0))
    if end + 1 != len(frame):
        raise _Stop(Refusal("frame", "bytes after LF", end + 1))
    return frame[:end]


def _check(good, reason, *steps):
    if not good:
        raise _Stop(Refusal("document", reason, None, pointer(steps)))


def _members(value, names, *steps):
    _check(type(value) is dict, "an object", *steps)
    for name in value:
        _check(name in names, "a member too many", *steps, name)
    for name in sorted(names):
        _check(name in value, "a missing member", *steps, name)


def _text(value, *steps):
    _check(type(value) is str, "a string", *steps)
    return value


def _entries(pool, profile):
    """The shape of every entry, in written order. A case has a shape too, although E2 refuses it later."""
    for label, value in pool.items():
        if type(value) is _Digits:
            continue
        _check(profile in LACKS and type(value) is list and value and type(value[0]) is str, "an entry", "pool", label)
        if value[0] == "case":
            _check(len(value) == 5 and type(value[1]) is str and type(value[2]) is _Digits and type(value[3]) is _Digits
                   and type(value[4]) is str, "a case entry", "pool", label)
            continue
        _check(value[0] == "tuple" and len(value) == 2, "an entry", "pool", label)
        _check(type(value[1]) is list, "an array", "pool", label, 1)
        for place, child in enumerate(value[1]):
            if type(child) is not str:
                _text(child, "pool", label, 1, place)


def _graph(pool):
    """Every reference has its entry, no entry holds itself, and no two hold one value (E2-a 1). One cursor per open entry."""
    classes, owner, active = {}, {}, set()

    def children(value):
        return () if type(value) is _Digits else value[1] if value[0] == "tuple" else value[4:]

    for root in pool:
        if root in classes:
            continue
        work = [[root, 0]]
        active.add(root)
        while work:
            label, cursor = work[-1]
            value = pool[label]
            below = children(value)
            while cursor < len(below) and below[cursor] in classes:
                cursor += 1
            work[-1][1] = cursor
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
            head = ("natural", str(value)) if type(value) is _Digits else tuple(value[:1] if value[0] == "tuple" else value[:4])
            content = (head, tuple(classes[child] for child in below))
            _check(content not in owner, "two entries with one value", "pool", label)
            owner[content] = classes[label] = len(classes)
            active.remove(label)
            work.pop()


def _document(frame, value):
    # Another edition has members and shapes of its own, so its name is looked for before anything is asked of the shape.
    _check(type(value) is dict, "an object")
    profile = value.get("context")
    for name in ("descriptors", "profile"):
        profile = profile.get(name) if type(profile) is dict else None
    if type(profile) is str and profile in ELSEWHERE:
        return OtherRoute(profile)
    _members(value, KEPT | TAIL)
    _check(set(list(value)[-3:]) == TAIL, "the last three members")
    batch, start = _text(value["batch"], "batch"), _text(value["start"], "start")
    context = value["context"]
    _members(context, CONTEXT, "context")
    descriptors = context["descriptors"]
    _members(descriptors, {"canonical", "hash", "profile"}, "context", "descriptors")
    for name in descriptors:
        _text(descriptors[name], "context", "descriptors", name)
    for name in sorted(CONTEXT - {"descriptors"}):
        _text(context[name], "context", name)
        _check(context[name] == FIXED.get(name, context[name]), "a fixed value", "context", name)
    _check(value["format"] == "M2-offer-1", "the format", "format")
    _check(value["observer"] in ("ordinary", "linked-exact"), "the observer", "observer")
    subject = _text(value["subject"], "subject")
    _check(re.fullmatch("[0-9a-f]{64}", subject), "the subject", "subject")
    pool, mapping, offered = value["pool"], value["admissions"], value["offered"]
    grant, selection = value["grant"], value["selection"]
    _check(type(pool) is dict, "an object", "pool")
    _entries(pool, profile)
    _check(type(mapping) is dict, "an object", "admissions")
    for handle in mapping:
        _text(mapping[handle], "admissions", handle)
    _check(type(offered) is list, "an array", "offered")
    for place, handle in enumerate(offered):
        _text(handle, "offered", place)
    _check(type(grant) is dict, "an object", "grant")
    for name in grant:
        _check(name in ("W", "C"), "a limit", "grant", name)
        _check(type(grant[name]) is _Digits, "a natural", "grant", name)
    _check(type(selection) is list, "an array", "selection")
    _check(len(selection) == 3, "a triple", "selection", min(len(selection), 3))
    _text(selection[0], "selection", 0)
    _text(selection[1], "selection", 1)
    _check(type(selection[2]) is _Digits, "a natural", "selection", 2)
    # Then the order of SPEC-P2 R3 40: the graph, the mapped targets, offered twice, the declarations, the first case.
    _graph(pool)
    for handle in mapping:
        _check(mapping[handle] in pool, "a mapping without an entry", "admissions", handle)
    seen = set()
    for place, handle in enumerate(offered):
        _check(handle not in seen, "a handle offered twice", "offered", place)
        seen.add(handle)
    _check(type(value["declarations"]) is dict and not value["declarations"], "no declarations", "declarations")
    for label in pool:
        _check(type(pool[label]) is _Digits or pool[label][0] == "tuple", "a case in the pool", "pool", label)
    _check(len(offered) == 1, "one offered handle", "offered")
    data = SubjectData(
        context["program"], profile, context["build"], tuple(descriptors.items()),
        (context["admission"], context["admission_map"]), tuple(mapping.items()),
        tuple((label, ("natural", str(entry)) if type(entry) is _Digits else ("tuple", tuple(entry[1])))
              for label, entry in pool.items()),
    )
    return Offer(ValidatedOffer(frame, data, subject, value["observer"]), batch, start, offered[0],
                 tuple((name, str(amount)) for name, amount in grant.items()),
                 (selection[0], selection[1], str(selection[2])))


def read(frame):
    """An Offer, a Refusal or OtherRoute, from the bytes alone."""
    if type(frame) is not bytes:
        raise TypeError("a frame is bytes")
    try:
        return _document(frame, scan(payload(frame)))
    except _Stop as stopped:
        return stopped.args[0]


def receive(frame):
    """The same, as p2_verify.verify_before_entry takes it."""
    answer = read(frame)
    return answer.validated if type(answer) is Offer else PriorFailure(answer)


def judge(offer, entry, definitions):
    """Enter, the one Report, or the count of Several (E2-d 2 to 4). The program is p2_resolve's, of the bought start.

    entry is a position. A definition is (name, parameters, root, ((site, node), ...)).
    """
    data, found = offer.validated.data, offer.grounds
    labels, lacks = {label for label, _ in data.catalogue}, LACKS.get(data.profile, ())
    for name, _, _, sites in definitions:
        for site, node in sites:
            if node[0] == "literal" and node[1] not in labels:
                return Refusal("document", "a literal without an entry", None, pointer(
                    ("program", "definitions", name, "sites", site, 1)))
            if node[0] in ENABLED and data.profile not in LACKS:
                return Refusal("document", "a form of another profile", None, pointer(
                    ("program", "definitions", name, "sites", site, 0)))
            if node[0] in lacks:
                place = {"definition": name, "occurrence": site, "site": f"{name}.{site}"}
                found.append({"category": "profile", "detail": "missing-operation-row", "profile": data.profile,
                              "program": data.program, "operations": [{"occurrence": place, "operation": node[0]}]})
            if node[0] == "case":
                # A row is missing in both profiles, so this never stands alone, unless the profile is unknown.
                count = CHOICES.get(node[1])
                extra = {"choice": node[1], "alternative": _Digits(node[2]), "definition": name, "occurrence": site,
                         "site": f"{name}.{site}", "program": data.program}
                if count is None:
                    found.append({"category": "admission", "detail": "undeclared-choice", **extra})
                elif len(node[2]) > 1 or int(node[2]) >= count:
                    found.append({"category": "admission", "detail": "case-number-out-of-range", "count": _Digits(count), **extra})
    if offer.validated.observer == "linked-exact":
        definition, occurrence, _ = offer.selection
        places = {name: dict(sites) for name, _, _, sites in definitions}
        node = places.get(definition, {}).get(occurrence)
        if definition in places and occurrence == "entry":
            if definition != definitions[entry][0]:
                found.append(offer.selected("admission", "structural-selection"))
        elif node is None:
            found.append(offer.selected("configuration", "unknown-selected-occurrence"))
        elif node[0] == "let":
            found.append(offer.selected("admission", "structural-selection"))
    if not found:
        return Enter()
    if len(found) > 1:
        return Several(len(found))
    line = {"batch": offer.batch, "start": offer.start, "observer": offer.validated.observer, "kind": "pre-entry",
            "report": found[0]}
    return Report((write(line) + "\n").encode("utf-8"))

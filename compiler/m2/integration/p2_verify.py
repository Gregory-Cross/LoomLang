"""Separate pre-entry comparison of the build's subject record, over validated receiver data.

The build supplies its record bytes and nothing else. The purchase binds the original start, whose program this module's
sibling p2_resolve resolves, and the profile, which selects P2-1, P2-2 or P2-3. All else comes from the received offer. The
caller binds one receiver result to the exact captured frame. This module has no receiver, issuer, output, or launcher.
Only Match is eligible for a subsequent entry gate.
"""

from dataclasses import dataclass, field
from hashlib import sha256

from p2_resolve import PRIMS as LATER, Budget, Capped as _Capped, Invalid as _Invalid, keeps, require as _require, resolve


FRAME_BYTES = 8_000_000
OBSERVERS = ("ordinary", "linked-exact")
PREDICATES = ("record", "subject", "observer", "wire")
EXHAUSTED = (_Capped, MemoryError, OverflowError, RecursionError)


class Answer:
    """One kind of answer. Every kind would be true, so a test for truth would let everything through: it raises."""

    def __bool__(self):
        raise TypeError("ask for the type of an answer, not for its truth")


@dataclass(frozen=True)
class Limits:
    """Caller's verification workspace limits, separate from input validity."""

    items: int
    text_bytes: int
    record_bytes: int
    mismatch_bytes: int
    start_bytes: int


@dataclass(frozen=True)
class SubjectData:
    program: str
    profile: str
    build: str
    descriptors: tuple[tuple[str, str], ...]
    admission: tuple[str, str]
    mapping: tuple[tuple[str, str], ...]
    # A value is (natural, digits), (binary, bits), (tuple, labels) or (case, choice, count, number, label).
    catalogue: tuple[tuple[str, tuple], ...]
    # The written pairs (name, digits of the count), in order. An E2 offer has none.
    declarations: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class ByteBinding:
    data: bytes
    size: int
    digest: str


@dataclass(frozen=True)
class BuildExport:
    """The thing under test: the bytes that the build exported. It says nothing else to this module."""

    origin: str
    record: ByteBinding


@dataclass(frozen=True)
class ExpectedPurchase:
    """Bound before the build ran, all but the export. start is the original start, program included."""

    identity: str
    profile: str
    start: ByteBinding
    frame_origin: str
    observer: str
    frame: ByteBinding
    build: BuildExport


@dataclass(frozen=True)
class ValidatedOffer(Answer):
    """One successful receiver report, whose fields come from its own frame."""

    frame: bytes
    data: SubjectData
    subject: str
    observer: str


@dataclass(frozen=True)
class PriorFailure(Answer):
    """An unchanged framing or document outcome from the owning receiver."""

    outcome: object


@dataclass(frozen=True)
class Unavailable(Answer):
    """Local verification state. It carries no program diagnostic or exit."""

    reason: str


@dataclass(frozen=True)
class Match(Answer):
    purchase: ExpectedPurchase


@dataclass(frozen=True)
class PendingMismatchEvidence:
    """Immutable inputs for a bounded retry of complete evidence encoding."""

    _value: tuple = field(repr=False)

    def materialize(self, limit):
        if type(limit) is not int or limit <= 0:
            return Unavailable("missing mismatch evidence work bound")
        try:
            return _materialize(self._value, limit)
        except EXHAUSTED:
            return Unavailable("CAPPED mismatch evidence")


@dataclass(frozen=True)
class Mismatch(Answer):
    purchase: ExpectedPurchase
    failures: tuple[str, ...]
    evidence: bytes | None
    pending: PendingMismatchEvidence | None = None


def _budget(limits):
    return Budget(limits.items, limits.text_bytes)


def _decimal(value, budget):
    budget.text(value)
    _require(value.isascii() and value.isdecimal())
    _require(len(value) == 1 or value[0] != "0")
    return value


def _pairs(values, budget, check_value):
    keys = set()
    for pair in budget.sequence(values):
        key, value = budget.sequence(pair, 2)
        budget.text(key)
        _require(key not in keys)
        keys.add(key)
        check_value(value)


def _declarations(values, budget):
    """Pairs in written order. A repeated name is a program that E3 reports, not a bad document."""
    for pair in budget.sequence(values):
        name, count = budget.sequence(pair, 2)
        budget.text(name)
        _decimal(count, budget)


def _below(value):
    """The labels that an entry of the catalogue holds."""
    return value[1] if value[0] == "tuple" else value[4:]


def _catalogue_table(catalogue, mapping, occurrences, budget, version):
    """Classify the whole graph, then filter only the literal closure."""

    def check_node(value):
        budget.sequence(value)
        _require(len(value) >= 2)
        tag, payload = budget.text(value[0]), value[1]
        if tag == "tuple":
            _require(len(value) == 2)
            for label in budget.sequence(payload):
                budget.text(label)
        elif tag == "natural":
            _require(len(value) == 2)
            _decimal(payload, budget)
        elif tag == "binary":
            _require(version in LATER and len(value) == 2)
            bits = budget.text(payload)
            _require(bits != "" and not bits.strip("01") and (len(bits) == 1 or bits[-1] == "1"))
        else:
            _require(version in LATER and tag == "case" and len(value) == 5)
            budget.text(payload)
            _decimal(value[2], budget)
            _decimal(value[3], budget)
            budget.text(value[4])

    _pairs(catalogue, budget, check_node)
    index = {label: i for i, (label, _) in enumerate(catalogue)}
    nodes = [node for _, node in catalogue]
    active = set()
    complete = set()
    descriptors = set()
    completion_order = []
    for root in range(len(nodes)):
        if root in complete:
            continue
        stack = [(root, 0)]
        active.add(root)
        while stack:
            at, cursor = stack[-1]
            labels = _below(nodes[at])
            if cursor < len(labels):
                child_label = labels[cursor]
                _require(child_label in index)
                child = index[child_label]
                _require(child not in active)
                stack[-1] = (at, cursor + 1)
                if child not in complete:
                    active.add(child)
                    stack.append((child, 0))
                continue
            # Completed entries have distinct content, so indices already
            # identify exact child classes without any expansion of sharing.
            tag = nodes[at][0]
            classes = tuple(index[k] for k in labels)
            content = (tag, classes) if tag == "tuple" else (nodes[at][:4], classes)
            _require(content not in descriptors)
            descriptors.add(content)
            complete.add(at)
            active.remove(at)
            completion_order.append(at)
            stack.pop()
    _require(all(label in index for _, label in mapping))
    _require(all(label in index for _, _, label in occurrences))
    reached = {index[label] for _, _, label in occurrences}
    for at in reversed(completion_order):
        if at in reached:
            reached.update(index[label] for label in _below(nodes[at]))
    return tuple(row for i, row in enumerate(catalogue) if i in reached)


@dataclass(frozen=True)


class _EncodedAtom:
    value: tuple
    size: int


def _prefix(tag, amount):
    return tag + str(amount).encode("ascii") + b":"


def _chunks(value):
    # Only grammar-shaped values created by this module reach the encoder.
    # Tree and catalogue edges are positions or labels, never nested records.
    if isinstance(value, tuple):
        yield _prefix(b"L", len(value))
        for child in value:
            yield from _chunks(child)
    elif isinstance(value, _EncodedAtom):
        yield _prefix(b"A", value.size)
        yield from _chunks(value.value)
    else:
        if type(value) is int:
            data = str(value).encode("ascii")
        elif type(value) is str:
            data = value.encode("utf-8", "strict")
        else:
            data = value
        yield _prefix(b"A", len(data))
        yield data


def _measure(value, limit):
    size = 0
    for chunk in _chunks(value):
        if len(chunk) > limit - size:
            raise _Capped()
        size += len(chunk)
    return size


def _matches(value, expected):
    view = memoryview(expected)
    offset = 0
    for chunk in _chunks(value):
        end = offset + len(chunk)
        if end > len(view) or view[offset:end] != chunk:
            return False
        offset = end
    return offset == len(view)


def _materialize(value, limit):
    result = bytearray(_measure(value, limit))
    offset = 0
    for chunk in _chunks(value):
        end = offset + len(chunk)
        result[offset:end] = chunk
        offset = end
    return bytes(result)


def _subject(data, resolution, budget, limit):
    """The record that the build should have exported, from the verifier's own tree and the received data."""
    _require(type(data) is SubjectData)
    for value in (data.program, data.profile, data.build):
        budget.text(value)
    _pairs(data.descriptors, budget, budget.text)
    _require(len(data.descriptors) == 3)
    descriptors = dict(data.descriptors)
    _require(descriptors.keys() == {"canonical", "hash", "profile"})
    # A changed profile is received data. It selects no version and no other purchase.
    _require(descriptors["profile"] == data.profile)
    for value in budget.sequence(data.admission, 2):
        budget.text(value)
    _pairs(data.mapping, budget, budget.text)
    _declarations(data.declarations, budget)
    # P2-1 has no place for declarations, so none may be passed over in silence.
    _require(resolution.version in LATER or not data.declarations)
    table = _catalogue_table(data.catalogue, data.mapping, resolution.occurrences, budget, resolution.version)
    tree = (data.program, resolution.entry, resolution.definitions)
    return (
        resolution.version, _EncodedAtom(tree, _measure(tree, limit)),
        *((data.declarations,) if resolution.version in LATER else ()),
        resolution.occurrences, table, data.profile, data.build,
        data.descriptors, data.admission, data.mapping,
    )


def _digest_text(value):
    return (
        type(value) is str and len(value) == 64
        and all(c in "0123456789abcdef" for c in value)
    )


def _frame(frame):
    return (
        type(frame) is bytes and 1 < len(frame) <= FRAME_BYTES
        and frame.find(b"\n") == len(frame) - 1
    )


def _bound(binding, limit):
    _require(type(binding) is ByteBinding and type(binding.data) is bytes)
    if len(binding.data) > limit:
        raise _Capped()
    _require(type(binding.size) is int and binding.size == len(binding.data))
    _require(_digest_text(binding.digest))
    _require(sha256(binding.data).hexdigest() == binding.digest)
    return binding.data


def _trusted(expected, limits):
    """The purchase's own resolution, the bytes under test and the bound frame. The export is only bound here."""
    _require(type(expected) is ExpectedPurchase and type(expected.build) is BuildExport)
    _require(type(expected.observer) is str and expected.observer in OBSERVERS)
    budget = _budget(limits)
    for origin in (expected.identity, expected.frame_origin, expected.build.origin):
        _require(bool(budget.text(origin)))
    _require(type(expected.frame) is ByteBinding and _frame(expected.frame.data))
    wire = _bound(expected.frame, FRAME_BYTES)
    start = _bound(expected.start, limits.start_bytes)
    resolution = resolve(start, expected.profile, budget)
    # A frame of another start would let writer and build share a fault that no comparison sees.
    _require(keeps(wire, resolution.retained))
    return resolution, _bound(expected.build.record, limits.record_bytes), wire


def _failures(record, subject, observer, wire):
    comparisons = (record, subject, observer, wire)
    return tuple(name for name, agrees in zip(PREDICATES, comparisons) if not agrees)


def verify_before_entry(received, expected, limits):
    """Return Match, Mismatch, Unavailable, or the receiver's PriorFailure.

    Framing and document precedence belong to the receiver. The caller binds
    each report to the capture it validates and supplies the independent purchase
    with the build's export. Only Match permits entry; ask for its type, because
    no result has a truth value. A PriorFailure is returned unread: it says nothing about
    this purchase.
    """

    if type(received) is PriorFailure:
        return received
    if type(received) is not ValidatedOffer:
        return Unavailable("missing validated receiver evidence")
    if type(expected) is not ExpectedPurchase:
        return Unavailable("missing independent purchase")
    if type(limits) is not Limits or any(
        type(limit) is not int or limit <= 0
        for limit in (limits.items, limits.text_bytes, limits.record_bytes, limits.mismatch_bytes, limits.start_bytes)
    ):
        return Unavailable("missing verification work bounds")
    try:
        resolution, record, wire = _trusted(expected, limits)
    except EXHAUSTED:
        return Unavailable("CAPPED independent verification")
    except (_Invalid, UnicodeError):
        return Unavailable("unusable independent evidence")
    try:
        _require(_frame(received.frame))
        _require(type(received.observer) is str and received.observer in OBSERVERS)
        _require(_digest_text(received.subject))
        rebuilt = _subject(received.data, resolution, _budget(limits), limits.record_bytes)
        size = _measure(rebuilt, limits.record_bytes)
        failures = _failures(
            _matches(rebuilt, record),
            received.subject == expected.build.record.digest,
            received.observer == expected.observer,
            received.frame == wire,
        )
    except EXHAUSTED:
        return Unavailable("CAPPED received verification")
    except (_Invalid, UnicodeError):
        return Unavailable("unusable validated receiver evidence")
    if not failures:
        return Match(expected)

    # All captured values are immutable and were checked during comparison.
    pending = PendingMismatchEvidence((
        "P2-mismatch-1", record, _EncodedAtom(rebuilt, size),
        received.frame, expected.observer, failures,
    ))
    evidence = pending.materialize(limits.mismatch_bytes)
    if type(evidence) is bytes:
        return Mismatch(expected, failures, evidence)
    return Mismatch(expected, failures, None, pending)

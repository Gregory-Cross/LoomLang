"""Desk fixtures for the separate verifier; this is no receiver implementation."""

from dataclasses import replace
from hashlib import sha256
from itertools import permutations
import json
import tracemalloc
import unittest
from unittest.mock import patch

import p2_oracles
import p2_verify
from p2_resolve import Budget, Capped, Invalid, resolve
from p2_verify import (
    BuildExport, ByteBinding, ExpectedPurchase, FRAME_BYTES, Limits, Match,
    Mismatch, PriorFailure, SubjectData, Unavailable, ValidatedOffer, _failures,
    verify_before_entry,
)


LIMITS = Limits(12_000, 200_000, 200_000, 400_000, 200_000)
TAIL = ("format", "subject", "observer")
FIELDS = (
    "batch", "start", "context", "pool", "admissions", "offered", "grant",
    "declarations", "selection",
)
Q1 = (
    b"L9:A4:P2-1A65:L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L1:L2:A1:s"
    b"L3:A5:localA5:paramA1:0L0:L0:A7:a2-pairA1:BL3:L2:A9:canonicalA1:K"
    b"L2:A4:hashA1:HL2:A7:profileA7:a2-pairL2:A1:AA1:ML1:L2:A1:hA1:n"
)
Q2 = (
    b"L9:A4:P2-1A112:L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L3:L2:A1:s"
    b"L2:A5:tupleL2:A1:1A1:2L2:A1:uL2:A7:literalA1:tL2:A1:vL2:A7:literalA1:t"
    b"L2:L3:A1:0A1:1A1:tL3:A1:0A1:2A1:tL2:L2:A1:tL2:A5:tupleL2:A1:nA1:n"
    b"L2:A1:nL2:A7:naturalA1:5A7:a2-pairA1:BL3:L2:A9:canonicalA1:K"
    b"L2:A4:hashA1:HL2:A7:profileA7:a2-pairL2:A1:AA1:ML1:L2:A1:hA1:n"
)
PJ0 = (
    b"L9:A4:P2-1A63:L3:A5:emptyA1:0L1:L4:A2:d0L1:A2:p0A1:0L1:L2:A2:n0"
    b"L2:A5:tupleL0:L0:L0:A13:a2-tuple-pairA2:B0L3:L2:A9:canonicalA2:K0"
    b"L2:A4:hashA2:H0L2:A7:profileA13:a2-tuple-pairL2:A2:A0A3:A01"
    b"L1:L2:A2:h0A2:v0"
)


# SHA-256 of three whole records: 203, 183 and 314 bytes. check_pins.py names them.
RECORD_DIGESTS = (
    "4bf6ca2c1e521f4a29139666337ef3f14c8237209c8fea306061dacd7d3511d8",
    "5b87d1916110f8ed83af4f053052698079cd6952dda30c3f41d6f3bfa00ebb2b",
    "b0ec5479c07c9f98bdc7a1d0464e85ed07c2397dd56c5ebaf2b6d5c4dbc49047",
)


def digest(raw):
    return sha256(raw).hexdigest()


def bind(raw):
    return ByteBinding(raw, len(raw), digest(raw))


def example(number):
    if number == 0:
        program = dict(entry="d0", definitions=dict(d0=dict(
            parameters=["p0"], root="n0", sites=dict(n0=["tuple", []]))))
        data = SubjectData(
            "empty", "a2-tuple-pair", "B0",
            (("canonical", "K0"), ("hash", "H0"), ("profile", "a2-tuple-pair")),
            ("A0", "A01"), (("h0", "v0"),), (("v0", ("natural", "2")),),
        )
        return program, data, PJ0
    sites = dict(s=["local", "d.p"])
    catalogue = (("n", ("natural", "5")),)
    if number == 2:
        sites = dict(s=["tuple", ["u", "v"]], u=["literal", "t"], v=["literal", "t"])
        catalogue = (("t", ("tuple", ("n", "n"))),) + catalogue
    program = dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="s", sites=sites)))
    data = SubjectData(
        "P", "a2-pair", "B",
        (("canonical", "K"), ("hash", "H"), ("profile", "a2-pair")),
        ("A", "M"), (("h", "n"),), catalogue,
    )
    return program, data, Q1 if number == 1 else Q2


def document(data, subject, observer="ordinary"):
    offered = data.mapping[0][0]
    start = "empty"
    selection = ["d0", "n0", 1] if data.program == "empty" else ["d", "s", 1]
    context = dict(
        admission=data.admission[0], admission_map=data.admission[1],
        build=data.build, descriptors=dict(data.descriptors), export="b",
        program=data.program, schedule="no-external-interruption", scope="serial-root",
    )
    pool = {
        label: int(value) if tag == "natural" else ["tuple", list(value)]
        for label, (tag, value) in data.catalogue
    }
    return dict(
        batch="B4", start=start, context=context, pool=pool,
        admissions=dict(data.mapping), offered=[offered], grant={"W": 2, "C": 1},
        declarations={}, selection=selection, format="M2-offer-1",
        subject=subject, observer=observer,
    )


def wire(doc):
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate fixture key")
    return result


def fixture_receipt(raw):
    """Project selected good fixture documents and test limited tail variants."""
    if not raw.endswith(b"\n") or raw.count(b"\n") != 1 or len(raw) <= 1:
        return PriorFailure(("fixture frame",))
    doc = json.loads(raw[:-1].decode("utf-8"), object_pairs_hook=unique)
    keys = tuple(doc)
    if keys[:-3] != FIELDS or set(keys[-3:]) != set(TAIL):
        return PriorFailure(("fixture document",))
    context = doc["context"]
    catalogue = tuple(
        (key, ("natural", str(value)) if type(value) is int else (value[0], tuple(value[1])))
        for key, value in doc["pool"].items()
    )
    data = SubjectData(
        context["program"], context["descriptors"]["profile"], context["build"],
        tuple(context["descriptors"].items()), (context["admission"], context["admission_map"]),
        tuple(doc["admissions"].items()), catalogue,
    )
    return ValidatedOffer(raw, data, doc["subject"], doc["observer"])


def start_of(program, data):
    """The original start: the members that the offer keeps, and the program."""
    doc = document(data, "")
    return wire({**{key: doc[key] for key in FIELDS[:8]}, "program": program, "selection": doc["selection"]})


def purchase(program, data, expected, frame, observer="ordinary"):
    start = bind(start_of(program, data))
    return ExpectedPurchase("purchase fixture", data.profile, start, "independent wire fixture",
                            observer, bind(frame), BuildExport("isolated build fixture", bind(expected)))


def fixture(number, observer="ordinary"):
    program, data, record = example(number)
    frame = wire(document(data, digest(record), observer))
    return purchase(program, data, record, frame, observer)


def exported(expected, record):
    return replace(expected, build=replace(expected.build, record=bind(record)))

def atom(value):
    return b"A%d:" % len(value) + value


def mismatch(expected, rebuilt, raw, observer, names):
    failures = b"L%d:" % len(names) + b"".join(atom(name.encode("ascii")) for name in names)
    return (b"L6:A13:P2-mismatch-1" + atom(expected) + atom(rebuilt) + atom(raw)
            + atom(observer.encode("ascii")) + failures)


def call(received, expected, limits=LIMITS):
    return verify_before_entry(received, expected, limits)


class P2VerifyTests(unittest.TestCase):
    def assert_pair(self, expected, frame, names, rebuilt, observer=None):
        outcome = call(fixture_receipt(frame), expected)
        self.assertIs(type(outcome), Mismatch)
        self.assertIs(outcome.purchase, expected)
        self.assertEqual(outcome.failures, names)
        self.assertEqual(outcome.evidence, mismatch(
            expected.build.record.data, rebuilt, frame, observer or expected.observer, names,
        ))

    def test_no_result_has_a_truth_value(self):
        for result in (ValidatedOffer(b"", None, "", ""), Match(None), Mismatch(None, ("record",), None), Unavailable("x"), PriorFailure(None)):
            for ask in (bool, lambda x: not x, lambda x: x or 1, lambda x: any([x])):
                with self.assertRaises(TypeError):
                    ask(result)
            self.assertEqual(result, result)

    def test_three_exact_goldens_and_no_publication(self):
        predictions = (
            (0, 203, RECORD_DIGESTS[0]),
            (1, 183, RECORD_DIGESTS[1]),
            (2, 314, RECORD_DIGESTS[2]),
        )
        entered = []

        def gate(received, expected):
            outcome = call(received, expected)
            if type(outcome) is Match:
                entered.append(outcome.purchase)
            return outcome

        for number, size, sha in predictions:
            for observer in ("ordinary", "linked-exact"):
                with self.subTest(number=number, observer=observer):
                    expected = fixture(number, observer)
                    self.assertEqual((expected.build.record.size, expected.build.record.digest),
                                     (size, sha))
                    raw = expected.frame.data
                    received = fixture_receipt(raw)
                    failed = gate(fixture_receipt(b" " + raw), expected)
                    self.assertIs(type(failed), Mismatch)
                    missing = gate(received, None)
                    self.assertIs(type(missing), Unavailable)
                    failure = PriorFailure(("original status", 2))
                    self.assertIs(gate(failure, expected), failure)
                    self.assertIs(gate(received, expected).purchase, expected)
        self.assertEqual(len(entered), 6)

    def test_predicate_boundary_all_sixteen_masks(self):
        predicted = (
            (), ("wire",), ("observer",), ("observer", "wire"), ("subject",),
            ("subject", "wire"), ("subject", "observer"), ("subject", "observer", "wire"),
            ("record",), ("record", "wire"), ("record", "observer"),
            ("record", "observer", "wire"), ("record", "subject"),
            ("record", "subject", "wire"), ("record", "subject", "observer"),
            ("record", "subject", "observer", "wire"),
        )
        for mask, names in enumerate(predicted):
            with self.subTest(mask=mask):
                agrees = tuple(not bool(mask & bit) for bit in (8, 4, 2, 1))
                self.assertEqual(_failures(*agrees), names)

    def test_reachable_unrelated_and_independent_subject(self):
        expected = fixture(2)
        raw = expected.frame.data
        six = Q2.replace(b"A7:naturalA1:5", b"A7:naturalA1:6")
        changed = raw.replace(b'"n":5', b'"n":6')
        self.assert_pair(expected, changed, ("record", "wire"), six)
        refreshed = changed.replace(digest(Q2).encode(), digest(six).encode())
        self.assert_pair(expected, refreshed, ("record", "subject", "wire"), six)
        subject_only = raw.replace(digest(Q2).encode(), b"0" * 64)
        # An independently bound wire may have the wrong subject string.
        self.assert_pair(replace(expected, frame=bind(subject_only)), subject_only,
                         ("subject",), Q2)
        data = example(2)[1]
        extra = replace(data, catalogue=data.catalogue + (("unused", ("natural", "7")),))
        self.assert_pair(expected, wire(document(extra, digest(Q2))), ("wire",), Q2)
        pj0 = fixture(0)
        changed = pj0.frame.data.replace(b'"v0":2', b'"v0":3')
        self.assert_pair(pj0, changed, ("wire",), PJ0)

    def test_order_multiplicity_and_nonroot_map(self):
        expected = fixture(2)
        raw = expected.frame.data
        swapped_rows = b"L2:L2:A1:nL2:A7:naturalA1:5L2:A1:tL2:A5:tupleL2:A1:nA1:n"
        old_rows = b"L2:L2:A1:tL2:A5:tupleL2:A1:nA1:nL2:A1:nL2:A7:naturalA1:5"
        reversed_raw = raw.replace(b'"t":["tuple",["n","n"]],"n":5',
                                   b'"n":5,"t":["tuple",["n","n"]]')
        self.assert_pair(expected, reversed_raw, ("record", "wire"),
                         Q2.replace(old_rows, swapped_rows))
        one_slot = raw.replace(b'["n","n"]', b'["n"]')
        self.assert_pair(expected, one_slot, ("record", "wire"),
                         Q2.replace(b"L2:A5:tupleL2:A1:nA1:n", b"L2:A5:tupleL1:A1:n"))
        retained = raw.replace(b'"admissions":{"h":"n"}', b'"admissions":{"h":"n","q":"t"}')
        rebuilt = Q2.removesuffix(b"L1:L2:A1:hA1:n") + b"L2:L2:A1:hA1:nL2:A1:qA1:t"
        self.assert_pair(expected, retained, ("record", "wire"), rebuilt)
        des = raw.replace(b'"canonical":"K","hash":"H"', b'"hash":"H","canonical":"K"')
        rebuilt = Q2.replace(b"L2:A9:canonicalA1:KL2:A4:hashA1:H",
                             b"L2:A4:hashA1:HL2:A9:canonicalA1:K")
        self.assert_pair(expected, des, ("record", "wire"), rebuilt)

    def test_dead_literal_contributes_to_record(self):
        program, data, _ = example(1)
        program["definitions"]["z"] = dict(parameters=[], root="w", sites=dict(w=["literal", "n"]))
        inner = (b"L3:A1:PA1:0L2:L4:A1:dL1:A1:pA1:0L1:L2:A1:sL3:A5:localA5:paramA1:0"
                 b"L4:A1:zL0:A1:0L1:L2:A1:wL2:A7:literalA1:n")
        record = (b"L9:A4:P2-1" + atom(inner) +
                  b"L1:L3:A1:1A1:0A1:nL1:L2:A1:nL2:A7:naturalA1:5" + Q1[Q1.index(b"A7:a2-pair"):])
        frame = wire(document(data, digest(record)))
        expected = purchase(program, data, record, frame)
        self.assertIs(type(call(fixture_receipt(frame), expected)), Match)
        changed = frame.replace(b'"n":5', b'"n":6')
        self.assert_pair(expected, changed, ("record", "wire"),
                         record.replace(b"A7:naturalA1:5", b"A7:naturalA1:6"))

    def test_tolerant_tail_and_exact_wire(self):
        expected = fixture(0)
        doc = document(example(0)[1], digest(PJ0))
        for tail in permutations(TAIL):
            with self.subTest(tail=tail):
                base = wire({key: doc[key] for key in FIELDS + tail})
                if tail == TAIL:
                    self.assertEqual(base, expected.frame.data)
                    self.assertIs(type(call(fixture_receipt(base), expected)), Match)
                else:
                    self.assert_pair(expected, base, ("wire",), PJ0)
                spaced = b"\t " + base[:-1].replace(b'":', b'" \t: ') + b"\r\n"
                self.assert_pair(expected, spaced, ("wire",), PJ0)
                captured = replace(expected, frame=bind(spaced))
                self.assertIs(type(call(fixture_receipt(spaced), captured)), Match)
        moved = wire({key: doc[key] for key in (FIELDS[1], FIELDS[0]) + FIELDS[2:] + TAIL})
        result = fixture_receipt(moved)
        self.assertIs(type(result), PriorFailure)
        self.assertIs(call(result, expected), result)

    def test_observer_swaps_and_all_four_real_predicates(self):
        for observer in ("ordinary", "linked-exact"):
            expected = fixture(2, observer)
            other = "linked-exact" if observer == "ordinary" else "ordinary"
            raw = expected.frame.data.replace(observer.encode(), other.encode())
            self.assert_pair(expected, raw, ("observer", "wire"), Q2)
            unrelated = raw.replace(b'"n":5', b'"n":6').replace(digest(Q2).encode(), b"0" * 64)
            self.assert_pair(expected, unrelated, ("record", "subject", "observer", "wire"),
                             Q2.replace(b"A7:naturalA1:5", b"A7:naturalA1:6"))

    def test_prior_errors_and_frame_bindings(self):
        expected = fixture(1)
        good = fixture_receipt(expected.frame.data)
        for prior in (
            ("original", "EOF", 3, "/0", (("/0", 0),)),
            ("payload", "EOF", 2, "/0", (("/0", 0),)),
            ("frame", "incomplete", FRAME_BYTES - 1, None, ()),
            ("frame", "trailing", len(good.frame), None, ()),
        ):
            result = PriorFailure(prior)
            self.assertIs(call(result, None, None), result)
        for broken in (b"", b"\n", good.frame[:-1], good.frame + b"\n",
                       good.frame + b"X", b"\n" + good.frame):
            with self.subTest(size=len(broken)):
                self.assertIs(type(call(replace(good, frame=broken), expected)), Unavailable)
        prefix = good.frame[:-1]
        boundary = prefix + b" " * (FRAME_BYTES - len(good.frame)) + b"\n"
        self.assertIs(type(call(replace(good, frame=boundary),
                                replace(expected, frame=bind(boundary)))), Match)
        larger = boundary[:-1] + b" \n"
        self.assertIs(type(call(replace(good, frame=larger), expected)), Unavailable)
        self.assertIs(type(call(replace(good, frame=boundary + b"X"), expected)), Unavailable)

    def test_missing_or_bad_independent_evidence(self):
        expected = fixture(2)
        good = fixture_receipt(expected.frame.data)
        self.assertIs(type(call(None, expected)), Unavailable)
        self.assertIs(type(call(good, None)), Unavailable)
        self.assertIs(type(call(good, expected, None)), Unavailable)
        for broken in (
            replace(expected, identity=""), replace(expected, frame_origin=""),
            replace(expected, frame=None), replace(expected, frame=replace(expected.frame, size=0)),
            replace(expected, frame=replace(expected.frame, digest="0" * 64)),
            replace(expected, build=None),
            replace(expected, build=replace(expected.build, origin="")),
            replace(expected, profile="a2-tuple-pair"), replace(expected, profile="P2-1"),
            replace(expected, start=None),
            replace(expected, start=replace(expected.start, digest="0" * 64)),
            replace(expected, start=bind(expected.start.data.replace(b'"n":5', b'"n":6'))),
            replace(expected, start=bind(expected.start.data.replace(b'"declarations":{}', b'"declarations":[]'))),
            replace(expected, start=bind(expected.start.data.replace(b'"canonical":"K","hash":"H"', b'"hash":"H","canonical":"K"'))),
            replace(expected, start=bind(expected.start.data.replace(b'"W":2', b'"W":3'))),
            replace(expected, build=replace(expected.build, record=None)),
            replace(expected, build=replace(expected.build,
                                            record=replace(expected.build.record, size=313))),
            replace(expected, build=replace(expected.build,
                                            record=replace(expected.build.record, digest="0" * 64))),
        ):
            self.assertIs(type(call(good, broken)), Unavailable)

    def test_malformed_noncanonical_and_stale_exports_are_mismatches(self):
        expected = fixture(2)
        raw = expected.frame.data
        good = fixture_receipt(raw)
        for bad in (
            Q2.replace(b"A112:", b"A0112:", 1), Q2.replace(b"A112:", b"A111:", 1),
            Q2.replace(b"A112:", b"", 1), Q2.replace(b"A112:", b"A3:L0:", 1),
            Q2.replace(b"A1:P", b"A1:\xff", 1), Q2[:-1], Q2 + b"L0:",
            Q2.replace(b"A7:naturalA1:5", b"A7:naturalA1:6"),
            Q2.replace(b"L2:A9:canonicalA1:KL2:A4:hashA1:H",
                       b"L2:A4:hashA1:HL2:A9:canonicalA1:K"),
        ):
            with self.subTest(record=bad[:24], size=len(bad)):
                self.assert_pair(exported(expected, bad), raw, ("record", "subject"), Q2)
        nonutf = replace(good, data=replace(good.data, program="\ud800"))
        self.assertIs(type(call(nonutf, expected)), Unavailable)

    def test_diagnostic_shape_and_other_arity(self):
        expected = fixture(1)
        good = fixture_receipt(expected.frame.data)
        program = example(1)[0]
        program["definitions"]["d"]["sites"] = dict(
            s=["let", "i", "b"], i=["case", "unknown", 0, "x"], b=["local", "d.s"], x=["local", "d.p"])
        inner = (b"L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L4:L2:A1:sL3:A3:letA1:1A1:2"
                 b"L2:A1:iL4:A4:caseA7:unknownA1:0A1:3L2:A1:bL3:A5:localA3:letA1:0"
                 b"L2:A1:xL3:A5:localA5:paramA1:0")
        record = b"L9:A4:P2-1" + atom(inner) + Q1[Q1.index(b"L0:L0:"):]
        raw = wire(document(good.data, digest(record)))
        self.assertIs(type(call(fixture_receipt(raw), purchase(program, good.data, record, raw))), Match)

    def test_whole_catalogue_and_exact_utf8_natural_atoms(self):
        expected = fixture(2)
        good = fixture_receipt(expected.frame.data)
        data = good.data
        for bad in (
            replace(data, catalogue=data.catalogue + (("a", ("natural", "5")),)),
            replace(data, catalogue=data.catalogue + (("a", ("tuple", ("n", "n"))),)),
            replace(data, catalogue=data.catalogue + (("a", ("tuple", ("a",))),)),
            replace(data, catalogue=data.catalogue + (("a", ("tuple", ("absent",))),)),
            replace(data, catalogue=data.catalogue + (("a", ("natural", "05")),)),
            replace(data, catalogue=data.catalogue + (("n", ("natural", "6")),)),
            replace(data, mapping=(("h", "absent"),)),
            replace(data, catalogue=()),
        ):
            self.assertIs(type(call(replace(good, data=bad), expected)), Unavailable)
        wide = "1" * 5000
        doc = document(data, digest(Q2))
        # Validated fixture projection uses decimal text directly for a wide natural.
        raw = wire(doc).replace(b'"n":5', b'"n":' + wide.encode())
        wide_data = replace(data, catalogue=(data.catalogue[0], ("n", ("natural", wide))))
        wide_result = call(ValidatedOffer(raw, wide_data, good.subject, "ordinary"), expected)
        self.assertEqual(wide_result.evidence, mismatch(
            Q2, Q2.replace(b"A1:5", b"A5000:" + wide.encode()), raw, "ordinary", ("record", "wire"),
        ))
        utf8 = replace(data, build="\u00e9")
        raw = wire(document(utf8, digest(Q2)))
        self.assertIn(b"\xc3\xa9", raw)
        self.assert_pair(expected, raw, ("record", "wire"), Q2.replace(b"A1:BL3:", b"A2:\xc3\xa9L3:"))

    def test_shared_depth_width_and_checked_work_ceilings(self):
        expected = fixture(1)
        good = fixture_receipt(expected.frame.data)
        data = good.data
        chain = tuple((f"x{i}", ("tuple", (f"x{i-1}", f"x{i-1}")))
                      for i in range(1070, 1, -1))
        chain += (("x1", ("tuple", ("n", "n"))),)
        width = (("wide", ("tuple", ("n",) * 2000)),)
        for extra in (chain, width):
            rich = replace(data, catalogue=extra + data.catalogue)
            raw = wire(document(rich, digest(Q1)))
            self.assert_pair(expected, raw, ("wire",), Q1)
        literal = fixture(2)
        reached = replace(
            example(2)[1], catalogue=(("t", ("tuple", ("x1070", "n"))),)
            + chain + data.catalogue,
        )
        reached_raw = wire(document(reached, digest(Q2)))
        # Independently assemble the expected written rows without graph traversal.
        def row(label, *children):
            return (b"L2:" + atom(label.encode("ascii")) + b"L2:A5:tupleL2:"
                    + b"".join(atom(child.encode("ascii")) for child in children))

        table = b"L1072:" + row("t", "x1070", "n")
        table += b"".join(row(f"x{i}", f"x{i-1}", f"x{i-1}") for i in range(1070, 1, -1))
        table += row("x1", "n", "n") + b"L2:A1:nL2:A7:naturalA1:5"
        start = Q2.index(b"L2:L2:A1:t")
        end = Q2.index(b"A7:a2-pair")
        self.assert_pair(literal, reached_raw, ("record", "wire"), Q2[:start] + table + Q2[end:])
        raw = b" " + good.frame
        noisy = fixture_receipt(raw)
        exact = len(mismatch(Q1, Q1, raw, "ordinary", ("wire",)))
        self.assertIs(type(call(noisy, expected, replace(LIMITS, mismatch_bytes=exact))), Mismatch)
        for limits in (
            replace(LIMITS, record_bytes=len(Q1) - 1),
            replace(LIMITS, text_bytes=1), replace(LIMITS, items=1), replace(LIMITS, start_bytes=1),
        ):
            result = call(noisy, expected, limits)
            self.assertIs(type(result), Unavailable)
            self.assertTrue(result.reason.startswith("CAPPED"))
        self.assertIs(type(call(good, expected, replace(LIMITS, record_bytes=len(Q1)))), Match)

    def test_unknown_received_profile_is_compared_on_known_purchase(self):
        rebuilt = Q1.replace(b"A7:a2-pair", b"A1:x")
        self.assertEqual((len(Q1), len(rebuilt)), (183, 171))
        for observer, length in (("ordinary", 893), ("linked-exact", 902)):
            with self.subTest(observer=observer):
                expected = fixture(1, observer)
                raw = expected.frame.data
                self.assertEqual(raw.count(b'"profile":"a2-pair"'), 1)
                changed = raw.replace(b'"profile":"a2-pair"', b'"profile":"x"')
                received = fixture_receipt(changed)
                self.assertEqual(received.subject, expected.build.record.digest)
                self.assert_pair(expected, changed, ("record", "wire"), rebuilt)
                outcome = call(received, expected)
                self.assertEqual(len(outcome.evidence), length)
                self.assertIsNone(outcome.pending)

                own_subject = changed.replace(digest(Q1).encode(), digest(rebuilt).encode())
                unknown = purchase(example(1)[0], received.data, rebuilt,
                                   own_subject, observer)
                rejected = call(fixture_receipt(own_subject), unknown)
                self.assertEqual(rejected, Unavailable("unusable independent evidence"))

                invalid = replace(received, data=replace(received.data, profile="y"))
                self.assertEqual(call(invalid, expected),
                                 Unavailable("unusable validated receiver evidence"))

    def test_unknown_profile_document_failures_still_precede_pairing(self):
        for observer in ("ordinary", "linked-exact"):
            expected = fixture(1, observer)
            for case in ("unknown profile outer sub", "unknown profile tuple pool"):
                with self.subTest(observer=observer, case=case):
                    failure = PriorFailure(("fixture document", case))
                    self.assertIs(call(failure, expected), failure)
                    self.assertIs(call(failure, None, None), failure)

    def test_known_mismatch_survives_one_byte_short_evidence(self):
        for observer, length in (("ordinary", 903), ("linked-exact", 912)):
            with self.subTest(observer=observer):
                expected = fixture(1, observer)
                raw = b" " + expected.frame.data
                receipt = fixture_receipt(raw)
                names = ("wire",)
                evidence = mismatch(Q1, Q1, raw, observer, names)
                self.assertEqual(len(evidence), length)
                result = call(receipt, expected, replace(LIMITS, mismatch_bytes=length - 1))
                self.assertIs(type(result), Mismatch)
                self.assertIs(result.purchase, expected)
                self.assertEqual(result.failures, names)
                self.assertIsNone(result.evidence)
                self.assertEqual(result.pending.materialize(length - 1),
                                 Unavailable("CAPPED mismatch evidence"))
                self.assertEqual(result.pending.materialize(length), evidence)

                exact = call(receipt, expected, replace(LIMITS, mismatch_bytes=length))
                self.assertEqual(exact.evidence, evidence)
                self.assertEqual(exact.failures, names)
                self.assertIsNone(exact.pending)

                same = fixture_receipt(expected.frame.data)
                self.assertIs(type(call(same, expected, replace(LIMITS, mismatch_bytes=1))),
                              Match)

    def test_known_mismatch_survives_partial_staging_fault(self):
        expected = fixture(2)
        six = Q2.replace(b"A7:naturalA1:5", b"A7:naturalA1:6")
        raw = expected.frame.data.replace(b'"n":5', b'"n":6')
        raw = raw.replace(digest(Q2).encode(), digest(six).encode())
        raw = raw.replace(b'"ordinary"', b'"linked-exact"')
        names = ("record", "subject", "observer", "wire")
        evidence = mismatch(Q2, six, raw, "ordinary", names)

        original_chunks = p2_verify._chunks
        passes = []

        def fault_after_first_staged_chunk(value):
            chunks = original_chunks(value)
            if type(value) is tuple and len(value) == 6 and value[0] == "P2-mismatch-1":
                passes.append(value[0])
                if len(passes) == 2:
                    yield next(chunks)
                    raise MemoryError("fixture fault after evidence staging starts")
            yield from chunks

        with patch.object(p2_verify, "_chunks", fault_after_first_staged_chunk):
            result = call(fixture_receipt(raw), expected)
        self.assertEqual(passes, ["P2-mismatch-1"] * 2)
        self.assertIs(type(result), Mismatch)
        self.assertIs(result.purchase, expected)
        self.assertEqual(result.failures, names)
        self.assertIsNone(result.evidence)
        self.assertEqual(result.pending.materialize(len(evidence)), evidence)


# The rest: the verifier's own reading of the start, against answers made by hand.
def encode(x):
    """This file's own encoder of nested values."""
    if isinstance(x, (list, tuple)):
        return b"L%d:" % len(x) + b"".join(map(encode, x))
    return atom(x if type(x) is bytes else str(x).encode("utf-8"))


def changed(x, path, new):
    if not path:
        return new
    if isinstance(x, dict):
        return {k: changed(v, path[1:], new) if k == path[0] else v for k, v in x.items()}
    return type(x)(changed(v, path[1:], new) if k == path[0] else v for k, v in enumerate(x))


POOL = dict(n=5, m=7, z=0)
IDENTITIES = ["a3b-pair", "B", [["canonical", "K0"], ["hash", "H0"], ["profile", "a3b-pair"]], ["A", "M"], [["h", "n"]]]


def small_start(version, declarations, entry, definitions):
    profile = "a3b-pair" if version == "P2-2" else "a2-pair"
    context = dict(program="P", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                   admission="A", admission_map="M", export="b", scope="serial-root",
                   schedule="no-external-interruption")
    start = dict(batch="X", start="X", context=context, pool=POOL, admissions=dict(h="n"), offered=["h"],
                 grant=dict(W=99, C=99), declarations=declarations if version == "P2-2" else {},
                 program=dict(entry=entry, definitions=definitions), selection=["d", "s", 1])
    return dict(start, builtin_pool=[]) if version == "P2-2" else start


def small_record(version, declarations, tree):
    """The whole record of such a start, from the tree that was made by hand."""
    entry, rows = tree
    if version == "P2-1":
        rows = [(name, parameters, form[1], sites) for name, parameters, form, sites in rows]
    literals = [(f, s, node[1]) for f, row in enumerate(rows) for s, (_, node) in enumerate(row[3]) if node[0] == "literal"]
    table = [(k, ("natural", v)) for k, v in POOL.items() if any(k == x[2] for x in literals)]
    profile, build, descriptors, admission, mapping = IDENTITIES
    if version == "P2-1":
        profile, descriptors = "a2-pair", [*descriptors[:2], ["profile", "a2-pair"]]
    return encode([version, encode(["P", entry, rows]), *([declarations] if version == "P2-2" else []),
                   literals, table, profile, build, descriptors, admission, mapping])


def offer_of(start, subject, observer="ordinary"):
    return wire({**{k: v for k, v in start.items() if k != "program"},
                 "format": "M2-offer-1", "subject": subject, "observer": observer})


def project(raw):
    """What a receiver would report of a good offer of either edition."""
    doc = json.loads(raw, object_pairs_hook=unique, parse_int=lambda digits: ("digits", digits))
    context, declared = doc["context"], doc["declarations"]

    def value(x):
        if x[0] == "digits":
            return "natural", x[1]
        if x[0] == "natural":
            return "binary", x[2]
        return ("tuple", tuple(x[1])) if x[0] == "tuple" else ("case", x[1], x[2][1], x[3][1], x[4])

    data = SubjectData(
        context["program"], context["descriptors"]["profile"], context["build"],
        tuple(context["descriptors"].items()), (context["admission"], context["admission_map"]),
        tuple(doc["admissions"].items()), tuple((k, value(v)) for k, v in doc["pool"].items()),
        tuple((k, v[1]) for k, v in (declared.items() if type(declared) is dict else declared)),
    )
    return ValidatedOffer(raw, data, doc["subject"], doc["observer"])


def bought(start, export, subject=None):
    """The purchase of a start whose build exported these bytes. The writer's subject is right unless given."""
    frame = offer_of(start, subject or digest(export))
    return ExpectedPurchase("small", start["context"]["descriptors"]["profile"], bind(wire(start)), "small wire",
                            "ordinary", bind(frame), BuildExport("small build", bind(export)))


# Q's program of three sites in E3, written out by hand: the read of the parameter, and that of the let.
Q_PARAMETER = (
    b"L10:A4:P2-2A120:L3:A1:PA1:0L1:L4:A1:dL1:A1:pL2:A4:rootA1:0L3:L2:A1:sL3:A3:letA1:1A1:2"
    b"L2:A1:iL2:A5:tupleL0:L2:A1:bL3:A5:localA5:paramA1:0L0:L0:L0:A8:a3b-pairA1:B"
    b"L3:L2:A9:canonicalA2:K0L2:A4:hashA2:H0L2:A7:profileA8:a3b-pairL2:A1:AA1:ML1:L2:A1:hA1:n"
)
Q_LET = Q_PARAMETER.replace(b"A120:", b"A118:").replace(b"A5:param", b"A3:let")
Q_OLD = (
    b"L9:A4:P2-1A110:L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L3:L2:A1:sL3:A3:letA1:1A1:2"
    b"L2:A1:iL2:A5:tupleL0:L2:A1:bL3:A5:localA5:paramA1:0L0:L0:A7:a2-pairA1:B"
    b"L3:L2:A9:canonicalA2:K0L2:A4:hashA2:H0L2:A7:profileA7:a2-pairL2:A1:AA1:ML1:L2:A1:hA1:n"
)

# Examples 3 and 4 of SUBJECT-RECORD-E3.md: the starts, and the records as that page writes them, but with
# the labels K0 and H0, the only ones that edition 3 takes.
E3_CONTEXT = small_start("P2-2", [["a", 2]], "d", {})
THREE = dict(E3_CONTEXT, pool=dict(n=5), program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="s", sites=dict(
    s=["case_of", "u", "a", [[1, "v"]], "w"], u=["local", "d.p"], v=["local", "d.s.b0"], w=["literal", "n"])))))
THREE_RECORD = (
    b"L10:A4:P2-2A180:L3:A1:PA1:0L1:L4:A1:dL1:A1:pL2:A4:rootA1:0L4:L2:A1:sL5:A7:case_ofA1:1A1:aL1:L2:A1:1A1:2L1:A1:3"
    b"L2:A1:uL3:A5:localA5:paramA1:0L2:A1:vL4:A5:localA3:armA1:0A1:0L2:A1:wL2:A7:literalA1:nL1:L2:A1:aA1:2"
    b"L1:L3:A1:0A1:3A1:nL1:L2:A1:nL2:A7:naturalA1:5A8:a3b-pairA1:BL3:L2:A9:canonicalA2:K0L2:A4:hashA2:H0"
    b"L2:A7:profileA8:a3b-pairL2:A1:AA1:ML1:L2:A1:hA1:n"
)
FOUR = dict(E3_CONTEXT, pool=dict(x=["case", "a", 2, 1, "n"], n=["natural", 3, "101"]), admissions=dict(h="x"),
            program=dict(entry="d", definitions=dict(
                d=dict(parameters=["p"], root="s", sites=dict(s=["prim", "compare", ["u", "u"]], u=["call", "f", ["v"]],
                                                             v=["local", "d.p"])),
                f=dict(parameters=["q"], rules=[dict(patterns=[["con", "a", 1, [["var", "x"]]]], body="g"),
                                               dict(patterns=[["var", "y"]], body="k")],
                       sites=dict(g=["local", "f.r0.x"], k=["literal", "x"])))))
FOUR_RECORD = (
    b"L10:A4:P2-2A285:L3:A1:PA1:0L2:L4:A1:dL1:A1:pL2:A4:rootA1:0L3:L2:A1:sL3:A7:compareA1:1A1:1L2:A1:uL3:A4:callA1:1"
    b"L1:A1:2L2:A1:vL3:A5:localA5:paramA1:0L4:A1:fL1:A1:qL2:A5:rulesL2:L2:L1:L4:A3:conA1:aA1:1L1:L2:A3:varA1:xA1:0"
    b"L2:L1:L2:A3:varA1:yA1:1L2:L2:A1:gL4:A5:localA4:ruleA1:0A1:0L2:A1:kL2:A7:literalA1:xL1:L2:A1:aA1:2"
    b"L1:L3:A1:1A1:1A1:xL2:L2:A1:xL5:A4:caseA1:aA1:2A1:1A1:nL2:A1:nL2:A6:binaryA3:101A8:a3b-pairA1:B"
    b"L3:L2:A9:canonicalA2:K0L2:A4:hashA2:H0L2:A7:profileA8:a3b-pairL2:A1:AA1:ML1:L2:A1:hA1:x"
)

# A build that is wrong in one component of example 4: the place in the record, and what stands there instead.
# The tree is taken apart too, so that (1, ...) is a place in it. Example 4 has one declaration and one literal.
FAULTS = (
    ("version", (0,), "P2-1"), ("program", (1, 0), "Q"), ("entry", (1, 1), 1),
    ("definition name", (1, 2, 1, 0), "g"), ("parameter name", (1, 2, 1, 1, 0), "r"),
    ("target", (1, 2, 0, 3, 1, 1, 1), 0), ("argument", (1, 2, 0, 3, 1, 1, 2, 0), 1),
    ("operation", (1, 2, 0, 3, 0, 1, 0), "sub"), ("side", (1, 2, 0, 3, 0, 1, 2), 2),
    ("kind of binder", (1, 2, 0, 3, 2, 1, 1), "let"), ("site name", (1, 2, 0, 3, 2, 0), "w"),
    ("form", (1, 2, 1, 2, 0), "root"), ("body of a rule", (1, 2, 1, 2, 1, 0, 1), 1),
    ("choice in a pattern", (1, 2, 1, 2, 1, 0, 0, 0, 1), "b"), ("number in a pattern", (1, 2, 1, 2, 1, 0, 0, 0, 2), 0),
    ("variable in a pattern", (1, 2, 1, 2, 1, 1, 0, 0, 1), "x"), ("no subpattern", (1, 2, 1, 2, 1, 0, 0, 0, 3), []),
    ("rule of a binder", (1, 2, 1, 3, 0, 1, 2), 1), ("label", (1, 2, 1, 3, 1, 1, 1), "n"),
    ("count of a declaration", (2, 0, 1), 3), ("name of a declaration", (2, 0, 0), "b"), ("no declaration", (2,), []),
    ("a declaration twice", (2,), [["a", 2], ["a", 2]]), ("a declaration more", (2,), [["a", 2], ["b", 1]]),
    ("no occurrence", (3,), []), ("definition of an occurrence", (3, 0, 0), 0), ("site of an occurrence", (3, 0, 1), 0),
    ("label of an occurrence", (3, 0, 2), "n"),
    ("no entry", (4,), []), ("a missing payload", (4,), [["x", ["case", "a", 2, 1, "n"]]]),
    ("the order of entries", (4,), [["n", ["binary", "101"]], ["x", ["case", "a", 2, 1, "n"]]]),
    ("count in an entry", (4, 0, 1, 2), 3), ("number in an entry", (4, 0, 1, 3), 0), ("bits", (4, 1, 1, 1), "111"),
    ("a natural for bits", (4, 1, 1), ["natural", 5]),
    ("profile", (5,), "a3a-pair"), ("build", (6,), "C"), ("a descriptor", (7, 0, 1), "L"),
    ("the order of descriptors", (7,), [["hash", "H0"], ["canonical", "K0"], ["profile", "a3b-pair"]]),
    ("profile in the descriptors", (7, 2, 1), "a3a-pair"), ("admission", (8, 0), "B"), ("admission map", (8, 1), "N"),
    ("handle", (9, 0, 0), "g"), ("mapped label", (9, 0, 1), "n"), ("no map", (9,), []),
)


def decode(raw):
    def read(at):
        colon = raw.index(b":", at)
        count, after = int(raw[at + 1:colon]), colon + 1
        if raw[at:at + 1] == b"A":
            return raw[after:after + count], after + count
        items = []
        for _ in range(count):
            item, after = read(after)
            items.append(item)
        return items, after
    return read(0)[0]


class P2ResolverTests(unittest.TestCase):
    def judge(self, start, right, export, names):
        """The outcome for an export, with a writer that is right and with one that shares the build's fault."""
        outcome = call(project(offer_of(start, digest(right))), bought(start, export, digest(right)))
        shared = call(project(offer_of(start, digest(export))), bought(start, export))
        if not names:
            self.assertEqual((type(outcome), type(shared)), (Match, Match))
            return
        self.assertEqual(outcome.failures, ("record", "subject"))
        # Writer, build and bound frame agree on the fault. Only the verifier's own reading is left to see it.
        self.assertEqual(shared.failures, names)
        frame = offer_of(start, digest(export))
        self.assertEqual(shared.evidence, mismatch(export, right, frame, "ordinary", names))

    def test_three_sites_by_hand(self):
        sites = dict(s=["let", "i", "b"], i=["tuple", []], b=["local", "d.p"])
        for version, right, wrong, sizes in (
            ("P2-2", Q_PARAMETER, Q_LET, (247, 245)),
            ("P2-1", Q_OLD, Q_OLD.replace(b"A110:", b"A108:").replace(b"A5:param", b"A3:let"), (231, 229)),
        ):
            with self.subTest(version=version):
                self.assertEqual((len(right), len(wrong)), sizes)
                start = small_start(version, [], "d", dict(d=dict(parameters=["p"], root="s", sites=sites)))
                self.judge(start, right, right, ())
                self.judge(start, right, wrong, ("record",))
                twin = small_start(version, [], "d", dict(d=dict(parameters=["p"], root="s", sites=dict(sites, b=["local", "d.s"]))))
                self.judge(twin, wrong, wrong, ())
                self.judge(twin, wrong, right, ("record",))

    def test_each_kind_of_name_by_hand(self):
        self.assertEqual((len(p2_oracles.TREES), sum(row[8] is not None for row in p2_oracles.TREES)), (21, 17))
        for kind, versions, declarations, _, entry, definitions, tree, result, twin in p2_oracles.TREES:
            for version in versions:
                with self.subTest(kind=kind, version=version):
                    start = small_start(version, declarations, entry, definitions)
                    right = small_record(version, declarations, tree)
                    self.judge(start, right, right, ())
                    if twin is None:
                        continue
                    path, written, place, node, other = twin
                    self.assertNotEqual(result, other)
                    if path:
                        second = small_start(version, declarations, entry, changed(definitions, path, written))
                    else:
                        second = small_start(version, declarations, written, definitions)
                    wrong = small_record(version, declarations, changed(tree, place, node))
                    self.judge(start, right, wrong, ("record",))
                    self.judge(second, wrong, wrong, ())
                    self.judge(second, wrong, right, ("record",))

    def test_names_with_no_meaning_or_two(self):
        self.assertEqual(len(p2_oracles.REFUSED), 33)
        for kind, versions, definitions in p2_oracles.REFUSED:
            for version in versions:
                with self.subTest(kind=kind, version=version):
                    start = small_start(version, [["a", 2]], "d", definitions)
                    profile = start["context"]["descriptors"]["profile"]
                    with self.assertRaises(Invalid):
                        resolve(wire(start), profile, Budget(9999, 9999))
                    outcome = call(project(offer_of(start, "0" * 64)), bought(start, Q1, "0" * 64))
                    self.assertEqual(outcome, Unavailable("unusable independent evidence"))

    def test_the_pages_examples(self):
        for start, record, size in ((THREE, THREE_RECORD, 357), (FOUR, FOUR_RECORD, 496)):
            self.assertEqual(len(record), size)
            self.judge(start, record, record, ())
        as_object = dict(FOUR, declarations=dict(a=2))
        self.judge(as_object, FOUR_RECORD, FOUR_RECORD, ())

    def test_a_fault_in_each_component(self):
        value = decode(FOUR_RECORD)
        value[1] = decode(value[1])
        for what, path, new in FAULTS:
            with self.subTest(fault=what):
                wrong = changed(value, path, new)
                wrong[1] = encode(wrong[1])
                self.assertNotEqual(encode(wrong), FOUR_RECORD)
                self.judge(FOUR, FOUR_RECORD, encode(wrong), ("record",))
        # The whole record of the other version, as a build that took E3 for E2 would write it.
        old = decode(Q_PARAMETER)
        tree = decode(old[1])
        tree[2][0][2] = tree[2][0][2][1]
        old = encode([b"P2-1", encode(tree), *old[3:]])
        sites = dict(s=["let", "i", "b"], i=["tuple", []], b=["local", "d.p"])
        start = small_start("P2-2", [], "d", dict(d=dict(parameters=["p"], root="s", sites=sites)))
        self.judge(start, Q_PARAMETER, old, ("record",))

    def test_received_data_never_selects_the_version_or_the_tree(self):
        frame = offer_of(FOUR, digest(FOUR_RECORD))
        expected = bought(FOUR, FOUR_RECORD)
        for profile in ("a2-pair", "a3a-pair", "x"):
            with self.subTest(profile=profile):
                raw = frame.replace(b'"profile":"a3b-pair"', b'"profile":"%s"' % profile.encode())
                outcome = call(project(raw), expected)
                rebuilt = FOUR_RECORD.replace(b"A8:a3b-pair", atom(profile.encode()))
                self.assertEqual(outcome.failures, ("record", "wire"))
                self.assertEqual(outcome.evidence, mismatch(FOUR_RECORD, rebuilt, raw, "ordinary", ("record", "wire")))
        for old, new, right, wrong in (
            (b'[["a",2]]', b'[["a",3]]', b"L1:L2:A1:aA1:2L1:L3:", b"L1:L2:A1:aA1:3L1:L3:"),
            (b'[["a",2]]', b'[["a",2],["a",2]]', b"L1:L2:A1:aA1:2L1:L3:", b"L2:L2:A1:aA1:2L2:A1:aA1:2L1:L3:"),
            (b'["case","a",2,1,"n"]', b'["case","a",2,0,"n"]', b"L5:A4:caseA1:aA1:2A1:1", b"L5:A4:caseA1:aA1:2A1:0"),
            (b'["natural",3,"101"]', b'["natural",3,"111"]', b"A6:binaryA3:101", b"A6:binaryA3:111"),
        ):
            with self.subTest(received=new):
                raw = frame.replace(old, new)
                outcome = call(project(raw), expected)
                self.assertEqual(outcome.evidence, mismatch(
                    FOUR_RECORD, FOUR_RECORD.replace(right, wrong), raw, "ordinary", ("record", "wire")))

    def test_a_frame_of_another_start_is_no_evidence(self):
        # Writer, build and bound frame all leave out a declaration that the bought start has.
        start = dict(THREE, declarations=[["a", 2], ["b", 1]])
        self.assertIs(type(call(project(offer_of(THREE, digest(THREE_RECORD))), bought(THREE, THREE_RECORD))), Match)
        expected = replace(bought(THREE, THREE_RECORD), start=bind(wire(start)))
        self.assertEqual(call(project(expected.frame.data), expected), Unavailable("unusable independent evidence"))
        for path, new in ((("grant", "W"), 1), (("offered", 0), "g"), (("selection", 2), 2), (("builtin_pool",), ["n"]),
                          (("context", "schedule"), "other"), (("batch",), "Y")):
            with self.subTest(member=path[0]):
                expected = replace(bought(THREE, THREE_RECORD), start=bind(wire(changed(THREE, path, new))))
                self.assertIs(type(call(project(expected.frame.data), expected)), Unavailable)

    def test_received_catalogue_of_e3(self):
        good = project(offer_of(FOUR, digest(FOUR_RECORD)))
        expected = bought(FOUR, FOUR_RECORD)
        for value in (("binary", ""), ("binary", "10"), ("binary", "12"), ("binary", "101"), ("case", "a", "2", "1", "n"),
                      ("case", "a", "2", "1", "absent"), ("case", "a", "2", "1", "y"), ("case", "a", "02", "1", "n"),
                      ("case", "a", "2", "1"), ("other", "1"), ("natural",)):
            with self.subTest(value=value):
                bad = replace(good, data=replace(good.data, catalogue=good.data.catalogue + (("y", value),)))
                self.assertEqual(call(bad, expected), Unavailable("unusable validated receiver evidence"))
        # P2-1 has no place for E3's entries or for declarations.
        old = fixture(1)
        good = fixture_receipt(old.frame.data)
        for data in (replace(good.data, declarations=(("a", "2"),)),
                     replace(good.data, catalogue=good.data.catalogue + (("y", ("binary", "11")),))):
            self.assertIs(type(call(replace(good, data=data), old)), Unavailable)

    def test_a_repeated_variable_a_shared_get_and_the_order_of_a_frame(self):
        local = lambda name: ["local", name]
        # The head (y, x, x) repeats x. E3 reports it, and the record takes the first x, which is pattern 1.
        ruled = dict(parameters=["a"], rules=[dict(patterns=[["var", "y"], ["var", "x"], ["var", "x"]], body="g")],
                     sites=dict(g=local("f.r0.x")))
        entry = dict(parameters=["p"], root="s", sites=dict(s=local("d.p")))
        start = small_start("P2-2", [], "d", dict(d=entry, f=ruled))
        rows = resolve(wire(start), "a3b-pair", Budget(9999, 9999)).definitions[1][3]
        self.assertEqual(rows, (("g", ("local", "rule", 0, 1)),))
        # Only a prim may name one child twice.
        for version in ("P2-1", "P2-2"):
            shared = small_start(version, [], "d", dict(d=dict(parameters=["p"], root="s", sites=dict(
                s=["get", "t", "t"], t=local("d.p")))))
            with self.assertRaises(Invalid):
                resolve(wire(shared), shared["context"]["descriptors"]["profile"], Budget(9999, 9999))
        # A frame with the start's members in another order is not the offer of that start.
        turned = dict(reversed(list(THREE.items())))
        expected = replace(bought(THREE, THREE_RECORD), frame=bind(offer_of(turned, digest(THREE_RECORD))))
        self.assertEqual(call(project(expected.frame.data), expected), Unavailable("unusable independent evidence"))

    def test_a_long_name_costs_what_the_start_costs(self):
        # 3000 arms of one site with a name of 20,000 bytes: 60 MB if each spelling were joined.
        site, arms = "s" * 20_000, range(3000)
        sites = {site: ["case_of", "u", "a", [[k, f"x{k}"] for k in arms], None], "u": ["local", "d.p"]}
        sites.update({f"x{k}": ["literal", "n"] for k in arms})
        raw = wire(small_start("P2-2", [["a", 2]], "d", dict(d=dict(parameters=["p"], root=site, sites=sites))))
        tracemalloc.start()
        try:
            resolve(raw, "a3b-pair", Budget(60_000, 400_000))
            self.assertLess(tracemalloc.get_traced_memory()[1], 20_000_000)
        finally:
            tracemalloc.stop()

    def test_start_text_and_work_bounds(self):
        good = wire(FOUR)
        enough = lambda raw: resolve(raw, "a3b-pair", Budget(9999, 9999))
        self.assertEqual(enough(good).version, "P2-2")
        for old, new in ((b'"entry":"d"', b'"entry":"d","entry":"d"'), (b'"entry":"d"', b'"entry":"\\u0064"'),
                         (b'"entry":"d"', b'"entry":"\xff"'), (b'"con","a",1', b'"con","a",01'),
                         (b'"con","a",1', b'"con","a",-0'), (b'"con","a",1', b'"con","a",1.0'),
                         (b'"con","a",1', b'"con","a","1"'), (b'"con","a",1', b'"con","a",true'),
                         (b'"entry":"d"', b'"entry":"d","more":1'), (b'"entry":"d"', b'"entry":"x"'),
                         (b'{"batch"', b'{"format":"M2-offer-1","batch"')):
            with self.subTest(text=new):
                self.assertEqual(good.count(old), 1)
                with self.assertRaises(Invalid):
                    enough(good.replace(old, new))
        wide = b"9" * 5000
        self.assertEqual(enough(good.replace(b'"con","a",1', b'"con","a",' + wide)).definitions[1][2][1][0][0][0][2],
                         wide.decode())
        for budget in (Budget(9, 9999), Budget(9999, 9)):
            with self.assertRaises(Capped):
                resolve(good, "a3b-pair", budget)
        with self.assertRaises(Capped):
            enough(b"[" * 200_000)
        # A chain of 3000 lets, each read once: deep trees need no host recursion.
        names = [f"x{k}" for k in range(3000)]
        sites = {}
        for k, name in enumerate(names):
            sites[name] = ["let", f"i{k}", names[k + 1] if k + 1 < len(names) else "end"]
            sites[f"i{k}"] = ["local", f"d.{names[k - 1]}" if k else "d.p"]
        sites["end"] = ["local", "d.x0"]
        for version in ("P2-1", "P2-2"):
            start = small_start(version, [], "d", dict(d=dict(parameters=["p"], root="x0", sites=sites)))
            rows = resolve(wire(start), start["context"]["descriptors"]["profile"], Budget(60_000, 400_000)).definitions[0][3]
            self.assertEqual((rows[1], rows[5999], rows[6000]),
                             (("i0", ("local", "param", 0)), ("i2999", ("local", "let", 5996)), ("end", ("local", "let", 0))))


if __name__ == "__main__":
    unittest.main()

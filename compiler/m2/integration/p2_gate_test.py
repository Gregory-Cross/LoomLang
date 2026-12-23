"""The gate on one start of E2 and one of E3, written by hand. Their records are written by hand from SUBJECT-RECORD.md and
SUBJECT-RECORD-E3.md."""

from hashlib import sha256
import unittest
from unittest.mock import patch

import p2_gate
from p2_gate import OnlyReports, Release, Withheld, release
import p2_receive_e3 as e3
import p2_receive_e3_test as E3
from p2_receive import Enter, OtherRoute, Refusal, Report, Several
from p2_verify import Limits, Mismatch, Unavailable


HEAD = (b'{"batch":"B","start":"S","context":{"admission":"A","admission_map":"M","build":"C","descriptors":{"canonical":"K",'
        b'"hash":"H","profile":"a2-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},')
PROGRAM = b'"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"s","sites":{"s":["local","d.p"]}}}},'
REST = (b'"pool":{"n":5},"admissions":{"h":"n"},"offered":["h"],"grant":{"W":2,"C":1},"declarations":{},'
        b'"selection":["d","s",1]')
RECORD = (b"L9:A4:P2-1A65:L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L1:L2:A1:sL3:A5:localA5:paramA1:0L0:L0:A7:a2-pairA1:CL3:L2:A9:canonicalA1:K"
          b"L2:A4:hashA1:HL2:A7:profileA7:a2-pairL2:A1:AA1:ML1:L2:A1:hA1:n")
# The build and the writer both take the name of the site for another one.
WRONG = RECORD.replace(b"A1:sL3:", b"A1:tL3:")
IMAGE = b"MZ, the bytes of the locked file"


# The same for E3: the first start of p2_receive_e3_test.py, which has no literal and two declarations.
RECORD_E3 = (b"L10:A4:P2-2A75:L3:A1:PA1:0L1:L4:A1:dL1:A1:pL2:A4:rootA1:0L1:L2:A1:sL3:A5:localA5:paramA1:0L2:L2:A1:aA1:3L2:A1:bA1:1L0:L0:"
             b"A8:a3b-pairA1:CL3:L2:A9:canonicalA2:K0L2:A4:hashA2:H0L2:A7:profileA8:a3b-pairL2:A1:AA1:ML2:L2:A1:hA1:cL2:A1:gA1:n")


def sha(raw):
    return sha256(raw).hexdigest()


def frame(rest=REST, record=RECORD, observer=b"ordinary"):
    return HEAD + rest + b',"format":"M2-offer-1","subject":"' + sha(record).encode() + b'","observer":"' + observer + b'"}\n'


def asked(rest=REST, **changes):
    """The arguments of a right launch, with a row that was frozen for it. A change comes after the freezing."""
    start, offer = HEAD + PROGRAM + rest + b"}\n", frame(rest)
    row = dict(suite="E2", fixture_key="B/S", variant="healthy/S", observer="ordinary", build_mode="production", profile="a2-pair",
               source=dict(bytes=len(start), sha256=sha(start), path="s"), emitted_offer=dict(bytes=len(offer), sha256=sha(offer), path="o"))
    row.update(changes.pop("row", {}))
    built = dict(source=sha(start), profile="a2-pair", mode="production", plant=None, export=sha(RECORD))
    built.update(changes.pop("built", {}))
    built.setdefault("subject", built["export"])
    return {**dict(wire=offer, row=row, start=start, frame=offer, record=RECORD, manifest=built,
                   approved=sha(IMAGE), image=IMAGE), **changes}


def asked_e3(head=E3.HEAD, program=E3.PROGRAM, rest=E3.REST, record=RECORD_E3, **changes):
    """The same for E3."""
    start = head + program + rest + b"}\n"
    offer = head + rest + E3.TAIL.replace(E3.SUBJECT, sha(record).encode())
    row = dict(suite="E3-A3B", fixture_key="B/S", variant="healthy/S", observer="ordinary", build_mode="production", profile="a3b-pair",
               source=dict(bytes=len(start), sha256=sha(start), path="s"), emitted_offer=dict(bytes=len(offer), sha256=sha(offer), path="o"))
    row.update(changes.pop("row", {}))
    built = dict(source=sha(start), profile="a3b-pair", mode="production", plant=None, export=sha(record), subject=sha(record))
    built.update(changes.pop("built", {}))
    return {**dict(wire=offer, row=row, start=start, frame=offer, record=record, manifest=built, approved=sha(IMAGE), image=IMAGE), **changes}


class P2GateTests(unittest.TestCase):
    def withheld(self, part, detail, **changes):
        answer = release(**asked(**changes))
        self.assertIs(type(answer), Withheld, changes)
        self.assertEqual((answer.part, type(answer.detail)), (part, detail), answer)
        self.assertFalse(hasattr(answer, "frame"))
        return answer

    def test_a_right_launch_gets_the_frozen_bytes(self):
        given = asked()
        given["wire"] = bytes(bytearray(given["wire"]))
        answer = release(**given)
        self.assertIs(type(answer), Release)
        self.assertIs(answer.frame, given["frame"])
        self.assertEqual((answer.image, answer.answer), (sha(IMAGE), Enter()))

    def test_a_report_and_several_need_a_match_and_have_one(self):
        one, two = REST.replace(b'["h"]', b'["g"]'), REST.replace(b'["h"]', b'["g"]').replace(b'"W":2,', b"")
        self.assertIs(type(release(**asked(one)).answer), Report)
        self.assertEqual(release(**asked(two)).answer, Several(2))
        for rest in (one, two):
            self.withheld("verifier", Mismatch, rest=rest, record=WRONG, built=dict(export=sha(WRONG)))

    def test_other_bytes_to_send(self):
        good = frame()
        self.withheld("verifier", Mismatch, wire=good.replace(b'"W":2', b'"W": 2'))
        self.withheld("verifier", Mismatch, wire=good.replace(b'"W":2', b'"W":3'))
        self.withheld("verifier", Mismatch, wire=frame(observer=b"linked-exact"))
        self.withheld("receiver", Refusal, wire=good[:-1])
        # The writer lost the body, control 29a, and the frame of another edition.
        self.withheld("receiver", Refusal, wire=b"{}\n")
        self.withheld("receiver", OtherRoute, wire=good.replace(b"a2-pair", b"a3a-pair"))

    def test_no_way_for_a_document_that_is_frozen_as_a_refusal(self):
        bad = frame().replace(b'{"h":"n"}', b'{"h":"gone"}')
        self.withheld("receiver", Refusal, wire=bad, frame=bad,
                      row=dict(emitted_offer=dict(bytes=len(bad), sha256=sha(bad), path="o"), exit=2))

    def test_a_wrong_build(self):
        for changes in (dict(), dict(wire=frame(record=WRONG))):
            answer = self.withheld("verifier", Mismatch, record=WRONG, built=dict(export=sha(WRONG)), **changes)
            self.assertIn("record", answer.detail.failures)
        # In a real build the writer makes the subject, so a wrong export differs from it too. The answer names the record.
        answer = self.withheld("verifier", Mismatch, record=WRONG, built=dict(export=sha(WRONG), subject=sha(RECORD)))
        self.assertIn("record", answer.detail.failures)
        # The same fault everywhere, the frozen frame too: the start alone shows it.
        lost = frame(record=WRONG)
        answer = self.withheld("verifier", Mismatch, record=WRONG, built=dict(export=sha(WRONG)), wire=lost, frame=lost,
                               row=dict(emitted_offer=dict(bytes=len(lost), sha256=sha(lost), path="o")))
        self.assertEqual(answer.detail.failures, ("record",))

    def test_what_is_not_the_frozen_or_the_approved_thing(self):
        self.withheld("row", type(None), start=HEAD + PROGRAM + REST.replace(b'"W":2', b'"W":3') + b"}\n")
        self.withheld("row", type(None), frame=frame().replace(b'"W":2', b'"W":3'), wire=frame().replace(b'"W":2', b'"W":3'))
        self.withheld("build", type(None), record=WRONG)
        self.withheld("build", type(None), built=dict(export=None, subject=sha(RECORD)))
        self.withheld("build", type(None), image=b"another file")
        # The digest in the plan does not say what the locked file holds.
        self.withheld("build", type(None), image=sha(IMAGE))
        for other in (dict(source="0" * 64), dict(profile="a2-tuple-pair"), dict(mode="development"), dict(plant="IX3")):
            self.withheld("build", type(None), built=other)
        # An image of E1 for a start whose export is a right record of E2.
        for subject in ("0" * 64, None):
            self.assertIn("another subject", self.withheld("build", type(None), built=dict(subject=subject)).reason)
        given = asked()
        del given["manifest"]["subject"]
        self.assertEqual(release(**given).part, "build")
        given = asked()
        del given["manifest"]["plant"]
        self.assertEqual(release(**given).part, "build")
        self.withheld("build", type(None), approved="cd" * 32)
        for nothing in (None, "", "image", True):
            self.withheld("build", type(None), approved=nothing, image=nothing)
            self.withheld("build", type(None), approved=nothing)
        for name in ("suite", "source", "emitted_offer", "fixture_key", "variant", "observer", "build_mode", "profile"):
            self.withheld("row", type(None), row={name: None})
        # A size that disagrees with its digest was never frozen together with it.
        self.withheld("row", type(None), row=dict(source=dict(asked()["row"]["source"], bytes=1)))
        for profile in ("a4-pair", "a1-add-pair", "unregistered"):
            self.withheld("row", type(None), row=dict(profile=profile))
        # A profile of E3 for a start of E2: the manifest is another start's then.
        self.withheld("build", type(None), row=dict(profile="a3a-pair"))
        # Row and manifest can agree on a mode that no build has.
        for mode in ("debug", "Production", "production "):
            self.assertEqual(self.withheld("row", type(None), row=dict(build_mode=mode), built=dict(mode=mode)).reason, "no mode of a build")
        self.withheld("row", type(None), manifest=None)
        self.assertIs(type(release(**{**asked(), "row": None})), Withheld)

    def test_a_row_of_another_launch(self):
        self.withheld("verifier", Mismatch, row=dict(observer="linked-exact"))
        self.withheld("verifier", Unavailable, row=dict(profile="a2-tuple-pair"), built=dict(profile="a2-tuple-pair"))

    def test_a_reached_limit_is_no_agreement(self):
        for name in ("items", "text_bytes", "record_bytes", "start_bytes"):
            values = dict(p2_gate.LIMITS.__dict__, **{name: 3})
            with patch.object(p2_gate, "LIMITS", Limits(**values)):
                self.assertTrue(self.withheld("verifier", Unavailable).detail.reason.startswith("CAPPED"))
        with patch.object(p2_gate, "read", side_effect=MemoryError):
            self.withheld("limit", type(None))

    def test_no_match_of_another_purchase(self):
        kept = release(**asked(REST.replace(b'"W":2', b'"W":9'))).purchase
        with patch.object(p2_gate, "verify_before_entry", return_value=p2_gate.Match(kept)):
            self.withheld("verifier", p2_gate.Match)

    def test_no_document_after_the_judge(self):
        with patch.object(p2_gate, "judge", return_value=Refusal("document", "a literal without an entry")):
            self.withheld("judge", Refusal)

    def test_a_limit_met_exactly_and_passed_by_one(self):
        for given in (asked(), asked_e3()):
            sizes = dict(record_bytes=len(given["record"]), start_bytes=len(given["start"]))
            for name, size in sizes.items():
                for limit, kind in ((size, Release), (size - 1, Withheld)):
                    with patch.object(p2_gate, "LIMITS", Limits(**dict(p2_gate.LIMITS.__dict__, **{name: limit}))):
                        answer = release(**given)
                    self.assertIs(type(answer), kind, (name, limit))
                    self.assertTrue(kind is Release or answer.detail.reason.startswith("CAPPED"))

    def test_two_rows_exchanged(self):
        """Each row comes with its own frozen files. The image, the manifest and the bytes to send are those of the other launch."""
        one, two = asked(), asked(REST.replace(b'"W":2', b'"W":9'))
        for mine, other in ((one, two), (two, one)):
            self.assertIs(type(release(**mine)), Release)
            answer = release(**dict(mine, **{name: other[name] for name in ("row", "start", "frame")}))
            self.assertEqual((answer.part, answer.reason), ("build", "the manifest of another start, profile or mode"))
            # The manifest is exchanged too, so nothing but the bytes to send shows it.
            answer = release(**dict(mine, **{name: other[name] for name in ("row", "start", "frame", "manifest")}))
            self.assertEqual((answer.part, type(answer.detail)), ("verifier", Mismatch))
            self.assertEqual(answer.detail.failures, ("wire",))

    def test_open_by_design(self):
        """An export that was copied from the frozen start is the right record whatever was compiled. So the gate releases, and it says
        nothing about the image. The frozen stream has to. export_shapes.py checks that the build's record comes from its own tree."""
        given = asked(image=b"the image of another program", approved=sha(b"the image of another program"))
        self.assertIs(type(release(**given)), Release)
        self.assertIn("open by design", p2_gate.__doc__)

    def test_a_right_launch_of_e3(self):
        given = asked_e3()
        answer = release(**given)
        self.assertIs(type(answer), Release, answer)
        self.assertIs(answer.frame, given["frame"])
        self.assertEqual(answer.answer, Enter())
        self.assertIs(type(release(**asked_e3(rest=E3.REST.replace(b'"offered":["h"]', b'"offered":["x"]'))).answer), Report)

    def held_e3(self, part, detail, **changes):
        answer = release(**asked_e3(**changes))
        self.assertIs(type(answer), Withheld, changes)
        self.assertEqual((answer.part, type(answer.detail)), (part, detail), answer)
        return answer

    def test_what_is_withheld_in_e3(self):
        good = asked_e3()
        # A declaration less in what the build says, and in what is sent. In the wire alone it is no Match either.
        less = RECORD_E3.replace(b"L2:L2:A1:aA1:3L2:A1:bA1:1", b"L1:L2:A1:aA1:3")
        answer = self.held_e3("verifier", Mismatch, record=less, built=dict(export=sha(less), subject=sha(less)))
        self.assertIn("record", answer.detail.failures)
        self.held_e3("verifier", Mismatch, wire=good["wire"].replace(b',["b",1]', b""))
        for old, new in ((b'"builtin_pool":["z","n"]', b'"builtin_pool":["n","z"]'), (b'"W":5', b'"W":6'), (b'["d","s",1]', b'["d","s",2]')):
            answer = self.held_e3("verifier", Mismatch, wire=good["wire"].replace(old, new))
            self.assertEqual(answer.detail.failures, ("wire",))
        self.held_e3("receiver", Refusal, wire=good["wire"].replace(b'["natural",3,"011"]', b'["natural",4,"0110"]'))
        self.held_e3("receiver", OtherRoute, wire=frame())
        self.held_e3("build", type(None), built=dict(export=p2_gate.NO_RECORD))
        # A row of E3 for a start of E2 has a receiver that doesn't take it.
        answer = release(**asked(row=dict(profile="a3b-pair"), built=dict(profile="a3b-pair")))
        self.assertEqual((answer.part, type(answer.detail)), ("receiver", OtherRoute))

    def reported(self, program=E3.PROGRAM.replace(b'"s":["local","d.p"]', b'"s":["case","nn",0,"t"],"t":["local","d.p"]'), **changes):
        """A program that names a choice which nobody declares. Its build has no record, and its row says so."""
        row, built = dict(only_reports=True, **changes.pop("row", {})), dict(export=p2_gate.NO_RECORD, **changes.pop("built", {}))
        return release(**asked_e3(program=program, row=row, built=built, **dict(dict(record=RECORD_E3), **changes)))

    def test_a_program_that_its_image_only_reports(self):
        answer = self.reported()
        self.assertIs(type(answer), OnlyReports, answer)
        self.assertIs(type(answer.answer), Report)
        self.assertIn(b"undeclared-choice", answer.answer.line)
        self.assertEqual(answer.frame, asked_e3()["frame"])
        two = self.reported(rest=E3.REST.replace(b'"offered":["h"]', b'"offered":["x"]'))
        self.assertEqual((type(two), two.answer), (OnlyReports, Several(2)))

    def test_a_false_word_that_a_program_only_reports(self):
        """The row and the manifest both say it, and the program runs, or only its input has a ground. The judge is asked, not they."""
        good = asked_e3()
        for part, reason, changes in (
                ("judge", "does not only report", dict(program=E3.PROGRAM)),
                ("judge", "does not only report", dict(program=E3.PROGRAM, rest=E3.REST.replace(b'"offered":["h"]', b'"offered":["x"]'))),
                ("build", "a record of a program", dict(built=dict(export=sha(RECORD_E3)))),
                ("build", "another subject", dict(built=dict(subject="0" * 64))),
                ("build", "planted", dict(built=dict(plant="A1"))),
                ("build", "not the approved one", dict(image=b"another")),
                ("verifier", "other bytes", dict(wire=good["wire"].replace(b'"W":5', b'"W":6'))),
                ("row", "other bytes", dict(start=good["start"])),
                ("verifier", "another observer", dict(row=dict(observer="linked-exact")))):
            built = dict(dict(export=p2_gate.NO_RECORD), **changes.pop("built", {}))
            program = changes.pop("program", E3.PROGRAM.replace(b'"s":["local","d.p"]', b'"s":["case","nn",0,"t"],"t":["local","d.p"]'))
            answer = release(**asked_e3(program=program, row=dict(dict(only_reports=True), **changes.pop("row", {})), built=built, **changes))
            self.assertEqual((type(answer), answer.part), (Withheld, part), answer)
            self.assertIn(reason, answer.reason)
        # Its frozen offer is that of another start.
        start = asked_e3(program=E3.PROGRAM.replace(b'"s":["local","d.p"]', b'"s":["case","nn",0,"t"],"t":["local","d.p"]'), row=dict(only_reports=True), built=dict(export=p2_gate.NO_RECORD))
        wire = start["wire"].replace(b'"W":5', b'"W":6')
        row = dict(start["row"], emitted_offer=dict(bytes=len(wire), sha256=sha(wire), path="o"))
        self.assertEqual(release(**dict(start, wire=wire, frame=wire, row=row)).reason, "the offer of another start")
        # Row and manifest both say that it runs, and there is a true record of it. The judge knows better.
        record = (b'L10:A4:P2-2A105:L3:A1:PA1:0L1:L4:A1:dL1:A1:pL2:A4:rootA1:0L2:L2:A1:sL4:A4:caseA2:nnA1:0A1:1L2:A1:tL3'
                  b':A5:localA5:paramA1:0L2:L2:A1:aA1:3L2:A1:bA1:1L0:L0:A8:a3b-pairA1:CL3:L2:A9:canonicalA2:K0L2:A4:hashA'
                  b'2:H0L2:A7:profileA8:a3b-pairL2:A1:AA1:ML2:L2:A1:hA1:cL2:A1:gA1:n')
        gated = asked_e3(program=E3.PROGRAM.replace(b'"s":["local","d.p"]', b'"s":["case","nn",0,"t"],"t":["local","d.p"]'), record=record)
        answer = release(**gated)
        self.assertEqual((type(answer), answer.part, answer.reason), (Withheld, "judge", "a program that its image only reports"), answer)
        # A row that doesn't say it: there is no record, so nothing goes.
        self.assertEqual(release(**dict(start, row=dict(start["row"], only_reports=False))).reason, "the manifest has no export")

    def test_what_no_image_can_do_is_withheld_by_its_name(self):
        answer = self.held_e3("image", e3.Unsupported, head=E3.HEAD.replace(E3.PLAIN, E3.STOP))
        self.assertEqual(answer.reason, "not supported yet: scheduled stop")
        # It is no fault of the document, and no verdict on it.
        self.assertFalse(hasattr(answer, "frame"))
        with patch.object(e3, "judge", return_value=e3.Unsupported("rules")):
            self.assertEqual(self.held_e3("image", e3.Unsupported).reason, "not supported yet: rules")

    def test_neither_answer_has_a_truth_value(self):
        for answer in (release(**asked()), release(**asked(image=b"no"))):
            with self.assertRaises(TypeError):
                bool(answer)


if __name__ == "__main__":
    unittest.main()
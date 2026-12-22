"""The gate on one start written by hand. Its record is written by hand from SUBJECT-RECORD.md."""

from hashlib import sha256
import unittest
from unittest.mock import patch

import p2_gate
from p2_gate import Release, Withheld, release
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
        for profile in ("a3a-pair", "a1-add-pair", "unregistered"):
            self.withheld("row", type(None), row=dict(profile=profile))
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

    def test_neither_answer_has_a_truth_value(self):
        for answer in (release(**asked()), release(**asked(image=b"no"))):
            with self.assertRaises(TypeError):
                bool(answer)


if __name__ == "__main__":
    unittest.main()
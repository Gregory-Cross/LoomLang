"""The gate on edition E4, profile a4-pair: a document of E3 whose program may have seven more operations.

The record below is written by hand from SUBJECT-RECORD-E3.md, with the version P2-3 that a2_subject.py proposes. The documents
are those of p2_receive_e3_test.py under the other profile."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import p2_gate
from p2_gate import OnlyReports, Release, Withheld, release
import p2_gate_test as G
import p2_oracles
import p2_receive
import p2_receive_e3 as e3
import p2_receive_e3_test as E3
from p2_receive import Enter, OtherRoute, Report, Several
from p2_resolve import Budget, Invalid, resolve
import p2_runs as R
import p2_runs_test as T
from p2_verify import Match, Mismatch
import p2_verify_test as V


SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
HEAD = E3.HEAD.replace(b"a3b-pair", b"a4-pair")
PROGRAM = (b'"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"s","sites":{"s":["prim","divmod",["x","y"]],'
           b'"x":["local","d.p"],"y":["literal","n"]}}}},')
TREE = b"L3:A1:PA1:0L1:L4:A1:dL1:A1:pL2:A4:rootA1:0L3:L2:A1:sL3:A6:divmodA1:1A1:2L2:A1:xL3:A5:localA5:paramA1:0L2:A1:yL2:A7:literalA1:n"
RECORD = (b"L10:A4:P2-3A%d:" % len(TREE) + TREE + b"L2:L2:A1:aA1:3L2:A1:bA1:1L1:L3:A1:0A1:2A1:nL1:L2:A1:nL2:A7:naturalA1:1"
          b"A7:a4-pairA1:CL3:L2:A9:canonicalA2:K0L2:A4:hashA2:H0L2:A7:profileA7:a4-pairL2:A1:AA1:ML2:L2:A1:hA1:cL2:A1:gA1:n")
UNDECLARED = E3.PROGRAM.replace(b'"s":["local","d.p"]', b'"s":["case","nn",0,"t"],"t":["local","d.p"]')


def asked(head=HEAD, program=PROGRAM, rest=E3.REST, record=RECORD, row=None, built=None, **changes):
    return G.asked_e3(head, program, rest, record, row=dict(dict(suite="E4-A4", profile="a4-pair"), **row or {}), built=dict(dict(profile="a4-pair"), **built or {}), **changes)


def prim(op, *below, a=b"b", b=b"c"):
    return E3.body(b'["prim","%s",["%s","%s"]]' % (op.encode(), a, b), *below)


def judged(program, head=HEAD, profile="a4-pair"):
    offer = e3.read(head + E3.REST + E3.TAIL)
    found = resolve(head + program + E3.REST + b"}\n", profile, Budget(10_000, 100_000))
    return e3.judge(offer, found.entry, found.definitions)


class E4Tests(unittest.TestCase):
    def held(self, part, detail, **changes):
        answer = release(**asked(**changes))
        self.assertIs(type(answer), Withheld, changes)
        self.assertEqual((answer.part, type(answer.detail)), (part, detail), answer)
        return answer

    def test_a_right_launch(self):
        given = asked()
        answer = release(**given)
        self.assertIs(type(answer), Release, answer)
        self.assertIs(answer.frame, given["frame"])
        self.assertEqual(answer.answer, Enter())
        # A ground of the input alone. The program is compiled, so it has a record and a Match, and the image gives the report.
        for old, new, kind in ((b'"offered":["h"]', b'"offered":["x"]', Report), (b'"grant":{"W":5,"C":0},"declarations":[["a",3]', b'"grant":{},"declarations":[["a",3]', Report)):
            self.assertEqual(E3.REST.count(old), 1)
            self.assertIs(type(release(**asked(rest=E3.REST.replace(old, new))).answer), kind)
        two = E3.REST.replace(b'"offered":["h"]', b'"offered":["x"]').replace(b'"W":5,', b"")
        self.assertEqual(release(**asked(rest=two)).answer, Several(2))

    def test_a_wrong_record_is_no_match(self):
        """What a build would say that lowered another program, or that took the edition for the one before."""
        for what, old, new in (("another operation", b"A6:divmodA1:1A1:2", b"A6:divmulA1:1A1:2"), ("the operands exchanged", b"A6:divmodA1:1A1:2", b"A6:divmodA1:2A1:1"),
                               ("one operand twice", b"A6:divmodA1:1A1:2", b"A6:divmodA1:1A1:1"), ("the version of E3", b"A4:P2-3", b"A4:P2-2"),
                               ("the profile of E3", b"A7:a4-pairA1:C", b"A8:a3b-pairA1:C"), ("a declaration less", b"L2:L2:A1:aA1:3L2:A1:bA1:1", b"L1:L2:A1:aA1:3")):
            with self.subTest(what):
                self.assertEqual(RECORD.count(old), 1)
                wrong = RECORD.replace(old, new)
                answer = self.held("verifier", Mismatch, record=wrong, built=dict(export=G.sha(wrong), subject=G.sha(wrong)))
                self.assertIn("record", answer.detail.failures)
        self.held("verifier", Mismatch, wire=asked()["wire"].replace(b'"W":5', b'"W":6'))
        self.held("receiver", OtherRoute, wire=G.frame())
        self.held("build", type(None), built=dict(plant="A1"))

    def test_another_profile_in_the_row_or_the_start(self):
        # The row says E3 and the start E4, and the other way round. No record of either is then the right one.
        self.assertIs(type(release(**asked(row=dict(profile="a3b-pair"), built=dict(profile="a3b-pair")))), Withheld)
        self.assertIs(type(release(**G.asked_e3(row=dict(profile="a4-pair", suite="E4-A4"), built=dict(profile="a4-pair")))), Withheld)
        # The seven words are none under E3, whatever the record says.
        with self.assertRaises(Invalid):
            resolve(E3.HEAD + PROGRAM + E3.REST + b"}\n", "a3b-pair", Budget(10_000, 100_000))

    def test_the_first_gated_launch_allows_match_only(self):
        """PROPOSED until the owner opens it: a program of E4 with a ground of its own is withheld, although E3 may report it."""
        given = dict(program=UNDECLARED, row=dict(only_reports=True), built=dict(export=p2_gate.NO_RECORD))
        self.assertIn("allows Match only", self.held("row", type(None), **given).reason)
        # Each of the two signs is enough.
        self.assertIn("allows Match only", self.held("row", type(None), program=UNDECLARED, built=dict(export=p2_gate.NO_RECORD)).reason)
        self.assertIn("allows Match only", self.held("row", type(None), row=dict(only_reports=True)).reason)
        self.assertIs(type(release(**G.asked_e3(program=UNDECLARED, row=dict(only_reports=True), built=dict(export=p2_gate.NO_RECORD)))), OnlyReports)

    def test_each_operation_is_read_and_judged(self):
        for op in SEVEN:
            with self.subTest(op):
                self.assertEqual(judged(prim(op, E3.P, E3.P)), Enter())
                found = resolve(HEAD + prim(op, E3.P, b'["literal","n"]') + E3.REST + b"}\n", "a4-pair", Budget(10_000, 100_000))
                self.assertEqual((found.version, found.definitions[0][3][0]), ("P2-3", ("a", (op, 1, 2))))
                with self.assertRaises(Invalid):
                    judged(prim(op, E3.P, E3.P), E3.HEAD, "a3b-pair")
                self.assertEqual(judged(prim(op, E3.P, b=b"b")), e3.Unsupported(e3.SHARED))
                # B14: an analysis may be no operand, on either side and at the end of a let.
                for sides in ((b"b", b"c"), (b"c", b"b")):
                    screened = prim(op, E3.P, b'["let","d","e"]', E3.P, b'["case_of","f","a",[[0,"g"]],"h"]', E3.P, b'["local","d.e.b0"]', E3.P, a=sides[0], b=sides[1])
                    self.assertEqual(judged(screened).reason, "an analysis as an operand of a primitive: d.e")
        for word in (b'"mod"', b'"natural_mul"', b"7", b'["mul"]', b"null"):
            with self.assertRaises(Invalid):
                judged(E3.body(b'["prim",%s,["b","c"]]' % word, E3.P, E3.P))

    def test_what_no_image_can_do_is_withheld(self):
        answer = self.held("image", e3.Unsupported, head=HEAD.replace(E3.PLAIN, E3.STOP))
        self.assertEqual(answer.reason, "not supported yet: scheduled stop")

    def test_the_names_of_e3_mean_the_same(self):
        """Every hand-made tree of E3, read as E4: the same tree and a record that differs in the version and the profile only."""
        seen = 0
        for kind, versions, declarations, _, entry, definitions, tree, _, _ in p2_oracles.TREES:
            if "P2-2" in versions:
                old = V.small_start("P2-2", declarations, entry, definitions)
                start = json.loads(json.dumps(old).replace('"a3b-pair"', '"a4-pair"'))
                record = V.small_record("P2-2", declarations, tree).replace(b"A4:P2-2", b"A4:P2-3").replace(b"A8:a3b-pair", b"A7:a4-pair")
                with self.subTest(kind):
                    self.assertIs(type(V.call(V.project(V.offer_of(start, V.digest(record))), V.bought(start, record))), Match)
                    self.assertEqual(resolve(V.wire(start), "a4-pair", Budget(9999, 9999)).definitions, resolve(V.wire(old), "a3b-pair", Budget(9999, 9999)).definitions)
                seen += 1
        self.assertEqual(seen, 21)

    def test_the_reader_of_e2_knows_the_name(self):
        self.assertEqual(p2_receive.read(G.frame().replace(b"a2-pair", b"a4-pair")), OtherRoute("a4-pair"))


class TableTests(unittest.TestCase):
    """The table of stored starts of E4 isn't there yet. Then every run is withheld by that name, and none is an exception."""

    ROW = dict(T.ROWS_E3[0], suite="E4-A4", profile="a4-pair")
    REFUSED = dict(next(row for row in T.ROWS if row["control"] == "bad-self-cycle" and row["build_mode"] == "production"), suite="E4-A4", profile="a4-pair", made_from="E2-A2A")

    def order(self, row, **more):
        plan = dict(a1=dict(mode="production", plant=more.pop("plant", None), profile=row["profile"]), g2={})
        return R.order(plan, row, {}, more.pop("control", None), lambda key: T.stderr(row))

    def ask(self, row, entry):
        given = dict(wire=b"", start=b"", frame=b"", record=b"", manifest={}, approved="", image=b"")
        return R.ask(entry, "own", row=row, **given)

    def tree(self, raw):
        """p2_runs as it stands in a tree with this table, or without one."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        here = Path(folder.name) / "m2/integration"
        here.mkdir(parents=True)
        if raw is not None:
            at = Path(folder.name) / "m2/frozen/A1/addenda/E4-A4"
            at.mkdir(parents=True)
            (at / "CONTROLS.json").write_bytes(raw)
        return patch.object(R, "__file__", str(here / "p2_runs.py"))

    def test_the_kind(self):
        self.assertEqual(R.family(self.ROW, "production"), "E4")
        for other in (dict(profile="a3b-pair"), dict(suite="E3-A3B"), dict(suite="E4-A4B"), dict(suite=None), dict(build_mode="development")):
            with self.assertRaisesRegex(ValueError, "no known kind"):
                R.family(dict(self.ROW, **other), "production")
        self.assertFalse(R.silent(dict(self.ROW, only_reports=True)))

    def test_without_a_table_every_run_is_withheld(self):
        with self.tree(None):
            # A refusal, a plant and control 29a go around the gate in every edition. Without a table they don't.
            for row, more in ((self.ROW, {}), (self.REFUSED, {}), (self.ROW, dict(plant="IX3")), (self.ROW, dict(control="29a")), (dict(self.ROW, emitted_offer={}), {})):
                entry = self.order(row, **more)
                self.assertEqual((entry["kind"], entry["decision"]), ("E4", "asked"))
                self.assertIn("no table of stored starts E4-A4", entry["table"])
        # The order was given in a tree with a table, and the gate is asked in one without.
        with self.tree(None), patch.object(R, "read_gate", return_value=RAW):
            entry = dict(gate=R.NAME, kind="E4", row=R.identity(self.ROW), decision="asked")
            self.assertIsNone(self.ask(self.ROW, entry))
        self.assertEqual((entry["decision"], entry["part"], entry["status"], entry["loaded"]), ("withheld", "row", "INCOMPLETE", True))
        self.assertEqual(entry["reason"], "there is no table of stored starts E4-A4 in this tree")
        run = T.receipt(self.ROW, "withheld", gate=dict(part=entry["part"], reason=entry["reason"]))
        got = R.table([self.ROW], {0: (run, False)}, T.FILES, T.stderr)["E4"]
        self.assertEqual((got["rows"], got["withheld"], got["withheld because"]), (1, 1, {"row": 1}))
        with self.assertRaisesRegex(ValueError, "withheld run that passed"):
            R.table([self.ROW], {0: (run, True)}, T.FILES, T.stderr)

    def test_a_table_that_is_broken_or_has_not_this_row(self):
        text = lambda value: json.dumps(value).encode()
        short = {k: v for k, v in self.ROW.items() if k != "stream"}
        for raw, why in ((b"", "can't be read"), (b"{}", "can't be read"), (b"[]", "can't be read"), (text(dict(rows=[])), "not in the table"), (text(dict(rows={})), "not in the table"),
                         (text(dict(rows=[7])), "not in the table"), (text(dict(rows=[self.REFUSED])), "not in the table"), (text(dict(rows=[self.ROW, self.ROW])), "not in the table"),
                         (text(dict(rows=[short])), "not in the table"), (text(dict(rows=[dict(self.ROW, source=dict(self.ROW["source"], sha256="0" * 64))])), "not in the table"),
                         (text(dict(rows=[dict(self.ROW, stream=dict(self.ROW["stream"], sha256="0" * 64))])), "not in the table"),
                         (text(dict(rows=[dict(self.ROW, only_reports=True)])), "not in the table")):
            with self.tree(raw), self.subTest(raw[:60]):
                self.assertIn(why, R.untabled(self.ROW))

    def test_with_its_table_a_row_goes_as_one_of_e3(self):
        with self.tree(json.dumps(dict(rows=[self.ROW, self.REFUSED])).encode()):
            # A launch adds members to its row. That changes nothing.
            entry = self.order(dict(self.ROW, account={}, cleanup="PASS"))
            self.assertEqual((entry["decision"], "table" in entry), ("asked", False))
            self.assertEqual(self.order(self.REFUSED)["reason"], R.REFUSAL)
            with patch.object(R, "read_gate", return_value=RAW):
                self.assertIsNone(self.ask(self.ROW, entry))
            self.assertEqual((entry["part"], entry["reason"]), ("row", "other bytes than the row's source"))  # the gate itself has looked
        run = T.receipt(self.ROW, "released")
        got = R.table([self.ROW], {0: (run, True)}, T.FILES, T.stderr)["E4"]
        self.assertEqual((got["gated and passed"], "only reports and passed" in got), (1, False))

    def test_the_other_editions_need_no_table_here(self):
        with self.tree(None):
            for row in (T.ROWS[0], T.ROWS_E3[0]):
                self.assertIsNone(R.untabled(row))


RAW = R.read_gate()

if __name__ == "__main__":
    unittest.main()

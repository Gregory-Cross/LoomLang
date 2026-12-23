"""Kinds of runs, the closed list of exceptions, and the table, on the frozen rows and on receipts written by hand."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import p2_receive
import p2_runs as R


M2 = Path(__file__).resolve().parents[1]
A1 = M2 / "frozen/A1"
ADDENDA = {"E2-A2A": A1 / "addenda/E2-A2A", "E2-A2B": A1 / "addenda/E2-A2B"}
E3 = {name: A1 / "addenda" / name for name in ("E3-A3A", "E3-A3B")}
ROWS = [row for folder in ADDENDA.values() for row in json.loads((folder / "CONTROLS.json").read_bytes())["rows"]]
FILES = {"p2_gate.py": "1" * 64}
# The tables of E3 can be absent. Then the tests that count their rows are NOT RUN, by name; the others have rows made from rows of E2.
TABLES_E3 = any(folder.exists() for folder in E3.values())  # one alone is an error, not a tree without tables
FROZEN_E3 = [row for folder in E3.values() for row in json.loads((folder / "CONTROLS.json").read_bytes())["rows"]] if TABLES_E3 else []
needs_tables = unittest.skipUnless(TABLES_E3, "NOT RUN: there is no frozen table of E3 in this tree")
ROWS_E3 = [dict(row, suite=suite, profile=R.E3_SUITES[suite], made_from=row["suite"]) for suite, row in zip(["E3-A3A", "E3-A3B"] * 3, [row for row in ROWS if row["build_mode"] == "production"])]
SILENT = dict(ROWS_E3[1], only_reports=True)


def stderr(row):
    return ({**ADDENDA, **E3}[row.get("made_from", row["suite"])] / row["reference_stderr"]["path"]).read_bytes()


def why(row):
    return R.exception(row, stderr(row))


def pick(control, suite="E2-A2A"):
    return next(row for row in ROWS if row["control"] == control and row["suite"] == suite)


def receipt(row, decision=None, **change):
    offer = {k: row["emitted_offer"].get(k) for k in ("bytes", "sha256")}
    made = dict(status="ATTESTED", input_released=True, image=dict(sha256="a" * 64), control=None, process=1, actual_child_stdin=dict(offer, EOF=True))
    if decision:
        made["gate"] = dict(gate=R.NAME, row=R.identity(row), decision=decision, files=FILES, image="a" * 64, frame=offer)
    if decision == "withheld":
        made.update(status="INCOMPLETE", input_released=False)
        del made["process"], made["actual_child_stdin"]
    made.get("gate", {}).update(change.pop("gate", {}))
    return dict(made, **change)


class P2RunsTests(unittest.TestCase):
    def test_every_frozen_row_has_a_kind(self):
        self.assertEqual(R.E2_PROFILES, tuple(sorted(p2_receive.LACKS)))
        self.assertEqual({R.family(row, row["build_mode"]) for row in ROWS}, {"E2"})
        seen = 0
        for file in A1.rglob("CONTROLS.json"):
            if file.parent.name not in {**ADDENDA, **E3}:
                for row in json.loads(file.read_bytes())["rows"]:
                    self.assertEqual(R.family(row, row.get("build_mode") or "production"), "A-1")
                    seen += 1
        self.assertGreater(seen, 700)
        self.assertEqual({(R.family(row, row["build_mode"]), row["profile"]) for row in ROWS_E3}, {("E3", "a3a-pair"), ("E3", "a3b-pair")})

    @needs_tables
    def test_every_frozen_row_of_e3_has_a_kind(self):
        self.assertEqual({(R.family(row, row["build_mode"]), row["profile"]) for row in FROZEN_E3}, {("E3", "a3a-pair"), ("E3", "a3b-pair")})

    def test_no_known_kind_stops(self):
        row = ROWS[0]
        for other in (dict(profile="a3a-pair"), dict(profile=None), dict(profile="b2-pair"), dict(profile="b4-pair", control="TI07"),
                      dict(suite="E3-A3A"), dict(suite="E3-A3A", profile="a3b-pair"), dict(suite="E3-A3B", profile="a3a-pair"), dict(suite="E4-A4A"),
                      dict(suite="E3-A3B", profile="a3b-pair", build_mode="development"), dict(suite=None), dict(suite=None, profile="a3a-pair"), dict(build_mode="development")):
            with self.assertRaisesRegex(ValueError, "no known kind"):
                R.family(dict(row, **other), "production")
        with self.assertRaisesRegex(ValueError, "no known kind"):
            R.family(row, "debug")
        with self.assertRaisesRegex(ValueError, "no known kind"):
            R.exception(row, stderr(row), control="30")

    def test_the_closed_list_on_all_rows(self):
        got = Counter((row["suite"], why(row)) for row in ROWS)
        # Counted by hand from CHECKS/rowfields.txt: a row with several faults is gated.
        self.assertEqual(got, {("E2-A2A", None): 364, ("E2-A2A", R.NO_OFFER): 14, ("E2-A2A", R.UNKNOWN): 2, ("E2-A2A", "TI07"): 4,
                               ("E2-A2A", "gate-b4"): 4, ("E2-A2A", "gate-b8"): 4, ("E2-A2A", R.REFUSAL): 86,
                               ("E2-A2B", None): 768, ("E2-A2B", R.NO_OFFER): 36, ("E2-A2B", R.REFUSAL): 152})
        self.assertEqual(R.exception(ROWS[0], None, plant="IX3"), R.PLANT)
        self.assertEqual(R.exception(ROWS[0], None, control="29a"), R.C29A)
        with self.assertRaisesRegex(ValueError, "reference_stderr"):
            R.exception(pick("bad-self-cycle"), b" pre-entry faults")

    @needs_tables
    def test_the_closed_list_on_the_rows_of_e3(self):
        self.assertEqual({why(row) for row in FROZEN_E3}, {None, R.NO_OFFER, R.REFUSAL})
        self.assertTrue(any(R.silent(row) for row in FROZEN_E3))
        # Every row that enters is gated, and nothing else than a refusal goes around the gate.
        for row in FROZEN_E3:
            if why(row) is not None:
                last = (E3[row["suite"]] / row["stream"]["path"]).read_bytes()
                self.assertFalse(last, row["receipt"])

    def test_a_program_that_its_image_only_reports_is_counted_apart(self):
        """The gate is asked, whatever the row and the manifest say. Its own word is another one than for a Match."""
        good, none = ROWS_E3[1], "none: the program has a ground, so its image only reports"
        self.assertEqual({self.order(row, dict(export=export))["decision"] for row in (SILENT, good) for export in (none, "a" * 64)}, {"asked"})
        got = self.table([SILENT, SILENT, good, SILENT], {0: (receipt(SILENT, "only reports"), True), 1: (receipt(SILENT, "only reports"), False), 2: (receipt(good, "released"), True)})["E3"]
        self.assertEqual({k: n for k, n in got.items() if n}, {"rows": 4, "gated and passed": 1, "only reports and passed": 1, "only reports and failed": 1, "not run": 1})
        self.assertNotIn("only reports and passed", self.table(ROWS, {})["E2"])
        for text, row, made in (("another kind", good, receipt(good, "only reports")), ("another kind", SILENT, receipt(SILENT, "released")),
                                ("closed list", SILENT, receipt(SILENT, "excepted", gate=dict(reason="a program that its image only reports"))),
                                ("another kind", dict(ROWS[0], only_reports=True), receipt(ROWS[0], "only reports")),
                                ("other bytes", SILENT, receipt(SILENT, "only reports", gate=dict(frame=dict(bytes=1, sha256="0" * 64)))),
                                ("took other bytes", SILENT, receipt(SILENT, "only reports", input_released=False))):
            with self.assertRaisesRegex(ValueError, text):
                self.table([row], {0: (made, True)})

    def test_the_name_in_the_plan(self):
        self.assertIs(R.ordered(dict(a1={}, g2={})), False)
        self.assertIs(R.ordered(dict(a1=dict(gate=R.NAME), g2=dict(gate=R.NAME))), True)
        for a1, g2 in (("p2-gate-2", "p2-gate-2"), (R.NAME, None), (None, R.NAME), (True, True)):
            with self.assertRaises(ValueError):
                R.ordered(dict(a1=dict(gate=a1), g2=dict(gate=g2)))
        with self.assertRaises(ValueError):
            R.ordered(dict(g2=dict(gate="other")))

    def order(self, row, manifest=None, name=None, control=None, plant=None, required=False, profile=None):
        plan = dict(a1=dict(mode="production", plant=plant, profile=profile or (row or {}).get("profile")), g2={})
        if name:
            plan["a1"]["gate"] = plan["g2"]["gate"] = name
        with patch.object(R, "EXPORT_REQUIRED", required):
            return R.order(plan, row, manifest or {}, control, lambda key: stderr(row))

    def test_when_the_gate_is_asked(self):
        row, a1 = ROWS[0], dict(profile="b3-pair", suite=None)
        self.assertIsNone(self.order(row))
        self.assertEqual(self.order(row, dict(export="x"))["decision"], "asked")
        self.assertEqual(self.order(row, name=R.NAME)["decision"], "asked")
        self.assertEqual(self.order(pick("gate-b4"), dict(export="x"))["reason"], "gate-b4")
        self.assertEqual(self.order(row, dict(export="x"), control="A1", plant="A1")["reason"], R.PLANT)
        self.assertEqual(self.order(row, dict(export="x"), control="29a")["reason"], R.C29A)
        self.assertIsNone(self.order(a1, dict(export="x")))
        self.assertIsNone(self.order(None))
        for other in (a1, None):
            with self.assertRaisesRegex(ValueError, "names the gate for a run"):
                self.order(other, name=R.NAME)
        self.assertEqual(self.order(row, required=True)["decision"], "asked")
        self.assertIsNone(self.order(a1, required=True))
        # A row that says A-1 for a start of E2.
        with self.assertRaisesRegex(ValueError, "another profile"):
            self.order(a1, required=True, profile="a2-pair")

    def test_the_switch_follows_the_build(self):
        """The commit that brings the export must set EXPORT_REQUIRED, or this fails."""
        kept = sys.path[:]
        sys.path[:0] = [str(M2 / "machine"), str(M2.parent / "m1/machine"), str(M2.parent / "m1/integration")]
        try:
            import a1_bundle
            row = pick("Call2")
            source = (ADDENDA["E2-A2A"] / row["source"]["path"]).read_bytes()
            frames = dict.fromkeys(a1_bundle.generated(source), 160)
            self.assertIs(R.EXPORT_REQUIRED, "export" in a1_bundle.finish(source, "production", None, frames, 0)[1])
        finally:
            sys.path[:] = kept

    def table(self, rows, runs, **more):
        return R.table(rows, runs, FILES, stderr, **more)

    def test_the_parts_add_up(self):
        good, refused = ROWS[0], pick("bad-self-cycle")
        a1 = dict(suite=None, profile="b3-pair")
        rows = [good] * 6 + [refused, pick("gate-b4"), pick("bad-dangling-literal"), a1, a1, a1]
        runs = {0: (receipt(good, "released"), True), 1: (receipt(good, "released"), False), 2: (receipt(good, "withheld"), False),
                3: (receipt(good), True), 4: (receipt(good), False), 6: (receipt(refused, "excepted", gate=dict(reason=R.REFUSAL)), True),
                7: (receipt(rows[7], "excepted", gate=dict(reason="gate-b4")), False), 8: (None, True), 9: ({}, True), 10: ({}, False)}
        self.assertEqual(self.table(rows, runs, older={3, 4}, aside={5: ["interrupted"]}), {
            "set aside": {5: ["interrupted"]},
            "E2": {"rows": 9, "gated and passed": 1, "gated and failed": 1, "withheld": 1, "excepted": 3, "not run": 3, "withheld because": {"None": 1},
                   "exceptions": {R.REFUSAL: dict(passed=1, failed=0), "gate-b4": dict(passed=0, failed=1), R.NO_OFFER: dict(passed=1, failed=0)}},
            "E2, before the gate": dict(rows=2, passed=1, failed=1),
            "A-1": {"rows": 3, "passed": 1, "failed": 1, "not run": 1}})
        # The image could not be locked: the gate was never asked, and the row has failed.
        early = receipt(good, "asked", status="INCOMPLETE", input_released=False)
        del early["process"], early["actual_child_stdin"]
        self.assertEqual(self.table([good], {0: (early, False)})["E2"]["withheld"], 1)
        # The manifest was another build's: the kind was never known, so there is no entry.
        early = dict(status="MISMATCH", input_released=False)
        self.assertEqual(self.table([good], {0: (early, False)})["E2"]["withheld"], 1)
        self.assertEqual(self.table([good], {0: (early, False)}, older={0})["E2"]["not run"], 1)
        self.assertEqual(self.table([refused], {0: (early, False)})["E2"]["exceptions"], {R.REFUSAL: dict(passed=0, failed=1)})
        for run in ((early, True), (dict(early, process=1), False), (dict(early, input_released=True), False), ({}, False)):
            with self.assertRaisesRegex(ValueError, "without an entry"):
                self.table([good], {0: run})
        nothing = self.table(ROWS, {})
        self.assertEqual((nothing["E2"]["rows"], nothing["E2"]["not run"]), (1434, 1434))

    def test_a_gate_that_can_not_be_loaded(self):
        """One failed run of its row. The other runs keep their count."""
        good = ROWS_E3[0]
        def run(damage):
            raw = R.read_gate()
            damage(raw)
            entry = dict(gate=R.NAME, kind="E3", row=R.identity(good), decision="asked")
            with patch.object(R, "read_gate", return_value=raw):
                self.assertIsNone(R.ask(entry, "own", wire=b"", row=good, start=b"", frame=b"", record=b"", manifest={}, approved="", image=b""))
            self.assertEqual((entry["decision"], entry["part"], entry["status"], entry["loaded"]), ("withheld", "gate", "INCOMPLETE", False))
            # The digests are those of the bytes that were read, also of the broken file.
            self.assertEqual(entry["files"]["p2_gate.py"], None if raw["p2_gate"] is None else sha256(raw["p2_gate"]).hexdigest())
            self.assertEqual(len(entry["files"]), 1 + len(R.MODULES))
            return receipt(good, "withheld", gate=entry)
        for name in R.MODULES:
            for damage in (lambda raw: raw.update({name: b"def ("}), lambda raw: raw.update({name: None}), lambda raw: raw.update({name: b"1 / 0"})):
                broken = run(damage)
                got = self.table([good, good], {0: (broken, False), 1: (receipt(good, "released"), True)})["E3"]
                self.assertEqual((got["withheld"], got["gated and passed"], got["withheld because"]), (1, 1, {"the gate could not be loaded": 1}))
                with self.assertRaisesRegex(ValueError, "withheld run that passed"):
                    self.table([good], {0: (broken, True)})
        # The caller's own modules stay, and another gate that did load is still none of ours.
        self.assertIs(sys.modules["p2_receive"], p2_receive)
        with self.assertRaisesRegex(ValueError, "another gate"):
            self.table([good], {0: (receipt(good, "withheld", gate=dict(loaded=True, files={})), False)})

    def test_what_an_image_can_not_do_yet_is_a_failed_run(self):
        good = ROWS_E3[0]
        run = receipt(good, "withheld", gate=dict(part="image", reason="not supported yet: rules"))
        got = self.table([good], {0: (run, False)})["E3"]
        self.assertEqual((got["withheld"], got["withheld because"]), (1, {"image: not supported yet: rules": 1}))

    def test_a_run_of_a1_without_a_receipt(self):
        with self.assertRaisesRegex(ValueError, "no receipt for a run of A-1: row 0"):
            self.table([dict(suite=None, profile="b3-pair")], {0: (None, False)})

    def test_two_receipts_exchanged(self):
        one, two = [row for row in ROWS_E3 if why(row) is None][:2]
        runs = {0: (receipt(one, "released"), True), 1: (receipt(two, "released"), True)}
        self.assertEqual(self.table([one, two], runs)["E3"]["gated and passed"], 2)
        with self.assertRaisesRegex(ValueError, "another gate or row"):
            self.table([one, two], {0: runs[1], 1: runs[0]})

    def test_every_attempt_is_accounted_for(self):
        rows = [row for row in ROWS_E3 if why(row) is None][:3]
        def attempt(row, k):
            return json.dumps(dict(row={name: row[name] for name in R.IDENTITY}, challenge=str(k))).encode()
        def ended(raw, released=True):
            made = dict(attempt=dict(sha256=sha256(raw).hexdigest()), input_released=released, capture=dict(challenge=json.loads(raw)["challenge"]))
            return dict(made, process=1) if released else made
        a, b, c, d, e = (attempt(rows[i], k) for k, i in enumerate((0, 0, 0, 1, 2)))
        name = lambda raw: sha256(raw).hexdigest()
        got = R.account(rows, [a, b, c, d, e], [ended(a), ended(b, False), ended(c), ended(d), dict(input_released=False)], [name(c), name(d)])
        self.assertEqual(got, dict(selected=2, repeated=1, refused=1, pending=1, attempts=5, before_its_row_was_known=1, no_run_selected=[2],
                                   aside={0: ["repeated " + name(a), "refused " + name(b)], 2: ["pending " + name(e)]}))
        # The texts are what the table wants beside its runs.
        shown = self.table(rows, {0: (receipt(rows[0], "released"), True), 1: (receipt(rows[1], "released"), True)}, aside=got["aside"])
        self.assertEqual(set(shown["set aside"]), {0, 2})
        for text, given in (("selected attempt without a receipt", (rows, [a], [], [name(a)])), ("selected twice", (rows, [a], [ended(a)], [name(a)] * 2)),
                            ("two selected attempts at one row", (rows, [a, b], [ended(a), ended(b)], [name(a), name(b)])),
                            ("two receipts of one attempt", (rows, [a], [ended(a), ended(a)], [])), ("that is not there", (rows, [], [ended(a)], [])),
                            ("one attempt is there twice", (rows, [a, a], [], [])), ("run without an attempt", (rows, [], [dict(input_released=True)], [])),
                            ("run without an attempt", (rows, [], [dict(input_released=False, process=1)], [])),
                            ("receipt of another attempt", (rows, [a], [dict(ended(a), capture=dict(challenge="x"))], [])),
                            ("at no row, or at more than one", (rows[1:], [a], [], [])), ("at no row, or at more than one", ([rows[0]] * 2, [a], [], []))):
            with self.assertRaisesRegex(ValueError, text):
                R.account(*given)

    def test_what_is_not_counted(self):
        good, refused, several = ROWS[0], pick("bad-self-cycle"), pick("grounds-3")
        sent = receipt(good, "released")["actual_child_stdin"]
        cases = [
            ("another gate", good, receipt(good, "released", gate=dict(files={"p2_gate.py": "2" * 64})), True),
            ("another gate", good, receipt(good, "withheld", gate=dict(files={})), False),
            ("another gate or row", good, receipt(good, "released", gate=dict(row="x")), True),
            ("another gate or row", good, receipt(good, "released", gate=dict(gate="p2-gate-0")), True),
            ("other bytes", good, receipt(good, "released", gate=dict(frame=dict(bytes=1, sha256="0" * 64))), True),
            ("another image", good, receipt(good, "released", image=dict(sha256="b" * 64)), True),
            ("took other bytes", good, receipt(good, "released", actual_child_stdin=dict(sent, sha256="0" * 64)), True),
            ("took other bytes", good, receipt(good, "released", input_released=False), True),
            ("took other bytes", good, receipt(good, "released", status="INCOMPLETE"), True),
            ("without a decision", good, receipt(good, "asked"), True),
            ("withheld run", good, receipt(good, "withheld"), True),
            ("withheld run", good, receipt(good, "withheld", input_released=True), False),
            ("withheld run", good, receipt(good, "withheld", process=1), False),
            ("closed list", good, receipt(good, "excepted", gate=dict(reason="too slow")), True),
            ("the row doesn't show", good, receipt(good, "excepted", gate=dict(reason=R.REFUSAL)), True),
            ("the row doesn't show", several, receipt(several, "excepted", gate=dict(reason=R.REFUSAL)), True),
            ("the row doesn't show", refused, receipt(refused, "excepted", gate=dict(reason="TI07")), True),
            ("the run doesn't show", good, receipt(good, "excepted", gate=dict(reason=R.PLANT)), True),
            ("the run doesn't show", good, receipt(good, "excepted", gate=dict(reason=R.C29A)), True),
            ("has an exception", refused, receipt(refused, "released"), True),
            ("no receipt", good, None, True),
            ("without an entry", good, receipt(good), True),
            ("truth value", good, receipt(good, "released"), 1),
        ]
        for text, row, made, passed in cases:
            with self.assertRaisesRegex(ValueError, text):
                self.table([row], {0: (made, passed)})
        with self.assertRaisesRegex(ValueError, "without a row"):
            self.table([good], {1: (receipt(good), True)})
        for text, more in (("older run", dict(older={0})), ("without a reason", dict(aside={0: []})), ("without a row", dict(aside={1: ["lost"]}))):
            with self.assertRaisesRegex(ValueError, text):
                self.table([good], {0: (receipt(good, "released"), True)}, **more)
        with self.assertRaisesRegex(ValueError, "is not there"):
            self.table([good], {}, older={0})
        with self.assertRaisesRegex(ValueError, "run of A-1"):
            self.table([dict(suite=None, profile="b3-pair")], {0: (receipt(good, "released"), True)})

    def test_an_answer_as_json(self):
        big = b"x" * 5000
        self.assertEqual(R.shown(big), dict(bytes=5000, sha256=sha256(big).hexdigest(), hex=(b"x" * 2000).hex()))
        self.assertEqual(R.shown("y" * 5000)["bytes"], 5000)
        self.assertEqual(len(R.shown(tuple(range(500)))), 101)
        self.assertEqual(R.shown(p2_receive.Several(2)), dict(type="Several", count=2))
        json.dumps(R.shown([None, True, 3, {"a": 1.5}]))


if __name__ == "__main__":
    unittest.main()

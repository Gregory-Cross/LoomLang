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
ROWS = [row for folder in ADDENDA.values() for row in json.loads((folder / "CONTROLS.json").read_bytes())["rows"]]
FILES = {"p2_gate.py": "1" * 64}


def stderr(row):
    return (ADDENDA[row["suite"]] / row["reference_stderr"]["path"]).read_bytes()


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
            if file.parent.name not in ADDENDA:
                for row in json.loads(file.read_bytes())["rows"]:
                    self.assertEqual(R.family(row, row.get("build_mode") or "production"), "A-1")
                    seen += 1
        self.assertGreater(seen, 700)

    def test_no_known_kind_stops(self):
        row = ROWS[0]
        for other in (dict(profile="a3a-pair"), dict(profile=None), dict(profile="b2-pair"), dict(profile="b4-pair", control="TI07"),
                      dict(suite="E3-A3A"), dict(suite=None), dict(suite=None, profile="a3a-pair"), dict(build_mode="development")):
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
            "E2": {"rows": 9, "gated and passed": 1, "gated and failed": 1, "withheld": 1, "excepted": 3, "not run": 3,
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

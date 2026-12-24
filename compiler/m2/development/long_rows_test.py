"""The rows of long runs: what a table must say, what a pass needs, and how the tool reads a stream. No image, no evaluator.
python -B long_rows_test.py

The streams are the kept ones of stream_compare_test.json. Each fault is one change of something right, and the test names what must notice it."""
import copy
import json
import sys
import unittest

import stream_compare_test as K  # its kept streams, and its stand-in for the launcher
from stream_compare_test import S, a1_emit, compare
import long_rows

sys.path += [str(K.HERE.parents[1] / "m1/machine"), str(K.HERE.parent / "integration")]
import p2_runs
import production_profile

S.LONG, S.expectations = a1_emit.LONG, a1_emit.expectations
CASE = K.KEPT["a result"]
RAW = a1_emit.written(CASE.start)
EVALUATOR = "e" * 64


def table():
    """The row of the kept run with a result, as rows() makes it, with a name for the evaluator."""
    stream, end = long_rows.measured(CASE.lines, RAW, CASE.observer, 1 << 24)
    profile = CASE.start["context"]["descriptors"]["profile"]
    return dict(suite=next(k for k, v in a1_emit.LONG_SUITES.items() if v == profile), fixture_key="B/S", variant="long/S", observer=CASE.observer, build_mode="production", control="long", profile=profile,
                source=long_rows.bind(RAW), emitted_offer=dict(bytes=3, sha256="0" * 64), stream=stream, exit=0, ends="result", end=end, purchases=2, rests_on=dict(evaluator=EVALUATOR))


def named(row, rows=None, **more):
    """The part a1 of a plan for this row, and how its files are read."""
    raw = json.dumps(dict(rows=[row] if rows is None else rows)).encode()
    spec = dict(answer=a1_emit.LONG, variant="long/S", observer=CASE.observer, mode="production", plant=None, profile=row["profile"], source=long_rows.bind(RAW), expected=row["stream"], controls=long_rows.bind(raw))
    return dict(spec, **more), lambda item: raw


def receipt(row, **more):
    """A receipt of the live comparer for a right run of this row."""
    live = {k: v for k, v in {**row["account"], **row["account"]["raw_S2"]}.items() if k in compare.COUNTERS}
    line = json.dumps(dict(live, stdout_bytes=0), sort_keys=True, separators=(",", ":")).encode() + b"\n"
    seen = dict(launched=True, eof_before_deadline=True, eof=True, overflow=False, live_bytes=len(line))
    image = dict(gate=dict(decision="released", frame=row["emitted_offer"]), capture=seen, live=dict(long_rows.bind(line), hex=line.hex(), error=None))
    return dict(conclusion="agreement", missing_evidence=[], streams=[dict(row["stream"], eof=True, error=None) for _ in range(2)], reference=dict(executable=dict(sha256=EVALUATOR)), image=image, **more)


class LongRowTests(unittest.TestCase):
    def refused(self, why, row, rows=None, **more):
        with self.subTest(why, row={k: v for k, v in row.items() if k in ("exit", "ends")}, more=list(more)):
            with self.assertRaisesRegex(ValueError, why):
                a1_emit.expectations(*named(row, rows, **more))

    def test_the_row(self):
        row = table()
        got = a1_emit.expectations(*named(row))
        self.assertEqual(got[1:], (None, None, None))
        self.assertEqual([got[0]["account"][k] for k in ("pool_acquired", "owners_acquired")] + [got[0]["account"]["raw_S2"]["blocks_allocated"]], row["end"])
        self.refused("unique expectation", row, [])
        self.refused("unique expectation", row, [row, row])
        self.refused("unique expectation", row, mode="development")
        self.refused("long row$", row, plant="A9")
        self.refused("long row$", row, minima={})
        self.refused("long row$", dict(row, suite="E3-A3B"))
        self.refused("long row$", row, profile="a3a-pair" if row["profile"] == "a3b-pair" else "a3b-pair")
        for change in (dict(exit=2), dict(ends="stop"), dict(only_reports=True), dict(purchases=1)):
            self.refused("a long row without a result", dict(row, **change))
        for change in (dict(end=row["end"][:2]), dict(end=[0, *row["end"][1:]]), dict(stream=dict(row["stream"], path="x")), dict(stream=dict(row["stream"], records=0))):
            self.refused("long row value", dict(row, **change))
        self.refused("long row binding", row, expected=dict(row["stream"], sha256="0" * 64))
        self.refused("long row binding", row, source=dict(bytes=1, sha256="0" * 64))
        self.refused("controls", row, controls=dict(bytes=1, sha256="0" * 64))

    def test_the_gate_takes_it_for_edition_3(self):
        """So the launcher asks the gate, and p2_runs.table counts it as gated."""
        row = table()
        self.assertEqual((p2_runs.family(row, "production"), {s: p2_runs.LATER_SUITES.get(s) for s in a1_emit.LONG_SUITES}), ("E3", a1_emit.LONG_SUITES))
        for change in (dict(profile="a2-pair"), dict(build_mode="development")):
            with self.assertRaises(ValueError):
                p2_runs.family(dict(row, **change), "production")

    def test_a_row_of_edition_4(self):
        """The same way for a division, up to the gate. There a long row of E4 needs its table in the tree, as each row of E4 does."""
        case = K.KEPT["45 divided by 6"]
        raw = a1_emit.written(case.start)
        stream, end = long_rows.measured(case.lines, raw, case.observer, 1 << 24)
        row = dict(table(), suite="E4-A4-LONG", profile="a4-pair", source=long_rows.bind(raw), stream=stream, end=end, reference_stderr=long_rows.bind(b""))
        got = a1_emit.expectations(*named(row, source=long_rows.bind(raw)))[0]
        self.assertEqual(S.row_tests(compare, got, receipt(got)), dict.fromkeys(S.ROW_TESTS, True))
        self.refused("long row$", dict(row, suite="E3-A3B-LONG"), source=long_rows.bind(raw))
        self.assertEqual((p2_runs.family(row, "production"), p2_runs.untabled(row)), ("E4", "there is no table of stored starts E4-A4-LONG in this tree"))

    def test_no_other_way_passes_it(self):
        """The plain comparer asks for the bytes of the stream and of the floors, and such a plan has none."""
        spec, load = named(table())
        with self.assertRaises((ValueError, KeyError)):
            a1_emit.resolved_expectations(spec, load)
        plan = lambda a, g: dict(a1=dict(answer=a, plant=None), g2=dict(answer=g, control=None))
        self.assertEqual([production_profile.online(plan(x, x)) for x in (None, a1_emit.LONG, production_profile.ONLINE)], [False, False, True])
        for a, g in ((a1_emit.LONG, None), (None, a1_emit.LONG), (a1_emit.LONG, production_profile.ONLINE)):
            with self.assertRaises(production_profile.GateError):
                production_profile.online(plan(a, g))

    def test_what_a_pass_needs(self):
        row = a1_emit.expectations(*named(table()))[0]
        right = receipt(row)
        self.assertEqual(S.row_tests(compare, row, right), dict.fromkeys(S.ROW_TESTS, True))

        def fails(what, change):
            r = copy.deepcopy(right)
            change(r)
            with self.subTest(what):
                self.assertEqual([k for k, ok in S.row_tests(compare, row, r).items() if not ok], [what])
        fails("agreement of this run", lambda r: r.update(conclusion="incomplete"))
        fails("agreement of this run", lambda r: r.update(missing_evidence=["nothing held"]))
        whole = "both outputs are the row's stream"
        for side in (0, 1):
            for k in ("bytes", "records"):
                fails(whole, lambda r: r["streams"][side].update({k: r["streams"][side][k] + 1}))
            fails(whole, lambda r: r["streams"][side].update(sha256="0" * 64))
            fails(whole, lambda r: r["streams"][side].update(eof=False))
        fails(whole, lambda r: r["streams"].pop())
        fails("the row's evaluator", lambda r: r["reference"]["executable"].update(sha256="0" * 64))
        for decision in ("withheld", "excepted", "only reports", "asked"):
            fails("released by the gate", lambda r: r["image"]["gate"].update(decision=decision))
        fails("released by the gate", lambda r: r["image"].pop("gate"))
        fails("released by the gate", lambda r: r["image"]["gate"].update(frame=dict(bytes=4, sha256="0" * 64)))
        counted = [k for k in compare.COUNTERS if k in {**row["account"], **row["account"]["raw_S2"]}]
        self.assertEqual(len(counted), 12)
        for k in counted:
            def other(r):
                live = json.loads(bytes.fromhex(r["image"]["live"]["hex"]))
                line = json.dumps(dict(live, **{k: live[k] + 1}), sort_keys=True, separators=(",", ":")).encode() + b"\n"
                r["image"]["live"].update(long_rows.bind(line), hex=line.hex())
                r["image"]["capture"].update(live_bytes=len(line))
            fails("the row's account exactly", other)

    def test_what_each_record_acquires(self):
        """The rules of S2, one record at a time: holds of the pool, other owners, blocks."""
        account = long_rows.Account(CASE.start)
        pool, owners, blocks = account.end
        self.assertEqual(owners, 0)
        commit = lambda event, price=0, **shown: dict(kind="private-event", phase="Commit", event=event, latest_debit=[1, price], fragments=[dict(publication=shown)])
        select = lambda kind: dict(kind="private-structure", transition="analysis-select", selection=dict(kind=kind))
        for record, more in ((commit("local"), (1, 0)), (commit("call"), (0, 0)), (commit("entry"), (1, 0)), (commit("add", 1), (1, 1)), (commit("tuple", 3, slots=["a", "b"]), (3, 1)),
                             (dict(commit("local"), phase="Hold"), (0, 0)), (select("mapped"), (1, 0)), (select("else"), (0, 0)), (dict(kind="private-structure", transition="let-extension"), (0, 0))):
            before = account.end
            account.take(record)
            self.assertEqual([b - a for a, b in zip(before, account.end)], [0, *more], record)

        head = dict(kind="private-structure", transition="rule-selection", selection="matched", selected=dict(substitution=["x", "y"]))
        division = commit("divmod", 6, natural_stages=["q", "r"], slots=["q", "r"])  # two numbers and their pair
        by_zero = commit("divmod", 3, slots=["zero", "x"])
        for record, more in ((head, (2, 0)), (dict(head, selection="unmatched"), (0, 0)), (division, (3, 3)), (by_zero, (3, 1))):
            before = account.end
            account.take(record)
            self.assertEqual([b - a for a, b in zip(before, account.end)], [0, *more], record)

    def test_the_standing_zero(self):
        """A program that divides makes a zero before its first event, if it holds none. One that doesn't divide makes none."""
        start = K.KEPT["45 divided by 6"].start
        self.assertNotIn(0, start["pool"].values())
        site = next(k for k, x in start["program"]["definitions"]["d"]["sites"].items() if x[:2] == ["prim", "divmod"])
        other = copy.deepcopy(start)
        other["program"]["definitions"]["d"]["sites"][site][1] = "mul"
        plain = long_rows.Account(other).end
        self.assertEqual(long_rows.Account(start).end, [plain[0] + 1, 0, plain[2] + 1])
        for zero in (0, ["natural", 1, "0"]):
            held = [long_rows.Account(dict(s, pool=dict(s["pool"], none=zero), builtin_pool=[*s["builtin_pool"], "none"])).end for s in (start, other)]
            self.assertEqual(held, [[plain[0] + 1, 0, plain[2] + 1]] * 2)

    def test_the_tool_reads_a_stream(self):
        stream, end = long_rows.measured(CASE.lines, RAW, CASE.observer, 1 << 24)
        self.assertEqual(stream, dict(long_rows.bind(b"".join(CASE.lines)), records=len(CASE.lines)))
        self.assertTrue(all(n > 0 for n in end))
        for name, case in K.KEPT.items():
            if case.ends != "result":
                with self.subTest(name), self.assertRaisesRegex(ValueError, "without a result"):
                    long_rows.measured(case.lines, a1_emit.written(case.start), case.observer, 1 << 24)
        for why, lines, limit in (("CAPPED", CASE.lines, stream["bytes"] - 1), ("without a result", CASE.lines[:-1], 1 << 24), ("event after the projection", CASE.lines * 2, 1 << 24)):
            with self.subTest(why), self.assertRaisesRegex(ValueError, why):
                long_rows.measured(lines, RAW, CASE.observer, limit)

    def test_a_difference_counts_only_beside_the_row_s_stream(self):
        """The whole comparison with a stand-in: the image prints something else. If the reference isn't the row's either, nobody is found wrong."""
        whole = b"".join(CASE.lines)
        other = b"".join(CASE.lines[:-1]) + CASE.lines[-1].replace(b'"batch":"', b'"batch":"?')
        row = table()

        def compared(expected):
            real = K.S.execute
            def execute(launch, mod, plan, *rest):
                plan["a1"] = dict(answer=a1_emit.LONG, expected=expected)
                return real(launch, mod, plan, *rest)
            K.S.execute = execute
            try:
                return K.verdict(CASE, whole, other)
            finally:
                K.S.execute = real
        got = compared(row["stream"])
        self.assertEqual((got["conclusion"], got["first"]["not_counted"], got["first"]["image_follows_frozen"]), ("established mismatch", [], False))
        got = compared(dict(row["stream"], sha256="0" * 64))
        self.assertEqual((got["conclusion"], got["first"]["not_counted"]), ("incomplete", ["the reference did not give the whole stream that the long row names"]))


if __name__ == "__main__":
    unittest.main()

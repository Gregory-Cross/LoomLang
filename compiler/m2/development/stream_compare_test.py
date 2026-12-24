"""The comparer of long streams on kept records of the reference evaluator, without an image, an evaluator or Windows.
python -B stream_compare_test.py

stream_compare_test.json has small starts and the evaluator's stream for each. The context of the start, which every event repeats, is kept once.
Each right stream is taken as it is, and each planted fault is refused with the reason that it has, although both sides show the same bytes.
Then whole comparisons run, with a small process in the place of the evaluator and a thread in the place of the launcher and the image."""
import contextlib
import copy
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import types
import unittest
import unittest.mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_compare
import a1_emit
import compare
import stream_compare as S

sys.path.append(str(HERE.parents[1] / "m1/machine"))  # image.py, for a reader that is told to stop
for name, value in dict(stop_record=a1_compare.stop_record, envelopes=a1_compare.envelopes, subject_cut=a1_compare.subject_cut, own_end=a1_compare.own_end, REFUSES=a1_compare.REFUSES, DEPTH=a1_emit.DEPTH, E3_PROFILES=a1_emit.E3_PROFILES, LONG=a1_emit.LONG).items():
    setattr(S, name, value)


def kept():
    for row in json.loads((HERE / "stream_compare_test.json").read_text(encoding="utf-8")):
        records = [dict(r, start_context=row["context"]) if r.get("start_context", 0) is None else r for r in row["records"]]
        lines = [a1_emit.encode(r) for r in records]
        if sha256(b"".join(lines)).hexdigest() != row["sha256"]:
            raise SystemExit("a kept stream is not the evaluator's: " + row["name"])
        yield row["name"], types.SimpleNamespace(start=row["start"], observer=row["observer"], ends=row["ends"], records=records, lines=lines)


KEPT = dict(kept())


def said(case, lines, start=None):
    """The reason of the comparer's order for these lines, "no end", or None"""
    ending = S.Ending(json.loads(json.dumps(start or case.start), parse_int=str), case.observer)
    return next(filter(None, map(ending.take, lines)), None) or (None if ending.complete else "no end")


def changed(name, at, path, new):
    """The kept lines with one value of one record changed. `new` is a value, or a function of the old one."""
    records = copy.deepcopy(KEPT[name].records)
    place = records[at]
    for step in path[:-1]:
        place = place[step]
    place[path[-1]] = new(place[path[-1]]) if callable(new) else new
    return list(map(a1_emit.encode, records))


def without(name, *gone):
    return [x for k, x in enumerate(KEPT[name].lines) if k % len(KEPT[name].lines) not in {g % len(KEPT[name].lines) for g in gone}]


# what, the lines, the kept start, a part of the reason
def for_case(case, line):
    """Keep a borrowed record's order fault reachable under the receiving purchase."""
    return a1_emit.encode(dict(json.loads(line), batch=case.start["batch"],
                               start=case.start["start"], observer=case.observer))


def faults():
    k = lambda name: KEPT[name].lines
    yield "a run goes on after its stop", [*k("after a commit")[:-1], k("after a commit")[-2], k("after a commit")[-1]], "after a commit", "event after a stop"
    for what, member, new in (("another boundary", "after", "hold"), ("another cause", "cause", "alarm")):
        yield "a paid event with a stop of " + what, changed("after a commit", -2, ("terminal", "stop", member), new), "after a commit", "event without one commit or stop"
    for what, member, new in (("visit", "visit", 2), ("site", "occurrence", "n9"), ("definition", "definition", "f")):
        yield "a stop after a commit at another " + what, changed("after a commit", -2, (member,), new), "after a commit", "event without one commit or stop"
    for member, new in (("site", "d.n9"), ("occurrence", "n9"), ("definition", "f"), ("visit", 2), ("committed_prefix", 9)):
        yield "a stop that names another " + member, changed("after a commit", -2, ("terminal", "stop", member), new), "after a commit", "event without one commit or stop"
    yield "a run that never stops", [for_case(KEPT["after a commit"], x) for x in k("a result")], "after a commit", "a commit without the stop"
    yield "a result after the stop", changed("after a commit", -1, ("projection",), {"result": 0}), "after a commit", "result after a stop"
    yield "no cut of the open subject", without("after a commit, in a subject", -2), "after a commit, in a subject", "an open subject before public-projection"
    yield "the cut of another account", changed("after a commit, in a subject", -2, ("committed_prefix",), 9), "after a commit, in a subject", "a cut that its analysis and the stop"
    yield "the value formed last has another number", changed("after a commit, in a subject", -3, ("fragments", -1, "publication", "reference", 1), 2), "after a commit, in a subject", "formation 1 gives the names"
    call = KEPT["after a ruled call"]
    unreached = dict(next(r for r in KEPT["no head fits"].records if r.get("transition") == "rule-selection"), selection="matched")
    yield "a search after a stopped call", [*call.lines[:-1], for_case(call, a1_emit.encode(unreached)), call.lines[-1]], "after a ruled call", "a selection of rules that doesn't follow its call"
    failed = KEPT["no head fits"].records
    search = next(i for i, r in enumerate(failed) if r.get("transition") == "rule-selection")
    yield "a failure where a head fits always", [a1_emit.encode({**r, "start_context": {**r["start_context"], "meaning_manifest": {"head_coverage": {"f": "all-variable-head"}}}}) if "start_context" in r else a1_emit.encode(r)
                                               for r in failed], "no head fits", "a selection of rules that its call doesn't give"
    yield "a result after a failure", changed("no head fits", -1, ("projection",), {"result": 0}), "no head fits", "projection without one result or stop"
    yield "a failure without its search", changed("no head fits", search, ("selection",), "matched"), "no head fits", "projection without one result or stop"
    yield "an event after a failure", [*k("no head fits")[:search + 1], k("no head fits")[search - 1]], "no head fits", "event after a failure"
    yield "an analysis after a failure", [*k("no head fits, in a subject")[:-1], for_case(KEPT["no head fits, in a subject"], next(x for x in k("no head fits, in a subject") if b"analysis-enter" in x))], "no head fits, in a subject", "a structure after the projection or a stop"
    yield "two reports", k("a report") * 2, "a report", "record after a report"
    yield "an event after a report", [*k("a report"), for_case(KEPT["a report"], k("after a commit")[0])], "a report", "event after a failure or a report"
    yield "the report of another start", changed("a report", 0, ("start",), "x"), "a report", "record of another purchase"
    yield "a report after an event", [k("after a commit")[0], for_case(KEPT["after a commit"], k("a report")[0])], "after a commit", "pre-entry in place of public-projection"
    yield "nothing", [], "a report", "no end"
    d = "45 divided by 6"
    at = next(i for i, r in enumerate(KEPT[d].records) if r.get("event") == "divmod")
    stage, commit = (next(j for j, f in enumerate(KEPT[d].records[at]["fragments"]) if f["phase"] == phase) for phase in ("Stage", "Commit"))
    parts = ("fragments", commit, "publication", "natural_stages")
    yield "one name for the three values", changed(d, at, ("fragments", commit, "publication", "reference"), ["formed", 1]), d, "a division for 8 gives the names"
    yield "quotient and remainder with exchanged numbers", changed(d, at, parts, lambda two: [dict(two[0], reference=["formed", 2]), dict(two[1], reference=["formed", 1])]), d, "a division for 8 gives the names"
    yield "the pair before its parts, in the Stage alone", changed(d, at, ("fragments", stage), lambda f: dict(f, reference=["formed", 1])), d, "a division for 8 gives the names"
    yield "the remainder first", changed(d, at, parts, lambda two: [dict(two[1], reference=["formed", 1]), dict(two[0], reference=["formed", 2])]), d, "with other numbers than it paid for"
    yield "a digit more than was paid", changed(d, at, (*parts, 0, "binary_digits"), "0111"), d, "with other numbers than it paid for"
    yield "the slots exchanged", changed(d, at, ("fragments", commit, "publication", "slots"), lambda two: two[::-1]), d, "whose pair has the slots"
    yield "no numbers", changed(d, at, parts, []), d, "a division for 8 gives the names"
    yield "the same line after a formation more", changed(d, at, ("latest_debit", 1), 0), d, "number 3 after 0 formations"
    yield "a division under E3", k(d), d, "formation 1 gives the names"
    z = "7 divided by 0"
    at = next(i for i, r in enumerate(KEPT[z].records) if r.get("event") == "divmod")
    last = len(KEPT[z].records[at]["fragments"]) - 1
    yield "a division by zero that counts three", changed(z, at, ("fragments", last, "publication", "reference"), ["formed", 3]), z, "a division for 3 gives the names"
    yield "a division by zero that forms its zero", changed(z, at, ("fragments", last, "publication", "slots", 0), ["formed", 1]), z, "whose pair has the slots"
    p = "45 times 6"
    at = next(i for i, r in enumerate(KEPT[p].records) if r.get("event") == "mul")
    yield "a product that counts three", changed(p, at, ("fragments", -1, "publication", "reference"), ["formed", 3]), p, "formation 1 gives the names"
    yield "an analysis of E4 under a3a-pair", k("a division in an arm"), "a division in an arm", "unknown structure"


UNDER = {"a division under E3": "a3b-pair", "an analysis of E4 under a3a-pair": "a3a-pair"}


class Pipe:
    """What the image writes, in pieces."""
    def __init__(self, data):
        self.data = data

    def read(self, size):
        got, self.data = self.data[:min(size, 1000)], self.data[min(size, 1000):]
        return got


class Launcher:
    """The launcher's part of `execute`: the drainer of stderr and one image that prints `out`. No program starts here."""
    LIMIT = 1 << 20

    class Drainer(threading.Thread):
        def __init__(self, stream, *, limit=None):
            super().__init__(daemon=True)
            self.stream, self.data, self.eof, self.failure, self.error = stream, b"", False, None, None

        def run(self):
            self.data = self.stream.read()
            self.eof = True

    def __init__(self, out, code=0, words=b""):
        self.out, self.code, self.words = out, code, words

    @staticmethod
    def process_identity(process):
        return dict(pid=process.pid)

    @staticmethod
    def checked_file(item):
        return item["raw"]

    def run(self, plan, static, raw, observer, root, stream):
        drain = stream.reader(Pipe(self.out))
        drain.start()
        drain.join()
        out, process, code = drain.binding, dict(pid=1), self.code
        live = dict(dict.fromkeys(compare.COUNTERS, 0), phase="decoded", status="done", edition="M2-live-2", observer=observer, subject=plan["subject"]["sha256"], challenge="0" * 32,
                    evidence="ok", stdout_transport="ok", records_published=out["records"], stdout_bytes=out["bytes"])
        line = json.dumps(live, sort_keys=True, separators=(",", ":")).encode() + b"\n"
        bound = lambda data: dict(bytes=len(data), sha256=sha256(data).hexdigest())
        return dict(status="ATTESTED", input_released=True, events=["verified-mapped-image"], process=process, loaded=dict(process=process), completed_process=process, offered_wire=bound(raw),
                    actual_child_stdin=dict(bound(raw), EOF=True, final=True), stdout=dict(out, final=True), stderr=dict(bytes=len(self.words), hex=self.words.hex(), final=True), exit=code, terminal_exit=code,
                    capture=dict(launched=True, drainer_ran=True, early_close=False, digests_ok=True, exited_before_deadline=True, killed=False, exit=code, eof_before_deadline=True, eof=True,
                                 overflow=False, live_bytes=len(line), challenge="0" * 32),
                    live=dict(bound(line), hex=line.hex(), error=None), environment=dict(LOOM_M2_CHALLENGE="0" * 32), worker_stopped=dict.fromkeys(("ready", "stdin", "stdout", "stderr"), True))


def verdict(case, left, right, exits=(0, 0), words=b""):
    """The receipt of one whole comparison: the evaluator prints `left`, the image `right`, and `words` on its error stream."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "left").write_bytes(left)
        code = "import sys\nsys.stdin.buffer.read()\nsys.stdout.buffer.write(open('left','rb').read())\nsys.stdout.flush()\nsys.exit(%d)" % exits[0]
        plan = dict(subject=dict(sha256="5" * 64))
        return S.execute(Launcher(right, exits[1], words), compare, plan, None, a1_emit.written(case.start), case.observer, root, [sys.executable, "-I", "-c", code], dict(os.environ), 30, 1 << 24, 1 << 22)


class StreamCompareTests(unittest.TestCase):
    def test_right_streams(self):
        self.assertEqual({case.ends for case in KEPT.values()}, {"result", "stop", "failure", "report"})
        for name, case in KEPT.items():
            with self.subTest(name):
                self.assertIsNone(said(case, case.lines))

    def test_shared_e3_record_faults(self):
        case = KEPT["a result"]
        self.assertIn(case.start["context"]["descriptors"]["profile"], S.E3_PROFILES)
        lines = case.lines
        self.assertEqual(case.records[0]["kind"], "private-event")
        self.assertEqual(case.records[-1]["kind"], "public-projection")
        wrong = changed("a result", 0, ("batch",), case.start["batch"] + "!")
        crlf = [lines[0][:-1] + b"\r\n", *lines[1:]]
        duplicate = [*lines[:-1], lines[-1][:-2] + b',"kind":"public-projection"}\n']
        for rows, reason in ((wrong, "record of another purchase"),
                             (crlf, "record with CR LF"),
                             (duplicate, "unreadable record: ValueError")):
            with self.subTest(reason):
                self.assertEqual(said(case, rows), reason)
                data = b"".join(rows)
                got = verdict(case, data, data)
                self.assertEqual(got["conclusion"], "incomplete")
                self.assertEqual(got["malformed"]["reason"], reason)

    def test_e3_labels_and_repeated_values(self):
        case = KEPT["a result"]
        batch = "123"
        start = dict(case.start, batch=batch, start="\u03bb")
        def check(value):
            rows = [a1_emit.encode(dict(r, batch=value, start=start["start"])) for r in case.records]
            return said(case, rows, start)
        self.assertIsNone(check(batch))
        self.assertEqual(check(123), "record of another purchase")
        self.assertEqual(json.loads('["x","x"]', object_pairs_hook=S.unique_members), ["x", "x"])

    def test_planted_faults(self):
        seen = 0
        for what, lines, name, reason in faults():
            with self.subTest(what):
                case = KEPT[name]
                start = copy.deepcopy(case.start)
                start["context"]["descriptors"]["profile"] = UNDER.get(what, start["context"]["descriptors"]["profile"])
                self.assertIn(reason, str(said(case, lines, start)))
                seen += 1
        self.assertEqual(seen, 40)

    def test_a_stop_after_a_commit_that_no_schedule_orders(self):
        case = KEPT["after a commit"]
        for schedule in ("no-external-interruption", dict(case.start["context"]["schedule"], after="hold"), dict(case.start["context"]["schedule"], selection=["d", "n0", 2])):
            start = dict(case.start, context=dict(case.start["context"], schedule=schedule))
            self.assertEqual(said(case, case.lines, start), "event without one commit or stop")
        for after in ("hold", "before-quote"):  # nor may a run commit the event before which its schedule stops it
            start = dict(case.start, context=dict(case.start["context"], schedule=dict(case.start["context"]["schedule"], after=after)))
            self.assertEqual(said(case, [for_case(case, x) for x in KEPT["a result"].lines], start), "a commit without the stop that the schedule gives it")
        # The editions before have no such order.
        old = copy.deepcopy(case.start)
        old["context"]["descriptors"]["profile"] = "a2-pair"
        self.assertEqual(said(case, case.lines, old), "event without one commit or stop")

    def test_the_guard_in_place_of_each_paid_event(self):
        """The record of a guard's stop, as a1_compare makes it from the paid one, for each kind of event. No image is stopped here."""
        kinds = set()
        for name, case in KEPT.items():
            before = None
            for paid, line in zip(case.records, case.lines):
                if paid["kind"] == "private-event" and set(paid["terminal"]) == {"commit"}:
                    stop = a1_compare.stop_record(paid, json.loads(before)["latest_debit"] if before else [0, 0], "memory guard")
                    self.assertEqual(S.guard_stop(before, line, stop), "memory guard")
                    self.assertIsNone(S.guard_stop(before, line, stop.replace(b'"memory guard"', b'"memory gaurd"')))
                    kinds.add(paid["event"])
                before = line if paid["kind"] == "private-event" else before
        self.assertEqual(kinds, {"entry", "local", "literal", "call", "mul", "divmod"})

    def test_what_follows_a_guard_inside_three_open_analyses(self):
        """After the stop record come three cuts and then the projection. One with a stop leaves the run incomplete, one with a result is a mismatch."""
        case = KEPT["three open analyses"]
        at = next(i for i, r in enumerate(case.records) if r.get("occurrence") == "s" and r["kind"] == "private-event")
        before = next(x for x, r in zip(reversed(case.lines[:at]), reversed(case.records[:at])) if r["kind"] == "private-event")
        stop = a1_compare.stop_record(case.records[at], json.loads(before)["latest_debit"], "memory guard")
        enters = [r for r in case.records[:at] if r.get("transition") == "analysis-enter"]
        self.assertEqual(len(enters), 3)
        cuts = [a1_emit.encode(a1_compare.subject_cut(r, json.loads(stop))) for r in reversed(enters)]
        last = case.records[-1]
        stopped = dict(last, projection=dict({k: v for k, v in last["projection"].items() if k != "result"}, stop=dict(cause="memory guard")), private_projection_accesses=[])
        whole = b"".join(case.lines)
        for end, due in ((stopped, "incomplete"), (last, "established mismatch")):
            image = b"".join([*case.lines[:at], stop, *cuts, a1_emit.encode(end)])
            self.assertEqual(verdict(case, whole, image, (0, 0))["conclusion"], due)

    def test_a_stack_stop_needs_the_open_calls_of_the_image(self):
        """The guard stops the call that is one too many, so a call with fewer activations before it is no stop of the guard."""
        case = KEPT["after a ruled call"]
        at = next(i for i, r in enumerate(case.records) if r.get("event") == "call")
        before = next((x for x, r in zip(reversed(case.lines[:at]), reversed(case.records[:at])) if r["kind"] == "private-event"), None)
        paid = {k: v for k, v in case.records[at].items()}
        paid["terminal"] = {"commit": paid["terminal"]["commit"]}
        stop = a1_compare.stop_record(paid, json.loads(before)["latest_debit"] if before else [0, 0], "stack guard")
        with unittest.mock.patch.object(S, "DEPTH", paid["activation"]):
            self.assertEqual(S.guard_stop(before, a1_emit.encode(paid), stop), "stack guard")
        with unittest.mock.patch.object(S, "DEPTH", paid["activation"] + 1):
            self.assertIsNone(S.guard_stop(before, a1_emit.encode(paid), stop))

    def test_main_takes_the_depth_from_the_manifest(self):
        """The static comparison has the manifest of the image. Everything after it is cut off here."""
        class Reached(Exception):
            pass

        def blob(path, limit):
            if path.name == "offer":
                raise Reached(S.DEPTH)
            return path.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "static").write_text(json.dumps(dict(plan_sha256="p", status="MATCH", source_set=dict(stack=dict(D=1187)))), encoding="utf-8")
            (root / "build").write_bytes(b"")
            plan = dict(input_transport="M2-offer-1", a1=dict(plant=None), g2={}, build=dict(path=str(root / "build")))
            launcher = types.SimpleNamespace(read_plan=lambda path, digest: plan, checked_file=lambda item: None, blob=blob, digest=lambda raw: "s", read_json=json.loads)
            argv = ["stream_compare.py", "--plan", "plan", "--comparison", str(root / "static"), "--build", str(root / "build"), "--reference-build", "r", "--offer", "offer", "--out", str(root / "out"),
                    "--plan-sha256", "p", "--comparison-sha256", "s", "--answer", "frozen", "--observer", "ordinary", "--seconds", "1", "--bytes", "1", "--record-bytes", "1"]
            with unittest.mock.patch.object(S, "DEPTH", 64), unittest.mock.patch.object(S, "setup", lambda m2: (launcher, None)), unittest.mock.patch.object(sys, "argv", argv), \
                    contextlib.redirect_stdout(io.StringIO()):
                S.main()
            self.assertEqual(json.loads((root / "out/receipt.json").read_text(encoding="utf-8"))["failure"], "Reached(1187)")

    def test_whole_comparisons(self):
        """Agreement needs a result and equal bytes. A difference is a mismatch only after the reference's own exit 0."""
        for name, case in KEPT.items():
            with self.subTest(name):
                whole = b"".join(case.lines)
                got = verdict(case, whole, whole)
                self.assertNotIn("malformed", got)
                self.assertEqual((got["conclusion"], got["missing_evidence"], got["errors"]), ("agreement", [], []) if case.ends == "result" else ("incomplete", ["ended with a result, not a stop"], []))
                other = b"".join(case.lines[:-1]) + case.lines[-1].replace(b'"batch":"', b'"batch":"?')
                got = verdict(case, whole, other)
                self.assertEqual((got["conclusion"], got["first"]["not_counted"]), ("established mismatch", []))
                got = verdict(case, whole, other, (1, 0))
                self.assertEqual((got["conclusion"], got["first"]["not_counted"]), ("incomplete", ["the reference did not end by itself with exit 0"]))
                # Bytes are missing: a mismatch only if the side without them has ended normally.
                short = whole[:-9]
                self.assertEqual([verdict(case, whole, short, (0, code))["conclusion"] for code in (0, 2, 3)], ["established mismatch", "incomplete", "incomplete"])

    def test_a_fault_that_both_sides_share(self):
        for what, lines, name, _ in faults():
            if what in ("a paid event with a stop of another cause", "a result after a failure", "a run that never stops", "the slots exchanged"):
                got = verdict(KEPT[name], b"".join(lines), b"".join(lines))
                self.assertEqual((got["conclusion"], "malformed" in got), ("incomplete", True), what)


if __name__ == "__main__":
    unittest.main()

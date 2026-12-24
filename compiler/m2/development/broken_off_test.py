"""One list of runs that broke off, given to the three judges of edition 4: the runner of its set, a1_compare.py and stream_compare.py. They must
say what the page says (E4-e and E4-f). No image, no evaluator, no launcher.
python -B broken_off_test.py

Each run is a document of the set with bytes, an exit and words that are made up here. The runner starts a small process that gives them. The two comparers
take them through their own whole judgement, a1_compare.py with a receipt made here. Only its tables of expected rows are replaced, since they have no
start of this set. "no verdict" of a1_compare.py is a run that it doesn't judge, for example after a crash: it counts as incomplete."""
import contextlib
from hashlib import sha256
import io
import json
import lzma
from pathlib import Path
import sys
import tempfile
import types
import unittest
import unittest.mock

import stream_compare_test as K  # its stand-in for the launcher, and the paths
import a1_compare as A
import machine.a1_emit as M

SET = K.HERE.parent / "editions/E4/tests"
sys.path.insert(0, str(SET))
import run

NAME, CALLS, REFUSED, SELECTED = "divmod-34", "reads-entry-as-variable", "screen-mul-r", "03-div-computed-zero"
with open(SET / "starts.jsonl", "rb") as f:
    DOCUMENTS = {n: line + b"\n" for line in f.read().split(b"\n")[:-1] for n in (NAME, CALLS, REFUSED, SELECTED) if b'"start":"%s"' % n.encode() in line}
with lzma.open(SET / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
    RECORDS = {n: text.encode() for n, o, text in map(json.loads, f) if n in DOCUMENTS and o == "ordinary"}
WHOLE = RECORDS[NAME]
LINES = WHOLE.splitlines(True)


def own_stop(name, event, cause):
    """What comes before a program's own stop at this event, the line of the stop, and the projection after it."""
    lines = RECORDS[name].splitlines(True)
    at = next(i for i, x in enumerate(lines) if json.loads(x).get("event") == event)
    end = dict(json.loads(lines[-1]), projection=dict(later_readable_state={}, public_actions=[], stop=dict(cause=cause)), private_projection_accesses=[])
    return b"".join(lines[:at]), A.stop_record(json.loads(lines[at]), json.loads(lines[at - 1])["latest_debit"], cause), M.encode(end)


BEFORE, STOP, END = own_stop(NAME, "divmod", "memory guard")
FULL = b"".join(own_stop(CALLS, "call", "stack guard"))
LIMIT, OUTPUT, GUARD, REFUSES = b"m1 child: record bytes\r\n", b"m1 child: record transport\r\n", b"m1 child: memory guard\r\n", A.in_e4(A.ENVELOPE)
CRASHES, FAULT = b"Fatal error: exception Out_of_memory\n", b"m1 child: retain overflow\r\n"      # exit 2 with words that refuse nothing
CRASH = -11
RIGHT, WRONG, OPEN = "agreement", "established mismatch", "incomplete"
wrong = LINES[1].replace(b'"visit":1', b'"visit":7', 1)
# what, standard output, exit, words, the page's answer
RUNS = [
    ("the right record", WHOLE, 0, b"", RIGHT),
    ("nothing, no word, exit 2", b"", 2, b"", OPEN),
    ("nothing, exit 2, a word after CR alone", b"", 2, b"x\rrefused: y\n", OPEN),
    ("nothing, exit 2, says that it refuses the document", b"", 2, REFUSES, WRONG),
    ("two right lines, no word, exit 2", b"".join(LINES[:2]), 2, b"", OPEN),
    ("two right lines, exit 2, words", b"".join(LINES[:2]), 2, REFUSES, OPEN),
    ("a wrong line, no word, exit 2", LINES[0] + wrong, 2, b"", WRONG),
    ("the whole record, exit 2", WHOLE, 2, b"", OPEN),
    ("nothing, crash", b"", CRASH, b"", OPEN),
    ("a line cut in the middle, crash", LINES[0] + LINES[1][:90], CRASH, b"", OPEN),
    ("a line cut in the middle, output failed", LINES[0] + LINES[1][:90], 3, OUTPUT, OPEN),
    ("a cut line whose last byte is wrong", LINES[0] + LINES[1][:90] + b"?", 3, OUTPUT, WRONG),
    ("a wrong line, crash", LINES[0] + wrong, CRASH, b"", WRONG),
    ("one line too few, exit 0", b"".join(LINES[:-1]), 0, b"", WRONG),
    ("the program's own stop and its end", BEFORE + STOP + END, 3, GUARD, OPEN),
    ("the program's own stop, cut in its line, crash", BEFORE + STOP[:-200], CRASH, b"", OPEN),
    ("the program's own stop, cut, its last byte wrong", BEFORE + STOP[:-200] + b"?", CRASH, b"", WRONG),
    ("the program's own stop and nothing after it, exit 0", BEFORE + STOP, 0, b"", OPEN),
    ("the program's own stop, cut in its line, exit 0", BEFORE + STOP[:-200], 0, b"", OPEN),
    ("the program's own stop, then the other cause", BEFORE + STOP + END.replace(b'"memory guard"', b'"stack guard"'), 3, GUARD, WRONG),
    ("a stop of its own with a cause that isn't one of the two", BEFORE + STOP.replace(b'"memory guard"', b'"tea"'), 0, b"", WRONG),
    ("the program's own stop after a wrong line", LINES[0] + wrong + BEFORE[len(LINES[0] + LINES[1]):] + STOP + END, 3, GUARD, WRONG),
    ("the program's own stop, then a result", BEFORE + STOP + LINES[-1], 3, GUARD, WRONG),
    ("the program's own stop, cut in its line, exit 0", BEFORE + STOP[:-200], 0, b"", OPEN),
    ("the program's own stop, its end cut off", BEFORE + STOP + END[:-20], CRASH, b"", OPEN),
    ("the program's own stop, then other bytes without a line feed", BEFORE + STOP + b"rubbish", CRASH, b"", WRONG),
    ("the program's own stop, its end with another cause", BEFORE + STOP + END.replace(b'"memory guard"', b'"tea"'), 3, GUARD, WRONG),
    ("the program's own stop, its end with a member too many", BEFORE + STOP + END.replace(b'"public_actions":[]', b'"public_actions":[],"result":1'), 3, GUARD, WRONG),
    ("the program's own stop, its end twice", BEFORE + STOP + END + END, 3, GUARD, WRONG),
    ("a stop at the bound on open calls, at a division", BEFORE + STOP.replace(b'"memory guard"', b'"stack guard"') + END.replace(b'"memory guard"', b'"stack guard"'), 3, b"m1 child: stack guard\r\n", WRONG),
    ("nothing, exit 2, a line feed as its only word", b"", 2, b"\n", OPEN),
    ("nothing, exit 2, says that it ran out of storage", b"", 2, CRASHES, OPEN),
    ("nothing, exit 2, says that the image has a fault", b"", 2, FAULT, OPEN),
    ("nothing, exit 2, the evaluator's way to refuse", b"", 2, b"program: x at /pool\n", WRONG),
    ("nothing, exit 2, the word document", b"", 2, b"document: x\n", WRONG),
    ("nothing, exit 2, the word reader", b"", 2, b"reader: x\n", WRONG),
    ("nothing, exit 2, a capital letter", b"", 2, b"Refused: x\n", OPEN),
    ("nothing, exit 2, a sentence with the word in it", b"", 2, b"not refused: x\n", OPEN)]
AT_THE_BOUND = [
    ("one open call too many, exit 0", FULL, 0, b"", OPEN),
    ("one open call too many, exit 3", FULL, 3, b"m1 child: stack guard\r\n", OPEN),
    ("one open call too many after a wrong line", FULL.replace(b'"visit":1', b'"visit":7', 1), 0, b"", WRONG)]
REFUSALS = [
    ("nothing, exit 2, says so", b"", 2, REFUSES, RIGHT),
    ("nothing, no word, exit 2", b"", 2, b"", OPEN),
    ("nothing, exit 2, says that it ran out of storage", b"", 2, CRASHES, OPEN),
    ("nothing, exit 2, says that the image has a fault", b"", 2, FAULT, OPEN),
    ("nothing, exit 2, the words without the claim", b"", 2, A.ENVELOPE, OPEN),
    ("a line, no word, exit 2", LINES[0], 2, b"", WRONG),
    ("a line, exit 2, says so", LINES[0], 2, REFUSES, WRONG),
    ("nothing, no room", b"", 3, b"m1 child: child stdin storage unavailable\r\n", OPEN)]


def runner(name, out, code, err):
    """run.py's word for a program that gives these bytes. Both observers run, and the word for `ordinary` counts."""
    with tempfile.TemporaryDirectory() as folder:
        at = Path(folder)
        (at / "out").write_bytes(out)
        (at / "err").write_bytes(err)
        shown = io.StringIO()
        gives = types.SimpleNamespace(returncode=code, stdout=out, stderr=err)
        with unittest.mock.patch.object(run, "whole", lambda folder: []), unittest.mock.patch.object(run.subprocess, "run", lambda *a, **k: gives), contextlib.redirect_stdout(shown):
            run.main(["--set", "large", "--only", name, "--cmd", "none", "--out", str(at / "said")])
        said = [line.split("\t") for line in (at / "said").read_text(encoding="utf-8").splitlines()]
    return next(({"different": WRONG, "incomplete": OPEN}[x[0]] for x in said if x[2] == "ordinary"), RIGHT)


def streamed(name, out, code, err):
    case = types.SimpleNamespace(start=json.loads(DOCUMENTS[name]), observer="ordinary")
    with unittest.mock.patch.object(K.S, "DEPTH", 1):  # an image with room for one open call
        return K.verdict(case, RECORDS[name], out, (0, code), err)["conclusion"]


def bound(raw):
    return dict(bytes=len(raw), sha256=sha256(raw).hexdigest())


def compared(name, out, code, err, profile="a4-pair", part="conclusion"):
    """a1_compare.py's word, from a receipt of a launch that went well but for what the program itself did."""
    raw, stream, none = DOCUMENTS[name], RECORDS[name], "0" * 64
    subject, wire, fields = M.prepare(raw, "ordinary")
    triples = [[0, 0, 0]] * (stream.count(b"\n") + 1)
    row = dict(variant=name, observer="ordinary", fixture_key=fields["key"], control="none", start=name, suite="E3-A3B", profile="a4-pair", source=bound(raw), stream=bound(stream),
               subject=bound(subject), emitted_offer=bound(wire), exit=0 if stream else 2)
    row = dict(M.completed(row, stream, triples), profile=profile)
    manifest = M.encode(dict(descriptor=row["edition"], source=fields["source"], subject=fields["subject"], control=None, plant=None, mode="production", actions=[], edition="M2-live-2"))
    same = dict(plan_sha256=none, comparison_sha256=none, build=none, image=dict(sha256=none))
    chosen = dict(variant=name, observer="ordinary", mode="production", expected=bound(stream))
    selection = dict(same, variant=name, observer="ordinary", key=row["fixture_key"], control=None, mode="production", inputs={}, mixed=False, manifest=bound(manifest), wrapper_exit=0, actions=[], a1=dict(chosen, plant=None))
    failed = err == OUTPUT
    live = M.encode(dict(dict.fromkeys(A.COUNTERS, 0), phase="decoded", status="invalid" if code == 2 else "done", edition="M2-live-2", observer="ordinary", subject=sha256(subject).hexdigest(), challenge="0" * 32, evidence="ok",
                         stdout_bytes=len(out), stdout_transport="failed" if failed else "ok", records_published=out.count(b"\n") + failed))
    if A.before_decode(out, err, code):
        live = M.encode(dict(json.loads(live), phase="before-decode", observer=None, subject=None))
    seen = code if code >= 0 else 0xC0000005
    given = lambda b: dict(bound(b), hex=b.hex(), error=None, capped=False, final=True)
    process = dict(pid=1)
    offer = dict(fields, profile=profile, mode="production", variant=name, expected=sha256(stream).hexdigest(), image=none, child_stdin=bound(wire))
    receipt = dict(same, status="ATTESTED", control=None, input_released=True, exit=seen, terminal_exit=seen, exit_sha256=sha256(str(seen).encode()).hexdigest(), process=process, completed_process=process,
                   loaded=dict(process=process), offered_sha256=fields["source"], offered_wire=bound(wire), offer=offer, actual_child_stdin=dict(bound(wire), final=True, EOF=True), stdout=given(out), stderr=given(err),
                   live=given(live), environment=dict(LOOM_M2_CHALLENGE="0" * 32), g2=dict(chosen, image_sha256=none, manifest=bound(manifest), control=None),
                   capture=dict(launched=True, drainer_ran=True, early_close=False, digests_ok=True, exited_before_deadline=True, killed=False, exit=seen, eof=True, eof_before_deadline=True, overflow=False,
                                live_bytes=len(live), challenge="0" * 32))
    prepared = lambda *a: (subject, wire, dict(fields, profile=profile))
    with unittest.mock.patch.multiple(A, resolved_expectations=lambda spec, load: (row, stream, triples, None, dict(source_index=0)), completed=lambda row, *_: row,
                                      matching=lambda *_: (A.ENVELOPE, "the evaluator's words"), prepare=prepared):
        got = A.compare(row, selection, receipt, raw, manifest, stream)
    return got.get(part) or "no verdict"


class BrokenOffTests(unittest.TestCase):
    def test_three_judges_give_the_answer_of_the_page(self):
        self.assertEqual({r[-1] for r in RUNS}, {RIGHT, WRONG, OPEN})
        for name, runs in ((NAME, RUNS), (CALLS, AT_THE_BOUND), (REFUSED, REFUSALS)):
            for what, out, code, err, page in runs:
                for judge in (runner, compared) if name == REFUSED else (runner, compared, streamed):  # a stream that the page refuses has no comparison
                    with self.subTest(what, document=name, judge=judge.__name__):
                        got = judge(name, out, code, err)
                        self.assertEqual(OPEN if judge is compared and got == "no verdict" else got, page)

    def test_the_bound_is_no_invalid_capture(self):
        """Our image ends with exit 3 there. a1_compare.py must know it, and not call the run it judged incomplete a mismatch in the row's comparison."""
        self.assertEqual([[compared(CALLS, FULL, code, err, part=part) for part in ("conclusion", "comparison", "invalid_capture")] for code, err in ((0, b""), (3, A.STACK_GUARD))], [[OPEN, OPEN, "no verdict"]] * 2)
        self.assertEqual(compared(CALLS, FULL, 3, b"m1 child: tea\r\n", part="comparison"), WRONG)

    def test_a_refusal_for_another_reason(self):
        """The page fixes no words behind the claim, so the runner says match. a1_compare.py asks our own images for the right reason, and may only claim less."""
        other = A.in_e4(b"m1 child: catalogue: a label occurs twice\r\n")
        self.assertEqual([runner(REFUSED, b"", 2, other), compared(REFUSED, b"", 2, other)], [RIGHT, OPEN])

    def test_what_follows_a_stop_is_what_the_evaluator_writes(self):
        """The two comparers make these lines themselves. Here they are held against each record of the set with a stop at `hold`, for both observers: open analyses, and with
        `linked-exact` the selected event, paid before the stop or not."""
        starts = {json.loads(x)["start"]: json.loads(x) for x in (SET / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
        seen = {"ordinary": 0, "linked-exact, paid before": 0, "linked-exact, not paid": 0, "an open analysis": 0}
        with lzma.open(SET / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
            records = [json.loads(x) for x in f]
        for name, observer, text in records:
            lines = text.encode().splitlines(True)
            at = next((i for i, x in enumerate(lines) if b'"scheduled_stage":"after_full_hold"' in x and json.loads(x)["kind"] == "private-event"), None)
            if at is None:
                continue
            rest, ending = b"".join(lines[at + 1:]), K.S.Ending(json.loads(json.dumps(starts[name]), parse_int=str), observer)
            for x in lines[:at]:
                self.assertIsNone(ending.take(x), name)
            other = rest.replace(b'"selected_debit":[', b'"selected_debit":[9', 1) if observer == "linked-exact" else rest.replace(b'"public_actions":[]', b'"public_actions":[1]')
            with self.subTest(name, observer=observer):
                self.assertEqual(A.own_end(b"".join(lines[:at]), json.loads(lines[at])), rest)
                self.assertEqual([K.S.after_guard(lines[at], lines[at], ending.open, x.splitlines(True), ending.picked) for x in (rest, rest[:-9], other)], [True, True, False])
            seen["ordinary" if observer == "ordinary" else "linked-exact, paid before" if ending.picked else "linked-exact, not paid"] += 1
            seen["an open analysis"] += bool(ending.open)
        self.assertTrue(all(seen.values()), seen)

    def test_the_selected_visit_and_no_later_one(self):
        """The start selects visit 2 of a site; with 1 in its place stream_compare.py has to keep the first of the two paid events."""
        start, lines = json.loads(DOCUMENTS[SELECTED], parse_int=str), RECORDS[SELECTED].splitlines(True)
        start["selection"][2] = "1"
        ending = K.S.Ending(start, "ordinary")
        self.assertEqual([ending.take(x) for x in lines[:-1]], [None] * (len(lines) - 1))
        self.assertEqual([json.loads(ending.picked)[x] for x in ("definition", "occurrence", "visit")], [*start["selection"][:2], 1])

    def test_words_beside_the_right_record(self):
        """E4-f compares output and exit, so it is a match. The two comparers want an image without words, and may only claim less."""
        self.assertEqual([judge(NAME, WHOLE, 0, b"note: x\r\n") for judge in (runner, compared, streamed)], [RIGHT, OPEN, OPEN])
        self.assertEqual(compared(NAME, WHOLE, 0, b"note: x\r\n", "a3b-pair"), WRONG)

    def test_an_own_stop_after_the_selected_event_was_paid(self):
        """The whole judgement of stream_compare.py for the observer `linked-exact`: the last line names what the selected event cost."""
        with lzma.open(SET / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
            text = next(t for n, o, t in map(json.loads, f) if (n, o) == (SELECTED, "linked-exact"))
        lines, start = text.encode().splitlines(True), json.loads(DOCUMENTS[SELECTED])
        items = [json.loads(x) for x in lines]
        chosen = next(x for x in items if x["kind"] == "private-event" and [x["definition"], x["occurrence"], x["visit"]] == start["selection"])
        at = next(i for i in range(len(items) - 1, 0, -1) if items[i]["kind"] == "private-event")
        self.assertGreater(at, items.index(chosen))
        items = items[:at]
        stop = A.stop_record(json.loads(lines[at]), items[-1]["latest_debit"], "memory guard")
        for debit, page in ((chosen["event_debit"], OPEN), ([chosen["event_debit"][0] + 1, 0], WRONG)):
            end = dict(json.loads(lines[-1]), private_projection_accesses=[], projection=dict(later_readable_state={}, public_actions=[], stop=dict(cause="memory guard"), available=chosen["settled"], selected_debit=debit))
            case = types.SimpleNamespace(start=start, observer="linked-exact")
            self.assertEqual(K.verdict(case, text.encode(), b"".join(lines[:at]) + stop + M.encode(end), (0, 3), GUARD)["conclusion"], page)

    def test_the_editions_before_stay_as_they_are(self):
        self.assertEqual([compared(name, b"", 2, b"", "a3b-pair") for name in (NAME, REFUSED)], [WRONG, WRONG])
        self.assertEqual([compared(REFUSED, b"", 2, words, "a3b-pair") for words in (A.ENVELOPE, REFUSES)], [RIGHT, WRONG])
        old = json.loads(DOCUMENTS[NAME])
        old["context"]["descriptors"]["profile"] = "a3b-pair"
        case = types.SimpleNamespace(start=old, observer="ordinary")
        self.assertEqual(K.verdict(case, WHOLE, b"", (0, 2), REFUSES)["conclusion"], OPEN)


if __name__ == "__main__":
    unittest.main()

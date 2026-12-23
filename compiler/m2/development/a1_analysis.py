"""Analyses (S3 B01, B02, B04, B07, B08, B13, B14) under a3b-pair, against streams that were made before the code.
python -B a1_analysis.py NEW_FOLDER [--starts | --replay | --twins] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

a1_analysis.json has starts of its own with the SHA-256 of the stream for each observer (`own`; null: exit 2 and no record, and `says` has the
reason), the same digests for the documents of edition E3 that have a3b-pair and no rules (`files`), and those for C2's starts under this profile
(`replay`). The evaluator could not run an analysis in E3 yet, so the streams come from a model that shares nothing with the compiler. Each image must
print them and give every owner back. One document is deeper than an image goes: its `streams` are the edition's answer for an image, with a stop at the
depth guard, and `whole` has the evaluator's.
The twins are images whose program or runtime has an edited text. What they must print is made here from a stream that has passed.
a1_jumps.py calls `main` with a table and twins of its own."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import json
from pathlib import Path
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_case
import a1_compare
import a1_emit
import a1_form
import a1_offer
from a1_case import HEAD, NOTHING, OBSERVERS, OTHER, RECORDS, RUNTIME, SAME, STOP, STORAGE, TRANSPORT, lines, place

TABLE = json.loads((HERE / "a1_analysis.json").read_bytes())
HEADER, PROGRAM = "a1_analysis.h", "program.c"
ENTER, SELECT, CUT, PROJECTION = "analysis-enter", "analysis-select", "analysis-subject-cut", "public-projection"
RUNS = "a result where the edition refuses"
SENT = '    return finish_line(r,l,"record storage");\n'
WATCHED = "    A1_WATCH(l,r,kind);\n"
KEPT = "    if (!a1_selected(r,f,q,t,k,kept?&next:NULL)) return -1;\n"
OWNED = "    if (kept) {\n        im->tickets[at]=next;\n"
FREED = "    return a1_release(r,f,from,false)?(int)k:-1;\n"
# At a failed selection: does the subject still stand in its cell, is the variable's cell empty, and how many subjects are open?
SEEN = "        fprintf(stderr,\"%d %d %zu\\n\",f->cells[from].box==b,!f->cells[to].box,r->open);\n        return -1;\n    }\n"
MATCH = "    if (b->kind==A1_CASE && b->tag.choice==s->choice) {\n"
CUTS = "    for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+n,"
BLOCK = "    block *b=e->box=allocate_block(n);\n"


def unstored(kind, after=0):
    """The storage of a line of this kind fails, after so many good ones."""
    return (HEADER, WATCHED, WATCHED + "    static size_t left=%d;\n    if (kind==%d && !left--) l->failed=true;\n" % (after, kind))


def unsent(kind):
    return (HEADER, SENT, "    if (kind==%d) { P(\"\\n\"); ++r->published; r->transport_stop=true; free(l->data); return false; }\n" % kind + SENT)


FAILED = dict(stdout_transport="failed", sent=1)
FAULT = lambda text: "m1 child: %s\n" % text
# name, edits, start, the line it is about (its kind and which of them), exit, stderr (None: any), what is printed, what the live record must say
# (None: an exit that is not 0, or an account that does not close)
TWINS = [
    # A line that can't be stored or sent: the run ends there, and every owner comes back.
    ("no storage for the line at the start of an analysis", [unstored(13)], "a-mapped", (ENTER, 0), 3, STORAGE, HEAD, {}),
    ("the same inside an open subject", [unstored(13, 1)], "in-subject", (ENTER, 1), 3, STORAGE, HEAD, {}),
    ("the same in a call in a subject", [unstored(13, 1)], "tuple-in-called-subject", (ENTER, 1), 3, STORAGE, HEAD, {}),
    ("no storage for a selection that takes an arm", [unstored(14), (HEADER, KEPT, KEPT.replace(" return -1;\n", " {\n") + SEEN)], "nested-both", (SELECT, 0), 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("the same inside an arm", [unstored(14, 1), (HEADER, KEPT, KEPT.replace(" return -1;\n", " {\n") + SEEN)], "nested-both", (SELECT, 1), 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("no storage for a selection that gives none", [unstored(14, 1), (HEADER, KEPT, KEPT.replace(" return -1;\n", " {\n") + SEEN)], "N-N", (SELECT, 1), 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("no storage for a selection of the else", [unstored(14)], "a-unmapped", (SELECT, 0), 3, STORAGE, HEAD, {}),
    ("the owners move before the line of the selection", [unstored(14), (HEADER, KEPT, ""), (HEADER, FREED, KEPT.replace(" return -1;\n", " {\n") + SEEN + FREED)],
     "a-mapped", (SELECT, 0), 3, "1 0 0\n" + STORAGE, HEAD, None),
    ("no storage for the first cut", [unstored(15)], "cut-N-N-W1", (CUT, 0), 3, STORAGE, HEAD, {}),
    ("no storage for the second cut", [unstored(15, 1)], "cut-N-N-W1", (CUT, 1), 3, STORAGE, HEAD, {}),
    ("the line at the start isn't sent", [unsent(13)], "a-mapped", (ENTER, 0), 3, TRANSPORT, HEAD, FAILED),
    ("a selection isn't sent", [unsent(14)], "nested-both", (SELECT, 0), 3, TRANSPORT, HEAD, FAILED),
    ("a cut isn't sent", [unsent(15)], "cut-N-N-W1", (CUT, 0), 3, TRANSPORT, HEAD, FAILED),
    # A guard's stop while subjects are open brings their cuts too.
    ("no storage for a tuple in a subject", [(RUNTIME, BLOCK, "    block *b=e->box=NULL; (void)n;\n")], "tuple-in-subject", ("tuple", 0), 3, a1_form.GUARD, STOP, {}),
    ("the same in two subjects", [(RUNTIME, BLOCK, "    block *b=e->box=NULL; (void)n;\n")], "tuple-in-two-subjects", ("tuple", 0), 3, a1_form.GUARD, STOP, {}),
    ("the same in a call in a subject", [(RUNTIME, BLOCK, "    block *b=e->box=NULL; (void)n;\n")], "tuple-in-called-subject", ("tuple", 0), 3, a1_form.GUARD, STOP, {}),
    ("the same where no subject is open any more", [(RUNTIME, BLOCK, "    block *b=e->box=NULL; (void)n;\n")], "nested-both", ("tuple", 0), 3, a1_form.GUARD, STOP, {}),
    # What an analysis looks at.
    ("the choice isn't looked at", [(HEADER, MATCH, "    if (b->kind==A1_CASE) {\n")], "b-same-number", (SELECT, 0), 0, "", OTHER, {}),
    ("an arm takes every other case", [(HEADER, "s->arms[k].number!=b->tag.number", "s->arms[k].number==b->tag.number")], "a-unmapped", (SELECT, 0), 0, "", OTHER, {}),
    ("the number of a case is cut to 32 bits", [(HEADER, "s->arms[k].number!=b->tag.number", "(uint32_t)s->arms[k].number!=(uint32_t)b->tag.number")], "wide-numbers", (SELECT, 0), 0, "", OTHER, {}),
    ("a case that no arm names gives none", [(HEADER, "        kept=NULL;\n", "        if (k<s->alternative) kept=NULL; else k=paths;\n")], "a-unmapped", (SELECT, 0), 0, "", OTHER, {}),
    # What its lines and the events after it say.
    ("a visit isn't counted", [(HEADER, "    ++*v;\n", "")], "a-mapped", (ENTER, 0), 0, "", OTHER, {}),
    ("the position of an arm is its alternative", [(HEADER, 'P(",\\"position\\":"); N(k);', 'P(",\\"position\\":"); N(s->arms[k].number);')], "branches-reversed", (SELECT, 0), 0, "", OTHER, {}),
    ("the prefix of a variable is that of the start", [(HEADER, "next.bound=r->prefix;", "next.bound=q->prefix;")], "a-mapped", (SELECT, 0), 0, "", OTHER, {}),
    ("a variable forgets what it was taken from", [(HEADER, "next.subject=b->id;", "next.subject=kept->id;")], "a-mapped", (SELECT, 0), 0, "", OTHER, {}),
    ("a bare none has no origin", [(HEADER, "            next.origin=(producer){i,q->visit,0};\n", "")], "bare-field-direct", ("literal", 2), 0, "", OTHER, {}),
    ("a call's result keeps the origin of a bare none", [(RUNTIME, "    t->origin=(producer){0}; /* for the caller the call has paid for it, whatever gave it in here */\n", "")],
     "id(g(0))-funded", ("call", 1), 0, "", OTHER, {}),
    ("a bare none has no payment", [(HEADER, "next.ordinal=t->ordinal;", "next.ordinal=0;")], "bare-argument-direct", ("call", 0), 2, None, HEAD, None),
    ("a payment doesn't pass an analysis on its way to an argument", [(RUNTIME, "(r->im->nodes[s->parent].op==ANALYSIS || (", "((")], "bare-argument-direct", ("call", 0), 2, None, HEAD, None),
    ("the cuts have the outermost first", [(HEADER, CUTS, CUTS.replace("n=r->open;n-- &&", "n=0;n<r->open && (++n,true) &&").replace("subjects+n", "subjects+n-1"))], "cut-N-N-W1", (CUT, 0), 0, "", OTHER, {}),
    ("one cut too few", [(HEADER, CUTS, CUTS.replace("n=r->open;n--", "n=r->open;n-->1"))], "cut-N-N-W1", (CUT, 1), 0, "", OTHER, {}),
    ("no cut", [(RUNTIME, " || a1_unreached(r,f,i))) a1_cut(r,f,send);", " || a1_unreached(r,f,i))) {}")], "cut-N-N-W1", (CUT, 0), 0, "", OTHER, {}),
    ("a selection leaves its subject open", [(HEADER, "    --r->open;\n", "")], "cut-mixed-W8", (PROJECTION, 0), 0, "", OTHER, {}),
    ("a cut has a byte too few of the stop", [(HEADER, "stop->to-stop->from", "stop->to-stop->from-1")], "cut-N-N-W1", (CUT, 0), 0, "", OTHER, {}),
    # Owners.
    ("the subject isn't given back", [(HEADER, FREED, "    return (int)k;\n")], "a-mapped", (SELECT, 0), 0, "", SAME, None),
    ("the variable isn't given back", [(PROGRAM, "if(!a1_release(r,&f,1,false)) return M1_INVALID;\n", "")], "a-mapped", (SELECT, 0), 0, "", SAME, None),
    ("the variable is given back twice", [(PROGRAM, "if(!a1_release(r,&f,1,false)) return M1_INVALID;\n", "if(!a1_release(r,&f,1,false)) return M1_INVALID;\nif(!a1_release(r,&f,1,false)) return M1_INVALID;\n")],
     "a-mapped", (PROJECTION, 0), 2, None, HEAD, None),
    ("a path gives back the outer arm's variable too", [(PROGRAM, "if(!a1_release(r,&f,2,false)) return M1_INVALID;\n", "if(!a1_release(r,&f,2,false)) return M1_INVALID;\nif(!a1_release(r,&f,1,false)) return M1_INVALID;\n")],
     "nested-both", (PROJECTION, 0), 2, FAULT("empty d.cell.1"), HEAD, None),
    ("the else runs after an arm too", [(PROGRAM, "} else if(b==1) {\n", "} if(b<2) {\n")], "a-mapped", (PROJECTION, 0), 2, None, HEAD, None),
    ("the variable is given back before its read", [(PROGRAM, "if(b==0) {\n", "if(b==0) {\nif(!a1_release(r,&f,1,false)) return M1_INVALID;\n")], "a-mapped", ("local", 0), 2, None, HEAD, None),
    ("the variable holds nothing", [(HEADER, "        ++kept->refs; live_acquire();\n", "        live_acquire();\n")], "payload-in-pool", (SELECT, 0), 2, None, None, None),
    ("the variable's hold isn't in the live record", [(HEADER, "        ++kept->refs; live_acquire();\n", "        ++kept->refs;\n")], "a-mapped", (SELECT, 0), 0, "", SAME, None),
    # Tests before the line of the selection. Each fault ends the run with the line of the start as the last word of the analysis.
    ("a dead payload", [(HEADER, "        if (!live(kept)) {", "        if (kept) {")], "a-mapped", (SELECT, 0), 2, None, HEAD, None),
    ("no room in the payload's count", [(HEADER, "        if (kept->refs==SIZE_MAX) {", "        if (kept) {")], "a-mapped", (SELECT, 0), 2, FAULT("retain overflow"), HEAD, None),
    ("the variable's cell is full", [(HEADER, "        if (f->cells[to].box) {", "        if (kept) {")], "a-mapped", (SELECT, 0), 2, FAULT("full destination d.n0.b0"), HEAD, None),
    ("no free ticket", [(HEADER, "        if (at==im->capacity) {", "        if (kept) {")], "a-mapped", (SELECT, 0), 2, FAULT("ticket table"), HEAD, None),
    ("a visit counter at its end", [(HEADER, "    if (*v==A1_LIMIT)", "    if (!*v)")], "a-mapped", (ENTER, 0), 2, FAULT("analysis visit"), HEAD, None),
    # A program that says something else than the compiler's.
    # The compiler prints none of the first four. A name is compared with the next site's and with the parent's, before their turn.
    ("no image", [(PROGRAM, "{ return &program; }", "{ (void)&program; return NULL; }")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an entry without its definition", [(PROGRAM, 'NULL,ENTRY,0,0,0,0,"d",', "NULL,ENTRY,0,0,0,0,NULL,")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an analysis without its definition, the parent of a site", [(PROGRAM, 'NULL,ANALYSIS,0,0,0,0,"d",', "NULL,ANALYSIS,0,0,0,0,NULL,")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an image without its subject", [(PROGRAM, "{ return &program; }", "{ static image other; other=program; other.subject=NULL; return &other; }")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("one place for two open subjects", [(PROGRAM, ",loom_a1_subjects,2,NULL,", ",loom_a1_subjects,1,NULL,")], "N-N", (ENTER, 1), 2, FAULT("open subject table"), HEAD, None),
    ("the selection of an analysis that isn't open", [(PROGRAM, "b=a1_select(r,&f,8);", "b=a1_select(r,&f,10);")], "nested-both", (SELECT, 1), 2, FAULT("open subject"), HEAD, None),
    ("each path's code under the other's number", [(PROGRAM, "b=a1_select(r,&f,8);", "b=1-a1_select(r,&f,8);")], "nested-both", ("local", 0), 0, "", OTHER, None),
    ("an arm beyond the choice", [(PROGRAM, '{1,1,"d.n0.b0"}', '{2,1,"d.n0.b0"}')], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an arm with the parameter's cell", [(PROGRAM, '{1,1,"d.n0.b0"}', '{1,0,"d.n0.b0"}')], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an arm with the parameter's cell, in a definition that is called", [(PROGRAM, '{1,1,"f.n0.b0"}', '{1,0,"f.n0.b0"}')], "countdown-back", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an arm without a name", [(PROGRAM, '{1,1,"d.n0.b0"}', "{1,1,NULL}")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("more arms than paths", [(PROGRAM, ",3,2,arms_10,", ",3,3,arms_10,")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("arms without their table", [(PROGRAM, ",3,2,arms_10,", ",3,2,NULL,"), (PROGRAM, 'static const arm arms_10[]={{1,1,"d.n0.b0"},{0,1,"d.n0.b1"}};\n', "")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("a table of arms at a literal", [(PROGRAM, 'LITERAL,0,0,10,3,"d",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL}', 'LITERAL,0,0,10,3,"d",NULL,0,0,6,NULL,NULL,0,0,0,arms_10,NULL}')], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("an unknown choice", [(PROGRAM, ",3,2,arms_10,", ",9,2,arms_10,")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("no table of open subjects", [(PROGRAM, ",loom_a1_subjects,1,NULL,", ",NULL,1,NULL,")], "nested-both", (ENTER, 0), 2, FAULT("Admission shape"), NOTHING, None),
    ("the screen is left out", [(RUNTIME, "if (!grounds && im->screened)", "if (!grounds && im->screened && !r.o)")], "screen-add-L-direct", None, 0, "", RUNS, {}),
]


def limits(name, right):
    """The three lines are held to the bytes of a record. One byte less than it needs, and a line isn't sent."""
    text = right[name, "development", "ordinary"]
    for number, kind in ((13, ENTER), (14, SELECT), (15, CUT)):
        size = len(a1_offer.split(text, True)[place(text, (kind, 0))].encode("utf-8"))
        for limit, code, err, output in ((size, 0, "", SAME), (size - 1, 3, FAULT("record bytes"), HEAD)):
            # Only the first line of this kind has the limit: another may be longer.
            yield ("a line %s of %d bytes at a limit of %d" % (kind, size, limit), [(HEADER, "    out.limit=A1_RECORD_BYTES;", "    static bool one; out.limit=A1_RECORD_BYTES;\n    if (kind==%d && !one) { one=true; out.limit=%d; }\n   " % (number, limit))],
                   name, (kind, 0), code, err, output, {})


def stopped(text, at):
    """The stream up to this event, a guard's stop in its place, the cut of each subject that is open there, and a projection with the cause."""
    raw = text.encode("utf-8").splitlines(keepends=True)
    head, paid = b"".join(raw[:at]), json.loads(raw[at])
    stop = a1_compare.stop_record(paid, a1_compare.last_debit(head, len(head)), "memory guard")
    cuts = [a1_emit.encode(a1_compare.subject_cut(enter, json.loads(stop))) for enter in a1_compare.open_subjects(head)]
    end = dict(json.loads(raw[-1]), projection=dict(later_readable_state={}, public_actions=[], stop=dict(cause="memory guard")), private_projection_accesses=[])
    return head, stop, cuts, a1_emit.encode(end)


def comparers(right):
    """Both comparers on whole streams, and on a guard's stop while subjects are open: every cut, in order, no more and no fewer."""
    import stream_compare as S
    S.stop_record, S.envelopes, S.subject_cut, S.DEPTH, S.E3_PROFILES = a1_compare.stop_record, a1_compare.envelopes, a1_compare.subject_cut, a1_emit.DEPTH, a1_emit.E3_PROFILES
    answer = lambda seen, want: {} if seen == want else dict(seen=str(seen)[:300], want=str(want)[:300])
    context = lambda text: dict(batch=text["batch"], start=text["start"], context=dict(descriptors=text["start_context"]["descriptors"]))
    wrong, cut = [], 0
    for key, text in right.items():
        raw = text.encode("utf-8").splitlines(keepends=True)
        if not raw or json.loads(raw[0])["kind"] == "pre-entry":
            continue
        end = S.Ending(context(json.loads(raw[0])), key[-1])
        if {end.take(row) for row in raw} != {None} or not end.complete:
            wrong.append("order: %s" % (key,))
        shown = [x for x in raw if json.loads(x).get("transition") == CUT]
        at = next((i for i, x in enumerate(raw) if "stop" in json.loads(x).get("terminal", {})), None)
        opened = [] if at is None else a1_compare.open_subjects(b"".join(raw[:at]))
        cut += len(shown)
        if [a1_emit.encode(a1_compare.subject_cut(e, json.loads(raw[at]))) for e in opened] != shown:
            wrong.append("cuts: %s" % (key,))
    yield dict(case="comparers: the order and the cuts of every stream", differ=dict(wrong=wrong[:5]) if wrong or not cut else {})
    text = right["tuple-in-two-subjects", "development", "ordinary"]
    at = place(text, ("tuple", 0))
    raw = text.encode("utf-8").splitlines(keepends=True)
    head, stop, (inner, outer), end = stopped(text, at)
    start = context(json.loads(raw[0]))
    altered = a1_emit.encode(dict(json.loads(inner), committed_prefix=99))
    other = a1_emit.encode(dict(json.loads(end), projection=dict(json.loads(end)["projection"], stop={}, result=7)))
    live = S.Ending(start, "ordinary")
    for row in raw[:at]:
        live.take(row)
    row = dict(control="own", observer="ordinary", variant="own", account={}, profile="a3b-pair")
    # name, the rows after the stop record, may a run that couldn't store or send print them, may a run that a guard ended
    for name, rows, some, whole in (
            ("both cuts and the projection", [inner, outer, end], True, True), ("nothing", [], True, False), ("the inner cut alone", [inner], True, False),
            ("both cuts, no projection", [inner, outer], True, False), ("no cut", [end], False, False), ("the outer cut is missing", [inner, end], False, False),
            ("the inner cut is missing", [outer, end], False, False), ("the cuts in the other order", [outer, inner, end], False, False),
            ("one cut twice", [inner, inner, outer, end], False, False), ("a third cut", [inner, outer, outer, end], False, False),
            ("a cut after the projection", [inner, outer, end, outer], False, False), ("another account in a cut", [altered, outer, end], False, False),
            ("two projections", [inner, outer, end, end], False, False)):
        out = head + stop + b"".join(rows)
        yield dict(case="comparers: a guard's stop, then " + name, differ=answer(a1_compare.violation(out, len(head), text.encode("utf-8")), not some))
        yield dict(case="comparers, live: a guard's stop, then " + name, differ=answer(S.after_guard(raw[at], stop, live.open, rows), some))
        for err, code, right_ in ((b"memory guard", 3, whole), (b"record storage", 3, some)):
            seen = a1_compare.resource_stop(row, dict(stdout_bytes=len(out), records_published=out.count(b"\n"), stdout_transport="ok"), out, b"m1 child: " + err + b"\r\n", code, [],
                                            text.encode("utf-8"), mode="production", image=None, triples=[(0, 0, 0)] * 99)
            good = seen["reason"] == "unplanted resource stop" and seen["comparison"] == "incomplete"
            yield dict(case="comparers: %s, exit %d, then %s" % (err.decode(), code, name), differ={} if good == right_ else dict(reason=seen["reason"], comparison=seen["comparison"]))
    yield dict(case="comparers, live: a result after a guard's stop", differ=answer(S.after_guard(raw[at], stop, live.open, [inner, outer, other]), False))
    # A stream that a guard's plant has cut is its own expectation.
    out = head + stop + inner + outer + end
    for name, frozen, want in (("whole", out, "unplanted resource stop"), ("without a cut", head + stop + inner + end, "interrupted length")):
        seen = a1_compare.resource_stop(row, dict(stdout_bytes=len(frozen), records_published=frozen.count(b"\n"), stdout_transport="ok"), frozen, b"m1 child: memory guard\r\n", 3, [], frozen,
                                        mode="production", image=None, triples=[(0, 0, 0)] * 99)
        yield dict(case="comparers: a frozen stream with a guard's stop, " + name, differ=answer(seen["reason"], want))
    # The order of the lines of one stream.
    cut_text = right["cut-N-N-W1", "development", "ordinary"].encode("utf-8").splitlines(keepends=True)
    kinds = [json.loads(x).get("transition", json.loads(x)["kind"]) for x in cut_text]
    first, stop_at = kinds.index(ENTER), kinds.index(CUT) - 1
    select = right["N-N", "development", "ordinary"].encode("utf-8").splitlines(keepends=True)
    s = [i for i, x in enumerate(select) if json.loads(x).get("transition") == SELECT]
    old = dict(start, context=dict(descriptors=dict(start["context"]["descriptors"], profile="a3a-pair")))
    order = lambda rows, d, observer="ordinary": next((x for x in map(S.Ending(d, observer).take, rows) if x), None)
    mine, theirs = context(json.loads(cut_text[0])), context(json.loads(select[0]))
    for name, seen, want in (
            ("a cut stream", order(cut_text, mine), None), ("an analysis before the profile with analyses", order(raw, old), "unknown structure"),
            ("the outer cut first", order([*cut_text[:stop_at + 1], cut_text[stop_at + 2], cut_text[stop_at + 1]], mine), "a cut that its analysis and the stop don't give"),
            ("a projection before the last cut", order([*cut_text[:stop_at + 2], cut_text[-1]], mine), "an open subject before public-projection"),
            ("a cut without a stop", order([*cut_text[:stop_at], cut_text[stop_at + 1]], mine), "a cut without a stop or an open subject"),
            ("a cut too many", order([*cut_text[:-1], cut_text[-2]], mine), "a cut without a stop or an open subject"),
            ("a start after a stop", order([*cut_text[:stop_at + 1], cut_text[first]], mine), "a structure after the projection or a stop"),
            ("the outer selection first", order([*select[:s[0]], select[s[1]]], theirs), "a selection of an analysis that isn't the innermost"),
            ("a selection without a start", order([*select[:1], select[s[0]]], theirs), "a selection of an analysis that isn't the innermost"),
            ("a result inside a subject", order([*select[:s[1]], select[-1]], theirs), "an open subject before public-projection")):
        yield dict(case="comparers, order: " + name, differ=answer(seen, want))


def a3b(document):
    """A start of C2 under the other profile. It says so in each name, as every start does."""
    d = copy.deepcopy(document)
    d["context"]["descriptors"]["profile"] = "a3b-pair"
    return d


def rows(table, replay):
    """name, start, digests"""
    if replay:
        source = {name: start for name, start, _ in a1_case.rows()}
        for name, streams in table["replay"].items():
            yield name, a3b(source[name]), streams
        return
    for r in table["own"]:
        yield r["name"], r["start"], r["streams"]
    for name, r in table["files"].items():
        yield name, json.loads((a1_case.E3 / (name + ".json")).read_bytes()), r["streams"]


def counts(start, records):
    """The live record of a run that gave everything back. A selection that binds a variable or gives none by itself adds an owner, and so does each
    variable of the head that a search has found."""
    c = a1_case.counts(start, records)
    more = sum(r["selection"]["kind"] != "else" if r["transition"] == "analysis-select" else len(r["selected"]["substitution"]) if "selected" in r else 0
               for r in records if r.get("transition") in ("analysis-select", "rule-selection"))
    return dict(c, owners_acquired=c["owners_acquired"] + more, owners_released=c["owners_released"] + more)


class Lines:
    """The records of a long text, read again each time that somebody goes through them."""
    def __init__(self, text):
        self.text = text

    def __iter__(self):
        at = 0
        while at < len(self.text):
            end = self.text.index("\n", at) + 1
            yield json.loads(self.text[at:end])
            at = end

    def __getitem__(self, k):
        return json.loads(self.text[:self.text.index("\n")] if k == 0 else self.text[self.text.rindex("\n", 0, -1) + 1:])


def judged(build, row, good, document, healthy=None):
    """A twin against the stream of its start. `healthy` is the image of that start: with equal objects the edit has planted nothing."""
    name, edits, start, what, code, err, output, say = row
    differ = {}
    if good is None:
        return dict(case="twin " + name, differ=dict(base="the start itself is not right"))
    try:
        program = build("twin " + name, document, "development", edits)
    except SystemExit as e:
        return dict(case="twin " + name, differ=dict(build=str(e)[-700:]))
    if healthy and [p.read_bytes() for p in build.parts[program]] == [p.read_bytes() for p in build.parts[healthy]]:
        differ["edit"] = "its objects are those of the start"
    seen, text, error, live = a1_offer.child(program, a1_emit.prepare(a1_offer.raw(document), "ordinary")[1])
    if seen != code or err is not None and error != err:
        differ["exit"] = [code, seen, error[-200:]]
    at = place(good, what) if what else 0
    head = "".join(a1_offer.split(good, True)[:at])
    if output == STOP:
        before, stop, cuts, end = stopped(good, at)
        wanted = (before + stop + b"".join(cuts) + end).decode("utf-8")
    else:
        wanted = {SAME: good, OTHER: good, HEAD: head, NOTHING: ""}.get(output)
    if output == RUNS and "result" not in lines(text or "{}")[-1].get("projection", {}):
        differ["ending"] = text[-300:]
    if wanted is not None and (text == wanted) == (output == OTHER):
        spot = next((i for i, (a, b) in enumerate(zip(text, wanted)) if a != b), min(len(text), len(wanted)))
        differ["output"] = [spot, wanted[max(0, spot - 60):spot + 160], text[max(0, spot - 60):spot + 160]]
    if output == OTHER and not text.startswith(head):
        differ["head"] = "it differs before the record that this twin is about"
    balanced = live.get("evidence") == "ok" and not live.get("held_before_close") and all(
        live.get(a) == live.get(b) for a, b in (("blocks_allocated", "blocks_freed"), ("owners_acquired", "owners_released"), ("pool_acquired", "pool_released_at_close")))
    if (code == 0 and balanced) if say is None else not balanced:
        differ["live"] = live
    if say and (live.get("stdout_transport") != say["stdout_transport"] or live.get("records_published") != text.count("\n") + say["sent"]):
        differ["published"] = [live.get("stdout_transport"), live.get("records_published")]
    return dict(case="twin " + name, differ=differ)


def main(table=TABLE, planted=TWINS, doc=__doc__, after=None):
    """after(build, out): more rows for the report, with the last part of the twins. Without it: this file's limits and comparers."""
    parser = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--only", default="", help="only starts, or twins, with this text in their names")
    parser.add_argument("--starts", action="store_true", help="the starts, and no twin")
    parser.add_argument("--replay", action="store_true", help="the starts of C2 under a3b-pair, and no twin")
    parser.add_argument("--twins", action="store_true", help="the twins, and only the starts that they need")
    parser.add_argument("--part", default="1/1", help="K/N: every Nth start or twin, from the Kth")
    options = parser.parse_args()
    k, n = map(int, options.part.split("/"))
    out = options.folder
    out.mkdir()
    began = time.perf_counter()
    build = a1_offer.workshop(out)[0]
    twins = [] if options.starts or options.replay else [t for t in planted if options.only in t[0]][k - 1::n]
    last = bool(twins) and not options.only and k == n
    more = last and not after  # the last part has the limits and the comparers
    needed = {t[2] for t in twins} | ({"cut-mixed-W9", "tuple-in-two-subjects", "cut-N-N-W1", "N-N"} if more else set())
    every = list(rows(table, options.replay))
    chosen = [r for r in every if r[0] in needed] if options.twins else [r for r in every if options.only in r[0]][k - 1::n]
    if not chosen:
        parser.error("nothing is selected")
    report, starts, digests, waits = [], {}, {}, {}
    says = {r["name"]: r["says"] for r in table["own"] if "says" in r}
    alone, turn = {r["name"] for r in table["own"] if r.get("alone")}, threading.Lock()
    texts = {}  # starts that differ in their grant alone share one image
    for name, start, streams in chosen:
        try:
            texts[name] = hashlib.sha256(a1_emit.emit(a1_offer.raw(start), "production")[0]).hexdigest()
            starts[name], digests[name] = start, streams
        except ValueError as e:
            waits[name] = str(e)
    want = {name: a1_case.TABLE["waits"][name] for name, *_ in chosen if options.replay and name in a1_case.TABLE["waits"]}
    report.append(dict(case="what no image takes yet", differ={} if waits == want else dict(seen=waits, want=want)))
    modes = ("development",) if options.twins else ("production", "development")
    plans = [(name, mode) for name in starts for mode in modes]
    right, kinds = {}, Counter()
    with ThreadPoolExecutor(3) as pool:
        first = {}
        for name in starts:
            first.setdefault(texts[name], name)
        images = [(name, mode) for name in first.values() for mode in modes]
        built_ = dict(zip(images, pool.map(lambda p: build(p[0], starts[p[0]], p[1], []), images)))
        made = {(name, mode): built_[first[texts[name]], mode] for name, mode in plans}
        built = round(time.perf_counter() - began, 1)
        wire = lambda name, observer: a1_emit.prepare(a1_offer.raw(starts[name]), observer)[1]

        def healthy(job):
            if job[0][0] not in alone:
                return looked(job)
            with turn:
                return looked(job)

        def looked(job):
            (name, mode), observer = job
            code, text, err, live = a1_offer.child(made[name, mode], wire(name, observer))
            differ, frozen = {}, digests[name][observer]
            if frozen is None:  # S3 B14: refused after the grounds, before the entry
                if code != 2 or text or not err.startswith("m1 child: " + says.get(name, "analysis as a live primitive operand at ")):
                    differ["screen"] = [code, err[-200:], text[-200:]]
                wanted = dict(owners_acquired=0, evidence="ok")
            else:
                if (code, err) != (0, ""):
                    differ["exit"] = [code, err[-200:]]
                if hashlib.sha256(text.encode("utf-8")).hexdigest() != frozen["sha256"]:
                    differ["stream"] = text[-300:]
                if a1_form.misnamed(text):
                    differ["names"] = a1_form.misnamed(text)
                wanted = counts(starts[name], (Lines if name in alone else lines)(text)) if text else {}
            differ.update({key: [v, live.get(key)] for key, v in wanted.items() if live.get(key) != v})
            return dict(case="%s, %s, %s" % (name, mode, observer), differ=differ), text

        jobs = [(p, o) for p in plans for o in OBSERVERS]
        for ((name, mode), observer), (row, text) in zip(jobs, pool.map(healthy, jobs)):
            report.append(row)
            if row["differ"]:
                (out / "bad").mkdir(exist_ok=True)
                (out / "bad" / (hashlib.sha256(row["case"].encode()).hexdigest()[:12] + ".out")).write_text(text, encoding="utf-8", newline="\n")
                continue
            right[name, mode, observer] = text if twins or not after else None  # the comparers read it
            if (mode, observer) == ("production", "ordinary"):
                kinds["starts"] += 1
                records = Lines(text) if name in alone else lines(text)
                kinds["end: " + ("refused" if not text else "report" if records[-1]["kind"] == "pre-entry" else
                                 "result" if "result" in records[-1]["projection"] else records[-1]["projection"]["stop"].get("axis", "the depth guard"))] += 1
                for r in records:
                    if r["kind"] == "private-structure":
                        kinds[r["transition"] + ("" if "selection" not in r else " " + r["selection"] if type(r["selection"]) is str else " " + r["selection"]["kind"])] += 1

        def twin(row):
            return judged(build, row, right.get((row[2], "development", "ordinary")), starts.get(row[2]), made.get((row[2], "development")))

        if more and ("cut-mixed-W9", "development", "ordinary") in right:
            twins = [*twins, *limits("cut-mixed-W9", right)]
        report += pool.map(twin, twins)
        if not after and (more or not twins):
            report += comparers(right) if {("tuple-in-two-subjects", "development", "ordinary"), ("cut-N-N-W1", "development", "ordinary"),
                                           ("N-N", "development", "ordinary")} <= set(right) else [] if not more else [dict(case="comparers", differ=dict(base="their starts are not right"))]
        if last and after:
            report += after(build, out)
    failed = [r["case"] for r in report if r["differ"]]
    summary = dict(seconds=[built, round(time.perf_counter() - began, 1)], images=len(images) + len(twins), starts=len(starts), runs=len(jobs),
                   waits=dict(Counter(waits.values())), twins=len(twins), in_production=dict(sorted(kinds.items())), failed=len(failed))
    (out / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in [r for r in report if r["differ"]][:30]:
        print("BAD", ascii(json.dumps(r, ensure_ascii=False))[:1000])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

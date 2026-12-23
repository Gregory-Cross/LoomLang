"""Cases that a program forms, and the record of a let (S3 A06, A08 and lines 72 to 74), against the reference evaluator's streams.
python -B a1_case.py NEW_FOLDER [--starts | --twins | --only TEXT]     hold the build and run slots and the memory cap

a1_case.json has starts of its own with the SHA-256 of the evaluator's stream for each observer (`own`), and the same digests for every
frozen document of edition E3 whose profile is a3a-pair (`files`). All were made before the code. Each start is built in both modes and must print the
evaluator's bytes and give every owner back. `waits` has the documents that no image takes yet, with the reason.
The twins are images whose runtime has an edited text. What they must print is made here from a stream that has passed. The planted rows of
ROWS-A3A.json about a case or a comparison are among them: a price one unit off, and a line whose first or second growth fails.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_emit
import a1_form
import a1_offer

TABLE = json.loads((HERE / "a1_case.json").read_bytes())
OWN = {r["name"]: r for r in TABLE["own"]}
E3 = HERE.parent / "editions/E3"
OBSERVERS = ("ordinary", "linked-exact")
CASE, RUNTIME, RECORDS = "a1_case.h", "m1_runtime.c", "m1_records.c"


PLANTED = ("prices/CaseHit", "prices/NoneHit", "prices/Nest", "prices/compare")


def rows():
    """name, start, digests"""
    for name, r in OWN.items():
        yield name, r["start"], r["streams"]
    for name, streams in TABLE["files"].items():
        yield name, json.loads((E3 / (name + ".json")).read_bytes()), streams


def lines(text):
    return [json.loads(x) for x in text.splitlines()]


def slots(entry):
    return entry[1] if type(entry) is list and entry[0] == "tuple" else entry[4:] if type(entry) is list and entry[0] == "case" else []


def counts(start, records):
    """The live record of a run that gave everything back, from the pool and the paid events. A pool block has one hold, and one for each
    slot that names it. The empty tuple and none are blocks too: the pool's own if it reaches them, else made. A let acquires nothing."""
    if records[0]["kind"] == "pre-entry":
        return a1_form.balanced(0, 0, 0)
    pool, reached = start["pool"], set()
    waiting = [start["admissions"][start["offered"][0]], *start["builtin_pool"]]
    waiting += [s[1] for f in start["program"]["definitions"].values() for s in f["sites"].values() if s[0] == "literal"]
    while waiting:
        label = waiting.pop()
        if label not in reached:
            reached.add(label)
            waiting += slots(pool[label])
    held = [pool[k] for k in reached]
    empty = ["tuple", []] in held
    none = any(type(v) is list and v[:4] == ["case", "option", 2, 0] and pool[v[4]] == ["tuple", []] for v in held)
    blocks = len(reached) + (not empty) + (not none)
    owners = made = 0
    for r in records:
        if r["kind"] == "private-event" and r["phase"] == "Commit":
            shown = r["fragments"][-1]["publication"]
            fresh = a1_form.formed(r)
            owners += (r["event"] != "call") + (len(shown.get("slots", ())) if fresh else 0)
            made += fresh
    return a1_form.balanced(blocks + sum(len(slots(v)) for v in held) + (not none), owners, blocks + made)


SENT = '    return finish_line(r,l,"record storage");\n}\n#elif'
KEPT = "    if (!a1_extension(r,f,s,t)) return false;\n"
# At a failed line: is the value in its temporary, is the binder empty, and does the ticket name the temporary?
SEEN = (CASE, KEPT, "    if (!a1_extension(r,f,s,t)) {\n"
                    "        fprintf(stderr,\"%d %d %d\\n\",t->holder->box==t->box,!f->cells[s->binding].box,t->holder!=f->cells+s->binding);\n"
                    "        return false;\n    }\n")
UNSTORED = (CASE, "    A1_WATCH(l,r,12);\n", "    l->failed=true;\n")
UNSENT = (CASE, SENT, "    P(\"\\n\"); ++r->published; r->transport_stop=true; free(l->data); return false;\n}\n#elif")
EDGES = [(RUNTIME, "        for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; live_acquire(); }\n",
          "        for (size_t j=0;j<e->box->arity && e->box->kind!=A1_CASE;++j) { ++e->box->slot[j]->refs; live_acquire(); }\n")]
POOLED = [(RUNTIME, "        for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; live_acquire(); }\n",
           "        for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; if (e->box->slot[j]->pool) live_pool_acquire(); else live_acquire(); }\n")]
# The result keeps its owner, so the walk at the end finds it and all below it.
KEEP = (RUNTIME, "bool a1_release(run *r,activation *f,size_t i,bool cleanup) {\n",
        "bool a1_release(run *r,activation *f,size_t i,bool cleanup) {\n    if (i==SIZE_MAX && !cleanup) return true;\n")
WALKED = "            ++n; top=meet(t->slot[i],top);\n        }\n    }\n    live_walk(n);"
FAULTS = a1_form.FORMED_FAULTS
# A number is reserved at the quote, before the event is refused.
EARLY = (RUNTIME, "    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);\n",
         "    if (e->deficit.w || e->deficit.c) { ++r->formed; e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);\n")
BLOCK = "    block *b=e->box=allocate_block(n);\n"
NAMED = "    return name_content(r,e,b);\n}\n/* O11"
CHECKED = "            if (A1_FILLED(&e) && !fields_ready(r,e.box)) goto cancel;\n"
SAME, OTHER, STOP, HEAD, NOTHING = "the stream", "another stream", "a guard's stop", "the records before it", "no record"
UNENDED, UNSTOPPED, RETURN, REFUSAL = "all but the projection", "a guard's stop without its projection", "a result", "a refusal"
STORAGE, TRANSPORT = "m1 child: record storage\n", "m1 child: record transport\n"
L1 = ("let-extension", 0)
# name, edits, start, the record it is about (kind and which of them), exit, stderr, what is printed, what the live record must say
TWINS = [
    ("out-G49-storage", [SEEN, UNSTORED], "B8-G49", L1, 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("out-G50-storage", [SEEN, UNSTORED], "B8-G50", L1, 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("out-G49-send", [SEEN, UNSENT], "B8-G49", L1, 3, "1 1 1\n" + TRANSPORT, HEAD, dict(stdout_transport="failed", sent=1)),
    ("out-G50-send", [SEEN, UNSENT], "B8-G50", L1, 3, "1 1 1\n" + TRANSPORT, HEAD, dict(stdout_transport="failed", sent=1)),
    ("no storage for the line of a let in a called definition", [SEEN, UNSTORED], "let-in-call", L1, 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("the value moves before the line", [SEEN, UNSTORED, (CASE, KEPT.split("(!")[0] + "(!a1_extension(r,f,s,t)) {\n",
     "    cell *from=t->holder; f->cells[s->binding]=*from; t->holder=f->cells+s->binding; *from=(cell){0};\n    if (!a1_extension(r,f,s,t)) {\n")],
     "B8-G49", L1, 3, "1 0 0\n" + STORAGE, HEAD, {}),
    ("a let without its line", [(CASE, KEPT, "")], "let-in-body", L1, 0, "", OTHER, {}),
    ("a full binder", [(CASE, "    if (f->cells[s->binding].box) return", "    if (s) return")], "let-in-body", L1, 2, None, HEAD, None),
    ("the prefix of a binding is the ordinal of its value", [(RECORDS, "N(t->bound)", "N(t->ordinal)")], "let-call", ("local", 0), 0, "", OTHER, {}),
    ("the prefix of a binding is that of the read", [(RECORDS, "N(t->bound)", "N(r->prefix)")], "let-in-body", ("local", 0), 0, "", OTHER, {}),
    ("the choice is another", [(RUNTIME, "{s->choice,s->alternative}", "{s->choice?s->choice-1:1,s->alternative}")], "one-payload-all-tags", ("case", 0), 0, "", OTHER, {}),
    ("the alternative is another", [(RUNTIME, "{s->choice,s->alternative}", "{s->choice,s->alternative^1}")], "case-after-free", ("case", 0), 0, "", OTHER, {}),
    # The names. The first four faults show in the stream. The last two show in the counter alone, because a refusal ends the run.
    ("counted behind the line that makes the block live", FAULTS["counted behind the line that makes the block live"], "one-payload-all-tags", ("case", 1), 0, "", OTHER, {}),
    ("every commit counts", FAULTS["every commit counts"], "one-payload-all-tags", ("case", 0), 0, "", OTHER, {}),
    ("a number is given twice", FAULTS["a number is given twice"], "one-payload-all-tags", ("case", 1), 0, "", OTHER, {}),
    ("a number is left out", FAULTS["a number is left out"], "one-payload-all-tags", ("case", 1), 0, "", OTHER, {}),
    ("an equal value gets the old name, after its death", FAULTS["an equal value gets the old name"], "logical-reuse-after-death", ("case", 1), 0, "", OTHER, {}),
    ("the counter at the close", [a1_form.COUNTER], "mixed/G28", ("case", 0), 0, "formed 2\n", SAME, {}),
    ("a refused case takes no number", [a1_form.COUNTER], "prices/Nest-C", ("case", 0), 0, "formed 0\n", SAME, {}),
    ("a refused case takes a number", [a1_form.COUNTER, EARLY], "prices/Nest-C", ("case", 0), 0, "formed 1\n", SAME, {}),
    ("the tag has no part in the form of a pending field", [("a1.h", "#define A1_SLOTTED(op) ((op)==TUPLE || (op)==CASE)", "#define A1_SLOTTED(op) ((op)==TUPLE || ((op)==CASE && r))"),
                                                            (RECORDS, "return n==CALL?CALLS:A1_SLOTTED(n)?TUPLES", "return n==CALL?CALLS:n==TUPLE?TUPLES")],
     "mixed/G28", ("local", 0), 0, "", OTHER, {}),
    ("no storage for a case", [(RUNTIME, BLOCK, "    block *b=e->box=s->op==CASE?NULL:allocate_block(n);\n")], "mixed/G28", ("case", 0), 3, a1_form.GUARD, STOP, {}),
    ("no storage for a case that equals one of the start", [(RUNTIME, BLOCK, "    block *b=e->box=s->op==CASE?NULL:allocate_block(n);\n")], "prices/CaseHit-F", ("case", 0), 3, a1_form.GUARD, STOP, {}),
    ("miss-allocation, the outer one", [(RUNTIME, BLOCK, "    static size_t left=1; block *b=e->box=left--?allocate_block(n):NULL;\n")], "mixed/G28", ("case", 1), 3, a1_form.GUARD, STOP, {}),
    ("miss-preflight: the payload is dead", [(RUNTIME, NAMED, "    if (s->op==CASE) b->slot[0]->state=DYING;\n" + NAMED)], "mixed/G28", ("case", 0), 2, None, HEAD, None),
    ("miss-preflight: no room in the payload's count", [(RUNTIME, CHECKED, "            if (s->op==CASE) e.box->slot[0]->refs=SIZE_MAX;\n" + CHECKED)], "mixed/G28", ("case", 0), 2,
     "m1 child: retain overflow\n", HEAD, None),
    ("K7a-1-x", EDGES, "mixed/G28", ("case", 0), 2, None, None, None),
    ("shared-omit-payload", EDGES, "shared-payload", ("case", 0), 2, None, None, None),
    ("K7a-2-x", POOLED, "K7a-2", ("case", 0), 0, "", SAME, None),
    ("shared-class-swap", POOLED, "shared-payload", ("case", 0), 0, "", SAME, None),
    ("shared-omit-result", [KEEP], "shared-payload", ("case", 0), 0, "", SAME, dict(held_before_close=4, held_by_walk=4, evidence="ok")),
    ("shared-collapse-edges", [KEEP, (RUNTIME, WALKED, WALKED.replace("++n;", "if (!i || t->slot[i]!=t->slot[i-1]) { ++n; }"))], "shared-payload", ("case", 0), 0, "", SAME,
     dict(held_before_close=4, held_by_walk=3)),
    ("shared-per-path-walk", [KEEP, (RUNTIME, "    if (b->pool || b->mark) return top;\n    b->mark=true; b->link=top;\n    return b;\n}\n/* S1.",
                                     "    if (b->pool) return top;\n    if (b->mark) { live_walk(0); return top; }\n    b->mark=true; b->link=top;\n    return b;\n}\n/* S1."),
                              (RUNTIME, WALKED, WALKED.replace("++n;", "n+=i && t->slot[i]==t->slot[i-1]?1+t->slot[i]->arity:1;"))], "shared-payload", ("case", 0), 0, "", SAME,
     dict(held_before_close=4, held_by_walk=5)),
    ("shared-elide-second-path", [(RECORDS, "        if (v->kind==A1_NATURAL) { access_value", "        if (accesses==5) { put(text,\"a.1(7)\"); v=NULL; continue; }\n        if (v->kind==A1_NATURAL) { access_value")],
     "shared-payload", ("public-projection", 0), 0, "", OTHER, {}),
    ("timing-tuple-x", [(RECORDS, "contributions(l,r,f,p,child->position-1); }", "contributions(l,r,f,p,0); }")], "timing-tuple-clean", ("literal", 0), 0, "", OTHER, {}),
    ("a price with one unit more", [(RUNTIME, "    e->request=(pair_t){sum+n+1,n+1};\n", "    e->request=(pair_t){sum+n+1+(s->op==CASE),n+1};\n")], "mixed/G28", ("case", 0), 0, "", OTHER, {}),
    ("a tag beyond the table", [("program.c", ",3,1,NULL,NULL},", ",4,1,NULL,NULL},")], "mixed/G28", ("entry", 0), 2, "m1 child: Admission shape\n", NOTHING, None),
    ("a tag beyond the count", [("program.c", ",3,1,NULL,NULL},", ",3,2,NULL,NULL},")], "mixed/G28", ("entry", 0), 2, "m1 child: Admission shape\n", NOTHING, None),
    ("a tag at another site", [("program.c", 'LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL}', 'LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,3,1,NULL,NULL}')],
     "mixed/G28", ("entry", 0), 2, "m1 child: Admission shape\n", NOTHING, None),
]


# The hook that a planted growth has in A-1: the line of this kind fails at this growth. Here only the root's event has it.
def growth(kind, at, fresh=False):
    # The buffer of the stop line is kept between events, so a small one may already hold the root's line. `fresh` gives it back first.
    again = "{ free(r->fallback.data); r->fallback.data=NULL; r->fallback.capacity=0; " if fresh else "{ "
    return [("a1.h", "#ifdef A1_FAIL_KIND\n    size_t *witness;", "#define A1_OBSERVE 1\n#define A1_FAIL_KIND %d\n#define A1_FAIL_AT %d\n#ifdef A1_FAIL_KIND\n    size_t *witness;" % (kind, at)),
            (RUNTIME, "    A1_WATCH(&r->fallback,r,1);\n", "    if (!r->im->nodes[e->i].parent) " + again + "A1_WATCH(&r->fallback,r,1); }\n"),
            (RUNTIME, "        A1_WATCH(&record,r,", "        if (!s->parent) A1_WATCH(&record,r,")]


def unsent(number):
    return [(RECORDS, "    if (l->failed || r->transport_stop) return false;\n",
             "    if (l->failed || r->transport_stop) return false;\n    if (r->published==%d) { r->transport_stop=true; return false; }\n" % number)]


# A wrong kind has its own price, and nobody tests its construction, which is 0. A planted unit of it is tested as `form` does,
# and then the record finds an account that no wrong kind has.
WRONG = "    e->request=(pair_t){work,0};\n"
BUILT = [(RUNTIME, WRONG, "    e->request=(pair_t){work,1};\n"),
         (RUNTIME, "    e->deficit.w=a1_short(r->o->work,r->spent.w+work);\n    if (e->deficit.w) { e->state=WORK; return true; }\n    if (!prepare_stop",
          "    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+work),a1_short(r->o->construction,r->spent.c+1)};\n"
          "    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    if (!prepare_stop")]
FORMED, COMPARED = (RUNTIME, "    e->request=(pair_t){sum+n+1,n+1};\n"), ("a1_order.h", "    e->request=(pair_t){e->q.w,2};\n")
WIDTHS = ("12", "21", "22", "23", "32", "45", "47")


def planted(right):
    """The rows price-mut-…, storage-… and io-… whose event is a case or a comparison, and out-return-projection-…"""
    kinds = [("CaseHit", "case", "FWC"), ("NoneHit", "case", "FWC"), ("Nest", "case", "FWC"), *(("compare" + w, "compare", "FWC") for w in WIDTHS),
             *(("compareEdge%d" % k, "compare", "FW") for k in range(4))]
    for name, event, cuts in kinds:
        where, line = FORMED if event == "case" else COMPARED
        unit = {"-1": "-=1", "+1": "+=1"}
        for axis, by, start, output in (("w", "-1", "W", RETURN), ("w", "+1", "F", REFUSAL), ("c", "-1", "C", RETURN), ("c", "+1", "F", REFUSAL)):
            if start in cuts:
                change = [(where, line, line[:-1] + " e->request.%s%s;\n" % (axis, unit[by]))]
                if "Edge" in name:
                    change = BUILT if axis == "c" else [(RUNTIME, WRONG, "    work%s;\n" % unit[by] + WRONG)]
                if change is BUILT:  # the record's own account sees it first: a wrong kind makes nothing
                    yield "price: %s C +1" % name, change, "prices/%s-F" % name, (event, 0), 2, "m1 child: record balance\n", HEAD, None
                    continue
                yield ("price: %s %s %s" % (name, axis.upper(), by), change,
                       "prices/%s-%s" % (name, start), (event, 0), 0, "", output, {})
    full = lambda name: (right["mixed/G28" if name == "G28" else "prices/%s-F" % name, "ordinary"], "mixed/G28" if name == "G28" else "prices/%s-F" % name)
    for name, event in [("CaseHit", "case"), ("NoneHit", "case"), ("Nest", "case"), ("G28", "case"), *((n, e) for n, e, _ in kinds if e == "compare")]:
        text, start = full(name)
        root = (event, sum(r.get("event") == event for r in lines(text)) - 1)
        paid = lines(text)[place(text, root)]
        for at, word in ((1, "first"), (2, "later")):
            yield "storage: %s stop %s" % (name, word), growth(1, at, root[1] > 0), start, root, 4, "m1 child: stop record storage\n", HEAD, {}
            yield "storage: %s paid %s" % (name, word), growth(2, at), start, root, 0, U7 % (paid["site"], paid["committed_prefix_before"]), STOP, {}
    text, start = full("G28")
    inner, whole = ("case", 0), text.count("\n")
    at = place(text, inner)
    failed = lambda n: dict(stdout_transport="failed", sent=1)
    guard = [(RUNTIME, BLOCK, "    block *b=e->box=s->op==CASE?NULL:allocate_block(n);\n")]
    yield "io-refusal-line", [("a1.h", "#ifdef A1_FAIL_KIND\n    size_t *witness;", "#define A1_OBSERVE 1\n#define A1_FAIL_KIND 6\n#define A1_FAIL_AT 1\n#ifdef A1_FAIL_KIND\n    size_t *witness;")], "G28-inner-short", inner, 4, STORAGE, HEAD, {}
    yield "io-paid-send", unsent(at + 1), start, inner, 3, TRANSPORT, HEAD, failed(at)
    yield "io-stop-send", [*guard, *unsent(at + 1)], start, inner, 3, TRANSPORT, HEAD, failed(at)
    yield "io-stop-then-projection-send", [*guard, *unsent(at + 2)], start, inner, 3, TRANSPORT, UNSTOPPED, failed(at)
    yield "io-stop-then-projection-storage", [*guard, PROJECTION], start, inner, 3, STORAGE, UNSTOPPED, {}
    yield "out-return-projection-send", unsent(whole), start, inner, 3, TRANSPORT, UNENDED, failed(at)
    yield "out-return-projection-storage", [PROJECTION], start, inner, 3, STORAGE, UNENDED, {}


U7 = "U7 1 %s PAID %d 1\n"
PROJECTION = (RECORDS, "    A1_WATCH(l,r,4);\n", "    l->failed=true;\n")
# Two edges to one child: tuple(x,x) with x = a.0(0).
TWICE = "            if (s->op==TUPLE) e.box->slot[0]->%s;\n" + CHECKED
PREFLIGHT = [
    ("preflight-missing", [(RUNTIME, "    e->route=FORMING;\n", "    e->route=FORMING;\n    if (s->op==TUPLE) f->cells[r->im->nodes[s->args[1]].dest].box=NULL;\n")], None),
    ("preflight-overflow", [(RUNTIME, CHECKED, TWICE % "refs=SIZE_MAX")], "m1 child: retain overflow\n"),
    ("preflight-bound", [(RUNTIME, CHECKED, TWICE % "refs=SIZE_MAX-1")], "m1 child: retain overflow\n"),
    ("preflight-live", [(RUNTIME, CHECKED, TWICE % "state=DYING")], None),
]
TWINS += [(name, edits, "shared-payload", ("tuple", 0), 2, err, HEAD, None) for name, edits, err in PREFLIGHT]


class Passed:
    """A run whose stream was right, in the shape that a1_form.stopped takes."""
    def __init__(self, text):
        self.records = text.splitlines(keepends=True)


def place(text, what):
    kind, k = what
    return [i for i, r in enumerate(lines(text)) if kind in (r["kind"], r.get("transition"), r.get("event"))][k]


def comparers(text, start):
    """A line of a let is no event, and it may stand before the event at which a guard stops an image. Both comparers must know that."""
    import a1_compare
    import stream_compare as S
    S.stop_record, S.envelopes, S.DEPTH, S.E3_PROFILES = a1_compare.stop_record, a1_compare.envelopes, a1_emit.DEPTH, a1_emit.E3_PROFILES
    raw = text.encode("utf-8").splitlines(keepends=True)
    at = place(text, L1)
    head, paid = b"".join(raw[:at + 1]), json.loads(raw[at + 1])
    before = json.loads(raw[at - 1])["latest_debit"]
    stop = a1_compare.stop_record(paid, before, "memory guard")
    wrong = a1_compare.stop_record(paid, [before[0] + 1, before[1]], "memory guard")
    end, old = S.Ending(start, "ordinary"), dict(start, context=dict(start["context"], descriptors=dict(start["context"]["descriptors"], profile="b3-pair")))
    whole = [end.take(r) for r in raw]
    some, legacy, late, cut = S.Ending(start, "ordinary"), S.Ending(old, "ordinary"), S.Ending(start, "ordinary"), S.Ending(start, "ordinary")
    for r in raw[:at + 1]:
        some.take(r)
    for r in (*raw[:at], raw[-1]):
        late.take(r)
    for r in raw[:at]:
        cut.take(r)
    cut.stop = True
    for what, seen, want in (
            ("the last debit", a1_compare.last_debit(head, len(head)), before),
            ("a guard's stop after a let", a1_compare.violation(head + stop, len(head), text.encode("utf-8")), False),
            ("another record after a let", a1_compare.violation(head + wrong, len(head), text.encode("utf-8")), True),
            ("an expected stream cut short after a let", a1_compare.violation(head + raw[at + 1], len(head), head), False),
            ("the order of a stream with a let", (set(whole), end.complete), ({None}, True)),
            ("a guard's stop, live", S.guard_stop(some.last, raw[at + 1], stop), "memory guard"),
            ("another record, live", S.guard_stop(some.last, raw[at + 1], wrong), None),
            ("a let in an older edition", [legacy.take(r) for r in raw[:at + 1]][-1] is None, False),
            ("a let before any event", S.Ending(start, "ordinary").take(raw[at]) is None, False),
            ("a let after the projection", late.take(raw[at]) is None, False),
            ("a let after a stop", cut.take(raw[at]) is None, False),
            ("an unknown structure", some.take(raw[at].replace(b"let-extension", b"let-extensiom")) is None, False)):
        yield dict(case="comparers: " + what, differ={} if seen == want else dict(seen=str(seen), want=str(want)))


def named(right, start):
    """The check of the names must see each fault in a text, too: here it is planted in a right stream. The live comparer has the same check."""
    import stream_compare as S
    S.E3_PROFILES = a1_emit.E3_PROFILES
    good = right["one-payload-all-tags", "ordinary"]
    count = sum(map(a1_form.formed, lines(good)))
    again = good.replace('["formed",2]', '["formed",1]')
    late = re.sub(r'\["formed",(\d+)\]', lambda m: '["formed",%d]' % (int(m[1]) + (int(m[1]) > 1)), good)
    stage = good.replace('"phase":"Stage","reference":["formed",2]', '"phase":"Stage","reference":["formed",1]', 1)
    member = good.replace(',"phase":"Stage","reference":["formed",1]', ',"interned":false,"phase":"Stage","reference":["formed",1]', 1)
    for what, text, want in (("a right stream", good, False), ("a number twice", again, True), ("a number left out", late, True),
                             ("the wrong number in the Stage alone", stage, True), ("a member interned", member, True)):
        seen = a1_form.misnamed(text), next(filter(None, map(S.Ending(start, "ordinary").take, text.encode("utf-8").splitlines(keepends=True))), None)
        yield dict(case="names: " + what, differ={} if count > 2 and (text == good) != want and list(map(bool, seen)) == [want] * 2 else dict(seen=seen, formed=count))


def limits(name, right):
    """The line of a let is held to the bytes of a record. One byte less than it needs, and it isn't sent."""
    text = right[name, "ordinary"]
    line = text.splitlines(keepends=True)[place(text, L1)]
    size = len(line.encode("utf-8"))
    for limit, code, err, output in ((size, 0, "", SAME), (size - 1, 3, "m1 child: record bytes\n", HEAD)):
        yield ("a let's line of %d bytes at a limit of %d" % (size, limit), [(CASE, "out.limit=A1_RECORD_BYTES;", "out.limit=%d;" % limit)], name, L1, code, err, output, {})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--only", help="only starts with this text in their names, and no twin")
    parser.add_argument("--starts", action="store_true", help="every start, and no twin")
    parser.add_argument("--twins", action="store_true", help="the twins, and only the starts that they need")
    options = parser.parse_args()
    out = options.folder
    out.mkdir()
    began = time.perf_counter()
    build = a1_offer.workshop(out)[0]
    starts, digests, report, waits = {}, {}, [], {}
    needed = {t[2] for t in TWINS} | {"let-in-body", "G28-inner-short", "mixed/G28"}
    picked = lambda name: options.only in name if options.only else name in needed or name.startswith(PLANTED) if options.twins else True
    for name, start, streams in rows():
        if not picked(name):
            continue
        try:
            a1_emit.emit(a1_offer.raw(start), "production")
            starts[name], digests[name] = start, streams
        except ValueError as e:
            waits[name] = str(e)
    want = {k: v for k, v in TABLE["waits"].items() if picked(k)}
    report.append(dict(case="what no image takes yet", differ={} if waits == want else dict(more={k: v for k, v in waits.items() if want.get(k) != v}, less=sorted(set(want) - set(waits)))))
    plans = {(name, mode): [] for name in starts for mode in (("production",) if options.twins else ("production", "development"))}
    right, kinds = {}, Counter()
    with ThreadPoolExecutor(3) as pool:
        made = dict(zip(plans, pool.map(lambda k: build(k[0], starts[k[0]], k[1], []), plans)))
        built = round(time.perf_counter() - began, 1)
        wire = lambda name, observer: a1_emit.prepare(a1_offer.raw(starts[name]), observer)[1]

        def healthy(job):
            (name, mode), observer = job
            code, text, err, live = a1_offer.child(made[name, mode], wire(name, observer))
            differ = {}
            if (code, err) != (0, ""):
                differ["exit"] = [code, err[-200:]]
            if hashlib.sha256(text.encode("utf-8")).hexdigest() != digests[name][observer]["sha256"]:
                differ["stream"] = text[-300:]
            if a1_form.misnamed(text):
                differ["names"] = a1_form.misnamed(text)
            if text:
                differ.update({k: [v, live.get(k)] for k, v in counts(starts[name], lines(text)).items() if live.get(k) != v})
            return dict(case="%s, %s, %s" % (name, mode, observer), differ=differ), text

        jobs = [(k, o) for k in plans for o in OBSERVERS]
        for ((name, mode), observer), (row, text) in zip(jobs, pool.map(healthy, jobs)):
            report.append(row)
            if row["differ"]:
                (out / "bad").mkdir(exist_ok=True)
                (out / "bad" / (hashlib.sha256(row["case"].encode()).hexdigest()[:12] + ".out")).write_text(text, encoding="utf-8", newline="\n")
            else:
                right[name, observer] = text
                if mode == "production" and observer == "ordinary":
                    records = lines(text)
                    kinds["runs"] += 1
                    kinds["return" if "result" in records[-1].get("projection", {}) else "report" if records[-1]["kind"] == "pre-entry" else "cut"] += 1
                    kinds["let-extension"] += sum(r.get("transition") == "let-extension" for r in records)
                    for r in records:
                        if r.get("event") == "case":
                            kinds["case, " + ("paid, " + "a new name" if r["phase"] == "Commit" else "refused, " + r["terminal"]["stop"]["axis"])] += 1

        def twin(row):
            name, edits, start, what, code, err, output, say = row
            differ, good = {}, right.get((start, "ordinary"))
            if good is None:
                return dict(case="twin " + name, differ=dict(base="the start itself is not right"))
            try:
                program = build("twin " + name, starts[start], "development", edits)
            except SystemExit as e:
                return dict(case="twin " + name, differ=dict(build=str(e)[-700:]))
            seen, text, error, live = a1_offer.child(program, wire(start, "ordinary"))
            if seen != code or err is not None and error != err:
                differ["exit"] = [code, seen, error[-200:]]
            at = place(good, what)
            head = "".join(good.splitlines(keepends=True)[:at])
            wanted = {SAME: good, OTHER: good, HEAD: head, NOTHING: "", UNENDED: "".join(good.splitlines(keepends=True)[:-1])}.get(output)
            if output in (STOP, UNSTOPPED):
                wanted = a1_form.stopped(Passed(good.encode("utf-8")), at).decode("utf-8")
                if output == UNSTOPPED:
                    wanted = "".join(wanted.splitlines(keepends=True)[:-1])
            if output in (RETURN, REFUSAL):
                ends = [[k for k in ("result", "stop") if k in lines(t)[-1].get("projection", {})] for t in (good, text)] if text else [[], []]
                if ends != ([["stop"], ["result"]] if output == RETURN else [["result"], ["stop"]]) or not text.startswith(head):
                    differ["ending"] = ends
            if wanted is not None and (text == wanted) == (output == OTHER):
                spot = next((i for i, (a, b) in enumerate(zip(text, wanted)) if a != b), min(len(text), len(wanted)))
                differ["output"] = [spot, wanted[max(0, spot - 60):spot + 160], text[max(0, spot - 60):spot + 160]]
            if output == OTHER and not text.startswith(head):
                differ["head"] = "it differs before the record that this twin is about"
            if say is None:  # a fault or a wrong account: it must be seen
                if code == 0 and live.get("evidence") == "ok" and live.get("pool_acquired") == live.get("pool_released_at_close") and live.get("owners_acquired") == live.get("owners_released"):
                    differ["live"] = live
            else:
                say = dict(say) or dict(evidence="ok", held_before_close=0, held_by_walk=0)
                if say.pop("sent", 0) and live.get("records_published") != text.count("\n") + 1:
                    differ["published"] = live.get("records_published")
                if "held_by_walk" in say and say["held_by_walk"] == 0:
                    say.update({k: live.get(j) for k, j in (("blocks_allocated", "blocks_freed"), ("owners_acquired", "owners_released"), ("pool_acquired", "pool_released_at_close"))})
                differ.update({k: [v, live.get(k)] for k, v in say.items() if live.get(k) != v})
            return dict(case="twin " + name, differ=differ)

        if not options.twins:  # what a broken twin can't take away
            (out / "starts.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        twins = []
        if not options.only and not options.starts:
            twins = [*TWINS, *planted(right), *limits("let-in-body", right)] if len(right) == len(starts) * len(OBSERVERS) else TWINS
        report += pool.map(twin, twins)
        if ("let-in-body", "ordinary") in right:
            report += comparers(right["let-in-body", "ordinary"], starts["let-in-body"])
        if ("one-payload-all-tags", "ordinary") in right:
            report += named(right, starts["one-payload-all-tags"])
    failed = [r["case"] for r in report if r["differ"]]
    summary = dict(seconds=[built, round(time.perf_counter() - began, 1)], images=len(plans) + len(twins), starts=len(starts), runs=len(jobs), waits=dict(Counter(waits.values())),
                   twins=len(twins), in_production=dict(sorted(kinds.items())), failed=len(failed))
    (out / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in [r for r in report if r["differ"]][:30]:
        print("BAD", ascii(json.dumps(r, ensure_ascii=False))[:1000])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

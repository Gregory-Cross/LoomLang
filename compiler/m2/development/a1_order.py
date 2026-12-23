"""The comparison of two naturals (S3 A09 to A11) against the reference evaluator's streams. python -B a1_order.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. a1_order.json has the starts, as documents of a3a-pair, and for each observer, as
`reference`, the SHA-256 of the evaluator's whole stream. An image must print just that stream. (`expected` is older: it is for a run without the
reader of E3.)
A run here is no pass of a frozen row.
The twins are images whose runtime has an edited text. What they must print is made here from a stream that has passed.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_emit
import a1_form
import a1_offer

ROWS = {r["name"]: r for r in json.loads((HERE / "a1_order.json").read_bytes())}
OBSERVERS = ("ordinary", "linked-exact")
ORDER, RUNTIME, RECORDS = "a1_order.h", "m1_runtime.c", "m1_records.c"


def below(value):
    """The labels in the slots of a pool entry."""
    return {"tuple": lambda: value[1], "case": lambda: value[4:]}.get(value[0], list)() if type(value) is list else []


def counts(start, records):
    """The live record of a run that gave everything back, from the pool and the paid events. A pool block has one hold and one for each slot.
    Entries of one content are one block, and the profile's own two constants are blocks too."""
    pool = start["pool"]
    waiting = [start["admissions"][h] for h in start.get("offered", start["admissions"])] + start.get("builtin_pool", [])
    waiting += [s[1] for f in start["program"]["definitions"].values() for s in f["sites"].values() if s[0] == "literal"]
    reached = set()
    while waiting:
        label = waiting.pop()
        if label not in reached:
            reached.add(label)
            waiting += below(pool[label])
    numbers, content = {}, {}  # each content once, a value after those in its slots

    def number(kind, parts):
        return numbers.setdefault((kind, *parts), len(numbers))
    number("case", ("option", 0, number("tuple", ())))
    todo = sorted(reached)
    while todo:
        label, value = todo[-1], pool[todo[-1]]
        missing = [k for k in below(value) if k not in content]
        if missing:
            todo += missing
            continue
        todo.pop()
        inner = [content[k] for k in below(value)]
        content[label] = (number("tuple", inner) if type(value) is list and value[0] == "tuple" else number("case", (value[1], value[3], *inner))
                          if type(value) is list and value[0] == "case" else number("natural", (int(value[2][::-1], 2) if type(value) is list else value,)))
    slots = sum(len(k) - 1 if k[0] == "tuple" else k[0] == "case" for k in numbers)
    blocks = len(numbers)
    owners = made = 0
    for r in records:
        owners += r.get("transition") == "analysis-select" and r["selection"]["kind"] != "else"  # an arm's variable, or the none of the analysis itself
        owners += len(r["selected"]["substitution"]) if r.get("transition") == "rule-selection" and "selected" in r else 0  # the variables of a chosen head
        if r["kind"] != "private-event" or r["phase"] != "Commit":
            continue
        shown = r["fragments"][-1]["publication"]
        fresh = a1_form.formed(r)
        owners += (r["event"] != "call") + (len(shown.get("slots", ())) if fresh else 0)
        made += fresh
    return a1_form.balanced(blocks + slots, owners, blocks + made)


def lines(text):
    return [json.loads(x) for x in text.splitlines()]


TOLD = (RECORDS, "    if (e->before) P(\"null\"); else amount(l,e->request,e->unknown_c);",
        "    if (e->before) N(destination(r,f,p->args[0])->box->width); else amount(l,e->request,e->unknown_c);")
HELD = "    if (STOPPED(e)) return true;\n    size_t number"
TRACE = [(ORDER, HELD, HELD.replace("    size_t", '    fprintf(stderr,"hold\\n");\n    size_t')),
         (ORDER, "    a1_bit(e,position,i,v);\n", '    fprintf(stderr,"%u %zu\\n",position,i);\n    a1_bit(e,position,i,v);\n')]
WRONG = "    if (x->kind!=A1_NATURAL || y->kind!=A1_NATURAL) return retain_none(r,f,e,x->width+y->width+1);\n"
QUOTED = "    if (!order_quote(x->width,y->width,&e->q))"
BLOCK = "    block *b=e->box=allocate_block(1);\n"
SLOT = "    b->slot[0]=r->none->slot[0];\n"
SHORT = "    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n"
EARLY = (ORDER, SHORT, SHORT.replace("{ e->state", "{ ++r->formed; e->state"))
SAME, OTHER, LATER, STOP = "the stream", "another stream", "another stream, but the same first comparison", "a stop"
# name, edits, start, exit, stderr, what is printed. A traced image writes the hold and each digit, position and index, to stderr.
TWINS = [
    ("traced: from the highest digit down, only under the hold, and not after a difference", TRACE, "cmp-4-7-F", 0, "hold\n1 2\n2 2\n1 1\n2 1\n", SAME),
    ("traced: every digit of equal naturals", TRACE, "cmp-2-2-F", 0, "hold\n1 1\n2 1\n1 0\n2 0\n", SAME),
    ("traced: no digit if the widths differ", TRACE, "cmp-3-2-F", 0, "hold\n1 1\n2 1\n1 0\n2 0\n", SAME),
    ("traced: no digit at other widths", TRACE, "cmp-1-2-F", 0, "hold\n", SAME),
    ("traced: no digit if work is short", TRACE, "cmp-4-7-W", 0, "", SAME),
    ("traced: no digit if only the construction is short", TRACE, "cmp-4-7-C", 0, "", SAME),
    ("traced: no digit before the quote", TRACE, "before-wide", 0, "", SAME),
    *(("traced: no digit at a wrong kind, " + n, TRACE, "wrong-%s-F" % n, 0, "", SAME) for n in ("tuple-nat", "nat-tuple", "tuple-tuple", "empty-nat")),
    ("a digit before the hold", [*TRACE, (ORDER, QUOTED, "    (void)order_digit(e,1,0);\n" + QUOTED)], "cmp-4-7-W", 0, "1 0\n", SAME),
    ("a digit at a wrong kind", [*TRACE, (ORDER, WRONG, "    if (x->kind!=y->kind) (void)order_digit(e,x->kind==A1_NATURAL?1:2,0);\n" + WRONG)],
     "wrong-nat-tuple-F", 0, "1 0\n", SAME),
    ("a wrong kind gives an order", [(ORDER, WRONG, "")], "wrong-nat-tuple-F", 0, "", OTHER),
    ("compare-invert", [(ORDER, "number=v<w?A1_LESS:A1_GREATER;", "number=v<w?A1_GREATER:A1_LESS;")], "cmp-4-7-F", 0, "", OTHER),
    ("less and greater by width are exchanged", [(ORDER, "x->width<y->width?A1_LESS:x->width>y->width?A1_GREATER:", "x->width<y->width?A1_GREATER:x->width>y->width?A1_LESS:")],
     "cmp-1-2-F", 0, "", OTHER),
    ("it reads on after a difference", [(ORDER, "        break;\n", "")], "cmp-4-7-F", 0, "", OTHER),
    ("from the lowest digit up", [(ORDER, "i=number==A1_EQUAL?x->width:0;i-->0;)", "i=0,n=number==A1_EQUAL?x->width:0;i<n;++i)")], "cmp-4-7-F", 0, "", OTHER),
    ("the two operands swapped", [(ORDER, "*x=e->x=t->box,*y=e->y=u->box;", "*x=e->x=u->box,*y=e->y=t->box;")], "cmp-4-7-F", 0, "", OTHER),
    ("position 2 before position 1", [(ORDER, "        unsigned v=order_digit(e,1,i);\n        unsigned w=order_digit(e,2,i);\n",
                                       "        unsigned w=order_digit(e,2,i);\n        unsigned v=order_digit(e,1,i);\n")], "cmp-4-7-F", 0, "", OTHER),
    ("the shortage of construction is not seen", [(ORDER, "a1_short(r->o->construction,r->spent.c+e->request.c)}", "0}")], "cmp-4-7-C", 2, "m1 child: record balance\n", None),
    ("the price has no gamma", [(ORDER, "+(a==b?1+2*m:1)", "+1")], "cmp-4-7-F", 0, "", OTHER),
    ("counted behind the line that makes the block live", a1_form.FORMED_FAULTS["counted behind the line that makes the block live"], "again", 0, "", LATER),
    ("every commit counts", a1_form.FORMED_FAULTS["every commit counts"], "again", 0, "", OTHER),
    ("an equal order gets the old name", a1_form.FORMED_FAULTS["an equal value gets the old name"], "again", 0, "", LATER),
    ("a refused comparison takes no number", [a1_form.COUNTER], "cmp-4-7-C", 0, "formed 0\n", SAME),
    ("a refused comparison takes a number", [a1_form.COUNTER, EARLY], "cmp-4-7-C", 0, "formed 1\n", SAME),
    ("no storage for the digits", [(ORDER, "    if (e->reads.failed && !e->reads.over)", "    if (e->route==ORDERED)")], "cmp-4-7-F", 3, a1_form.GUARD, STOP),
    ("no storage for the block", [(ORDER, BLOCK, "    block *b=e->box=NULL;\n")], "cmp-4-7-F", 3, a1_form.GUARD, STOP),
    ("no room in the count of the empty tuple", [(ORDER, SLOT, SLOT + "    b->slot[0]->refs=SIZE_MAX;\n")], "cmp-4-7-F", 2, "m1 child: retain overflow\n", None),
    ("the empty tuple is dead", [(ORDER, SLOT, SLOT + "    b->slot[0]->state=DYING;\n")], "cmp-4-7-F", 2, None, None),
    ("an order without its hold on the empty tuple", [("a1.h", "|| (e)->route==ORDERED)", "|| false)")], "cmp-4-7-F", 2, "m1 child: dead block builtin empty-tuple in pool, close\n", SAME),
    ("a comparison in edition 2", [("program.c", ",0,3,declared,", ",0,2,declared,")], "cmp-4-7-F", 2, "m1 child: Admission shape\n", None),
]


class Passed:
    """A run whose stream was right, in the shape that a1_form.stopped takes."""
    def __init__(self, text):
        self.records = text.splitlines(keepends=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began = time.perf_counter()
    build = a1_offer.workshop(out)[0]
    plans = {("", name, mode): []
             for name, row in ROWS.items() for mode in ("development", "production")
             if mode == "development" or name.endswith("-F") or "-" not in name}
    plans.update({(twin, name, "development"): edits for twin, edits, name, *_ in TWINS})
    runs, right, report = [], {}, []
    with ThreadPoolExecutor(3) as pool:
        made = dict(zip(plans, pool.map(lambda p: build(" ".join(p[0]), ROWS[p[0][1]]["start"], p[0][2], p[1]), plans.items())))
        built = round(time.perf_counter() - began, 1)

        def run(key, observer):
            return a1_offer.child(made[key], a1_emit.prepare(a1_offer.raw(ROWS[key[1]]["start"]), observer)[1])

        def healthy(job):
            (_, name, mode), observer = job
            code, text, err, live = run(*job)
            differ = {}
            if (code, err) != (0, ""):
                differ["exit"] = [code, err[-200:]]
            if hashlib.sha256(text.encode("utf-8")).hexdigest() != ROWS[name]["streams"][observer]["reference"]:
                differ["stream"] = text[-300:]
            if a1_form.misnamed(text):
                differ["names"] = a1_form.misnamed(text)
            want = counts(ROWS[name]["start"], lines(text))
            for k, v in want.items():
                if live.get(k) != v:
                    differ[k] = [v, live.get(k)]
            return dict(case="%s, %s, %s" % (name, mode, observer), differ=differ), text

        jobs = [(k, o) for k in plans if not k[0] for o in OBSERVERS]
        for (key, observer), (row, text) in zip(jobs, pool.map(healthy, jobs)):
            report.append(row)
            if not row["differ"]:
                right[key[1], observer] = text

        def twin(row):
            name, _, start, code, err, output = row
            seen, text, error, live = run((name, start, "development"), "ordinary")
            differ, good = {}, right.get((start, "ordinary"))
            if good is None:
                return dict(case="twin " + name, differ=dict(base="the start itself is not right"))
            if seen != code or err is not None and error != err:
                differ["exit"] = [code, seen, error[-200:]]
            at = next(i for i, r in enumerate(lines(good)) if r.get("event") == "compare")
            head = "".join(good.splitlines(keepends=True)[:at])
            if output == STOP:
                want = a1_form.stopped(Passed(good.encode("utf-8")), at).decode("utf-8")
            else:
                want = head if output is None else good
            if name == "a comparison in edition 2":
                want = ""
            if (text == want) == (output in (OTHER, LATER)):
                spot = next((i for i, (a, b) in enumerate(zip(text, want)) if a != b), min(len(text), len(want)))
                differ["output"] = [spot, want[spot - 60:spot + 160], text[spot - 60:spot + 160]]
            if output == OTHER and not text.startswith(head):
                differ["head"] = "it differs before the comparison"
            if output == LATER and not text.startswith("".join(good.splitlines(keepends=True)[:at + 1])):
                differ["head"] = "the first comparison differs"
            whole = live.get("evidence") == "ok" and live.get("held_before_close") == 0
            if code != 2 and not whole:
                differ["live"] = live
            return dict(case="twin " + name, differ=differ)

        report += pool.map(twin, TWINS)
        # What a record before the quote may not show: with it, the two starts would print two streams.
        texts = {}
        for name in ("before-narrow", "before-wide"):
            program = build("told " + name, ROWS[name]["start"], "development", [TOLD])
            texts[name] = a1_offer.child(program, a1_emit.prepare(a1_offer.raw(ROWS[name]["start"]), "ordinary")[1])[1]
        pair = {right.get((n, "ordinary")) for n in texts}
        report.append(dict(case="before the quote the widths don't show", differ={} if len(pair) == 1 and None not in pair and len(set(texts.values())) == 2 else dict(streams=len(pair))))
    failed = [r["case"] for r in report if r["differ"]]
    kinds = {}
    for (name, observer), text in right.items():
        for r in lines(text):
            if r.get("event") == "compare" and observer == "ordinary":
                kind = r["phase"] + " " + r.get("primitive", {}).get("route", "none")
                kinds[kind] = kinds.get(kind, 0) + 1
    summary = dict(seconds=[built, round(time.perf_counter() - began, 1)], images=len(plans) + 2, starts=len(ROWS), runs=len(jobs),
                   twins=len(TWINS) + 1, comparisons=kinds, failed=failed)
    (out / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in report:
        if r["differ"]:
            print("BAD", json.dumps(r, ensure_ascii=False)[:900])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

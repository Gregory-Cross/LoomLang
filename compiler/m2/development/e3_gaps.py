"""Starts for what the frozen set of E3 leaves untested, held against an evaluator, against compiled programs, or both.

python -B e3_gaps.py --evaluator PATH [--only NAME ...]                    an evaluator with the command line of reference/ocaml
python -B e3_gaps.py NEW_FOLDER [--evaluator PATH] [--only NAME ...]       compiled programs too; hold the shared build and run slots and the memory cap

The set in editions/E3/tests is frozen, so these starts stand here. NAME may have * and ? in it. A selection that takes nothing is an error.

e3_gaps.json has in `rows` for each start: why it is there, the start, for each observer the exit and the SHA-256 of the evaluator's whole stream, and
its `sources` beside the evaluator. `writer` and `ev4` are two programs written from the page of edition 4, which keeps these rules; their lines were
turned back into those of edition 3 where E3-h differs, and gave every byte. `rust` is contrib/evaluator-rust, written from the pages of
edition 3: every byte too. `hand` prices each event from the table of E3-b: the prices, the end and the result. In `records` stand the streams themselves, packed (base64 of xz), but for the
`long` starts, which have only the digest. `own` belongs to a start whose run needs a 65th activation. A compiled program stops itself there
(CONFORMANCE.md, Controlled stack stops), and `own` has the exit and the digests of the stream that it must write then: the evaluator's one under a
stop ordered at that call, under the hold and with the cause "stack guard", with the start's own schedule in the lines. Such a run is INCOMPLETE and
never a match. It is listed by name, and it is a failure at any start without `own`.

Every byte and every exit count, both observers run, and a compiled program must have closed its live account with the counts that its stream gives.
Two kinds of twins must be seen: an answer of the evaluator that is changed after the run, and images whose runtime has an edited text."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import fnmatch
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
OBSERVERS, MODES = ("ordinary", "linked-exact"), ("development", "production")
MATCH, INCOMPLETE = "match", "incomplete"
PLAIN = '"schedule":"no-external-interruption"'

RUNTIME, CASE, ORDER, NUMBERS = "m1_runtime.c", "a1_case.h", "a1_order.h", "m1_admission.c"
WORK_FIRST = "    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }"
OTHER_FIRST = WORK_FIRST.replace("e->deficit.w?WORK:CONSTRUCTION", "e->deficit.c?CONSTRUCTION:WORK")
AFTER = "\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);"
# name, edits, the starts that must see it
TWINS = [
    ("the check of work comes before the stop before the quote", [(RUNTIME, "    if (scheduled(r,i)) {\n        /* The visit counts.", "    if (scheduled(r,i) && a1_at_least(r->o->work,r->spent.w+1)) {\n        /* The visit counts.")],
     ("before-lacks-work-local", "before-lacks-work-literal", "before-lacks-work-call")),
    ("construction before work, tuple and case", [(RUNTIME, WORK_FIRST + AFTER, OTHER_FIRST + AFTER)], ("both-short-tuple", "both-short-case")),
    ("construction before work, length", [(RUNTIME, WORK_FIRST + AFTER.replace("(n)", "(0)"), OTHER_FIRST + AFTER.replace("(n)", "(0)"))], ("both-short-length",)),
    ("construction before work, comparison", [(ORDER, "e->state=e->deficit.w?WORK:CONSTRUCTION;", "e->state=e->deficit.c?CONSTRUCTION:WORK;")], ("both-short-compare", "both-short-compare-widths")),
    ("construction before work, sum and difference", [(RUNTIME, "    if (e->deficit.w) {\n        e->state=WORK;\n#ifdef A1_PLANT_A5", "    if (e->deficit.w && !a1_short(r->o->construction,r->spent.c+e->q.lo)) {\n        e->state=WORK;\n#ifdef A1_PLANT_A5")],
     ("both-short-add", "both-short-sub")),
    ("the stop under the hold comes before both checks, tuple and case", [(RUNTIME, WORK_FIRST + AFTER, WORK_FIRST.replace("(e->deficit.w || e->deficit.c)", "((e->deficit.w || e->deficit.c) && !HOLDS(r,e->i))") + AFTER)],
     ("hold-lacks-work-tuple", "hold-lacks-construction-tuple", "hold-lacks-work-case", "hold-lacks-construction-case")),
    ("the stop after the commit comes before the check of work", [(RUNTIME, "if (e.state==PAID && due(r,i,\"commit\"))", "if ((e.state==PAID || e.state==WORK) && due(r,i,\"commit\"))")], ("commit-lacks-work-local",)),
    ("the stop under the hold comes before the check of construction, sum and difference", [(RUNTIME, "if (e->deficit.c) { e->state=CONSTRUCTION; return true; }", "if (e->deficit.c && !HOLDS(r,e->i)) { e->state=CONSTRUCTION; return true; }")],
     ("hold-lacks-construction-add", "hold-lacks-construction-sub")),
    ("a payment does not pass a let on its way to an argument", [(RUNTIME, "|| (s->position==2 && r->im->nodes[s->parent].op==LET)))", "))")], ("let-as-argument", "let-in-let-as-argument", "sum-in-a-let-as-second-argument")),
    ("the origin of a bare none is lost at the let", [(CASE, "t->bound=r->prefix;\n    return true;", "t->bound=r->prefix; t->origin=(producer){0};\n    return true;")], ("bare-none-in-let-in-tuple", "bare-none-in-let-as-argument")),
    ("no test of the depth", [(RUNTIME, "!tail && f->level==A1_DEPTH", "!tail && f->level==SIZE_MAX")], ("levels-65",)),
    ("the test of the depth one level early", [(RUNTIME, "!tail && f->level==A1_DEPTH", "!tail && f->level==A1_DEPTH-1")], ("levels-64",)),
    ("a call in last place is tested for its depth too", [(RUNTIME, "s->op==CALL && !tail && f->level", "s->op==CALL && (tail || !tail) && f->level")], ("jump-at-level-64",)),
    ("the level grows at a jump", [(RUNTIME, "    f->number=r->activation;\n    f->bound", "    f->number=r->activation; ++f->level;\n    f->bound")], ("jumps-64-with-calls",)),
    ("every set of arguments has its places at the front", [(RUNTIME, "*a=(argument_set){f->number,site,r->used};", "*a=(argument_set){f->number,site,0};")], ("call-as-second-argument",)),
    ("the number of formed values doesn't grow", [(RUNTIME, "if (e->box->state==PRIVATE) ++r->formed;", "if (e->box->state==PRIVATE && !r->formed) ++r->formed;")], ("formed-twice-tuple", "formed-twice-sum", "computed-zeros-beside-the-pool-zero")),
    ("the origin of a bare none is kept at the return", [(RUNTIME, "    t->origin=(producer){0}; /* for the caller", "    /* for the caller")], ("call-that-ends-in-a-bare-none",)),
    ("the arguments of a jump land in the other order", [(RUNTIME, "*from=argument(r,f,s,j),*to=f->cells+j;", "*from=argument(r,f,s,j),*to=f->cells+s->arity-1-j;")], ("jump-with-two-arguments",)),
    ("the payer of a jump's argument is the new activation", [(RUNTIME, "        t->payer=t->activation;\n#endif\n        t->activation=r->activation;", "        t->payer=r->activation;\n#endif\n        t->activation=r->activation;")], ("jump-into-rules",)),
    ("no carry from one word to the next", [(NUMBERS, "carry=v>>32;", "carry=v>>63;")], ("carry-over-32-digits",)),
    ("no borrow from one word to the next", [(NUMBERS, "borrow=a<limb(y,i)+borrow;", "borrow=0;")], ("borrow-over-32-digits",)),
    ("the sample is taken at every visit of its site", [(RUNTIME, " &&\n        clamped(r->o->select_visit)==r->im->visits[e->i]) {", ") {")], ("sample-of-the-second-visit",)),
    ("an ordered stop has the tool's own cause", [(RUNTIME, "e.state=AFTER; e.cause=r->o->stop_cause;", "e.state=AFTER;")], ("stack-guard-ordered-at-call-commit",)),
]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def verdict(row, observer, code, out, err, live=None, due=None):
    """MATCH, INCOMPLETE or what is wrong. `live` and `due` are the live record of a compiled run and what its stream makes of it."""
    account = {k: [v, live.get(k)] for k, v in (due or {}).items() if live.get(k) != v}
    if (code, digest(out), err) == (*row[observer], ""):
        return MATCH if not account else "the account: %s" % account
    own = row.get("own")
    if live is not None and own and (code, digest(out), err) == (own["exit"], own[observer], own["words"]):
        return INCOMPLETE if not account else "the account of its own stop: %s" % account
    if live is not None and b'"stop":{"cause":"stack guard"}' in out[out[:-1].rfind(b"\n") + 1:]:
        return "it stopped itself for its depth, and not as `own` says"
    return "exit %s, %d bytes, %s: %s" % (code, len(out), "other bytes" if digest(out) != row[observer][1] else "the right bytes", (err or out[-200:].decode("utf-8", "replace"))[-300:])


def evaluated(path, start, observer):
    raw = json.dumps(start, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    p = subprocess.run([str(path), start["batch"] + "/" + start["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")


# How an answer of the evaluator is spoilt; each must be seen at every start and observer
SPOILT = {
    "another exit": lambda c, out, err: (c + 1, out, err),
    "one digit of the last price": lambda c, out, err: (c, bytes([*out[:-3], out[-3] ^ 1, *out[-2:]]), err),
    "without its last line": lambda c, out, err: (c, out[:out[:-1].rfind(b"\n") + 1], err),
    "one line feed more": lambda c, out, err: (c, out + b"\n", err),
    "a word on standard error": lambda c, out, err: (c, out, "x"),
}


def ask_evaluator(path, rows, records):
    report = []
    for n, r in rows.items():
        for o in OBSERVERS:
            got = evaluated(path, r["start"], o)
            seen = verdict(r, o, *got)
            differ = {} if seen == MATCH else dict(seen=seen)
            if (n, o) in records and records[n, o] != got[1]:
                at = next((i for i, (a, b) in enumerate(zip(records[n, o], got[1])) if a != b), min(len(records[n, o]), len(got[1])))
                differ["first difference"] = [records[n, o][max(0, at - 60):at + 40].decode("utf-8", "replace"), got[1][max(0, at - 60):at + 40].decode("utf-8", "replace")]
            report.append(dict(case="evaluator, %s, %s" % (n, o), differ=differ))
            if not differ:
                unseen = [k for k, spoil in SPOILT.items() if verdict(r, o, *spoil(*got)) == MATCH]
                other = OBSERVERS[1 - OBSERVERS.index(o)]
                unseen += ["the other observer's"] if verdict(r, other, *got) == MATCH else []
                report.append(dict(case="twins of the answer, %s, %s" % (n, o), differ=dict(unseen=unseen) if unseen else {}))
        if "own" in r:       # where the stream of the compiled program's own stop comes from
            start = json.loads(json.dumps(r["start"]))
            start["context"]["schedule"] = dict(selection=r["own"]["call"], after="hold", cause="stack guard")
            there = ('"schedule":' + json.dumps(start["context"]["schedule"], sort_keys=True, separators=(",", ":"))).encode()
            for o in OBSERVERS:
                out = evaluated(path, start, o)[1].replace(there, PLAIN.encode())
                report.append(dict(case="evaluator, own stop of %s, %s" % (n, o), differ={} if digest(out) == r["own"][o] else dict(seen=digest(out))))
    return report


def ask_programs(folder, rows, everything):
    sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
    import a1_emit
    import a1_form
    import a1_offer
    import a1_order
    build = a1_offer.workshop(folder)[0]
    # One image serves every offer with its subject: the grant, the schedule and the selection belong to the offer.
    raw = {n: a1_offer.raw(r["start"]) for n, r in rows.items()}
    wire = {(n, o): a1_emit.prepare(raw[n], o)[1:3] for n in rows for o in OBSERVERS}
    subject = {n: wire[n, OBSERVERS[0]][1]["subject"] for n in rows}
    first = {}
    for n in rows:
        first.setdefault(subject[n], n)

    def judged(program, n, o):
        code, text, err, live = a1_offer.child(program, wire[n, o][0])
        try:
            lines = [json.loads(x) for x in a1_offer.split(text)]
            # A report before the entry comes before the pool is made.
            due = a1_form.balanced(0, 0, 0) if lines[-1]["kind"] == "pre-entry" else a1_order.counts(rows[n]["start"], lines)
        except (ValueError, KeyError, IndexError):
            due = dict(evidence="a stream that can be read")
        seen = verdict(rows[n], o, code, text.encode("utf-8"), err, live, due)
        names = a1_form.misnamed(text) if seen in (MATCH, INCOMPLETE) else None
        return "the names: %s" % names if names else seen
    twins = [t for t in TWINS if everything or set(t[2]) & set(rows)]
    with ThreadPoolExecutor(3) as pool:
        plans = [(n, mode) for n in first.values() for mode in MODES]
        made = dict(zip(plans, pool.map(lambda p: build(" ".join(p), rows[p[0]]["start"], p[1], []), plans)))
        jobs = [(n, mode, o) for n in rows for mode in MODES for o in OBSERVERS]
        seen = dict(zip(jobs, pool.map(lambda j: judged(made[first[subject[j[0]]], j[1]], j[0], j[2]), jobs)))
        report = [dict(case="%s, %s, %s" % j, differ={} if s == (INCOMPLETE if "own" in rows[j[0]] else MATCH) else dict(seen=s)) for j, s in seen.items()]
        stopped = sorted({j[0] for j, s in seen.items() if s == INCOMPLETE})

        def twin(row):
            name, edits, names = row
            unseen = {}
            for n in names:
                if n in rows:
                    o = OBSERVERS[name.startswith("the sample")]  # only linked-exact has one
                    s = judged(build("twin %s, %s" % (name, n), rows[n]["start"], "development", edits), n, o)
                    if s == seen[n, "development", o]:
                        unseen[n] = s
            return dict(case="twin " + name, differ=unseen)
        report += pool.map(twin, twins)
    return report, dict(images=len(plans), runs=len(jobs), runtime_twins=len(twins), incomplete=stopped)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--evaluator", type=Path, help="an evaluator to hold against the starts")
    parser.add_argument("--only", nargs="+", metavar="NAME", help="only these starts; * and ? may stand in a name")
    options = parser.parse_args()
    if not (options.folder or options.evaluator):
        parser.error("name a new folder, an evaluator or both")
    table = json.loads((HERE / "e3_gaps.json").read_bytes())
    everything = {r["start"]["start"]: r for r in table["rows"]}
    records = {(n, o): text.encode("utf-8") for n, o, text in json.loads(lzma.decompress(base64.b64decode(table["records"])))}
    wrong = [n for n, r in everything.items() for o in OBSERVERS if ((n, o) not in records) != r.get("long", False) or (n, o) in records and digest(records[n, o]) != r[o][1]]
    if wrong or not everything or len(everything) != len(table["rows"]):
        raise SystemExit("e3_gaps.json contradicts itself: %s" % (wrong[:5] or "a name stands twice or there is no start"))
    rows = {n: r for n, r in everything.items() if not options.only or any(fnmatch.fnmatchcase(n, p) for p in options.only)}
    idle = [p for p in options.only or () if not any(fnmatch.fnmatchcase(n, p) for n in everything)]
    if idle or not rows:
        raise SystemExit("no start has the name %s" % ", ".join(idle))
    began, report, more = time.perf_counter(), [], {}
    if options.folder:
        options.folder.mkdir()
    if options.evaluator:
        report += ask_evaluator(options.evaluator.resolve(strict=True), rows, records)
    if options.folder:
        there, more = ask_programs(options.folder.resolve(), rows, not options.only)
        report += there
    failed = [r["case"] for r in report if r["differ"]]
    summary = dict(seconds=round(time.perf_counter() - began, 1), starts=len(rows), of=len(everything), cases=len(report), evaluator=bool(options.evaluator), **more, failed=failed)
    if options.folder:
        (options.folder / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in report:
        if r["differ"]:
            print("BAD", json.dumps(r, ensure_ascii=False)[:900])
    print(json.dumps(summary))
    return int(bool(failed) or not report)


if __name__ == "__main__":
    sys.exit(main())

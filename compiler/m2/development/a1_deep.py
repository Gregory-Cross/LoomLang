"""Programs of edition 3 with more open calls than 64, against the evaluator's streams.
python -B a1_deep.py NEW_FOLDER [--starts | --twins]     hold the build and run slots and the memory cap

An image of edition 3 has a limit of its own, that a1_bundle.deepest computes from its frames. Here the limit is given with each row of a1_deep.json, so that
the rows don't move with a compiler. A row has the SHA-256 of the evaluator's stream for each observer. If the limit is below the run's greatest number of
open frames (`frames`), it is the stream up to the first call that doesn't fit, with the records of a stop that a1_compare.py makes from it.
The twins are images with a fault in what only a deep run needs: each must print something else, or refuse."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import functools
import hashlib
import json
from pathlib import Path
import sys
import threading

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_bundle
import a1_emit
import a1_offer

ROWS = json.loads((HERE / "a1_deep.json").read_bytes())
RUNTIME, RECORDS, RULES, ANALYSIS = "m1_runtime.c", "m1_records.c", "a1_rules.h", "a1_analysis.h"
GUARD = "f->level==A1_DEPTH"
# name, edit, row
TWINS = [
    ("the limit is 64 again", (RUNTIME, GUARD, "f->level==64"), "lets, one call to spare"),
    ("the limit comes one call late", (RUNTIME, GUARD, "f->level==A1_DEPTH+1"), "lets, one call too many"),
    ("the limit comes one call early", (RUNTIME, GUARD, "f->level==A1_DEPTH-1"), "lets, exactly"),
    ("a release doesn't say where a ticket is free", (RUNTIME, "    if (c->index<r->low) r->low=c->index;\n", ""), "a tree, exactly"),
    ("a search of the rules begins above a free ticket", (RULES, "k=0,j,at=r->low,", "k=0,j,at=im->capacity,"), "rules"),
    ("a selection begins above a free ticket", (ANALYSIS, "to=s->dest,at=r->low;", "to=s->dest,at=im->capacity;"), "arms"),
    ("the way down leaves the innermost frame out", (RECORDS, "        if (frame==f) break;\n", "        if (frame==f || frame->inner==f) break;\n"), "everything waits"),
    ("the way down leaves the entry out", (RECORDS, "    for (;;frame=frame->inner) {\n", "    if (frame!=f) frame=frame->inner;\n    for (;;frame=frame->inner) {\n"), "the entry waits too"),
    ("a frame keeps its first link", (RECORDS, "frame->caller->inner=(activation *)frame;", "if (!frame->caller->inner) frame->caller->inner=(activation *)frame;"), "the entry waits too"),
    ("a form that waits hides the next one below it", (RECORDS, "nodes+q->parent!=above", "!above"), "everything waits"),
    ("a frame waits at the last call, not at its own", (RECORDS, "A1_WAITING(frame->inner))", "f->call)"), "everything waits"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--starts", action="store_true")
    parser.add_argument("--twins", action="store_true")
    args = parser.parse_args()
    args.folder.mkdir()
    build, _ = a1_offer.workshop(args.folder)
    plain = a1_bundle.bundle

    limit_lock = threading.Lock()

    def seen(row, mode, observer, edits=()):
        with limit_lock:  # build asks a1_bundle for the text of the program at its start
            a1_bundle.bundle = functools.partial(plain, depth=row["limit"])
            try:
                program = build(row["name"] + observer + str(edits), row["start"], mode, list(edits))
            finally:
                a1_bundle.bundle = plain
        code, text, err, live = a1_offer.child(program, a1_emit.prepare(a1_offer.raw(row["start"]), observer)[1])
        closed = live.get("held_before_close") == live.get("held_by_walk") == live.get("backstop_releases") == 0 and live.get("blocks_allocated") == live.get("blocks_freed") and live.get("evidence") == "ok"
        return [code, hashlib.sha256(text.encode("utf-8")).hexdigest(), err, closed]

    def start(job):
        row, mode, observer = job
        got = seen(row, mode, observer)
        return dict(case="%s, %s, %s" % (row["name"], mode, observer), ok=got == [0, row["streams"][observer], "", True], seen=got)

    def twin(job):
        name, edit, where = job
        row = next(r for r in ROWS if r["name"] == where)
        got = seen(row, "production", "ordinary", [edit])
        return dict(case="twin: " + name, ok=got[:2] != [0, row["streams"]["ordinary"]], seen=got)
    jobs = [] if args.twins else [(start, (r, m, o)) for r in ROWS for m in ("production", "development") for o in ("ordinary", "linked-exact")]
    jobs += [] if args.starts else [(twin, t) for t in TWINS]
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda j: j[0](j[1]), jobs))
    failed = [r for r in rows if not r["ok"]]
    (args.folder / "report.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(json.dumps(dict(rows=len(rows), starts=len(ROWS), twins=len(TWINS), failed=failed)))
    return 1 if failed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())

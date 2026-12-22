"""The text of the digits that an event has read keeps the limit of a record. python -B a1_log.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. `add`, `sub` and `compare` write each digit that they read into a buffer, with the name
of the operand in each entry. So a long name needs much more storage than its start has bytes. The images here report the length and the size of
that buffer after each such event. The expected lengths come from the rule for one entry, written here by hand. A comparison is a `sub` whose
occurrence begins with c, turned after the reader by this process alone, as in a1_order.py. A twin is an image whose runtime has an edited text.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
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
import calls

LIMIT, SIZE = 4000000, 1 << 22  # of the text, and of its buffer, which doubles from 256
RUNTIME, RECORDS, ORDER = "m1_runtime.c", "m1_records.c", "a1_order.h"
END = "    free(record.data); free(e.reads.data);\n"
TRACE = (RUNTIME, END, '    if (e.reads.capacity) fprintf(stderr,"log %zu %zu\\n",e.reads.length,e.reads.capacity);\n' + END)
EDITION = ("program.c", ",0,2};", ",0,3};")
resolve = calls.resolve


def turned(written):
    definitions, nodes, order = resolve(written)
    return definitions, tuple(replace(n, op="compare") if n.op == "sub" and n.occ.startswith("c") else n for n in nodes), order


def start(op, x, y, name, work=10 ** 9, construction=10 ** 9):
    root = "c0" if op == "compare" else "n0"
    sites = {root: ["sub" if op == "compare" else op, "n1", "n2"], "n1": ["literal", name + "x"], "n2": ["literal", name + "xy"[x != y]]}
    return a1_offer.start({"o": 0, name + "xy"[x != y]: y, name + "x": x}, dict(d0=a1_offer.tree(root=root, **sites)), grant=dict(W=work, C=construction),
                          select=("d0", root, 1), profile="a2-pair")


def length(op, x, y, name):
    """Bytes of the whole text. add and sub read every digit of both, compare the pairs from the highest down to the first difference."""
    a, b = x.bit_length() or 1, y.bit_length() or 1
    if op == "compare":
        first = (x ^ y).bit_length() - 1 if x != y else 0
        read = [(i, p) for i in range(first, a) for p in (1, 2)] if a == b else []
    else:
        read = [(i, 1) for i in range(a)] + [(i, 2) for i in range(b)]
    each = len('{"digit":0,"index":,"position":0,"reference":""}') + len(name) + 1 + (len(',"sweep":"compare"') if op == "compare" else 0)
    return sum(each + len(str(i)) for i, _ in read) + max(len(read) - 1, 0)


LONG = "L" * 98277  # with it an offer of 100,000 bytes has two operands of 2730 digits
FULL, WIDE = (1 << 100) - 1, (1 << 2730) - 1
PASSES, BYTES, STORAGE = (0, ""), (3, "m1 child: record bytes\n"), (3, "m1 child: record storage\n")
# name, start, ending, records printed: the entry, two literals, then the event and the projection, unless the run ends before them
STARTS = {}
for _op in ("add", "sub", "compare"):
    STARTS.update({
        _op + " short": ((_op, FULL, FULL, "s"), PASSES, 5),
        _op + " over": ((_op, FULL, FULL, LONG), BYTES, 3),
        _op + " far over": ((_op, WIDE, WIDE, LONG), BYTES, 3),
        # The digits fit, the record that holds them doesn't: the same ending as before the limit.
        _op + " just under": ((_op, (1 << 20) - 1, (1 << 20) - 1, "L" * 97000), BYTES, 3)})
STARTS.update({
    "add over, no construction": (("add", FULL, FULL, LONG, 10 ** 9, 0), BYTES, 3),
    "sub over, no construction": (("sub", FULL, FULL, LONG, 10 ** 9, 0), BYTES, 3),
    "compare over, no construction": (("compare", FULL, FULL, LONG, 10 ** 9, 0), PASSES, 5),  # it is refused before a digit is read
    "add over, no work": (("add", FULL, FULL, LONG, 3, 9), PASSES, 5),
    "compare differs at once": (("compare", FULL, FULL ^ (1 << 98), LONG), PASSES, 5),
    "compare, other widths": (("compare", FULL, 1, LONG), PASSES, 5)})
NOLIMIT = (RECORDS, "    l->limit=A1_RECORD_BYTES; /*", "    /*")
TWINS = [
    ("add without the limit", "add over", [NOLIMIT], BYTES, 3, True),
    ("sub without the limit", "sub over", [NOLIMIT], BYTES, 3, True),
    ("compare without the limit", "compare over", [NOLIMIT], BYTES, 3, True),
    ("the limit has the name of a full store", "add over", [(RUNTIME, '    if (e->reads.over) { r->resource="record bytes"; return false; }\n', "")], STORAGE, 3, False),
    ("a comparison over the limit is a stop after the hold", "compare over", [(ORDER, "e->reads.failed && !e->reads.over", "e->reads.failed")], (3, a1_form.GUARD), 5, False),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began = time.perf_counter()
    calls.resolve = turned
    build = a1_offer.workshop(out)[0]
    jobs = [(n, n, m, [], end, records, False) for n, (_, end, records) in STARTS.items() for m in ("development", "production")]
    jobs += [("twin " + n, s, "development", e, end, records, free) for n, s, e, end, records, free in TWINS]

    def run(job):
        name, key, mode, edits, end, records, free = job
        args = STARTS[key][0]
        document = start(*args)
        program = build(name, document, mode, [TRACE, *edits, *([EDITION] if args[0] == "compare" else [])])
        code, text, err, live = a1_offer.child(program, a1_emit.prepare(a1_offer.raw(document), "ordinary")[1])
        logs = [tuple(map(int, m)) for m in re.findall(r"^log (\d+) (\d+)\n", err, re.M)]
        words = re.sub(r"^log .*\n", "", err, flags=re.M)
        differ, whole = {}, length(*args[:4])
        if (code, words) != end:
            differ["ending"] = [code, words[-200:]]
        if text.count("\n") != records:
            differ["records"] = [records, text.count("\n")]
        reads = whole and not key.endswith("no work") and key != "compare over, no construction"
        if len(logs) != bool(reads):
            differ["logs"] = logs
        for size, room in logs:
            if free:
                right = size == whole > LIMIT and room > SIZE
            else:
                right = room <= SIZE and (size == whole if whole <= LIMIT else LIMIT - len(args[3]) - 100 < size <= LIMIT)
            if not right:
                differ["log"] = [size, room, whole]
        if live.get("evidence") != "ok" or live["blocks_allocated"] != live["blocks_freed"] or live["held_before_close"]:
            differ["live"] = live
        return dict(case="%s, %s" % (name, mode), whole=whole, logs=logs, differ=differ)

    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(run, jobs))
    failed = [r["case"] for r in rows if r["differ"]]
    kept = [room for r in rows if "without the limit" not in r["case"] for _, room in r["logs"]]
    summary = dict(seconds=round(time.perf_counter() - began, 1), starts=len(STARTS), runs=len(jobs) - len(TWINS), twins=len(TWINS), largest_buffer=max(kept),
                   over=sum(r["whole"] > LIMIT and bool(r["logs"]) for r in rows), failed=failed)
    (out / "report.json").write_text(json.dumps(dict(summary, rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        if r["differ"]:
            print("BAD", json.dumps(r)[:700])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

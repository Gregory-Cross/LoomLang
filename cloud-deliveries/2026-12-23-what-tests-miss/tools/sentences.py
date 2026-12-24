"""Repeats ../results/sentences-planted.tsv: plants each fault and asks the set, or the new document that is named beside it.

    python3 sentences.py [sample|none|rest] [NUMBER ...]          (LOOM_TREE, LOOM_EV and LOOM_WORK as for lab.py)

About 6 seconds a row. A line of the output is: part, number, document, as the file says or not.
"""
import json, sys
from pathlib import Path
import build as B, lab


def new_document(name, kept={}):
    """the list for lab.seen_by that holds the one document `name` of ../docs"""
    if not kept:
        for p in sorted((Path(__file__).resolve().parent.parent / "docs").glob("*.py")):
            B.DOCS.clear(); exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), {**vars(B), "__name__": "documents"}); kept.update((d[0]["start"], d) for d in B.DOCS)
    B.DOCS[:] = [kept[name]]; r = B.make(str(lab.EV / "evaluator"))[0]
    return lab.laid("one-" + lab.hashlib.sha256(r[3]).hexdigest()[:16], [(r[0], r[3], None)])


if __name__ == "__main__":
    part = [a for a in sys.argv[1:] if not a.isdigit()]; numbers = {a for a in sys.argv[1:] if a.isdigit()}; bad = 0
    for l in (Path(__file__).resolve().parent.parent / "results/sentences-planted.tsv").read_text(encoding="utf-8").split("\n")[1:-1]:
        kind, no, edits, name, _, count, new, _ = l.split("\t")
        if part and kind not in part or numbers and no not in numbers: continue
        evaluator, words = lab.build(lab.WORK / f"sentences{__import__('os').getpid()}", [lab.replaced(*e) for e in json.loads(edits)])
        if evaluator is None: raise SystemExit(no + ": " + words)
        seen = lab.seen_by(evaluator, lab.e4(), 10 ** 9, 2)
        good = (not seen and (not new or new in lab.seen_by(evaluator, new_document(new)))) if kind == "none" else name in seen and (len(seen) >= 25 if count == "25 or more" else len(seen) == int(count))
        bad += not good; print(kind, no, new or name, "as written" if good else f"NOT as written: {len(seen)} fail", flush=True)
    sys.exit(1 if bad else 0)

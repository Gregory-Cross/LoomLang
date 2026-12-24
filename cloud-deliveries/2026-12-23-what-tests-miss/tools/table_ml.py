"""The list of the 150 faults drawn for the evaluator, from the bank's rows, the judgements below and what the new documents see.
    python3 table_ml.py ROWS.jsonl CLOSED.jsonl > ../results/evaluator.tsv        (the count goes to standard error)
Taken in the order of the draw until each class is full (../RULE.md). A place that a run reaches is taken. One that no run reaches is passed over only with a reason."""
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
JUDGED = json.loads((HERE / "judged_ml.json").read_text(encoding="utf-8"))        # "class n": [cause, words]; the cause "elsewhere" passes a place over
rows = {(r["cls"], r["n"]): r for r in map(json.loads, open(sys.argv[1], encoding="utf-8"))}; closed = {(r["cls"], r["n"]): r["new_documents"] for r in map(json.loads, open(sys.argv[2], encoding="utf-8"))}
CLASSES = ("order", "bound", "field", "name", "price", "case"); FULL = 25; count = collections.Counter(); causes = collections.Counter(); missing = []; taken = collections.Counter()
one = lambda s: " ".join(s.split())[:110]
print("class\tplace in the draw\tfile:line\twritten\tplanted\ttaken\tedition 4's 552 see it\tfirst of them\tedition 3's 434 see it\tcause if unseen\tnew documents that see it\twords")
for c in CLASSES:
    for n in range(max((k[1] for k in rows if k[0] == c), default=-1) + 1):
        if taken[c] == FULL: break
        r = rows.get((c, n))
        if r is None: missing.append(f"{c} {n}"); continue
        head = [c, n, f"{r['file']}:{r['line']}", one(r["old"]), one(r["new"]) or "(nothing)"]
        if "out" in r: count[c, "doesn't compile"] += 1; continue
        cause, words = JUDGED.get(f"{c} {n}", ("", "")); new = closed.get((c, n), []); reached = r["e4n"] or r["e3as4n"] or r.get("reached") and any(r["reached"].values())
        if cause == "elsewhere" or not reached and not cause and r["file"] in ("arithmetic.ml", "driver.ml"):
            print(*head, "passed over", "", "", "", "", "", words or "arithmetic.ml and driver.ml's other modes serve the trial profiles alone", sep="\t"); count[c, "passed over"] += 1; continue
        taken[c] += 1; seen = "30 or more" if r["e4n"] >= 30 else r["e4n"]
        if r["e4n"]: count[c, "seen"] += 1; cause = ""
        elif not cause: missing.append(f"{c} {n} has no judgement ({r['file']}:{r['line']})")
        else: count[c, "unseen"] += 1; causes[cause, "closed" if new else "open"] += 1
        print(*head, "yes", seen, ", ".join(r["e4"][:3]), r["e3n"], cause, f"{len(new)}: " + ", ".join(new[:3]) if new else "", words, sep="\t")
    if taken[c] < FULL: missing.append(f"class {c} has {taken[c]}")
print(dict(taken), file=sys.stderr); print(*(f"{c}: " + ", ".join(f"{k} {count[c, k]}" for k in ("seen", "unseen", "passed over", "doesn't compile")) for c in CLASSES), sep="\n", file=sys.stderr)
print("unseen by cause:", dict((" ".join(k), v) for k, v in causes.items()), file=sys.stderr); print("missing:", missing, file=sys.stderr)

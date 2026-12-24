"""The 895 documents of a4-pair (editions/E4/tests) in compiled programs, against the stored records.
python -B a4_set.py NEW_FOLDER [--set small] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

Each document runs for both observers in both build modes: 3,580 runs. A run is one of
  match          exit 0 and the record of the set, byte for byte
  only reported  the same, but the record is a report before entry
  refused        the compiler refuses the document, or the image does with exit 2, no record and a line `refused: ...`, and so must every evaluator
  no image       the compiler refuses a document that the set admits
  incomplete     the image met a limit: exit 3, and what it wrote are the first lines of the record. This is a failed run and never a match
  DIFFERENT      anything else
a4_set.json names the documents that aren't four matches, with their kind and the words. Any other outcome fails, also a better one: then this list must change."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import lzma
from pathlib import Path
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_emit
import a1_offer

SET = HERE.parent / "editions/E4/tests"
whole = runpy.run_path(str(SET / "run.py"))["whole"]
MODES, OBSERVERS = ("production", "development"), ("ordinary", "linked-exact")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--set", choices=("small", "large"), default="large")
    parser.add_argument("--only", default="", help="documents with this text in their names")
    parser.add_argument("--part", default="1/1", help="K/N: every N-th document, from the K-th on")
    args = parser.parse_args()
    args.folder.mkdir()
    sys.set_int_max_str_digits(0)
    # The set is whole: no document missing, too many or changed, and each file is that of SHA256SUMS.
    wrong = whole(str(SET))
    if wrong:
        raise SystemExit("editions/E4/tests isn't whole: " + "; ".join(wrong[:5]))
    k, n = map(int, args.part.split("/"))
    small = {r["name"] for r in csv.DictReader((SET / "SET.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE) if r["set"] == "small"}
    documents = [(d, line) for d, line in ((json.loads(x), x + b"\n") for x in (SET / "starts.jsonl").read_bytes().split(b"\n")[:-1]) if args.only in d["start"] and (args.set == "large" or d["start"] in small)][k - 1::n]
    records = {(name, observer): text for name, observer, text in map(json.loads, lzma.open(SET / "records.jsonl.xz", "rt", encoding="utf-8"))}
    refused = {tuple(row[:2]) for row in (line.split("\t") for line in (SET / "expected.tsv").read_text(encoding="utf-8").splitlines()[1:]) if row[2] == "2"}
    known = json.loads((HERE / "a4_set.json").read_text(encoding="utf-8"))
    build, _ = a1_offer.workshop(args.folder)

    def one(document):
        (d, line), seen = document, []
        for mode in MODES:
            try:
                offers = {o: a1_emit.prepare(line, o)[1] for o in OBSERVERS}
                program = build(d["start"], d, mode, [])
            except ValueError as why:
                seen += [["refused" if (d["start"], o) in refused else "no image", str(why)] for o in OBSERVERS]
                continue
            for o in OBSERVERS:
                code, text, err, live = a1_offer.child(program, offers[o])
                due = records.get((d["start"], o), "")
                closed = live.get("blocks_allocated") == live.get("blocks_freed") and live.get("evidence") == "ok"
                if (d["start"], o) in refused:
                    kind = "refused" if code == 2 and not text and re.match("refused: ", err) else "DIFFERENT"      # E4-e: exit 2 alone doesn't say so
                elif code == 0 and text == due and not err and closed:
                    kind = "only reported" if json.loads(text.split("\n")[0])["kind"] == "pre-entry" else "match"
                elif code == 3 and due.startswith(text) and text.endswith("\n"):
                    kind = "incomplete"
                else:
                    kind = "DIFFERENT"
                seen.append([kind, err.strip()])
        return d["start"], seen
    with ThreadPoolExecutor(3) as pool:
        rows = dict(pool.map(one, documents))
    others = {name: [list(x) for x in dict.fromkeys(map(tuple, seen))] for name, seen in rows.items() if any(kind != "match" for kind, _ in seen)}
    failed = [name for name in rows if others.get(name) != known.get(name) or "DIFFERENT" in str(others.get(name))]
    if args.set == "large" and not args.only and n == 1:
        failed += sorted(set(known) - set(rows))  # a name in the list that the set doesn't have
    (args.folder / "report.json").write_text(json.dumps(others, indent=1), encoding="utf-8")
    print(json.dumps(dict(documents=len(rows), runs=dict(Counter(kind for seen in rows.values() for kind, _ in seen)), failed=[[f, others.get(f, "four matches")] for f in failed])))
    return 1 if failed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())

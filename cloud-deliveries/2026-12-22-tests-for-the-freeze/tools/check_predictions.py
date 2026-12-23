"""The predictions beside the evaluator.  python3 -B check_predictions.py EVALUATOR DOCUMENT_FOLDER PREDICTIONS.jsonl"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import observe
def main():
    ref, folder, rows = sys.argv[1], Path(sys.argv[2]), [json.loads(l) for l in open(sys.argv[3], encoding="utf-8")]; bad = 0
    for r in rows:
        raw = (folder / (r["name"] + ".json")).read_bytes(); want = r["predicted"]
        for o in [r["observer"]] if r["observer"] else observe.OBSERVERS:
            got = observe.short(*observe.evaluator(ref, raw, o)); same = {k: got.get(k) for k in want if k not in ("selected", "available") or o == "linked-exact"}
            if r["today"]: want = dict(ending=r["today"]); same = dict(ending=got["ending"])
            differ = {k: (want[k], v) for k, v in same.items() if v != want[k]}
            if differ: bad += 1; print("DIFFERS", r["name"], o, differ, got.get("message", ""))
    print(len(rows), "documents,", bad, "runs differ from the prediction"); return bool(bad)
if __name__ == "__main__": sys.exit(main())

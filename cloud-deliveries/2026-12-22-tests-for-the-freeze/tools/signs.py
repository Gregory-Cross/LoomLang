"""Runs the whole set (run_set.py) against every planted fault and notes which documents fail and where: faults/SIGNS.jsonl. Then says how often
run_set.py would name the right sentence for a fault that it doesn't know (each fault left out once).
python3 -B signs.py FAULTS EVALUATORS_FOLDER TREES_FOLDER [OUT PART/OF]      then: python3 -B signs.py judge FAULTS SIGNS_PART..."""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); import run_set
def main():
    if sys.argv[1] == "judge":
        F = [json.loads(l) for l in open(sys.argv[2], encoding="utf-8")]; seen = {r["id"]: r["seen"] for p in sys.argv[3:] for r in map(json.loads, open(p))}
        rows = [dict(id=f["id"], breaks=f["breaks"], title=f["title"], seen=seen[f["id"]]) for f in F]
        (ROOT / "faults/SIGNS.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        asks = {r["name"]: r["asks"] for r in map(json.loads, open(ROOT / "set/EXPECTED.jsonl", encoding="utf-8"))}
        for left_out in (False, True):
            first = any_ = asked = 0
            for r in rows:
                if not r["seen"]: continue
                s, _ = run_set.blame(r["seen"], rows, asks, asks, r["id"] if left_out else None)
                first += s[0] in r["breaks"]; any_ += bool(set(s) & set(r["breaks"])); asked += bool({x for n in r["seen"] for x in asks[n]} & set(r["breaks"]))
            n = sum(bool(r["seen"]) for r in rows); print("%s: of %d faults the first sentence named is right for %d, one of those named (at most three) for %d; the lists of the failing documents hold it for %d" % ("each fault left out once" if left_out else "all faults known", n, first, any_, asked))
        print("noticed by no document of the set:", [r["id"] for r in rows if not r["seen"]]); return
    faults, ev, trees, out, part = sys.argv[1:]; k, of = map(int, part.split("/"))
    with open(out, "w") as f:
        for r in [json.loads(l) for l in open(faults, encoding="utf-8")][k::of]:
            a = ["evaluator", str(Path(ev) / r["id"] / "ref")] if r["id"][0] == "E" else ["compiled", str(Path(trees) / r["id"])]
            p = subprocess.run([sys.executable, "-B", str(ROOT / "run_set.py"), *a], capture_output=True, text=True, env={**os.environ, "PLACES": "1"})
            l = p.stdout.splitlines(); f.write(json.dumps(dict(id=r["id"], seen=json.loads(l[0]) if l and l[0].startswith("{") else {}, error=p.stderr[-300:])) + "\n"); f.flush()
if __name__ == "__main__": main()

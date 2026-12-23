"""Run E3 start documents on the evaluator and summarize. Importable: run(exe, document, observer).

usage: python3 -B run_start.py EVALUATOR FILE...   (each file holds one start, or a list of starts)"""
import json, subprocess, sys
def run(exe, doc, observer="linked-exact"):
    """doc: dict or raw bytes. Returns exit, records (list of dict), stderr text, raw bytes."""
    raw = doc if isinstance(doc, bytes) else json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    d = json.loads(raw); key = d["batch"] + "/" + d["start"]
    r = subprocess.run([str(exe), key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=30)
    return r.returncode, [json.loads(x) for x in r.stdout.splitlines()], r.stderr.decode("utf-8", "replace"), r.stdout
if __name__ == "__main__":
    for f in sys.argv[2:]:
        x = json.load(open(f, encoding="utf-8"))
        for d in x if isinstance(x, list) else [x]:
            for obs in ("ordinary", "linked-exact"):
                code, rows, err, _ = run(sys.argv[1], d, obs)
                print(d["batch"] + "/" + d["start"], obs, "exit", code, "rows", len(rows), json.dumps(rows[-1], ensure_ascii=False)[:700] if rows else err.strip()[:300])

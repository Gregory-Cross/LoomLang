"""Holds what the evaluator counted (the OUT of trial.py) against another counter. Four at once.
usage: compare.py COUNTER.py OUT.jsonl...   COUNTER reads starts and writes {"end","largest","checks","paid","events"}, one line each."""
import collections, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
def part(rows):
    p = subprocess.run([sys.executable, sys.argv[1]], input="".join(json.dumps(r["start"]) + "\n" for r in rows), capture_output=True, text=True)
    out = p.stdout.splitlines()
    if len(out) != len(rows): sys.exit(f"the counter broke off after {len(out)} of {len(rows)}: {p.stderr[-400:]}")
    return list(zip(rows, map(json.loads, out)))
rows = [json.loads(l) for f in sys.argv[2:] for l in open(f, encoding="utf-8")]
rows.sort(key=lambda r: len(r["got"]["checks"])); parts = [rows[i::16] for i in range(16)]
ends, bad, n, kinds = collections.Counter(), collections.Counter(), 0, collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for done in ex.map(part, [p for p in parts if p]):
        for r, b in done:
            a = r["got"]; ends[a["end"]] += 1; n += len(a["checks"])
            if b["end"] == "capped": kinds["capped, no pass"] += 1; continue
            diff = [k for k in ("end", "largest", "checks", "paid", "events") if a[k] != b[k]]
            if diff:
                bad[r["name"]] += 1
                if len(bad) <= 5 and bad[r["name"]] == 1:
                    i = next((i for i, (x, y) in enumerate(zip(a["checks"], b["checks"])) if x != y), None)
                    print("DIFFERS", r["name"], r["start"]["grant"], diff, a["end"], b["end"], i, *([a["checks"][i], b["checks"][i]] if i is not None else []))
print(f"{len(rows)} runs, {n} checks, {sum(bad.values())} runs differ in {len(bad)} starts; ends {dict(sorted(ends.items()))} {dict(kinds) or ''}")
sys.exit(bool(bad) or bool(kinds))

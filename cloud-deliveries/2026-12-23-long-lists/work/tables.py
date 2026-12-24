"""tables.py: writes ../TABLES.md from ../data."""
import json, math, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
rows = {}
for f in ("list", "records"):
    for l in (D / f"data/{f}.jsonl").read_text().splitlines(): r = json.loads(l); rows[r["program"], r["n"]] = r
for l in (D / "data/prices.jsonl").read_text().splitlines():
    r = json.loads(l); k = r["program"], r["n"]; p = r["paid"]
    if k in rows: assert (rows[k]["W"], rows[k]["C"]) == (p["work"], p["construction"]), k   # two evaluators, one price
    else: rows[k] = {"program": k[0], "n": k[1], "W": p["work"], "C": p["construction"]}
N = {"sum-list": "1 build 1..n and add up", "reverse-list": "2 reverse a list", "table-list": "3 table as a list", "table-tree": "3 table as a tree, no call waits", "table-tree-waiting": "3 table as a tree, calls wait (the shelf's way)",
     "table-tree-ways": "3 table as a tree, the ways to all places a constant", "sort-merge": "4 sort by merging", "sum-put": "1 with `put`", "reverse-put": "2 a tuple, with `put`", "table-put": "3 with `put`"}
def mb(b): return f"{b / 1e6:.1f} MB"
out = ["# Measured", "", "SOURCE. Prices come from runs of the reference evaluator, those of n = 4096 and, but for `put`, of n = 1024 from the Rust evaluator in `contrib/`; where both ran, the prices are the same. Every answer was compared with one worked out in Python. The record is that of the observer ordinary. `work/tables.py` writes this page from `data/`.", "",
       "| Program | n | work | construction | priced events | record | work, 4 times n |", "|---|---:|---:|---:|---:|---:|---:|"]
for p in N:
    ns = sorted(n for q, n in rows if q == p)
    for n in ns:
        r = rows[p, n]; g = rows.get((p, 4 * n))
        out.append(f"| {N[p] if n == ns[0] else ''} | {n} | {r['W']:,} | {r['C']:,} | {r['events'] if 'events' in r else '–'} | {mb(r['bytes']) if 'bytes' in r else '–'} | {'× %.2f' % (g['W'] / r['W']) if g else ''} |")
out += ["", "A dash: the record was NOT RUN at this size. n steps give × 4, n² gives × 16, n·log n lies a little above 4.", "",
 "## Before and after", "", "Work / construction / record. Before is edition 3 with the plain list; part 3 is the best that edition 3 gives without a change; after is the trial profile. Under it the old programs cost just what they did (run at n = 64 for four of them).", "",
 "| | n | before | part 3's best | after |", "|---|---:|---:|---:|---:|"]
def c(p, n): r = rows.get((p, n)); return "–" if not r else f"{r['W']:,} / {r['C']:,} / {mb(r['bytes']) if 'bytes' in r else '–'}"
for head, a, b, d in (("build and add up", "sum-list", None, "sum-put"), ("reverse", "reverse-list", None, "reverse-put"), ("table", "table-list", "table-tree-waiting", "table-put"), ("sort", "sort-merge", None, None)):
    for n in (16, 64, 256, 1024): out.append(f"| {head if n == 16 else ''} | {n} | {c(a, n)} | {c(b, n) if b else 'the same'} | {c(d, n) if d else 'the same'} |")
(D / "TABLES.md").write_text("\n".join(out) + "\n"); print("\n".join(out))

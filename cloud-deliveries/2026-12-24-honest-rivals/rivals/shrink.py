"""Writes the table of the twelve jobs at n = 32 from twelve.jsonl (stdin) as Markdown."""
import json, sys
R = [json.loads(l) for l in sys.stdin]; jobs = list(dict.fromkeys(r["job"] for r in R)); N = int(sys.argv[1]) if len(sys.argv) > 1 else 32
f = lambda r: f"{r['work']:,}/{r['construction']:,}; {r['lines']:,}; {r['bytes']/1e6:.2f}; {r['seconds']:.2f}"
print("| Job | A old, E3 | A new, E4 | mine, E3 | mine, E4 |\n|---|---|---|---|---|")
for j in jobs:
    a = {r["edition"]: r for r in R if r["job"] == j and r["n"] == N and r["who"] == "A"}; c = [r for r in R if r["job"] == j and r["n"] == N and r["who"] == "mine"]
    cell = lambda ed: "<br>".join(f"{r['form']}: {f(r)}" + "".join(f" (+{v[0]:,}/{v[1]:,}; {v[2]:,} from the {k})" for k, v in r["making"].items()) for r in c if r["edition"] == ed)
    print(f"| {j} | {a[3]['form']}: {f(a[3])} | {a[4]['form']}: {f(a[4])} | {cell(3)} | {cell(4)} |")

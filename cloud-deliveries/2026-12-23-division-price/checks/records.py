"""How long the record is, and how much of it change 3 takes away. Two measures: the frozen records of the draft's set, and single operations.
usage: records.py EVALUATOR records.jsonl.xz"""
import json, lzma, sys, collections, random
from loom import Prog, run
sys.set_int_max_str_digits(0)
dump = lambda x: len(json.dumps(x, separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode())
SEVEN = {"mul", "divmod", "shl", "shr", "and", "or", "xor"}
def strip(x, repeat, decimal, L):
    if isinstance(x, list): return [strip(v, repeat, decimal, L) for v in x]
    if isinstance(x, dict):
        return {k: strip(v, repeat, decimal, L) for k, v in x.items() if not (repeat and k == "publication") and not (decimal and k == "natural" and isinstance(v, int)) and not (L and k == "L" and "route" in x)}
    return x
def row(name, lines):
    full = sum(map(dump, lines)); cut = [sum(dump(strip(l, *f)) for l in lines) for f in ((1,0,0),(0,1,0),(0,0,1),(1,1,1))]
    print(f"| {name} | {len(lines)} | {full} | " + " | ".join(f"{full-c} ({100*(full-c)/full:.1f} %)" for c in cut) + " |")
print("| Lines | how many | bytes | saved: no repeat in Commit | no decimal form | no L | all three |\n|---|---:|---:|---:|---:|---:|---:|")
by = collections.defaultdict(list); every = []
for l in lzma.open(sys.argv[2], "rt", encoding="utf-8"):
    n, o, t = json.loads(l)
    if o != "ordinary": continue
    for x in t.splitlines():
        x = json.loads(x); every.append(x)
        if x.get("event") in SEVEN and x.get("phase") == "Commit": by[x["event"]].append(x)
row("the whole set, every line", every)
for k in sorted(by): row(f"set: committed `{k}`", by[k])
R = random.Random(7)
for op in "mul", "divmod":
    for w in 8, 64, 1024, 8192:
        x, y = (R.getrandbits(w) | 1 << w-1 for _ in range(2)); x = x << w//2 if op == "divmod" else x
        p = Prog({"main": (["p"], (op, ("get", "p", 0), ("get", "p", 1)))}); out = [json.loads(l) for l in run(sys.argv[1], p.start(["t", [x, y]])).decode().splitlines()]
        row(f"one {op}, {w} digits", [l for l in out if l.get("event") == op])

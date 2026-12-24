"""Changed graphs through one compiled image. Every answer is held against flips.json (made before) and against the definition, pair by pair.
  python3 -B changed.py TREE FOLDER HEALTHY.json FLIPS.json JOBS OUT.jsonl"""
import json, re, sys, tempfile, pathlib
from concurrent.futures import ThreadPoolExecutor
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent / "graph")]
import pair, flips
tree, folder, healthy, table, jobs, out = sys.argv[1:]; table = json.load(open(table)); base = json.load(open(healthy)); pair.machine(tree)
label = base["admissions"]["h"]; rows_label = base["pool"][label][1][3]; names = base["pool"][rows_label][1]; rows = [base["pool"][x] for x in names]
none = [k for k, v in table.items() if v[1] == 0]; red = sorted((v[2], k) for k, v in table.items() if v[1] == 1); blue = sorted((v[2], k) for k, v in table.items() if v[1] == 2)
pick = lambda s, n: [s[i * (len(s) - 1) // (n - 1)][1] for i in range(n)]
chosen = none + pick(red, 9) + pick(blue, 9)
work = tempfile.mkdtemp()
def start(k):
    a, b = map(int, k.split("-")); d = json.loads(json.dumps(base)); new = flips.change(rows, a, b)
    for x, v in zip(names, new): d["pool"][x] = v
    p = pathlib.Path(work, k + ".json"); p.write_text(json.dumps(d, separators=(",", ":"))); return p, new
def one(k):
    p, new = start(k); r = pair.alone(tree, folder, p); got = r["end"] and r["end"].get("result"); tag, points = table[k][1], table[k][2]
    m = re.fullmatch(r"ramsey\.(\d)\((.*)\)", got or ""); named = []
    if m and m[1] != "0": named = [i for i in range(64) if int(m[2]) >> i & 1]
    ok = r["exit"] == 0 and m and int(m[1]) == tag and named == list(points) and (tag == 0 or flips.really(new, named, 1 if tag == 1 else 0))
    return dict(change=k, predicted=[tag, points], result=got, named=named, ok=bool(ok), bytes=r["bytes"], seconds=r["wall_s"], sha256=r["sha256"], said=r["said"])
with ThreadPoolExecutor(int(jobs)) as pool, open(out, "w") as f:
    for r in pool.map(one, chosen): f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush(); print(r["change"], r["result"], r["named"], r["ok"], r["bytes"], r["seconds"], r["said"][:100], flush=True)

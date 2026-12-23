"""Judges 0356 and 0357: runs their start documents, as data, on my two evaluators. outside.py FOLDER_0356 FOLDER_0357 SCOPE LAST
None of their scripts is run. For each program: N from an ample run, then the run at exactly N and at N-1."""
import base64, gzip, json, re, sys
from pathlib import Path
from run import read
import subprocess
f56, f57, scope, last = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]


def go(image, doc, grant, profile="a4-live"):
    d = json.loads(json.dumps(doc)); d["grant"] = grant; d["context"]["descriptors"]["profile"] = profile
    d.setdefault("builtin_pool", [])
    data = json.dumps(d, ensure_ascii=False).encode()
    p = subprocess.run([image, f'{d["batch"]}/{d["start"]}', "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
    return read(p.returncode, p.stdout, p.stderr.decode())


def need(image, doc):
    a = go(image, doc, {"W": 10**8, "C": 10**8, "L": 10**8})
    if a["end"][0] != "return": return a, None
    w, c = (sum(e[3][i] for e in a["events"]) for i in (0, 1)); n = a["largest"]
    at, below = go(image, doc, {"W": w, "C": c, "L": n}), go(image, doc, {"W": w, "C": c, "L": n - 1})
    assert at["end"] == a["end"] and below["end"][:2] == ["refused", "live"], (at["end"], below["end"])
    return a, (n, [w, c])


panel = json.loads(gzip.decompress(base64.b64decode((f56 / "PANEL-V2-01.gz.b64").read_text())))
extra = json.loads((f56 / "SUPPLEMENT.json").read_text()); extra = extra if isinstance(extra, list) else list(extra.values())
table = {}
for line in (f56 / "TABLE.md").read_text().splitlines():
    m = re.match(r"\| (\S+) \| (\d+) \| (\d+) \| \[(\d+), (\d+)\]", line)
    if m: table[m[1]] = tuple(int(x) for x in m.groups()[1:])
bad = 0
print("0356: program, N scope, N last read, W, C on my evaluators; their table")
for row in panel + extra:
    a, x = need(scope, row["document"]); b, y = need(last, row["document"])
    if x is None: print(row["name"], a); bad += 1; continue
    mine = (x[0], y[0], *x[1]); same = mine == table.get(row["name"]) and x[1] == y[1] and [e[:5] for e in a["events"]] == [e[:5] for e in b["events"]]
    bad += not same; print(f"{row['name']:20}", *mine, "equal" if same else f"DIFFERS {table.get(row['name'])} {y[1]}")
print("0357: start, result, W, C, N scope, N last read; their draft peak")
model = [json.loads(l) for l in (f57 / "MODEL.jsonl").read_text().splitlines()]
for m in model:
    for arm in m["arms"]:
        doc = json.loads((f57 / (arm["id"] + ".json")).read_text())
        a, x = need(scope, doc); b, y = need(last, doc)
        same = [a["end"][1], x[1], len(a["events"]), x[0]] == [arm["result"], [arm["W"], arm["C"]], arm["E"], arm["peak_L_draft"]]
        bad += not same; print(f"{arm['id']:14}", a["end"][1], *x[1], x[0], y[0], "equal" if same else f"DIFFERS {arm}")
for name in ("zero-turn-mutual", "zero-turn-dispatch"):
    doc = json.loads((f57 / (name + ".json")).read_text()); print(name, need(scope, doc)[1], need(last, doc)[1])
print("rows that differ:", bad); sys.exit(bool(bad))

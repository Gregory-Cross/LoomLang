"""evaluator4.py REPOSITORY EVALUATOR: runs the three programs of reference/lean/E4-shelf/data on the shelf's two inputs each, on edition 4.
The repository has both series in; the evaluator is what `linux-quickstart.py FOLDER build` leaves in FOLDER."""
import importlib.util, json, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()
s = importlib.util.spec_from_file_location("shelfrun", R / "examples/run.py"); m = importlib.util.module_from_spec(s); sys.dont_write_bytecode = True; s.loader.exec_module(m)
cat = json.loads((R / "examples/catalogue.json").read_text(encoding="utf-8")); rows = cat if isinstance(cat, list) else cat["programs"]
PAID = {("08", 1): (5734, 383), ("08", 2): (819, 61), ("10", 1): (2355, 140), ("10", 2): (2311, 136), ("13", 1): (4067, 250), ("13", 2): (2269, 140)}
bad = 0
for n in ("08-prime-proof-tree", "10-pell-least-solution", "13-code-distance"):
    row = next(r for r in rows if n in json.dumps(r))
    t = json.loads((R / f"reference/lean/E4-shelf/data/{n}.json").read_text(encoding="utf-8")); t.setdefault("builtin_pool", [])
    for i in (1, 2):
        x = json.loads((R / f"examples/{n}/input-{i}.json").read_text(encoding="utf-8"))
        doc, b, claim = m.make_start(t, row["kind"], x, "a4-pair")
        p = subprocess.run([sys.argv[2], doc["batch"] + "/" + doc["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
        end, paid, _ = m.observe(p.stdout, doc)        # the shelf's own reader of a record; it checks every balance
        ok = tuple(paid) == PAID[n[:2], i]; bad += not ok
        print(n, i, "ends", json.dumps(end, ensure_ascii=False), "paid", paid, "as in Lean" if ok else f"but Lean says {PAID[n[:2], i]}")
sys.exit(bool(bad))

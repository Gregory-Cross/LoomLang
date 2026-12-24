"""After a change on the shelf: runs the named rows, writes their answers.json, then the digests in catalogue.json and in run.py.
usage: seal_shelf.py EXAMPLES EVALUATOR ; rows to add are read from standard input, one JSON object a line without digests"""
import hashlib, importlib.util, json, re, sys
from pathlib import Path
X, ev = Path(sys.argv[1]), Path(sys.argv[2]).resolve(); sha = lambda b: hashlib.sha256(b).hexdigest()
sp = importlib.util.spec_from_file_location("shelf", X/"run.py"); shelf = importlib.util.module_from_spec(sp); sp.loader.exec_module(shelf)
cat = json.loads((X/"catalogue.json").read_text())
for l in sys.stdin:
    row = json.loads(l); place = X/row["name"]; up = "../" if "/" in row["name"] else ""; ans = []
    t, d = shelf.read(place/"program.json"); row["program_sha256"] = d
    for i in (1, 2):
        x, xx = shelf.read(place/f"{up}input-{i}.json"); doc, b, claim = shelf.make_start(t, row["kind"], x, row.get("profile", "a3b-pair"))
        out, err, rc, caps, sec = shelf.acquire(ev, sha(ev.read_bytes()), Path("/tmp/loom-examples.lock"), doc, b); assert not (err or rc or caps), (err, rc, caps)
        end, paid, _ = shelf.observe(out, doc); ans.append({"input": f"{up}input-{i}.json", "ending": end, "paid": paid, "sha256": xx}); print(row["name"], end, paid, len(out), out.count(b"\n"))
    (place/"answers.json").write_text(json.dumps(ans, ensure_ascii=False, indent=2) + "\n"); row["answers_sha256"] = sha((place/"answers.json").read_bytes())
    keys = ["name", "kind", "program_sha256", "answers_sha256", "profile"]; row = {k: row[k] for k in keys if k in row}
    if up: cat.insert(1 + max(i for i, r in enumerate(cat) if r["name"].split("/")[0] == row["name"].split("/")[0]), row)
    else: cat.append(row)
(X/"catalogue.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
s = (X/"run.py").read_text(); (X/"run.py").write_text(re.sub(r"CAT_SHA = '[0-9a-f]{64}'", f"CAT_SHA = '{sha((X/'catalogue.json').read_bytes())}'", s))

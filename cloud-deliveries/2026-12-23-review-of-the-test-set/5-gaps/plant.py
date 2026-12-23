"""plant.py SCRATCH FAULTS.jsonl WORK [ID...]: build each fault apart from the others. An old text must stand exactly once.
side evaluator: today's sources + the decided names + the fault, WORK/ev/ID/ref. side compiled: the decided tree + the fault, WORK/co/ID.
The id 'none' is the unchanged copy that stands beside the planted ones."""
import json, os, shutil, subprocess, sys, concurrent.futures as cf
from pathlib import Path
S, F, W = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
rows = [json.loads(x) for x in F.read_text().splitlines() if x.strip()]
rows += [dict(id="none", side="evaluator", edits=[])]
if any(r["side"] == "compiled" for r in rows): rows += [dict(id="none", side="compiled", edits=[])]
if sys.argv[4:]: rows = [r for r in rows if r["id"] in sys.argv[4:]]
decided = json.loads((S / "author/work/decided-names-evaluator.jsonl").read_text().splitlines()[0])["edits"]
def edit(folder, edits):
    for name, old, new in edits:
        p = folder / name; t = p.read_text()
        assert t.count(old) == 1, (name, t.count(old), old[:80])
        p.write_text(t.replace(old, new))
def one(r):
    try:
        d = W / ("ev" if r["side"] == "evaluator" else "co") / r["id"]
        if r["side"] == "evaluator":
            if (d / "ref").exists(): return
            shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
            for p in (S / "build/today").iterdir():
                if p.suffix in (".ml", ".mli"): shutil.copy(p, d)
            edit(d, decided); edit(d, r["edits"])
            p = subprocess.run(["sh", str(S / "ownbuild.sh"), str(d)], capture_output=True, text=True)
            if p.returncode or not (d / "ref").exists(): raise RuntimeError(p.stderr[-700:])
            for p in list(d.iterdir()):
                if p.name != "ref" : p.unlink()
        else:
            if d.exists(): shutil.rmtree(d)
            shutil.copytree(S / "build/deccomp/C-decided", d)
            shutil.copytree(S / "repo/compiler/m2/editions", d / "compiler/m2/editions", dirs_exist_ok=True)      # the delivered tree lacks them
            edit(d / "compiler/m2", r["edits"])
    except Exception as e:
        return r["id"], str(e)[:900]
with cf.ThreadPoolExecutor(os.cpu_count()) as pool: bad = [x for x in pool.map(one, rows) if x]
print(len(rows), "asked,", len(bad), "not planted")
for b in bad: print("NOT PLANTED", *b)

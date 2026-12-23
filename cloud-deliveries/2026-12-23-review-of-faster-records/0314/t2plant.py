"""python3 -B t2plant.py S x FAULT CHECK... : the repository's own checks, really run (load.py) over a scratch copy of the tree whose writer has the fault. Appends to S/t2plant.jsonl. Stops at the first check that notices, unless `all` stands before the checks."""
import sys, subprocess, shutil, time
from banks import *
_, F, _ = author(); i, *checks = sys.argv[3:]; whole = checks[0] == "all"; checks = checks[whole:]
tree = S / ("tree-" + i)
if not tree.exists():
    shutil.copytree(S / "tree/compiler", tree / "compiler"); 
    if i in OWN: u, old, new, _ = OWN[i]; _, t, z = planted(u, None, old, new)
    else:
        f = F[i]; u = f["file"].split("/")[-1]; t = (tree / f["file"]).read_text(encoding="utf-8"); l = t.split("\n"); n = next(n for n, x in enumerate(l, 1) if n >= f["line"] and x.strip() == f["source"].strip())
        assert l[n - 1].count('"' + f["old"] + '\\"') + l[n - 1].count('\\"' + f["old"] + '\\"') >= 1; b = subprocess.run(["git", "-C", str(REPO), "show", "e674e45:" + f["file"]], capture_output=True).stdout; o = f["offset"]; at = o - b.rfind(b"\n", 0, o) - 1
        l[n - 1] = l[n - 1][:at] + f["new"] + l[n - 1][at + len(f["old"]):]; z = "\n".join(l)
    (tree / "compiler/m2/runtime" / u).write_text(z, encoding="utf-8")
for c in checks:
    out = S / "t2" / i / c; shutil.rmtree(out, ignore_errors=True); out.parent.mkdir(exist_ok=True); began = time.time()
    p = subprocess.run([sys.executable, "-B", str(S / "load.py"), str(tree), c + ".py", str(out), *(["--starts"] if c in ("a1_jumps", "a1_analysis", "a1_case") else [])], capture_output=True, text=True, timeout=900)
    rows = []
    try: j = json.loads((out / "report.json").read_text()); rows = [r["case"] for r in j["rows"] if r["differ"]]
    except FileNotFoundError: rows = ["no report: " + p.stderr[-200:]] if p.returncode else []
    r = dict(fault=i, check=c, exit=p.returncode, notices=len(rows), without_twins=len([x for x in rows if not x.startswith("twin ")]), first=rows[:1], seconds=round(time.time() - began)); print(json.dumps(r), flush=True)
    with open(S / "t2plant.jsonl", "a") as g: g.write(json.dumps(r) + "\n")
    shutil.rmtree(out, ignore_errors=True)
    if rows and not whole: break
shutil.rmtree(tree)

"""Plants the faults of a list in scratch copies, one copy for each fault, and says which copies compile. It runs no document.
python3 -B plant.py REPO BUILT_EVALUATOR_FOLDER FAULTS.jsonl OUT      (evaluator: BUILT is the folder of br/stops/shared/build_reference.sh)
A row: {"id","breaks":[sentence ids],"title","edits":[[file, old, new],...]}   file: a name in reference/ocaml/src for "E" rows,
a path below compiler/m2 for "C" rows. Each old text must occur exactly once in its file, each file as it is at the pinned commit."""
import concurrent.futures as cf, json, os, shutil, subprocess, sys
from pathlib import Path
MODULES = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
def edited(root, edits):
    texts = {}
    for f, old, new in edits:
        t = texts.get(f) or (root / f).read_bytes().decode()
        assert t.count(old) == 1, "%s: %d times: %r" % (f, t.count(old), old[:70])
        assert old != new, "the edit changes nothing"
        texts[f] = t.replace(old, new)
    return texts
def evaluator(row, repo, built, out):
    """The folder `built` holds the staged sources and their objects; only the changed modules and what follows them are compiled again."""
    d = out / row["id"]; d.mkdir(parents=True)
    texts = edited(built, row["edits"])
    first = min(MODULES.index(f.split(".")[0]) for f in texts)
    for p in built.iterdir():
        if p.suffix in (".cmi", ".cmx", ".o", ".mli", ".ml"): os.symlink(p, d / p.name)
    for f, t in texts.items(): (d / f).unlink(); (d / f).write_bytes(t.encode())
    for m in MODULES[first:]:
        for s in ((".mli",) if (d / (m + ".mli")).exists() else ()) + (".ml",):
            for e in (".cmi",) if s == ".mli" else (".cmx", ".o") + (() if (d / (m + ".mli")).exists() else (".cmi",)): (d / (m + e)).unlink(missing_ok=True)
            p = subprocess.run(["ocamlopt", "-open", "Compat", "-w", "-a", "-c", m + s], cwd=d, capture_output=True, text=True)
            if p.returncode: raise RuntimeError(p.stderr[-700:])
    p = subprocess.run(["ocamlopt", "-o", "ref", "compat.cmx", *[m + ".cmx" for m in MODULES]], cwd=d, capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr[-700:])
    for p in list(d.iterdir()):
        if p.name != "ref": p.unlink()
    return d / "ref"
def compiled(row, repo, built, out):
    """A copy of compiler/m2 with the edits; C text is only checked here for its place, an image compiles it."""
    d = out / row["id"]; texts = edited(repo / "compiler/m2", row["edits"])
    shutil.copytree(repo / "compiler", d / "compiler", ignore=shutil.ignore_patterns("fixtures", "derived", "*.exe", "receipts"))
    for f, t in texts.items():
        (d / "compiler/m2" / f).write_bytes(t.encode())
        if f.endswith(".py"): compile(t, f, "exec")
    return d
def main():
    repo, built, faults, out = (Path(a).resolve() for a in sys.argv[1:5]); rows = [json.loads(l) for l in open(faults, encoding="utf-8") if l.strip()]
    def one(r):
        try: (evaluator if r["id"][0] == "E" else compiled)(r, repo, built, out); return r["id"], None
        except Exception as e: return r["id"], str(e) or repr(e) or repr(e)
    with cf.ThreadPoolExecutor(os.cpu_count()) as pool: bad = [x for x in pool.map(one, rows) if x[1]]
    print(len(rows), "faults,", len(bad), "not planted"); [print(*b) for b in bad]
    return bool(bad)
if __name__ == "__main__": sys.exit(main())

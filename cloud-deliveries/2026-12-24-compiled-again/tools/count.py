"""The 285 against 288 of 0606's reader: python3 -B count.py CLONE NEW_FOLDER. CLONE has main 8ba9ad83 and, after it, the eight patches; NEW_FOLDER gets three builds.
A: patch 1 whole. B: only its files under src, with run.py of main, as the reader applied it. C: the probe image from A."""
import pathlib, re, runpy, subprocess, sys
clone, out = map(pathlib.Path, sys.argv[1:]); out.mkdir()
def git(*a): return subprocess.run(["git", "-C", str(clone), *a], check=True, capture_output=True).stdout
MAIN, NEW = "8ba9ad8342462a56fa6176ba742d27f7528db4ee", "HEAD"
def tree(name, src, run):
    t = out / name; (t / "src").mkdir(parents=True)
    for p in git("ls-tree", "-r", "--name-only", src, "reference/ocaml/src").decode().split(): (t / "src" / pathlib.Path(p).name).write_bytes(git("show", src + ":" + p))
    (t / "run.py").write_bytes(git("show", run + ":reference/ocaml/run.py"))
    return runpy.run_path(str(t / "run.py"))
def stage(r, name, probe, own=False):
    to = out / (name + ("-probe" if probe else "-regular")); to.mkdir()
    locks = r["lock_entries"](r["SOURCE_LOCK"] + r["SWITCH_LOCKS"]["probe" if probe else "regular"], 18)
    if own:                                                  # fresh digests in place of the bound ones, as the reader did
        for p in locks:
            f = out / name / "src" / p.name
            if f.exists(): locks[p] = r["binding"](f, p.as_posix())
    r["stage_sources"](to, probe, locks)
    return to
for rev in (MAIN, NEW):
    text = git("show", rev + ":reference/ocaml/src/program.ml"); run = git("show", rev + ":reference/ocaml/run.py").decode()
    print(rev[:8], "marks in program.ml:", text.count(b"(* probe only *)"), text.count(b"(* end probe only *)"), "| run.py expects:", re.search(r"'program.ml': (\d\d\d),", run)[1])
a = tree("A", NEW, NEW)
print("A regular: staged", len(list(stage(a, "A", False).iterdir())), "files"); probe = stage(a, "A", True); print("A probe: staged", len(list(probe.iterdir())), "files")
b = tree("B", NEW, MAIN)
try: stage(b, "B", False, own=True); print("B: staged")
except Exception as e: print("B:", type(e).__name__, e)
compat = re.search(r'write_text\("""(.*?)"""\)', (clone / "reference/ocaml/linux-quickstart.py").read_text(), re.S)[1]
(probe / "compat.ml").write_text(compat)
def cc(*args): subprocess.run(["ocamlopt", *args], cwd=probe, check=True)
cc("-c", "compat.ml")
for m in a["MODULES"]:
    if (probe / (m + ".mli")).exists(): cc("-open", "Compat", "-c", m + ".mli")
    cc("-open", "Compat", "-c", m + ".ml")
cc("-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in a["MODULES"]))
print("C: built", (probe / "evaluator").stat().st_size, "bytes")

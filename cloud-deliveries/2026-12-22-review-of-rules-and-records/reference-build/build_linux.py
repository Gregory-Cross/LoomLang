"""Build the unchanged reference evaluator on Linux with a stock ocamlopt.

usage: python3 -B build_linux.py REPOSITORY FRESH_OUTPUT [--plant OLD NEW]
Sources are staged by the repository's own run.py (its source locks are checked), so the text that is
compiled is byte for byte the regular profile. Only the compiler and linker differ from the recorded
Windows toolchain. --plant replaces one exact text of program.ml, for controls. Needs OCaml >= 5.1 on PATH (List.find_index)."""
import importlib.util, json, pathlib, subprocess, sys
repo, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
spec = importlib.util.spec_from_file_location("ref_run", repo / "reference/ocaml/run.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
out.mkdir()
locks = R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS["regular"], 18)
names = R.stage_sources(out, False, locks)
for n, b in R.REGULAR_SOURCES.items():
    assert R.binding(out / n, n) == R.expected_binding(n, b), n
if "--plant" in sys.argv:
    old, new = sys.argv[sys.argv.index("--plant") + 1:][:2]
    p = out / "program.ml"; t = p.read_text(encoding="utf-8")
    assert t.count(old) == 1, t.count(old)
    p.write_text(t.replace(old, new), encoding="utf-8")
edges = R.prerequisites(names, subprocess.run(["ocamldep", "-modules", *names], cwd=out, check=True, capture_output=True, text=True).stdout)
done = set()
while edges:
    ready = sorted(n for n in edges if edges[n] <= done)
    assert ready, "cycle"
    for n in ready:
        subprocess.run(["ocamlopt", "-c", n], cwd=out, check=True); done.add(n); del edges[n]
subprocess.run(["ocamlopt", "-o", "evaluator", *[m + ".cmx" for m in R.MODULES]], cwd=out, check=True)
print("built", out / "evaluator", R.sha256((out / "evaluator").read_bytes()))

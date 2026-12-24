"""Plant a fault in linux-compile.py and see its test fail. python3 -B teeth.py TREE EVALUATOR"""
import pathlib, shutil, subprocess, sys, tempfile
tree, ev = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
P = [("bytes aren't compared", "a.held[:n] != b.held[:n]", "False"), ("an early end is forgiven", "longer = bool(a.held or b.held)", "longer = False"),
 ("nothing is enough", "at == a.size == b.size > 0 and a.ending and b.ending", "at == a.size == b.size"), ("exits aren't looked at", "ending(self.tail) if self.exit == 0 else None", "ending(self.tail)"),
 ("a stop isn't an ending", '"stop", ', ""), ("a refusal is a break", 'if any(refused): return "DIFFERENT"', 'if any(refused): return "BROKEN OFF"'), ("no time limit", "max(0, stop - time.time())", "30"),
 ("no ready pipe", '{"LOOM_M1_READY": str(w)}', "{}"), ("wrong observer", "a1_emit.prepare(raw, observer)", 'a1_emit.prepare(raw, "ordinary")')]
for name, old, new in P:
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); shutil.copytree(tree / "compiler/m2", t / "compiler/m2"); (t / "docs/start").mkdir(parents=True)
        for f in ("first", "sum-4"): shutil.copy(tree / "docs/start" / (f + ".json"), t / "docs/start")
        x = (tree / "compiler/linux-compile.py").read_text(); assert x.count(old) == 1, name
        (t / "compiler/linux-compile.py").write_text(x.replace(old, new)); shutil.copy(tree / "compiler/linux_compile_test.py", t / "compiler")
        r = subprocess.run([sys.executable, "-B", t / "compiler/linux_compile_test.py", ev], capture_output=True, text=True)
        print("%-26s exit %d, %s" % (name, r.returncode, [l[5:45] for l in r.stdout.splitlines() if l.startswith("FAIL ")] or r.stderr.strip().splitlines()[-1:]))

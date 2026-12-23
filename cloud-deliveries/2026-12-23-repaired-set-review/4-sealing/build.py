"""python3 -B build.py SOURCE-FOLDER OUT-FOLDER [OLD NEW COUNT]...  copies an evaluator source, replaces text in program.ml, builds OUT-FOLDER/ref."""
import shutil, subprocess, sys, pathlib
src, out, *e = sys.argv[1:]
out = pathlib.Path(out); shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out)
p = out/"program.ml"; t = p.read_text()
for old, new, n in zip(e[::3], e[1::3], e[2::3]):
    assert t.count(old) == int(n), (old, t.count(old))
    t = t.replace(old, new)
p.write_text(t); (out/"ref").unlink()
run = lambda *a: subprocess.run(a, cwd=out, check=True)
for f in ("program", "admission", "driver"): run("ocamlopt","-linscan","-open","Compat","-w","-a","-c",f+".ml")
run("ocamlopt","-linscan","-o","ref",*[m+".cmx" for m in "compat nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()])

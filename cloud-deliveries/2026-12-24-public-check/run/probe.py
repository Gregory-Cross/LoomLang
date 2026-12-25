"""NOT a documented way: the probe image on Linux, staged by run.py itself, compiled as linux-quickstart.py does. usage: probe.py CLONE OUT"""
import pathlib, re, runpy, subprocess, sys
C, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); sys.dont_write_bytecode = True
r = runpy.run_path(str(C/"reference/ocaml/run.py")); out.mkdir(); locks = r["lock_entries"](r["SOURCE_LOCK"] + r["SWITCH_LOCKS"]["probe"], 18)
for n in r["stage_sources"](out, True, locks):
    want = r["expected_binding"](n, r["PROBE_SOURCES"][n]) if n in r["PROBE_SOURCES"] else locks[pathlib.Path(n)]; assert r["binding"](out/n, n) == want, n
quick = (C/"reference/ocaml/linux-quickstart.py").read_text(encoding="utf-8"); (out/"compat.ml").write_text(re.search(r'"compat\.ml"\)\.write_text\("""(.*?)"""', quick, re.S)[1])
def cc(*a): subprocess.run(["ocamlopt", *a], cwd=out, check=True)
cc("-c", "compat.ml")
for m in r["MODULES"]:
    if (out/(m+".mli")).exists(): cc("-open", "Compat", "-c", m+".mli")
    cc("-open", "Compat", "-c", m+".ml")
cc("-o", "evaluator", "compat.cmx", *(m+".cmx" for m in r["MODULES"])); print("Built the probe image in", out)

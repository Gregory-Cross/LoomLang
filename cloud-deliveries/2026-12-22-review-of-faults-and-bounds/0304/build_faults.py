"""build_faults.py REFDIR OUTDIR [FAULTFILE]: one evaluator per fault (sources and objects of REFDIR, one file changed, that file and its dependants compiled again)."""
import importlib.util, shutil, subprocess, sys
from pathlib import Path
ref, out = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("faults", sys.argv[3] if len(sys.argv) > 3 else str(Path(__file__).parent/"my_faults.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ORDER = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
out.mkdir(parents=True, exist_ok=True)
for id_, part, name, old, new, why in m.F:
    text = (ref/name).read_text()
    assert text.count(old) == 1, (id_, text.count(old))
    if (out/id_).exists(): print(id_, "present"); continue
    w = out/("w"+id_); shutil.copytree(ref, w); (w/"ref").unlink()
    (w/name).write_text(text.replace(old, new))
    for u in ORDER[ORDER.index(name[:-3]):]:     # interfaces are unchanged, so only the objects are rebuilt
        r = subprocess.run(["ocamlopt","-open","Compat","-w","-a","-c",u+".ml"], cwd=w, capture_output=True, text=True)
        assert r.returncode == 0, (id_, r.stderr)
    subprocess.run(["ocamlopt","-o","ref","compat.cmx"]+[u+".cmx" for u in ORDER], cwd=w, check=True)
    shutil.move(str(w/"ref"), str(out/id_)); shutil.rmtree(w); print(id_, "built", flush=True)

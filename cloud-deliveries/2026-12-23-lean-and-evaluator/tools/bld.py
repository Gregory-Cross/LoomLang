"""bld.py TREE OUT regular|probe [loose] : one image with OCaml 5.5.2, staged by the tree's own run.py, pins on unless loose."""
import hashlib, importlib.util, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
TC = Path(os.environ["O5"])
def main(tree, out, kind, loose=False):
    tree, out = Path(tree).resolve(), Path(out).resolve(); probe = kind == "probe"
    sp = importlib.util.spec_from_file_location("runner", tree/"reference/ocaml/run.py"); R = importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
    out.mkdir(parents=True); locks = R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS[kind], 18)
    if loose:
        for p in locks:
            if p.name != "probe_switch.ml":
                b = (tree/"reference/ocaml/src"/p).read_bytes(); locks[p] = R.expected_binding(p.name, (len(b), hashlib.sha256(b).hexdigest()))
                if p.name in R.READ_REGIONS: R.READ_REGIONS[p.name] = b.count(b"(* probe only *)")
    pinned = R.PROBE_SOURCES if probe else R.REGULAR_SOURCES
    for n in R.stage_sources(out, probe, locks):
        want = R.expected_binding(n, pinned[n]) if n in pinned else locks[Path(n)]
        if not loose and R.binding(out/n, n) != want: raise SystemExit("staged source differs from its pin: " + n)
    env = dict(os.environ, PATH=f"{TC}/bin:{os.environ['PATH']}", CONDA_PREFIX=str(TC), CONDA_OCAML_CC="gcc", CONDA_OCAML_AS="as", CONDA_OCAML_AR="ar", CONDA_OCAML_LD="ld", CONDA_OCAML_RANLIB="ranlib", CONDA_OCAML_MKEXE="gcc -Wl,-E", CONDA_OCAML_MKDLL="gcc -shared")
    def cc(*w):
        p = subprocess.run([str(TC/"bin/ocamlopt.opt"), *w], cwd=out, env=env, capture_output=True, text=True)
        if p.returncode: raise SystemExit("ocamlopt %s: %s" % (w[-1], p.stderr[-3000:]))
        return p.stderr
    said = ""
    for m in R.MODULES:
        for ext in (".mli", ".ml"):
            if (out/(m+ext)).exists(): said += cc(*R.COMPILE_FLAGS, m+ext)
    cc("-o", "ref", *(m+".cmx" for m in R.MODULES)); print(out.name, "warnings", said.count("Warning"), hashlib.sha256((out/"ref").read_bytes()).hexdigest()[:16])
main(*sys.argv[1:4], loose=sys.argv[4:] == ["loose"])

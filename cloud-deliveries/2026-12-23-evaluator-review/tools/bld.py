"""Builds one image of the reference evaluator on Linux.  bld.py TREE OUT regular|probe 414|55 [loose]
Own builder of this review: stages with the tree's run.py; without "loose" each staged file must equal its pin. OUT/ref is the image."""
import hashlib, importlib.util, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
TC = Path(__file__).resolve().parents[1] / "tc55/r/bin"
def main(tree, out, kind, ver, loose=False):
    tree, out = Path(tree).resolve(), Path(out).resolve(); probe = kind == "probe"
    spec = importlib.util.spec_from_file_location("runner", tree / "reference/ocaml/run.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    out.mkdir(parents=True); locks = R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS[kind], 18)
    if loose:
        for p in locks:
            if p.name != "probe_switch.ml":
                b = (tree / "reference/ocaml/src" / p).read_bytes(); locks[p] = R.expected_binding(p.name, (len(b), hashlib.sha256(b).hexdigest()))
                if p.name in R.READ_REGIONS: R.READ_REGIONS[p.name] = b.count(b"(* probe only *)")
    pinned = R.PROBE_SOURCES if probe else R.REGULAR_SOURCES
    for n in R.stage_sources(out, probe, locks):
        want = R.expected_binding(n, pinned[n]) if n in pinned else locks[Path(n)]
        if not loose and R.binding(out / n, n) != want: raise SystemExit("staged source differs from its pin: " + n)
    env = dict(os.environ); opn = []
    if ver == "55":
        env.update(PATH=f"{TC}:{env['PATH']}", CONDA_OCAML_CC="gcc", CONDA_OCAML_AS="as", CONDA_OCAML_AR="ar", CONDA_OCAML_LD="ld", CONDA_OCAML_RANLIB="ranlib", CONDA_OCAML_MKEXE="gcc -Wl,-E", CONDA_OCAML_MKDLL="gcc -shared"); opt = str(TC / "ocamlopt.opt")
    else: opt = "ocamlopt"
    def cc(*w):
        p = subprocess.run([opt, *w], cwd=out, env=env, capture_output=True, text=True)
        if p.returncode: raise SystemExit("ocamlopt %s: %s" % (w[-1], p.stderr[-3000:]))
        return p.stderr
    objs = []
    if ver == "414":
        (out / "compat.ml").write_text("module List = struct include Stdlib.List\n let find_index p l = let rec go i = function [] -> None | x::r -> if p x then Some i else go (i+1) r in go 0 l\n let filter_mapi f l = Stdlib.List.filter_map (fun x -> x) (Stdlib.List.mapi f l)\nend\n")
        cc("-c", "compat.ml"); opn = ["-open", "Compat"]; objs = ["compat.cmx"]
    flags = list(R.COMPILE_FLAGS); said = ""
    for m in R.MODULES:
        for ext in (".mli", ".ml"):
            if (out / (m + ext)).exists(): said += cc(*opn, *flags, m + ext)
    cc("-o", "ref", *objs, *(m + ".cmx" for m in R.MODULES))
    (out / "warnings.txt").write_text(said); print(out.name, kind, ver, "warnings", said.count("Warning"), hashlib.sha256((out / "ref").read_bytes()).hexdigest()[:16], flags)
if __name__ == "__main__": main(*sys.argv[1:5], loose=sys.argv[5:] == ["loose"])

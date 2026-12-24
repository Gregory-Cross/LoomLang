"""Builds one image of the reference evaluator on Linux with the pins of its run.py on.
    python3 -B build.py TREE OUT regular|probe [loose]
TREE is a checkout, OUT a new folder; OUT/ref is the image. The staging is run.py's own, so a source or a table of sites that differs
from its pin ends the build. "loose" is for planted faults: a regular build that takes the sources as they are."""
import hashlib, importlib.util, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
# Four functions of List that OCaml 4.14 lacks. The pinned build has OCaml 5.5.2.
COMPAT = """module List = struct include Stdlib.List
  let find_index p l = let rec go i = function [] -> None | x::r -> if p x then Some i else go (i+1) r in go 0 l
  let filter_mapi f l = Stdlib.List.filter_map (fun x -> x) (Stdlib.List.mapi f l)
end
"""


def main(tree, out, kind, loose=False):
    tree, out, probe = Path(tree).resolve(), Path(out).resolve(), kind == "probe"
    spec = importlib.util.spec_from_file_location("runner", tree / "reference/ocaml/run.py")
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    out.mkdir(parents=True)
    locks = R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS[kind], 18)
    if loose:
        for path in locks:
            if path.name != "probe_switch.ml":
                data = (tree / "reference/ocaml/src" / path).read_bytes()
                locks[path] = R.expected_binding(path.name, (len(data), hashlib.sha256(data).hexdigest()))
                if path.name in R.READ_REGIONS:
                    R.READ_REGIONS[path.name] = data.count(b"(* probe only *)")
    pinned = R.PROBE_SOURCES if probe else R.REGULAR_SOURCES
    for name in R.stage_sources(out, probe, locks):
        want = R.expected_binding(name, pinned[name]) if name in pinned else locks[Path(name)]
        if not loose and R.binding(out / name, name) != want:
            raise SystemExit("staged source differs from its pin: " + name)
    (out / "compat.ml").write_text(COMPAT)

    def cc(*words):
        p = subprocess.run(["ocamlopt", *words], cwd=out, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit("ocamlopt %s: %s" % (" ".join(words[-2:]), p.stderr[-3000:]))
        return p.stderr
    cc("-c", "compat.ml")
    said = ""
    for m in R.MODULES:
        if (out / (m + ".mli")).exists():
            said += cc("-open", "Compat", "-c", m + ".mli")
        said += cc("-open", "Compat", "-c", m + ".ml")
    cc("-o", "ref", "compat.cmx", *(m + ".cmx" for m in R.MODULES))
    (out / "warnings.txt").write_text(said)
    print(out.name, kind, "built,", said.count("Warning"), "warnings")


if __name__ == "__main__":
    main(*sys.argv[1:4], loose=sys.argv[4:] == ["loose"])

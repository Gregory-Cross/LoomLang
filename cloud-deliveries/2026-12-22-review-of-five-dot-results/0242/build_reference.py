"""Build the reference evaluator by hand with OCaml 4.14 (Linux) and test it against the capture identities bound in run.py.
python3 -B build_reference.py <new folder>. It uses the repository's own staging functions. OCaml 5.5 names that 4.14 lacks come from shim.ml."""
import hashlib, json, pathlib, subprocess, sys
R = pathlib.Path("/home/user/LoomLang/reference/ocaml")
sys.path.insert(0, str(R))
import run
out = pathlib.Path(sys.argv[1])
out.mkdir()
for name in sorted([m + ".ml" for m in run.MODULES] + [m + ".mli" for m in run.INTERFACES]):
    d = (R / "src" / ("probe_switch_regular.ml" if name == "probe_switch.ml" else name)).read_bytes()
    if name in run.READ_REGIONS:
        d = run.program_profile(d, False, dict(bytes=len(d), sha256=run.sha256(d)), name)
    (out / name).write_bytes(run.guard_profile(d, False))
(out / "shim.ml").write_text("""module List = struct
  include Stdlib.List
  let find_index p l = let rec go i = function [] -> None | x::r -> if p x then Some i else go (i+1) r in go 0 l
  let filter_mapi f l = Stdlib.List.filter_map (fun x -> x) (Stdlib.List.mapi f l)
end
""")
ocaml = lambda *a: subprocess.run(["ocamlopt", *a], cwd=out, check=True)
ocaml("-c", "shim.ml")
order = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
for m in order:
    if (out / (m + ".mli")).exists():
        ocaml("-open", "Shim", "-c", m + ".mli")
    ocaml("-open", "Shim", "-w", "-a", "-c", m + ".ml")
ocaml("-o", "ev", "shim.cmx", *(m + ".cmx" for m in order))
for suite in "b3", "b4", "b14":
    h, n = hashlib.sha256(), 0
    for key, observers, *rest in run.program_arguments(suite + "-program-starts.json")({}):
        for observer in observers:
            r = subprocess.run([out / "ev", key, observer, *rest], capture_output=True)
            assert r.returncode == 0, r.stderr
            h.update(r.stdout)
            n += len(r.stdout)
    print(suite, n, h.hexdigest(), "equals the bound capture" if (n, h.hexdigest()) == run.REFERENCE_RECORDS[suite][None] else "DIFFERS")

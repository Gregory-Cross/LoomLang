#!/usr/bin/env python3
"""Linux teaching build; NOT the pinned Windows build."""
import hashlib, json, os, pathlib, resource, runpy, subprocess, sys, tempfile, time
P = pathlib.Path
def need(ok, msg):
    if not ok: raise SystemExit(msg)
need(len(sys.argv) == 4, "usage: python3 linux-quickstart.py CLONE NEW_BUILD {build|one|suites}")
repo, out = map(lambda x: P(x).resolve(), sys.argv[1:3])
mode = sys.argv[3]
need(mode in ("build", "one", "suites"), "choose build, one or suites")
need(not out.is_relative_to(repo), "build directory must be outside clone")
source = repo / "reference/ocaml/run.py"
need(hashlib.sha256(source.read_bytes()).hexdigest() == "00c306f126b3f2db51947529ed576235b5b7d498953662cd319832951ed96b31", "run.py mismatch: use the documented commit")
sys.dont_write_bytecode = True
r = runpy.run_path(str(source))
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
resource.setrlimit(resource.RLIMIT_FSIZE, (8_000_001, 8_000_001))
print("Linux teaching run; NOT pinned Windows build", flush=True)
if mode == "build":
    need(not out.exists(), "build directory already exists: choose a fresh sibling"); out.mkdir()
    locks = r["lock_entries"](r["SOURCE_LOCK"] + r["SWITCH_LOCKS"]["regular"], 18)
    for p, want in locks.items():
        raw = "probe_switch_regular.ml" if p.name == "probe_switch.ml" else p
        need(r["binding"](source.parent / "src" / raw, p.as_posix()) == want, f"raw source mismatch: {p}")
    for n in r["stage_sources"](out, False, locks):
        want = r["expected_binding"](n, r["REGULAR_SOURCES"][n]) if n in r["REGULAR_SOURCES"] else locks[P(n)]
        need(r["binding"](out / n, n) == want, f"staged source mismatch: {n}")
    (out / "compat.ml").write_text("""module List = struct
include Stdlib.List
let find_index f l = let rec go i = function [] -> None | x::r -> if f x then Some i else go (i+1) r in go 0 l
let filter_mapi f l = let rec go i a = function [] -> rev a | x::r -> go (i+1) (match f i x with None -> a | Some y -> y::a) r in go 0 [] l
end
""")
    def cc(*args): subprocess.run(["ocamlopt", *args], cwd=out, check=True, timeout=120)
    subprocess.run(["ocamlopt", "-version"], check=True); cc("-c", "compat.ml")
    for m in r["MODULES"]:
        if (out / (m+".mli")).exists(): cc("-open", "Compat", "-c", m+".mli")
        cc("-open", "Compat", "-c", m+".ml")
    cc("-o", "evaluator", "compat.cmx", *(m+".cmx" for m in r["MODULES"]))
    print("Built evaluator in", out); sys.exit(0)
need((out/"evaluator").is_file(), "run build first")
def capture(name, observer, args):
    data = bytes.fromhex(args[1]) if args[0] == "program" and len(args[1]) >= 120000 else None
    if data is not None: args = ["program-stdin", str(len(data))]
    with tempfile.TemporaryFile() as f, tempfile.TemporaryFile() as err:
        p = subprocess.run([str(out/"evaluator"), name, observer, *args], input=data, stdout=f, stderr=err, timeout=12)
        need(p.returncode == 0, f"{name}/{observer}: evaluator exit {p.returncode}")
        f.seek(0); b = f.read(8_000_001); err.seek(0); need(len(b)<=8_000_000 and not err.read(1), f"{name}: output limit or diagnostics")
    return b
if mode == "one":
    name, obs, *args = next(row for row in r["SUITES"]["b2"][0]({}) if row[0] == "B2/T03")
    rows = [json.loads(s) for s in capture(name, obs[0], args).splitlines()]
    projection = next(x["projection"] for x in rows if x["kind"] == "public-projection")
    print(name+": the evaluator returned" if "result" in projection else name+": the evaluator stopped", json.dumps(projection)); sys.exit(0)
for suite, (gen, count) in r["SUITES"].items():
    t=time.monotonic(); runs=[(n,o,a) for n,os_,*a in gen({}) for o in os_]
    need(len(runs)==count and len({(n,o) for n,o,a in runs})==count, f"{suite}: incorrect plan")
    b=b"".join(capture(n,o,a) for n,o,a in runs); actual=(len(b),hashlib.sha256(b).hexdigest())
    need(actual==r["REFERENCE_RECORDS"][suite][None], f"{suite}: expected {r['REFERENCE_RECORDS'][suite][None]}, got {actual}")
    print(suite, count, *actual, f"{time.monotonic()-t:.3f}s", "PASS", flush=True)

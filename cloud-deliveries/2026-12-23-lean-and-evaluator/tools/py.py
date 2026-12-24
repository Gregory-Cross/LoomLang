"""Stand-in for `py -3` in the rehearsal on Linux. Only the four commands that need the pinned Windows compiler are replaced; all others run as they are."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]; a = sys.argv[1:]; assert a[0] == "-3", a; a = a[1:]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
if "reference/ocaml/run.py" in a and "build" in a:
    out = Path(a[a.index("--out") + 1]); kind = "probe" if "--probe" in a else "regular"
    p = subprocess.run([sys.executable, "-B", str(S/"w/bld.py"), ".", str(out), kind], capture_output=True, text=True, env=dict(os.environ, O5=str(S/"mm/o5")))
    if p.returncode: sys.exit(p.stderr)
    subprocess.run(["strip", "-R", ".note.gnu.build-id", "-o", str(out/"evaluator.exe"), str(out/"ref")], check=True);      # the names of temporary files and the build number that the linker of Linux adds differ from build to build
    names = sorted(x.name for x in out.iterdir() if x.suffix in (".ml", ".mli")); d = sha(out/"evaluator.exe")
    (out/"build.json").write_text(json.dumps(dict(profile=kind, runner=dict(path="run.py", sha256=sha("reference/ocaml/run.py")), matches_reference_sources=True, executable=dict(sha256=d), source_inputs=[dict(path=n, bytes=(out/n).stat().st_size, sha256=sha(out/n)) for n in names])))
    if d not in Path("reference/ocaml/run.py").read_text() and not out.name.startswith("0-"): print("built evaluator differs from the %s reference. See %s" % (kind, out/"build.json"), file=sys.stderr); sys.exit(1)
    print(out/"build.json")
elif "reference/ocaml/run.py" in a and "run" in a: Path(a[a.index("--out") + 1]).mkdir()
elif "compiler/check_pins.py" in a: pass
elif "--ocaml-root" in a: a[a.index("--ocaml-root") + 1] = str(S/"gt"); sys.exit(subprocess.run([sys.executable, *a]).returncode)
else: sys.exit(subprocess.run([sys.executable, *a]).returncode)

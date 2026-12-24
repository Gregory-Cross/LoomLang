"""Stand-in for `py -3` in the rehearsal on Linux; $LOOM_SCRATCH is the scratch folder. Only what needs the PC is replaced:
run.py build (OCaml 5.5.2 here, through the tree's own contrib/evaluator-rust/compare/build_reference.py), run.py run, and
check_pins.py (pins.py beside this file, which judges every pin of a file in the repository). All else runs as it is."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
S = Path(os.environ["LOOM_SCRATCH"]); a = sys.argv[1:]; assert a[0] == "-3", a; a = a[1:]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
if "reference/ocaml/run.py" in a and "build" in a:
    out = Path(a[a.index("--out") + 1]); kind = "probe" if "--probe" in a else "regular"; sys.dont_write_bytecode = True
    if out.exists(): sys.exit("output folder exists")
    spec = importlib.util.spec_from_file_location("b", Path("contrib/evaluator-rust/compare/build_reference.py").resolve()); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
    work = out.with_name(out.name + "-w"); shutil.copytree("reference/ocaml", work); o = type("O", (), dict(ocaml=S / "gt/ocaml", cc=S / "cc", probe=kind == "probe"))
    sys.stdout.flush(); keep = os.dup(1); os.dup2(os.open(os.devnull, os.O_WRONLY), 1); exe = b.build(b.load(work), out, o); sys.stdout.flush(); os.dup2(keep, 1)
    subprocess.run(["strip", "-R", ".note.gnu.build-id", str(exe)], check=True)      # what the linker of Linux makes different each time
    names = sorted(x.name for x in out.iterdir() if x.suffix in (".ml", ".mli")); d = sha(exe)
    (out / "build.json").write_text(json.dumps(dict(profile=kind, runner=dict(path="run.py", sha256=sha("reference/ocaml/run.py")), matches_reference_sources=True, executable=dict(sha256=d), source_inputs=[dict(path=n, bytes=(out / n).stat().st_size, sha256=sha(out / n)) for n in names])))
    if d not in Path("reference/ocaml/run.py").read_text() and not out.name.startswith("0-"): sys.exit("built evaluator differs from the %s reference. See %s" % (kind, out / "build.json"))
    print(out / "build.json")
elif "reference/ocaml/run.py" in a and "run" in a: Path(a[a.index("--out") + 1]).mkdir()
elif "compiler/check_pins.py" in a: sys.exit(subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("pins.py")), "."]).returncode)
else:
    if "--ocaml-root" in a: a[a.index("--ocaml-root") + 1] = str(S / "gt")
    sys.exit(subprocess.run([sys.executable, *a]).returncode)

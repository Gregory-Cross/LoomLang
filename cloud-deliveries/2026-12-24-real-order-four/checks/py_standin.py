"""Stands in for `py.exe -3` in the rehearsal on Linux. LOOM_SCRATCH has: gt/ocaml (OCaml 5.5.2 built from its source), cc (a folder with bin/gcc), in/ (the older deliveries).
Replaced: `run.py build` (this OCaml, no comparison with a Windows image but the page's own rule: exit 1 until run.py names the image); `run.py run` (the suite, run by the tree's
own build_reference.py and held against the recorded sizes and digests); check_pins.py (pins.py of three-installs: judges every pin inside the repository); the tests that need the
pinned GCC (on_linux2.py of edition-four-final). Everything else runs as it is."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
S = Path(os.environ["LOOM_SCRATCH"]); a = sys.argv[1:]; assert a[0] == "-3", a; a = a[1:]; sys.dont_write_bytecode = True
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def go(*c, **k): sys.stdout.flush(); sys.exit(subprocess.run([sys.executable, *map(str, c)], **k).returncode)
def reference(exe_only=True):
    spec = importlib.util.spec_from_file_location("b", Path("contrib/evaluator-rust/compare/build_reference.py").resolve()); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b); return b
IMAGES = "a1_hand a1_offer a1_rules a1_jumps a4_set a4_compared a4_ends a4_storage e3_gaps a1_deep a1_frames profile_names a1_case a1_order a1_form a1_kinds a1_log a1_analysis a1_compared e3_offer e3_shared e3_stops runtime_finds".split()
opt = lambda n: a[a.index(n) + 1]
script = next((x for x in a if x.endswith(".py")), ""); name = Path(script).stem
if script.endswith("reference/ocaml/run.py") and "build" in a:
    out = Path(opt("--out")); kind = "probe" if "--probe" in a else "regular"
    if not Path(opt("--toolchain")).is_dir(): sys.exit("no toolchain")
    if out.exists(): print("output folder exists", file=sys.stderr); sys.exit(1)
    b = reference(); work = out.with_name(out.name + "-w"); shutil.copytree("reference/ocaml", work); o = type("O", (), dict(ocaml=S / "gt/ocaml", cc=S / "cc", probe=kind == "probe"))
    keep = os.dup(1); os.dup2(os.open(os.devnull, os.O_WRONLY), 1); exe = b.build(b.load(work), out, o); sys.stdout.flush(); os.dup2(keep, 1)
    subprocess.run(["strip", "-R", ".note.gnu.build-id", str(exe)], check=True)      # what the linker of Linux makes different each time
    names = sorted(x.name for x in out.iterdir() if x.suffix in (".ml", ".mli")); d = sha(exe); shutil.rmtree(work)
    (out / "build.json").write_text(json.dumps(dict(profile=kind, runner=dict(path="run.py", sha256=sha("reference/ocaml/run.py")), matches_reference_sources=True, executable=dict(sha256=d), toolchain_root=str(S / "gt"), environment=dict(os.environ), source_inputs=[dict(path=n, bytes=(out / n).stat().st_size, sha256=sha(out / n)) for n in names])))
    if d not in Path("reference/ocaml/run.py").read_text() and out.name != "main-probe":      # main names the PC's image there
        print("built evaluator differs from the %s reference. See %s" % (kind, out / "build.json"), file=sys.stderr); sys.exit(1)
    print(out / "build.json")
elif script.endswith("reference/ocaml/run.py") and "run" in a:
    out, build, suite = Path(opt("--out")), Path(opt("--build")).resolve(), opt("--suite"); out.mkdir()
    b = reference(); r = b.load(Path("reference/ocaml").resolve()); r.SUITES = {suite: r.SUITES[suite]}; kind = json.loads((build / "build.json").read_text())["profile"]
    refused = r.REFUSALS; print(suite, kind); b.check(r, build / "evaluator.exe", (out / "x").resolve(), type("O", (), dict(ocaml=S / "gt/ocaml", cc=S / "cc", probe=kind == "probe")))
elif script.endswith("compiler/check_pins.py"): go("-B", S / "in/2026-12-23-three-installs/tools/pins.py", ".")
elif name in IMAGES and not {"--reference", "--evaluator"} & set(a):
    i = a.index(script); env = dict(os.environ, LOOM_TREE=os.getcwd(), LOOM_WORK=str(S / "iw" / f"{os.getpid()}-{name}"), LOOM_EVALUATOR=str(Path("../four/w/regular2/evaluator.exe").resolve())); shutil.rmtree(S / "iw" / f"{os.getpid()}-{name}", ignore_errors=True); (S / "iw" / f"{os.getpid()}-{name}").mkdir(parents=True)
    go("-B", S / "in/2026-12-24-edition-four-final/set/linux/on_linux2.py", *a[i:], env=env)
elif name == "older": go("-B", *a[a.index(script):], "--gcc", "x86_64-w64-mingw32-gcc")
else:
    if "--ocaml-root" in a: a[a.index("--ocaml-root") + 1] = str(S / "gt")
    go(*a)

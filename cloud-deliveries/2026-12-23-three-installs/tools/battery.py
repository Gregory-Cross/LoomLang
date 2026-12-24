"""battery.py TREE EVALUATOR_DIR OUT [NAME...]: every test of the repository that needs no Windows compiler, two at a time.
One line for each: name, exit, seconds, last line. The whole output goes to OUT/<name>.txt."""
import concurrent.futures as cf, os, re, subprocess, sys, time
from hashlib import sha256
from pathlib import Path
T, EV, OUT = (Path(x).resolve() for x in sys.argv[1:4]); only = sys.argv[4:]; OUT.mkdir(parents=True, exist_ok=True)
E = str(EV / "evaluator"); H = sha256(Path(E).read_bytes()).hexdigest(); P = sys.executable
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", LOOM_REFERENCE=E, CARGO_TARGET_DIR=str(OUT / "cargo"))
S = T / "compiler/m2/editions/E3/tests"; D = T / "compiler/m2/development"; I = T / "compiler/m2/integration"
R = {"suites": (T, [P, "reference/ocaml/linux-quickstart.py", str(EV), "suites"]),
     "e3-check": (S, [P, "-I", "-B", "run.py", "check"]), "e3-evaluator": (S, [P, "-I", "-B", "run.py", "evaluator", E, H]),
     "e3-renamed": (S, [P, "-I", "-B", "run.py", "evaluator", E, H, "renamed"]), "e3-own-words": (S, [P, "-I", "-B", "run.py", "evaluator", E, H, "--own-words"]),
     "e3-cases": (S, [P, "-I", "-B", "cases.py"]), "e3-sentences": (S, [P, "-I", "-B", "sentences.py", "../EDITION.md"]),
     "record-diff": (T / "contrib/record-diff", [P, "-B", "test_diff.py"]), "shelf": (T, [P, "-B", "examples/run.py", "all", "--evaluator", E]),
     "pages": (T, [P, "-B", "docs/start/check_pages.py"]), "source-gate-selftest": (T / "reference/ocaml/tools/source-gate", [P, "-B", "selftest.py"]),
     "check-pins": (T, [P, "-B", "compiler/check_pins.py"]), "git-guard": (T, [P, "-B", ".agents/skills/loom-git-guardrails/scripts/test_block_dangerous_git.py"]),
     "playground-compare": (T / "playground", ["node", "test/compare.mjs", "--reference", E]),
     "calls-capture": (T / "compiler/m2/machine", [P, "-B", "-m", "unittest", "resolution_capture_test"]),
     **{f.stem: (f.parent, [P, "-B", f.name]) for f in [D / "stream_compare_test.py", D / "test_a1_recording.py", D / "long_rows_test.py", D / "test_a1_import.py", *sorted(I.glob("*_test.py"))]},
     "rust-unit": (T / "contrib/evaluator-rust", ["cargo", "test", "--release", "--offline"])}
if (T / "reference/ocaml/tests/kept.py").exists(): R["kept"] = (T, [P, "-I", "-B", "reference/ocaml/tests/kept.py", E])
if (T / "contrib/second-set").exists():
    C = T / "contrib/second-set"; R["second-set"] = (C, [P, "-B", "run.py", "--", E]); R["second-set-runner"] = (C, [P, "-B", "test_runner.py"]); R["second-set-playground"] = (C, [P, "-B", "public.py", "--", "node", "playground.js"])
def one(n):
    d, a = R[n]; t = time.time()
    try: p = subprocess.run(a, cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900); x, o = p.returncode, p.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired: x, o = "TIME", ""
    (OUT / (n + ".txt")).write_text(o, encoding="utf-8"); last = [l for l in o.splitlines() if l.strip()][-1:] or [""]
    return f"{n} | exit {x} | {time.time() - t:.0f} s | {last[0][:170]}"
with cf.ThreadPoolExecutor(2) as ex:
    for line in ex.map(one, only or R): print(line, flush=True)

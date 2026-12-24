"""plant15.py S ID : one of the fifteen faults of faults.json in a copy of the final tree, then the repository's tests that could notice it."""
import json, os, shutil, subprocess, sys
from pathlib import Path
S = Path(sys.argv[1]); f = next(x for x in json.load(open(Path(__file__).with_name("faults.json") if Path(__file__).with_name("faults.json").exists() else S / "faults15/faults.json")) if x["id"] == int(sys.argv[2])); tag = sys.argv[3] if len(sys.argv) > 3 else ""
base = S / (sys.argv[4] if len(sys.argv) > 4 else "tree"); T = S / ("p%d%s" % (f["id"], tag)); shutil.rmtree(T, ignore_errors=True); shutil.copytree(base, T, ignore=shutil.ignore_patterns(".git", "__pycache__")); W = S / ("pw%d%s" % (f["id"], tag)); shutil.rmtree(W, ignore_errors=True); (W / "objects").mkdir(parents=True); (W / "images").mkdir()
p = T / f["file"]; b = p.read_bytes(); o = f["old"].encode(); assert b.count(o) == 1, b.count(o); p.write_bytes(b.replace(o, f["new"].encode()))
C = S / "in/cloud-deliveries/2026-12-23-review-of-compiled-seven/checks"; D = T / "compiler/m2/development"; I = T / "compiler/m2/integration"; E4 = T / "compiler/m2/editions/E4/tests"; ev = S / "ev-new/evaluator"; seen = []
def run(name, *a):
    env = dict(os.environ, LOOM_TREE=str(T), LOOM_EVALUATOR=str(ev), LOOM_WORK=str(W)); q = subprocess.run([sys.executable, "-B", *map(str, a)], capture_output=True, text=True, env=env, timeout=280)
    if q.returncode: seen.append(name); print("   ", f["id"], name, "exit", q.returncode, (q.stdout + q.stderr).strip()[-160:].replace("\n", " / "), flush=True)
lin = lambda t: run(t, C / "on_linux.py", D / (t + ".py"), W / t)
if f["part"] == "evaluator":
    q = subprocess.run([sys.executable, "-B", S / "in/cloud-deliveries/2026-12-23-seven-in-todays-evaluator/checks/move_pins.py", base, T], capture_output=True, text=True); assert q.returncode == 0, q.stdout + q.stderr
    ev = W / "ev/evaluator"; q = subprocess.run([sys.executable, "-B", T / "reference/ocaml/linux-quickstart.py", ev.parent, "build"], capture_output=True, text=True); assert ev.exists(), q.stdout + q.stderr
    run("E4 set", E4 / "run.py", "--set", "large", "--cmd", "%s {key} {observer} program-stdin {bytes}" % ev); run("a4_ends --reference", D / "a4_ends.py", "--reference", ev)
    import hashlib; run("E3 set", "-I", T / "compiler/m2/editions/E3/tests/run.py", "evaluator", ev, hashlib.sha256(ev.read_bytes()).hexdigest())
elif f["part"] in ("runtime", "emitter"):
    for t in ("a4_set", "a4_compared", "a4_ends", "a4_divisions", "e3_shared", "a1_analysis", "a1_compared"):
        if (D / (t + ".py")).exists(): lin(t)
    run("plan_runs trees", D / "plan_runs.py", "trees")
elif f["part"] in ("comparer", "planner", "gate"):
    lin("a4_ends"); run("stream_compare_test", D / "stream_compare_test.py"); run("plan_runs trees", D / "plan_runs.py", "trees"); run("plan_runs kept", D / "plan_runs.py", "kept")
    for t in sorted(I.glob("p2_*_test.py")): run(t.stem, t)
else:
    run("E4 run.py --check", E4 / "run.py", "--check"); run("E4 run_test.py", E4 / "run_test.py"); run("plan_runs trees", D / "plan_runs.py", "trees"); lin("a4_compared")
    if (D / "a4_descriptor.py").exists(): run("a4_descriptor", D / "a4_descriptor.py")
print("fault %d%s: %s | %s" % (f["id"], tag, "noticed by " + ", ".join(seen) if seen else "NOBODY", f["what"]), flush=True); shutil.rmtree(T); shutil.rmtree(W)

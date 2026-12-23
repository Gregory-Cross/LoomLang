"""The repository's own tests, on Linux, in several copies of it at once.      python3 -B repo_tests.py OUT COPY .. [only=NAME,NAME]
LOOM_RUNNER: the folder `checks` of claude/cloud-2026-12-23-review-of-compiled-seven, whose on_linux.py puts gcc and stand-ins for Windows in place."""
import concurrent.futures, os, subprocess, sys, tempfile, time
from pathlib import Path
NEW_FOLDER = {"a1_rules", "a1_jumps", "a1_analysis", "a1_case", "a1_order", "a1_compared", "e3_shared", "e3_stops", "e3_offer", "a1_form", "a1_kinds", "a1_log", "a1_offer", "a1_shapes", "a1_sized"}
TESTS = ["a1_rules", "a1_jumps", "a1_compared", "a1_analysis", "a1_case", "a1_order", "a1_form", "a1_kinds", "a1_log", "e3_offer", "e3_shared", "e3_stops", "runtime_finds", "a1_frames", "a1_charge",
         "call_shapes", "arm_shapes", "export_shapes", "rule_shapes", "choice_shapes", "form_values", "profile_names", "plan_runs"]


def one(job):
    tree, test = job
    with tempfile.TemporaryDirectory() as t:
        env = dict(os.environ, LOOM_TREE=tree, LOOM_WORK=t, TEMP=t, TMP=t, TMPDIR=t)
        at = time.time()
        for more in ([f"{t}/out"], []):  # some want a new folder, others nothing
            p = subprocess.run([sys.executable, "-B", os.environ["LOOM_RUNNER"] + "/on_linux.py", f"{tree}/compiler/m2/development/{test}.py", *more], env=env, capture_output=True, text=True, cwd=t, timeout=1500)
            if "usage:" not in p.stderr:
                break
        said = [x for x in (p.stdout + "\n" + p.stderr).splitlines() if x.strip()]
        failed = [x[:300] for x in said if "FAIL" in x][:12]
    return tree, test, p.returncode, round(time.time() - at), said[-1][:250] if said else "", failed


if __name__ == "__main__":
    only = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), TESTS)
    trees = [str(Path(a).resolve()) for a in sys.argv[2:] if not a.startswith("only=")]
    with open(sys.argv[1], "a") as out, concurrent.futures.ThreadPoolExecutor(3) as pool:
        for tree, test, code, seconds, last, failed in pool.map(one, [(t, x) for x in only for t in trees]):
            print(f"{test:14} {Path(tree).name:6} exit {code} {seconds:4} s  {last}", file=out, flush=True)
            for x in failed:
                print("      ", x, file=out, flush=True)

"""Run the bound suites of the reference evaluator with a Linux build and compare with the bound records.

usage: python3 -B run_suites.py REPOSITORY EVALUATOR
The expected record identities are those that run.py binds for the Windows image. Four runs at a time."""
import hashlib, importlib.util, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repo, exe = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
spec = importlib.util.spec_from_file_location("ref_run", repo / "reference/ocaml/run.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
def one(argv):
    r = subprocess.run(argv, capture_output=True, timeout=60)
    return r.returncode, r.stdout, r.stderr
bad = 0
with ThreadPoolExecutor(4) as pool:
    for suite, (starts, runs) in sorted(R.SUITES.items()):
        plan = [[str(exe), n, o, *a] for n, allowed, *a in starts({}) for o in allowed]
        res = list(pool.map(one, plan))
        data = b"".join(x[1] for x in res)
        same = (len(data), hashlib.sha256(data).hexdigest()) == R.REFERENCE_RECORDS[suite][None]
        ok = same and len(plan) == runs and all(x[0] == 0 and not x[2] for x in res)
        bad += not ok
        print(f"{suite:11} runs {len(plan):3}/{runs:3} bytes {len(data):8} records {'IDENTICAL' if same else 'DIFFER'} {'ok' if ok else 'BAD'}", flush=True)
sys.exit(bool(bad))

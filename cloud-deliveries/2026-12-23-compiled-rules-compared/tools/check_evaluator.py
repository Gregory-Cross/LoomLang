"""Do the 13 suites of reference/ocaml/run.py give their bound records with the Linux build?  python3 check_evaluator.py EVALUATOR"""
import hashlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "reference/ocaml"))
import run as R
bad = 0
with ThreadPoolExecutor(4) as pool:
    for suite, (arguments, count) in sorted(R.SUITES.items()):
        runs = [(key, o, *rest) for key, observers, *rest in arguments({}) for o in observers]
        out = list(pool.map(lambda a: subprocess.run([sys.argv[1], *a], capture_output=True), runs))
        data = b"".join(x.stdout for x in out)
        same = (len(data), hashlib.sha256(data).hexdigest()) == R.REFERENCE_RECORDS[suite][None] and len(runs) == count
        bad += not same
        print(suite, len(runs), "runs", len(data), "bytes", "EQUAL to the bound records" if same else "DIFFERENT")
sys.exit(bad)

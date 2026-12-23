"""Runs every suite of reference/ocaml/run.py on a Linux build and compares the captures with the digests bound there.
Usage: run_suites.py REPO EXECUTABLE regular|probe [SUITE...]
Imports the runner as it stands in REPO, so the bound digests, start files and run counts are the repository's own."""
import hashlib, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repo, exe, profile = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3]
sys.dont_write_bytecode = True
sys.path.insert(0, repo + "/reference/ocaml")
import run
def one(args):
    p = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
    return p.returncode, p.stdout, p.stderr
bad = 0
with ThreadPoolExecutor(4) as pool:
    for name in sys.argv[4:] or run.SUITES:
        starts, count = run.SUITES[name]
        plan = [[exe, key, ob, *rest] for key, allowed, *rest in starts({}) for ob in allowed]
        out, err = hashlib.sha256(), hashlib.sha256(); no = ne = 0; exits = set()
        for code, a, b in pool.map(one, plan):
            exits.add(code); out.update(a); err.update(b); no += len(a); ne += len(b)
        same = (no, out.hexdigest()) == run.REFERENCE_RECORDS[name][None]
        if profile == "probe":
            bound = run.PROGRAM_DIAGNOSTICS.get(name) or run.REFERENCE_DIAGNOSTICS["probe"][None]
            same_err = (ne, err.hexdigest()) == bound
        else:
            same_err = ne == 0
        good = same and same_err and len(plan) == count and exits == {0}
        bad += not good
        print(name, len(plan), "runs", no, "bytes", "records EQUAL" if same else "records DIFFER", "diagnostics EQUAL" if same_err else "diagnostics DIFFER", "exits", sorted(exits), flush=True)
print("suites that differ:", bad); sys.exit(bool(bad))

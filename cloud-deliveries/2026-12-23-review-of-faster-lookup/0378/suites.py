"""All 13 suites of run.py on some images: stdout, stderr and exit against the first image, and stdout against the capture bound in run.py.
usage: suites.py REPO IMAGE...      For probe images stderr is also compared with the bound diagnostics."""
import hashlib, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, sys.argv[1] + "/reference/ocaml"); import run
images = sys.argv[2:]; bad = 0
def one(a): p = subprocess.run(a, capture_output=True, stdin=subprocess.DEVNULL, timeout=300); return p.returncode, p.stdout, p.stderr
for suite in sorted(run.SUITES):
    starts, count = run.SUITES[suite]; plan = [[n, o, *a] for n, os, *a in starts({}) for o in os]; assert len(plan) == count
    base = None; line = [suite, "%d runs" % count]
    for im in images:
        with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda a: one([im + "/ref", *a]), plan))
        base = base or got; out, err = (b"".join(g[k] for g in got) for k in (1, 2))
        bound = (len(out), hashlib.sha256(out).hexdigest()) == run.REFERENCE_RECORDS[suite][None]
        n = sum(g != b for g, b in zip(got, base)); o = sum(g[1] != b[1] or g[0] != b[0] for g, b in zip(got, base)); bad += n + (not bound)
        d = run.PROGRAM_DIAGNOSTICS.get(suite) or run.REFERENCE_DIAGNOSTICS["probe"][None]
        line.append("%s: records %s, %d differ in records or exit, %d in stderr%s" % (Path(im).name, "as bound" if bound else "NOT AS BOUND", o, sum(g[2] != b[2] for g, b in zip(got, base)),
            "" if not err else ", diagnostics " + ("as bound" if (len(err), hashlib.sha256(err).hexdigest()) == tuple(d) else "not as bound") + " (%d lines)" % err.count(b"\n")))
    print(" | ".join(line), flush=True)
print("total of differing runs and captures:", bad)

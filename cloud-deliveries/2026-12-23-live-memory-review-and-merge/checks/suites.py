"""suites.py REPO IMAGE regular|probe : every start of run.SUITES on an image; records and diagnostics against the digests
bound in run.py of BASE (the commit), given as fourth argument, so that a patch can't move its own goal posts."""
import hashlib, importlib.util, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
repo, image, prof, base = Path(sys.argv[1]).resolve(), str(Path(sys.argv[2]).resolve()), sys.argv[3], Path(sys.argv[4]).resolve()
def load(p, n):
    sys.path.insert(0, str(p)); s = importlib.util.spec_from_file_location(n, p / "run.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
R, B = load(repo / "reference/ocaml", "r1"), load(base / "reference/ocaml", "r2")
print("bound records equal those of the commit:", R.REFERENCE_RECORDS == B.REFERENCE_RECORDS)
sha = lambda b: (len(b), hashlib.sha256(b).hexdigest())
def go(a):
    data = None
    if len(a[-1]) > 120000: data = bytes.fromhex(a[-1]); a = a[:3] + ["program-stdin", str(len(data))]
    p = subprocess.run(a, input=data, capture_output=True, timeout=60); return p.returncode, p.stdout, p.stderr
bad = 0
for suite, (starts, count) in B.SUITES.items():
    jobs = [[image, n, ob, *more] for n, allowed, *more in starts({}) for ob in allowed]
    with ThreadPoolExecutor(2) as pool: res = list(pool.map(go, jobs))
    ok = len(jobs) == count and all(r[0] == 0 for r in res)
    for ob, bound in B.REFERENCE_RECORDS[suite].items():
        m = [r for r, j in zip(res, jobs) if ob in (None, j[2])]
        ok &= sha(b"".join(r[1] for r in m)) == tuple(bound)
        table = R.PROGRAM_DIAGNOSTICS[suite] if prof == "probe" and suite in R.PROGRAM_DIAGNOSTICS else B.REFERENCE_DIAGNOSTICS[prof][ob]
        same = sha(b"".join(r[2] for r in m)) == tuple(table); ok &= same
    note = "" if prof == "regular" or suite not in R.PROGRAM_DIAGNOSTICS else " diagnostics pin as in the commit: %s" % (R.PROGRAM_DIAGNOSTICS[suite] == B.PROGRAM_DIAGNOSTICS[suite])
    bad += not ok; print("  %-11s %4d runs  %s%s" % (suite, len(jobs), "equal" if ok else "DIFFERS", note))
print(prof, "suites that differ:", bad); sys.exit(bool(bad))

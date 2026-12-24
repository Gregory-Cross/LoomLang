"""perf record of each long start, one after another; time by function. argv: build, out folder, perf"""
import sys, subprocess, pathlib, os; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
o = R.S/sys.argv[2]; o.mkdir(exist_ok=True); perf = sys.argv[3]; only = sys.argv[4:]
for n, p in R.rows("long.tsv"):
    if only and n not in only: continue
    t, c, e, said = R.run([perf, "record", "-q", "-e", "cpu-clock", "-F", "1999", "-g", "-o", str(o/(n + ".data")), str(R.S/"exe"/sys.argv[1]/n/"program")], R.offer(p))
    r = subprocess.run([perf, "report", "-i", str(o/(n + ".data")), "--no-children", "-g", "none", "--sort", "dso,symbol", "--stdio", "-F", "overhead,sample,dso,symbol"], capture_output=True, text=True).stdout
    (o/(n + ".txt")).write_text(r); print(n, round(t, 2), e, said[-80:] if e != 5 else "")

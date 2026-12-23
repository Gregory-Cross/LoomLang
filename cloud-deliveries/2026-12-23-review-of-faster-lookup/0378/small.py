"""Small programs: wall time of all 904 suite runs, images taking turns, lowest and median of N rounds; s. usage: small.py REPO N IMAGE..."""
import statistics, subprocess, sys, time
sys.path.insert(0, sys.argv[1] + "/reference/ocaml"); import run
plan = [[n, o, *a] for s in sorted(run.SUITES) for n, os, *a in run.SUITES[s][0]({}) for o in os]; t = {i: [] for i in sys.argv[3:]}
for _ in range(int(sys.argv[2])):
    for i in t:
        a = time.perf_counter()
        for p in plan: subprocess.run([i + "/ref", *p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t[i].append(time.perf_counter() - a)
for i, x in t.items(): print(i, "%.2f %.2f" % (min(x), statistics.median(x)))

"""Seconds of the evaluator as a sum of two parts, a for each MB of record and b for each million units of work: python3 -B model.py BENCH.jsonl... -- STARTS_AND_PROGRAMS (NAME=START=PROGRAM)
Least squares on the relative error of the medians (counting pipe). The work is read from the record of the compiled program."""
import json, os, pathlib, re, statistics as st, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
at = sys.argv.index("--"); t, size, work = collections.defaultdict(list), {}, {}
for f in sys.argv[1:at]:
    for l in open(f):
        r = json.loads(l)
        if r["sink"] == "count": t[r["name"], r["kind"]].append(r["wall_s"]); size[r["name"]] = r["bytes"] / 1e6
for job in sys.argv[at + 1:]:
    n, s, p = job.split("=")
    if n not in size: continue
    c, tail = again.Child("compiled", p, os.environ["LOOM_TREE"], s, "ordinary"), b""
    while b := os.read(c.p.stdout.fileno(), 65536): tail = (tail + b)[-200000:]
    c.end(); work[n] = int(re.findall(rb'"committed_pair":\[(\d+),', tail)[-1]) / 1e6
for side in ("evaluator", "compiled"):
    rows = [(n, size[n], work[n], st.median(t[n, side])) for n in work if len(t[n, side]) >= 3 and st.median(t[n, side]) > 0.02]
    A = [(m / y, w / y) for _, m, w, y in rows]; aa, ab, bb = sum(x * x for x, _ in A), sum(x * w for x, w in A), sum(w * w for _, w in A); ya, yb = sum(x for x, _ in A), sum(w for _, w in A); D = aa * bb - ab * ab
    a, b = (ya * bb - yb * ab) / D, (yb * aa - ya * ab) / D
    print("%s: %.4f s for each MB of record + %.5f s for each million of work" % (side, a, b))
    for n, m, w, y in rows: print("   %-16s %7.2f MB %8.2f M work  measured %7.3f  by the formula %7.3f" % (n, m, w, y, a * m + b * w))

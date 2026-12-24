"""Builds of the long starts, one after another in turn, N rounds: processor seconds. Every run must say the same as the first build.
argv: N, out.json, names (comma), builds (comma), cpu. With CPU given the run is tied to that processor."""
import json, os, pathlib, statistics, sys; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
N, out, names, builds, cpu = int(sys.argv[1]), sys.argv[2], sys.argv[3].split(","), sys.argv[4].split(","), sys.argv[5] if len(sys.argv) > 5 else None
if cpu: os.sched_setaffinity(0, {int(cpu)})
record = builds[0].startswith("mid-"); paths = dict(R.rows("mid.tsv" if record else "long.tsv")); res = {}
for k in range(N):
    for n in names:
        first = None
        for b in builds[k % len(builds):] + builds[:k % len(builds)]:
            t, c, e, said = R.run([str(R.S/"exe"/b/n/"program")], R.offer(paths[n]))
            if first is None: first = e, said
            if (e, said) != first or e != (0 if record else 5): sys.exit("DIFFERENT %s %s %s %s" % (n, b, e, said[-300:]))
            res.setdefault(n, {}).setdefault(b, []).append(round(c, 4))
    json.dump(res, open(out, "w"), indent=0)
for n, r in res.items():
    base = statistics.median(r[builds[0]]); print(n, *("%s %.3f (%.2f)" % (b, statistics.median(v), statistics.median(v) / base) for b, v in r.items()), sep=" | ")

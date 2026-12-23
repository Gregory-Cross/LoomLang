"""Sum the outputs of run.py given on the command line or on stdin."""
import collections, json, sys
c, bad, first = collections.Counter(), collections.Counter(), {}
for f in ([open(x) for x in sys.argv[1:]] or [sys.stdin]):
    d = json.load(f); c.update(d["count"])
    for s, w, n, t in d["bad"]: bad[s, w] += n; first.setdefault((s, w), t)
for k in sorted(c): print(f"{c[k]:8} {k}")
print("DIFFERENCES", sum(bad.values()))
for k, n in bad.most_common(25): print(n, *k, "e.g.", first[k][:420])

"""python3 -B table.py BENCH.jsonl... : the median of the runs (least to greatest), and the gain, for a counting pipe and a file."""
import collections, json, statistics as st, sys
d, size = collections.defaultdict(list), {}
for f in sys.argv[1:]:
    for l in open(f): r = json.loads(l); d[r["name"], r["kind"], r["sink"]].append(r["wall_s"]); size[r["name"]] = r["bytes"] or size[r["name"]]
def s(v): return "–" if not v else "%.3g (%.3g–%.3g)" % (st.median(v), min(v), max(v))
print("| Start | record, MB | evaluator, pipe | compiled, pipe | evaluator, file | compiled, file | compiled, nothing kept | gain, pipe | gain, file |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for n in dict.fromkeys(k[0] for k in d):
    e, c, ef, cf, cn = (d.get((n, *k), []) for k in (("evaluator", "count"), ("compiled", "count"), ("evaluator", "file"), ("compiled", "file"), ("compiled", "null")))
    m = lambda a, b: "%.1f" % (st.median(a) / st.median(b)) if a and b else "–"
    print("| %s | %.2f | %s | %s | %s | %s | %s | %s | %s |%s" % (n, size[n] / 1e6, s(e), s(c), s(ef), s(cf), s(cn), m(e, c), m(ef, cf), "" if len(e) == len(ef) == 5 else " <!-- %d and %d runs -->" % (len(e), len(ef))))

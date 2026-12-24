"""What a run costs before its first payment: the long starts with an allowance of 0 work, so the program reads, checks and installs all and stops at the
entry. Least and median of N processor and wall times, in milliseconds. argv: N, builds"""
import json, statistics, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
for n, p in R.rows("long.tsv"):
    d = json.loads(pathlib.Path(p).read_bytes()); size = pathlib.Path(p).stat().st_size; d["grant"]["W"] = 0
    offer = R.a1_emit.prepare(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1]; out = [n, "%d KB" % (size // 1000)]
    for b in sys.argv[2:]:
        x = [R.run([str(R.S/"exe"/b/n/"program")], offer) for _ in range(int(sys.argv[1]))]; assert all(y[2] == 5 and b"ending work" in y[3] for y in x), x[0]
        out.append("%s wall %.1f (%.1f) cpu %.1f" % (b, min(y[0] for y in x) * 1e3, statistics.median(y[0] for y in x) * 1e3, min(y[1] for y in x) * 1e3))
    print(" | ".join(out))

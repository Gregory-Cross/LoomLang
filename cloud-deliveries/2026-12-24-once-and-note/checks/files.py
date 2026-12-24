"""Are the programs of two trees the same files? argv: FIRST OTHER"""
import os, pathlib, sys
S = pathlib.Path(os.environ["S"]); a, b = sys.argv[1:3]
for k in ("four", "e3", "old", "shelf"):
    for c in ("gcc", "clang"):
        x = {p.parent.name: p for p in (S/"exe"/("%s-%s-%s" % (a, c, k))).glob("*/program")}; y = {p.parent.name: p for p in (S/"exe"/("%s-%s-%s" % (b, c, k))).glob("*/program")}
        n = len(open(S/"starts"/(k + ".tsv")).readlines()); x = {i: p for i, p in x.items() if int(i) < n}; y = {i: p for i, p in y.items() if int(i) < n}
        print(k, c, "programs", len(x), len(y), "the same file", sum(x[i].read_bytes() == y[i].read_bytes() for i in x.keys() & y.keys()))

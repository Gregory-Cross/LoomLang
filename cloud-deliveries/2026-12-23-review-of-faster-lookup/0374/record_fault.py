"""python3 -B record_fault.py REF N : does the record comparison see a program with the two operands of every sub and compare exchanged?"""
import collections, copy, pathlib, sys
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent / "shared")]
import draw, ref
c = collections.Counter()
for i in range(int(sys.argv[2])):
    d = draw.document(i, "plain"); e = copy.deepcopy(d)
    for f in e["program"]["definitions"].values():
        for n in f["sites"].values():
            if n[0] == "prim" and n[1] != "add": n[2].reverse()
    c["program changed, " * (e != d) + ("records differ" if ref.run(sys.argv[1], d) != ref.run(sys.argv[1], e) else "records same")] += 1
print(dict(c))

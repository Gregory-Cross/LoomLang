"""Widest natural that a priced step reads in the edition's own starts. usage: frozen_widths.py REF REPOSITORY"""
import sys, os, json, glob
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref
def walk(j):
    if isinstance(j, dict):
        for k, v in j.items():
            if k in ("width", "left_width", "right_width") and isinstance(v, int): yield v
            yield from walk(v)
    elif isinstance(j, list):
        for v in j: yield from walk(v)
c, top = Counter(), (0, "")
for f in sorted(glob.glob(sys.argv[2] + "/compiler/m2/editions/E3/*/*.json")):
    ex, out, err = ref.run(sys.argv[1], open(f, "rb").read(), "linked-exact")
    w = max([0] + [x for r in ref.records(out) for x in walk(r)]); c["none" if not w else "1-8" if w <= 8 else "9-32" if w <= 32 else "over 32"] += 1
    top = max(top, (w, os.path.basename(f)))
print("frozen starts by widest natural read or built:", dict(c), "; widest", top)

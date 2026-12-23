"""Own predictions on drawn documents outside the listing (shared/draw_earlier.py: random pools, two parameters, nested calls, stops, grants). usage: drawn.py REF SHARED_DIR COUNT"""
import sys, os, collections
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, sys.argv[2]]
import own, ref, draw_earlier
K = collections.Counter(); shown = 0
for i in range(int(sys.argv[3])):
    d = draw_earlier.document(i, seed=383); obs = ("ordinary", "linked-exact")[i % 2]; c, out, err = ref.run(sys.argv[1], d, obs)
    if c or b'"kind":"pre-entry"' in out: K["not entered (exit %d)" % c] += 1; continue   # not predicted by own.py
    try: w = own.predict(d, obs)
    except Exception as e: w = repr(e)
    g = own.observe(out); K["agree" if g == w else "DIFFER"] += 1
    if g != w and shown < 4:
        shown += 1; print("DIFF", i, obs, w if isinstance(w, str) else next(((a, b) for a, b in zip(g, w) if a != b), (len(g), len(w))))
print(dict(K))

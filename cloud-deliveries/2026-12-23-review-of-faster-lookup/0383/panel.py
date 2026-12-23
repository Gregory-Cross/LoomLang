"""Own predictions on the author's whole panel of purchases (his readplan as data). usage: panel.py REF SHARED_DIR DELIVERY_DIR"""
import sys, os, json, collections
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, sys.argv[2], sys.argv[3]]
import own, ref, compare
K = collections.Counter(); rest = collections.Counter()
for n, k, ast, d, obs in compare.readplan():
    c, out, err = ref.run(sys.argv[1], d, obs)
    if c or b'"kind":"pre-entry"' in out: rest[json.loads(out)["report"]["cause"] if not c else "exit %d" % c] += 1; continue
    g, w = own.observe(out), own.predict(d, obs); K[n, "agree" if g == w else "DIFFER"] += 1
    if g != w: print("DIFF", k, obs, next(((a, b) for a, b in zip(g, w) if a != b), None))
print(dict(K), "not entered", dict(rest))

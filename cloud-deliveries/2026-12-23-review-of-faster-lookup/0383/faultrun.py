"""Runs the author's own 17,988 purchases (his readplan and norm, imported as data) on the reference and on each planted fault.
usage: faultrun.py REF FAULTY SHARED_DIR DELIVERY_DIR
First: does the reference here repeat the author's archived output hashes. Then per fault: first purchase whose bytes differ, whose own.observe rows
differ, and whose normal form (the author's comparison) differs. A pass ends at the first difference in the author's normal form."""
import sys, os, json, lzma, base64, hashlib, subprocess, time
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[4]; sys.path[:0] = [H, sys.argv[3], D]
import own, ref, compare
from plant import F
P = compare.readplan()
rows = {}
for l in lzma.decompress(base64.b64decode("".join(open("%s/counts-%03d.xz.b64" % (D, i)).read() for i in range(10)))).splitlines(): r = json.loads(l); rows[r["i"]] = r
def go(exe, p, fault=""):
    os.environ["LOOM_FAULT"] = fault; b = ref.raw(p[3]); q = subprocess.run([exe, p[3]["batch"] + "/" + p[3]["start"], p[4], "program-stdin", str(len(b))], input=b, capture_output=True); return q.stdout, q.stderr, q.returncode
base = []; same = agree = 0
for i, p in enumerate(P):
    x = go(sys.argv[1], p); base.append((hashlib.sha256(x[0]).digest(), x[2])); same += hashlib.sha256(x[0]).hexdigest() == rows[i]["sha256"]; agree += rows[i]["match"]
print("purchases", len(P), "archived rows", len(rows), "marked match", agree, "output hash repeated here", same, flush=True)
for f in dict.fromkeys(n for n, *_ in F):
    first = {}; t = time.time(); n = 0
    for i, p in enumerate(P):
        x = go(sys.argv[2], p, f); n += 1
        if (hashlib.sha256(x[0]).digest(), x[2]) == base[i]: continue
        first.setdefault("bytes", i); y = go(sys.argv[1], p)
        if "own rows" not in first and (x[2] or own.observe(x[0]) != own.observe(y[0])): first["own rows"] = i
        if compare.norm(*x) != compare.norm(*y): first["author's form"] = i; break
    print(f, "after", n, {k: (P[i][0], P[i][1], P[i][4]) for k, i in first.items()} or "never differs", round(time.time() - t), "s", flush=True)

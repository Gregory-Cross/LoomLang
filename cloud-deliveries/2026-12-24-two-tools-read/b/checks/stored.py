"""stored.py HERE A CORPUS PART OF : the checker and the image on every stored start with a text, ordinary observer"""
import sys, pickle; sys.path.insert(0, sys.argv[1]); sys.set_int_max_str_digits(0)
from look import *
from collections import Counter
A = Path(sys.argv[2]); ck = load(A / "checker.py"); n = Counter(); most = (0,); big = (0,)
for w, raw, t, _ in pickle.load(open(sys.argv[3], "rb"))[int(sys.argv[4])::int(sys.argv[5])]:
    if not t: n["no text"] += 1; continue
    d = json.loads(raw); keep = {}; M0 = ck.Machine
    class M(M0):
        def run(self): r = M0.run(self); keep["steps"] = r[2]; return r
    ck.Machine = M; ok, rec = ck.examine(t, d); ck.Machine = M0
    if not ok: n["no: " + ("a report or rules" if "image" in (x := rec.decode()) or "ground" in x else x.split(":")[-1][:40])] += 1; continue
    most = max(most, (keep["steps"], w[-60:])); big = max(big, (len(rec), w[-60:])); im, _ = image(raw, t)
    try: offer = a1_emit.prepare(raw, "ordinary")[1]
    except Exception: n["yes, but no offer can be made"] += 1; continue
    g = lab.run(im, offer); ok = g[0] == 0 and g[1] == rec
    n["yes, the same" if ok else "yes, but the image reports before the run" if g[0] == 0 and b"pre-entry" in g[1] and g[1].count(b"\n") == 1 else "yes, but the image refuses the start" if g[0] == 2 and not g[1] else "yes, OTHER: exit %s %s" % (g[0], g[2][-90:])] += 1
print(json.dumps([dict(n), most, big]))

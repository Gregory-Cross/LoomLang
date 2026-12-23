import sys, rig
from rig import lab, programs
import os
LEN = os.environ.get("RETURN") == "length"  # return length(ak): same live values, a one-line result
def d(k):
    b = ("length", "a%d" % k) if LEN else "a%d" % k
    for j in range(k, 0, -1):
        s = "a%d" % (j - 1) if j > 1 else "x"
        b = ("let", "a%d" % j, ("tuple", s, s), b)
    return programs.start(dict(main=(["x"], b)), 5, ("len%d" if LEN else "dbl%d") % k)
for k in map(int, sys.argv[1:]):
    doc = d(k)
    try:
        img, meta = lab.image(lab.raw(doc), full=True)
    except Exception as w:
        print(k, "REFUSED", type(w).__name__, str(w)[:200]); 
        try: img = lab.image(lab.raw(doc)); meta = {}
        except Exception as w: print("  also without the size check:", str(w)[:200]); continue
    r = rig.go(img, doc)
    l = r.get("live") or {}
    print("k=%d exit=%s err=%r out=%d lastline=%d rss=%dK heap=%d big=%d blocks=%s/%s records=%s frame=%s cpu=%s\n    last=%r .. %r" % (k, r["exit"], r["err"], r["bytes"], r["lastlen"], r["rss"], r["heap"], r["big"],
        l.get("blocks_allocated"), l.get("blocks_freed"), l.get("records_published"), (meta.get("frames") or {}).get("root"), r["cpu"], r["last"][:90], r["last"][-160:][:160]), flush=True)

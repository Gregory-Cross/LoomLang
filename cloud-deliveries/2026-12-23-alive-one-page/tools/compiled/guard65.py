"""D: chain(n) has n+2 frames, the root's among them."""
import rig, json, sys
from rig import lab, programs
def show(t, doc):
    r = rig.go(lab.image(lab.raw(doc)), doc); l = r["live"] or {}
    print(t, "exit", r["exit"], "err", repr(r["err"]), "out", r["bytes"], "rss", r["rss"], "status", l.get("status"), "blocks", l.get("blocks_allocated"), l.get("blocks_freed"), "records", l.get("records_published"), "\n   ", r["last"][-150:].decode(), flush=True)
for n in (62, 63, 70): show("chain(%d)" % n, programs.chain(n))
# the work that is left when the refused call is asked: search the least W at which chain(63) ends at the guard and not at work
def stop(w):
    d = programs.chain(63, work=w); x = lab.run(lab.image(lab.raw(d)), lab.a1_emit.prepare(lab.raw(d), "ordinary")[1]); return lab.ending(x["out"])
lo, hi = 1, 10**6
while hi - lo > 1:
    m = (lo + hi) // 2
    if stop(m).get("cause") == "stack guard": hi = m
    else: lo = m
print("least W that meets the guard:", hi, stop(hi), "one less:", stop(lo))

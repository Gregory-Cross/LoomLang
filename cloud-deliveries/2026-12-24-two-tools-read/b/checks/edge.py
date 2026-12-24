"""edge.py HERE A : lines of 3,999,998 to 4,000,003 bytes, with the checker's bound of 3,000,000 taken off: does the image print them?"""
import sys; sys.path.insert(0, sys.argv[1])
from look import *
A = Path(sys.argv[2]); ck = load(A / "checker.py"); ck.MAX_LINE = 10**8
base = json.loads((A / "bases/add.json").read_bytes())
def doc(op, pad, big):
    d = json.loads(json.dumps(base)); d["batch"] = "B" * pad
    d["program"]["definitions"]["d"]["sites"]["r"] = ["prim", op, ["a", "b"]]
    if big: d["pool"]["three"] = ["natural", big, "1" * big]; d["grant"] = dict(W=10**9, C=10**9)
    return d
def size(d):
    t = lab.text(a1_emit.written(d)); ok, r = ck.examine(t, d); assert ok, r; return max(map(len, r.splitlines(True)))
for op, big in (("add", 48000), ("sub", 48000), ("compare", 0), ("add", 0)):
    at = 1 if big else 1000; pad = 1; s = size(doc(op, 1, big)); step = size(doc(op, 2, big)) - s
    while big and s > 3_990_000: big -= 500; s = size(doc(op, 1, big))
    pad = 1 + (4_000_000 - s) // step
    for p in (pad - 1, pad, pad + 1, pad + 2):
        d = doc(op, p, big); raw = a1_emit.written(d); t = lab.text(raw)
        for o in ("ordinary",):
            r = look(ck, raw, t, (o,)); print(op, big, p, "longest line", size(d), r[o][0], r[o][1][:150], flush=True)

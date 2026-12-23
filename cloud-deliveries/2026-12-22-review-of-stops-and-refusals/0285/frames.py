"""The frame of the image (one line and one LF, at most 8,000,000 bytes), which the evaluator does not have, and the three walk limits.
python3 -B frames.py REPO REF FOLDER"""
import sys
from common import *
from image import Image
import own
repo, ref, work = sys.argv[1:4]
I = Image(repo, work); raw = own.raw(own.doc()).encode()
exe, offer = I.built(I.bundle.bundle(raw, "production", None, 0)[0]), I.emit.prepare(raw, "ordinary")[1]
want = evaluator(ref, raw, "ordinary")[1]
wide = lambda n: offer[:-2] + b" " * (n - len(offer)) + offer[-2:]   # n bytes with the LF, blanks before the last brace
F = [("as prepared", offer, 0), ("empty", b"", 2), ("LF alone", b"\n", 2), ("no LF", offer[:-1], 2), ("two LF", offer + b"\n", 2), ("another line", offer + b"{}\n", 2), ("CR before LF", offer[:-1] + b"\r\n", None),
     ("8,000,000 bytes with LF", wide(8000000), 0), ("8,000,001 bytes with LF", wide(8000001), 3), ("8,000,000 bytes, no LF", wide(8000001)[:-1], 3)]
for n, b, code in F:
    c, out, err = I.child(exe, b)
    print("%-26s exit %d%s %s %s" % (n, c, "" if code is None else " as E3-a says" if c == code else " NOT AS E3-a SAYS: %d" % code, "the evaluator's bytes" if out == want else "%d bytes of records" % len(out), err))
for r in own.ROWS:
    if r["name"].startswith("limit/"):
        b = r["document"].encode(); w = evaluator(ref, b, r["observer"]); g = I.refuse(b, r["observer"])
        print("%-34s evaluator exit %d %s | image exit %s %s %s" % (r["name"], w[0], w[2][:120], g[1], g[3][:120], "same bytes" if w[1] == g[2] else "other bytes"))

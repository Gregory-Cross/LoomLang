"""B: memory of self tail call loops. const: each turn makes one pair that dies at once; list: builds n nested pairs, returned as its length;
listout: the same, returned whole; nat: a sum that doubles n times (one natural of n bits)."""
import sys, rig
from rig import lab, programs
E = programs.EQUAL
L = lambda b: ("if", "x", 0, {E: "l"}, ("turn", ("sub", "x", 1), b))
main = lambda e: (["x"], e)
kinds = dict(
    const=lambda n: dict(main=main(("turn", "x", 0)), turn=(["x", "l"], L(("tuple", "x", "x")))),
    list=lambda n: dict(main=main(("length", ("turn", "x", ("tuple",)))), turn=(["x", "l"], L(("tuple", "x", "l")))),
    chain1=lambda n: dict(main=main(("length", ("turn", "x", ("tuple",)))), turn=(["x", "l"], L(("tuple", "l")))),
    listout=lambda n: dict(main=main(("turn", "x", ("tuple",))), turn=(["x", "l"], L(("tuple", "x", "l")))),
    nat=lambda n: dict(main=main(("length", ("tuple", ("turn", "x", 1)))), turn=(["x", "l"], L(("add", "l", "l")))))
kind = sys.argv[1]
for n in map(int, sys.argv[2:]):
    doc = programs.start(kinds[kind](n), n, kind)
    img = lab.image(lab.raw(doc))
    r = rig.go(img, doc); l = r.get("live") or {}
    if "rss" not in r: print(kind, n, r); continue
    print("%s n=%d exit=%s err=%r out=%d lastline=%d rss=%dK heap=%s leaked=%s big=%s allocs=%s blocks=%s/%s cpu=%s last=%r" % (kind, n, r["exit"], r["err"], r["bytes"], r["lastlen"], r["rss"], r.get("heap"), r.get("leaked"), r.get("big"), r.get("allocs"),
        l.get("blocks_allocated"), l.get("blocks_freed"), r["cpu"], r["last"][-60:]), flush=True)

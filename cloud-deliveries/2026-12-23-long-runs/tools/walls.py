"""walls.py PART : where does each side stop, and what does it say?  Parts: before (the time before the first event), walk, bytes, deep, mutual."""
import json, os, sys, time
import long_programs as P, rig
from long_programs import define, start, raw, SAME, L, NEXT, P as V
OLD = os.environ.get("LOOM_EVALUATOR_OLD")
show = lambda r: {k: r[k] for k in ("exit", "cpu", "rss", "bytes", "lines")} | {"says": r["err"][:260]} | ({"end": rig.answer(r)} if r["exit"] == 0 else {})


def sides(name, d, compiled=True, old=False):
    e = rig.evaluator(d, exe=OLD if old else None)
    print(name, "start", len(d), "| evaluator" + " (unpatched)" * old, show(e), flush=True)
    if compiled:
        t = time.monotonic()
        try:
            im = rig.image(d); made = time.monotonic() - t; c = rig.compiled(im, d)
            print(name, "| compiled", show(c), "text and image in %.1f s" % made, "| equal", c["sha256"] == e["sha256"], flush=True)
        except BaseException as x:
            print(name, "| compiled: refused before the run:", type(x).__name__, str(x)[:200], flush=True)


DEEP = [define("main", ["x"], ("call", "down", V("x"))),
        define("down", ["n"], SAME(V("n"), L("zero"), L("zero"), ("call", "up", V("n"), ("call", "down", ("sub", V("n"), L("one")))))),
        define("up", ["a", "b"], ("add", V("a"), V("b")))]
part = sys.argv[1] if len(sys.argv) > 1 else None
if part == "before":
    for n in (10000, 30000, 90000):
        sides("sum, grant 1, n=%d" % n, raw(P.make("sum", n, bits=20, grant=1)), old=n == 90000)
if part == "walk":
    for n in map(int, sys.argv[2:]):
        sides("sum, grant 1, n=%d" % n, raw(P.make("sum", n, bits=20, grant=1)))
if part == "bytes":
    for bits, n in ((530, 45000), (580, 45000)):
        sides("sum of %d numbers of %d bits, grant 1" % (n, bits), raw(P.make("sum", n, bits=bits, grant=1)))
if part == "deep":
    for n in map(int, sys.argv[2:]):
        d = raw(start("deep-%d" % n, DEEP, n))
        most = [0]
        rig.evaluator(d, f=lambda l: most.__setitem__(0, max(most[0], len(l))))
        print("longest line", most[0])
        sides("waiting calls n=%d" % n, d, compiled=n < 100)
if part == "mutual":
    for n in map(int, sys.argv[2:]):
        sides("mutual n=%d" % n, raw(P.make("mutual", n)))

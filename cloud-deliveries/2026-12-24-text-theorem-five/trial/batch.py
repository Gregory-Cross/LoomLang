"""batch.py NAME : one part of the runs, counts to logs/TREE-NAME.json. Environment CC, OPT"""
import sys, time; from lab import *
N = sys.argv[1]; CC = os.environ.get("CC", "gcc"); OPT = os.environ.get("OPT", ""); T0 = time.time(); s = Sum(); same = 0
def go(name, d, depth=64, bare=False):
    global same
    f = image(d, depth, CC, OPT); z = run(f, d); s.add([name, depth], z)
    if bare:
        y = run(image(d, depth, CC, OPT, harness=False), d); assert (y.exit, y.out, y.err) == (z.exit, z.out, z.err), name; same += 1
    return z
progs = lambda: [*((n, four(d)) for n, d in text_docs()), *((n, own(n)) for n in OWN)]
if N == "bare":                       # the harness changes neither the exit nor a byte
    for n, d in progs():
        for g in (None, 7, 23): go(n, grant(d, g), 64, True)
if N == "inputs":
    for n, d in progs():
        for v, e in inputs(n, d):
            for depth in (64, 3, 2): go("%s(%s)" % (n, v), e, depth)
if N.startswith("grants"):
    depth = int(N[6:])
    for n, d in progs():
        f = image(d, depth, CC, OPT)
        for w in range(41): s.add(["%s W=%d" % (n, w), depth], run(f, grant(d, w)))
        for c in range(13): s.add(["%s C=%d" % (n, c), depth], run(f, grant(d, None, c)))
if N.startswith("plans"):
    depth = int(N[5:])
    for n, d in progs():
        f = image(d, depth, CC, OPT)
        for at in call_sites(d):
            for v in (1, 2, 3):
                for after in ("before-quote", "hold", "commit"):
                    for w in (None, 12): e = plan(grant(d, w), [*at, v], after); s.add(["%s %s %d %s" % (n, at, v, after), depth], run(f, e))
if N.startswith("set"):
    for kind in ("calls", "rules"):
        for n, d in set_docs(kind):
            d = four(d)
            for depth in (2, 3, 64):
                try: f = image(d, depth, CC, OPT)
                except ValueError as e: s.exits["not emitted for " + TREE] += 1; break
                s.add([n, depth], run(f, d))
                for w in (3, 9, 17): s.add([n, depth, w], run(f, grant(d, w)))
if N.startswith("hands"):             # edition 4's own starts for calls that are handed over
    for r in json.loads((M2 / "development/a1_hand.json").read_bytes()):
        for depth in (2, 3, 64): go(r["name"], r["start"], depth)
        f = image(r["start"], 64, CC, OPT)
        if "cut" not in r["name"]:
            for w in range(0, 41): s.add([r["name"], w], run(f, grant(r["start"], w)))
            for at in call_sites(r["start"]):
                for v in (1, 2, 5):
                    for after in ("before-quote", "hold", "commit"): s.add([r["name"], at, v, after], run(f, plan(r["start"], [*at, v], after)))
x = s.data(); x["bare_equal"] = same; out = "%s-%s-%s%s.json" % (TREE, N, CC, OPT); (HERE / "logs" / out).write_text(json.dumps(x))
print(out, "runs", x["runs"], "bad", x["bad"], x["exits"], "same as bare", same, "checks", sum(c[2] for c in x["counts"]), round(time.time() - T0, 1), "s", x["first"][:3], flush=True)

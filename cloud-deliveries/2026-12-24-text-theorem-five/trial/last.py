"""last.py [table|sweep PART] : a call in the last allowed frame"""
from lab import *
def big(n): return doc(dict(main=D("x", "r", r=["call", "s", ["a"]], a=L("main.x")), s=dict(four(dict(text_docs())["sum"])["program"]["definitions"]["sum"])), P01, n) if 0 else None
base = four(dict(text_docs())["sum"]); base["pool"]["input"] = 100; base["grant"] = dict(W=10**6, C=10**6)
def stopline(z):
    """the line of the event that wasn't done: the last line with an event's site before the projection"""
    for l in reversed(z.out.splitlines()[:-1]):
        d = json.loads(l)
        if d["kind"] == "private-event": return d
def tell(z): return "exit %d, last line %s%s" % (z.exit, json.dumps(z.stop, separators=(",", ":")), ", stderr " + z.err[-1] if z.err else "")
if sys.argv[1] == "table":
    print("tree", TREE)
    for depth in (1, 2, 3, 64):
        f = image(base, depth); at = ("main", "startSum", 1) if depth == 1 else ("sum", "tail", depth - 1)
        lo, w = 0, 10**5; assert run(f, grant(base, w)).cause == "stack guard"
        while w - lo > 1: # less work never brings a run further
            m = (lo + w) // 2; lo, w = (lo, m) if run(f, grant(base, m)).cause == "stack guard" else (m, w)
        if depth == 2: print("  the stop line's terminal:", json.dumps(stopline(run(f, grant(base, w)))["terminal"]))
        for W, word in ((w, "enough work"), (w - 1, "one too little")):
            for after in (None, "before-quote", "hold", "commit"):
                for cause in ("planned", "stack guard") if after else ("",):
                    e = grant(base, W); e = plan(e, at, after, cause) if after else e
                    z = run(f, e); q = stopline(z); assert not z.bad and (q["definition"], q["occurrence"], q["visit"]) == at, q
                    print("depth %d | %s | %s%s | %s, phase %s" % (depth, word, after or "no plan", " (%s)" % cause if cause else "", tell(z), q["phase"]))
    sys.exit()
k, n = map(int, sys.argv[2].split("/")); seen, bad = collections.Counter(), []
jobs = [*((n, four(d)) for n, d in text_docs()), *((n, own(n)) for n in OWN)]
for name, d in jobs[k - 1::n]:
    deep = image(d, 64); shallow = {q: image(d, q) for q in (1, 2, 3)}
    for at in call_sites(d):
        for v in (1, 2, 3):
            for after in ("before-quote", "hold", "commit"):
                for cause in ("stack guard", "tea"):
                    for w in (None, 5, 14, 15, 16, 17, 18, 25):
                        e = plan(grant(d, w), [*at, v], after, cause); full = None
                        for q, f in shallow.items():
                            z = run(f, e); full = full or run(deep, e); eq = z.out == full.out; g = z.cause == "stack guard"
                            bad += z.bad[:1]
                            kind = "exit %d, %s, record %s that of depth 64" % (z.exit, "stack guard in the last line" if g else "no stack guard", "is" if eq else "isn't"); seen[kind] += 1
                            if full.exit == 0 and FOUR and (z.exit == 0) != eq: bad.append([name, at, v, after, cause, w, q, z.exit])
                            if z.exit not in (0, 3): bad.append([name, z.exit, z.err])
print(TREE, sys.argv[2], json.dumps(seen, indent=1), "bad", len(bad), bad[:3])

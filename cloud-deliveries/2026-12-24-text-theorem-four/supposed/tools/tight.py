"""Are the tables that the emitter sizes for D=4 frames really filled in runs, so that r_open, r_step, r_enter are tried at the edge? Each table one place shorter."""
from base import *; import progs
b = Bench(TREE, WORK / "tight"); import calls, a1_emit; calls.DEPTH = a1_emit.DEPTH = b.bundle.DEPTH = 4
def shorter(which):
    def f(t):
        m = re.search(r'",nodes,(\d+),(\d+),loom_a1_tickets,loom_a1_visits,&loom_a1_projection,(?:loom_a1_sets|NULL),(?:loom_a1_positions|NULL),(\d+),(\d+),.*(?:loom_a1_subjects|NULL),(\d+),NULL,NULL,0\};', t); place = dict(tickets=2, sets=3, positions=4, subjects=5)[which]
        n = int(m[place]); t = t[:m.start(place)] + str(n - 1) + t[m.end(place):]
        return re.sub(r"(loom_a1_%s\[)%d\]=" % (which, n), r"\g<1>%d]=" % (n - 1), t)
    return f
for name, x in (("sum", 4), ("nestself", 6), ("ackish", 5), ("mutual", 6)):
    d = progs.A[name]; d["pool"]["input"] = x; d["grant"] = dict(W=10**6, C=10**6); out = []
    for which in (None, "tickets", "sets", "positions", "subjects"):
        try: p = b.image(d, shorter(which) if which else None, single=False)
        except SystemExit as e: out.append((which, "no image: " + str(e)[:80])); continue
        c, o, err, _, _ = b.run(p, d); out.append((which or "as emitted", c, err.strip()[:60]))
    print(name, *out, sep="\n   ")

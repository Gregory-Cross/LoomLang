"""python3 -B healthy.py S REF : every document of every bank, both observers, compiled against the evaluator. Writes S/healthy.json, the cells that agree."""
from banks import *
b = banks(); docs = {}
for k in b:
    for h, (n, t) in unique(b[k]).items(): docs.setdefault(h, t)
bench = Bench("h")
def one(x):
    h, t = x; p = bench.program(t); r = {}
    for o in OBS:
        c, out, err = ref.run(REF, t, o)
        if p is None: r[o] = ("not compiled", None, "evaluator exit %d" % c); continue
        try: w = build.wire(t, o)
        except ValueError as e: r[o] = ("no offer", None, str(e)[:80]); continue
        a = build.child(p, w); same = (a[0], a[1]) == (c, out) and (not a[2] if c == 0 else True)
        r[o] = (("same: " if same else "DIFFERENT: ") + (build.ending(a[1]) if a[1] else "refusal, exit %d without a record" % a[0]), hashlib.sha256(a[1]).hexdigest(), a[2][-120:])
    return h, r
done = dict(map(one, docs.items()))
(S / "healthy.json").write_text(json.dumps(done))
for k in b:
    u = unique(b[k]); c = collections.Counter(done[h][o][0].split(": ")[0] + ": " + done[h][o][0].split(": ", 1)[-1] if ":" in done[h][o][0] else done[h][o][0] for h in u for o in OBS)
    print(k, len(b[k]), "documents,", len(u), "different;", dict(c.most_common()))
    for h in u:
        for o in OBS:
            if done[h][o][0][0] in "Dn" and not done[h][o][0].startswith("not"): print("   ", u[h][0], o, done[h][o][0], done[h][o][2])

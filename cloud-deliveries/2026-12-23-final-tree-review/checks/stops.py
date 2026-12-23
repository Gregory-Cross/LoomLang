"""stops.py K N : of twenty chosen programs, the K-th of every N: a stop at every paid event, at each of the three boundaries, both observers in turn."""
import collections, copy, json, os, sys
sys.path.insert(0, os.environ["LOOM_CHECKS"]); sys.set_int_max_str_digits(0)
import both, draw
SEVEN = set(draw.SEVEN)
def committed(text): return [r for r in map(json.loads, text.splitlines()) if r["kind"] == "private-event"]
def chosen():
    """The first twenty drawn programs that end in a result after 30 to 130 events, with at least five of the seven, and together with each of them ten times."""
    out, seed = [], 5000
    while len(out) < 20:
        d = draw.document(seed, 300, 5); seed += 1; e = both.evaluated(d, "ordinary", 5)
        if e[0] != 0: continue
        r = committed(e[1]); names = {x["event"] for x in r}
        if 30 <= len(r) <= 130 and len(names & SEVEN) >= 5: out.append((d, r))
    return out
k, n = int(sys.argv[1]), int(sys.argv[2]); count, ops, bad = collections.Counter(), collections.Counter(), 0
for i, (d, events) in enumerate(chosen()):
    for x in events: ops[x["event"]] += (k == 0)
    if i % n != k: continue
    images = {m: both.image(d, m) for m in both.MODES}
    for j, x in enumerate(events):
        site = x["source"]; sel = [x["definition"], x["site"].split(".", 1)[1] if x["event"] != "entry" else "entry", x["visit"]]
        for b, after in enumerate(("before-quote", "hold", "commit")):
            e = copy.copy(d); e["context"] = dict(d["context"], schedule=dict(selection=sel, after=after, cause="operator"))
            o = both.OBSERVERS[(j + b) % 2]; m = both.MODES[(j + b + i) % 2]
            a, c = both.evaluated(e, o), both.compiled(images[m], e, o); w = both.difference(a, c)
            ends = "refused" if a[0] == 2 else "stopped" if b'"HostStop"' in a[1] or b'"stop"' in a[1].splitlines()[-1] else "ran on"
            count[after + " " + ends + (" DIFFERENT" if w else " equal")] += 1
            if w and bad < 5: bad += 1; print(i, sel, after, w[:400], flush=True)
print("TOTAL part", k, dict(count), dict(ops))

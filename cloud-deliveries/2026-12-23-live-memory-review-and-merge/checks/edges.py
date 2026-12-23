"""edges.py REGULAR PROBE : documents at the edge of L-a, and the probe image against the regular one under a4-live."""
import sys, json, copy
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "own")]
import draw; from compare import call
p = draw.draw(0); G = {"W": 50, "C": 50, "L": 50}; bad = 0
def say(name, g, want, profile="a4-live"):
    global bad
    c, o, e = call(sys.argv[1], draw.document(p, g, None, profile)); r = json.loads(o.splitlines()[-1]) if o else {}
    got = "exit 2" if c == 2 else "ground " + str(r["report"]["cause"]) if r.get("kind") == "pre-entry" else "enters" if c == 0 else "exit %d" % c
    if got.startswith("ground"): got += " %s x%d" % (json.dumps(r["report"].get("locus")), len(o.splitlines()))
    ok = got.startswith(want); bad += not ok; print("%-46s %-7s %s %s" % (name, "ok" if ok else "WRONG", got, e.decode().strip()[:110]))
say("all three", G, "enters")
for k in "WCL": say("without " + k, {q: v for q, v in G.items() if q != k}, "ground missing-required-grant")
say("none", {}, "ground missing-required-grant"); say("L = 0 is present", {**G, "L": 0}, "enters"); say("L = 10^40", {**G, "L": 10**40}, "enters")
for v in ("7", -1, 1.5, None, [7], True): say("L = %r" % (v,), {**G, "L": v}, "exit 2")
say("a fourth member", {**G, "M": 1}, "exit 2"); say("a fourth member and L absent", {"W": 1, "C": 1, "M": 1}, "exit 2"); say("L wrong and W absent", {"C": 1, "L": -1}, "exit 2")
say("L under a3b-pair", G, "exit 2", "a3b-pair"); say("L under a3a-pair", G, "exit 2", "a3a-pair")
n = d = err = 0
for s in [*range(60), *range(100000, 100030)]:
    doc = draw.document(draw.draw(s), {"W": 500, "C": 900, "L": 45 if s % 3 else 10**6})
    for ob in ("ordinary", "linked-exact"): a, b = call(sys.argv[1], doc, ob), call(sys.argv[2], doc, ob); n += 1; d += a[:2] != b[:2]; err += bool(b[2])
print("probe image, records unlike the regular image's:", d, "of", n, "· with a diagnostic stream:", err); sys.exit(bool(bad or d))

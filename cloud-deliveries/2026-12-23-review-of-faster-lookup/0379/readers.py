"""What the readers were shown, and the ten scenarios through all three texts with my own evaluator build."""
import glob, re, collections
from forms import *
A = glob.glob(S + "/b/0379/dot-deliveries/*DOT-0379-*")[0]
sites = collections.Counter(); amp = rules = 0
for f in sorted(glob.glob(A + "/programs/*.start.json")):
    g = json.load(open(f))["program"]; n = f.split("/")[-1][:-11]; amp += open(A + "/programs/%s.compact" % n).read().count("&"); ops = collections.Counter(s[0] for d in g["definitions"].values() for s in d["sites"].values()); rules += sum("rules" in d for d in g["definitions"].values())
    odd = [s for d in g["definitions"].values() for s in d["sites"] if not re.fullmatch("[a-z][a-z0-9]*", s)]
    t = open(A + "/programs/%s.nested" % n).read(); print(n, dict(ops), "definitions", len(g["definitions"]), "| unusual site names", len(odd), "| leading spaces in NESTED: %d of %d bytes" % (sum(len(l) - len(l.lstrip()) for l in t.splitlines()), len(t)))
print("shared & in all reader programs:", amp, "| definitions by rules:", rules, "| unnamed sites:", sum(len(re.findall(r"[!~]:", open(f).read())) for f in glob.glob(A + "/programs/*.compact")))
l = [x.split(" =")[0].strip() for x in open(A + "/programs/P5.loom").read().split("def check(")[1].split("end\n")[0].splitlines()[1:]]; print("P5 explicit, order of the sites of check:", l[:12], "alphabetic:", l == sorted(l))
P = {"nested": N.parse_nested, "compact": N.parse_compact, "loom": lambda t: O.parse(t, graph_only=True)[0]}
for n, gr in (("P1", None), ("P1", (3, 5)), ("P1", (31, 2)), ("P1", (30, 2)), ("P1", (31, 1)), ("P2", None), ("P3", None), ("P4", None), ("P4-planted", None), ("P5", None), ("P5", (2, 10)), ("P5", (5, 10))):
    d = json.load(open(A + "/programs/%s.start.json" % n)); out = set()
    if gr: d["grant"] = dict(W=gr[0], C=gr[1])
    for k, p in P.items(): out.add(ref.run(REF, dict(d, program=p(open(A + "/programs/%s.%s" % (n, k)).read())))[:2])
    out.add(ref.run(REF, d)[:2]); (st, b), = out; L = [json.loads(q) for q in b.splitlines()]; ev = [q for q in L if q["kind"] == "private-event"]; e = ev[-1]
    print(n, gr or "", {k: v for k, v in L[-1]["projection"].items() if k in ("result", "stop")}, "paid", e["committed_pair"], "| last", e["site"], "asked", e["requested"], "missing", e["deficits"], "| calls", sum(q["event"] == "call" for q in ev), "compares", sum(q["event"] == "compare" for q in ev), "| first body sites", [q["site"] for q in ev[1:5]])

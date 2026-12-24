"""Hand answers of docs30.json against dot's two models and, for ends and prices, the reference evaluator.

usage: python3 run30.py MODELS EVALUATOR_BUILD
MODELS holds alive.py and count.py of dot/0563 unchanged; EVALUATOR_BUILD is what linux-quickstart.py built
from the base with the eight patches. The evaluator knows no L: it gets the same start under a4-pair, so it
checks admission, ending and the pair paid of the runs that this limit doesn't stop.
"""
import copy, json, pathlib, subprocess, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
from alive import Run
from count import Count
here = pathlib.Path(__file__).resolve().parent
rows = json.loads((here / "docs30.json").read_text(encoding="utf-8"))

def word(end):
    if "result" in end: return "return"
    if "failure" in end: return "failure"
    return end["stop"].get("axis") or "planned"
def models(doc, L):
    d = copy.deepcopy(doc); d["grant"]["L"] = L
    a, c = Run(d).run(), Count(d).run()
    one = dict(requests=[e["values"] + e["calls"] + e["growth"] for e in a.events if e["check"]], end=word(a.end), largest=a.largest, paid=list(a.paid))
    two = dict(requests=[v + k + g for v, k, g, ok in c.checks], end=word(c.end), largest=c.peak, paid=list(c.paid))
    return one, two, a.end
def evaluator(doc):
    d = copy.deepcopy(doc); del d["grant"]["L"]; d["context"]["descriptors"]["profile"] = "a4-pair"
    sel = next(((n, s) for n, q in d["program"]["definitions"].items() for s, r in q["sites"].items() if r[0] not in ("let", "case_of")))
    d["selection"] = [*sel, 1]
    data = json.dumps(d).encode()
    p = subprocess.run([sys.argv[2] + "/evaluator", "next-editions/" + d["start"], "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True)
    if p.returncode: return dict(exit=p.returncode, says=p.stderr.decode()[:200])
    lines = [json.loads(x) for x in p.stdout.splitlines()]
    last = [x for x in lines if x["kind"] == "private-event"][-1]
    pr = lines[-1]["projection"]
    return dict(end="return" if "result" in pr else "failure" if "failure" in pr else pr["stop"].get("axis") or "planned", paid=last["committed_pair"], projection=pr)

bad = 0
for r in rows:
    h, doc, notes = r["hand"], r["start"], []
    tries = [(doc["grant"]["L"], h["requests"], h["end"], h["largest"])]
    if "below" in h:
        m = h["largest"]; k = h["requests"].index(m) + 1
        tries += [(m - 1, h["requests"][:k], "live", h["below"]), (m + 1, h["requests"], h["end"], m)]
    for L, req, end, largest in tries:
        one, two, full = models(doc, L)
        for who, got in (("alive", one), ("count", two)):
            if (got["requests"], got["end"], got["largest"]) != (req, end, largest): notes.append(f"L={L} {who}: {got} for {req} {end} {largest}")
        if one["paid"] != two["paid"]: notes.append(f"paid {one['paid']} {two['paid']}")
    one, _, full = models(doc, doc["grant"]["L"]); ev = evaluator(doc)
    if h["end"] != "live" and (ev.get("end"), ev.get("paid")) != (one["end"], one["paid"]): notes.append(f"evaluator {ev} for {one['end']} {one['paid']}")
    bad += bool(notes)
    print(r["id"], h["end"], one["paid"], "agree" if not notes else "DIFFER", *notes)
print("documents", len(rows), "with a difference", bad)

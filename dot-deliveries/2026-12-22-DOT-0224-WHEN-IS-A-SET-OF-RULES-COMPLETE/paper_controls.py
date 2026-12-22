"""Bounded arithmetic and paper-example control only; no Loom source execution."""
from pathlib import Path
import hashlib
import itertools
import json
import re

root = Path(__file__).resolve().parent
inputs = root.parent / "inputs"
bind = json.loads((root / "INPUT_BINDINGS.json").read_bytes())
assert bind["number"] == 224
assert len(bind["files"]) == 37
for row in bind["files"]:
    p = inputs / row["path"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == row["sha256"], row
    assert row["commit"] == bind["pin"]
print("37/37 public blobs hash match")

paths = {"D": "docs/design/DESIGN.md",
         "E": "compiler/m2/editions/E3/EDITION.md",
         "M": "docs/spec/evaluator/MATCH.md",
         "G": "docs/spec/evaluator/GUARDS.md"}
count = 0
for name in ("COVERAGE.md", "GUARDS.md"):
    for row in (root / name).read_text().splitlines():
        ref = re.match(r"\| ([DEMG]) [^:]*?L(\d+): “(.*?)”", row)
        if not ref:
            continue
        source, number, quote = ref.groups()
        src = (inputs / paths[source]).read_text().splitlines()[int(number)-1]
        assert quote in src, (source, number, quote)
        count += 1
print(count, "table quotations exact")

sources = [r for r in bind["files"] if "/mixed/" in r["path"]]
assert len(sources) == 20
forms = {}
for row in sources:
    d = json.loads((inputs / row["path"]).read_bytes())
    profile = d["context"]["descriptors"]["profile"]
    defs = d["program"]["definitions"]
    ruled = [key for key, val in defs.items() if "rules" in val]
    forms[d["start"]] = d
    print("fixture", d["start"], profile, d["grant"], "ruled", ruled, "selected", d["selection"])
for k, grant in [("Fail", 3), ("CallShort", 2)]:
    d = forms[k]
    assert d["grant"] == {"W": grant, "C": 0}
    assert d["program"]["definitions"]["d"]["sites"]["n0"] == ["call", "f", ["n1"]]
    assert d["program"]["definitions"]["f"]["rules"][0]["patterns"][0][0:3] == ["con", "a", 1]
    assert d["pool"][d["admissions"][d["offered"][0]]] == 0
    assert d["selection"] == ["d","n0",1]
d = forms["NoRules"]
assert d["context"]["descriptors"]["profile"] == "a3a-pair"
assert d["program"]["definitions"]["d"]["sites"]["n0"][0] == "literal"
assert "rules" in d["program"]["definitions"]["f"]

# Tiny toy patterns only. A wildcard is None. Values are bounded tuple tags.
b0 = ("B0", ())
b1 = ("B1", ())
w0 = ("Box", (b0,))
w1 = ("Box", (b1,))
cases = [
    ("A", [(None, 0)], [b0,b1], b1, 0),
    ("B", [(None, 0),(b0,1)], [b0,b1], b0, 0),
    ("C", [(b0,0),(b1,1)], [b0,b1], b1, 1),
    ("D", [(w0,0),(w1,1)], [w0,w1], w1, 1),
    ("E", [(b0,0)], [b0,b1], b1, None)]
def first_match(heads, v):
    return next((out for pat,out in heads if pat is None or pat == v), None)
for label, heads, domain, value, expected in cases:
    result = first_match(heads, value)
    assert result == expected
    first_all = any(pat is None for pat,_ in heads)
    last_all = heads[-1][0] is None
    census = all(first_match(heads, v) is not None for v in domain)
    assert census == (label != "E")
    print("toy",label,"return" if result is not None else "unmatched",result,
          "any wildcard",first_all,"last wildcard",last_all,"census",census)
# Simple event trace ledger. The exact sample is captured only at paid f.
def ledger(events, grant, end):
    committed, sample = [], None
    for event in events:
        if grant == 0:
            return ("stop:" + event, len(committed), grant,
                    sample if sample is not None else (0, grant))
        grant -= 1
        committed.append(event)
        if event == "f":
            sample = (1, grant)
    return end, len(committed), grant, sample if sample is not None else (0, grant)
base = ["entry","arg"]
yes = base + ["q","qbody","f","fbody"]
no = base + ["q","qbody"]
unguarded = base + ["f","fbody"]
ledger_cases = [
    ("G1", yes, 6, "return", ("return",6,0,(1,1))),
    ("G2", no, 6, "failed", ("failed",4,2,(0,2))),
    ("G3", yes, 4, "return", ("stop:f",4,0,(0,0))),
    ("G4", yes, 3, "return", ("stop:qbody",3,0,(0,0))),
    ("G5", yes, 2, "return", ("stop:q",2,0,(0,0))),
    ("U1", unguarded, 6, "return", ("return",4,2,(1,3))),
    ("U2", unguarded, 4, "return", ("return",4,0,(1,1))),
    ("Fail", base+["f"],3,"failed",("failed",3,0,(1,0))),
    ("CallShort", base+["f"],2,"failed",("stop:f",2,0,(0,0))),
    ("E2", base+["f"],2,"failed",("stop:f",2,0,(0,0)))]
for label, events, grant, terminal, expect in ledger_cases:
    result = ledger(events,grant,terminal)
    assert result == expect,(label,result,expect)
    print("ledger",label,result)
print("G6 and NoRules are pre-entry cases, not event-ledger runs")
for k in range(1,5):
    vecs = list(itertools.product((0,1),repeat=k))
    # In the two-head family, the first bit distinguishes which row;
    # one matched head has k checked positions, other row may fail at first.
    checks = sum(k + v[0] for v in vecs)
    assert len(vecs) == 2**k and k*len(vecs) <= checks <= len(vecs)*2*k
    print("cartesian count",k,len(vecs),checks,"bound",len(vecs)*2*k)
print("PAPER CONTROLS PASS; no compiler/evaluator replay")

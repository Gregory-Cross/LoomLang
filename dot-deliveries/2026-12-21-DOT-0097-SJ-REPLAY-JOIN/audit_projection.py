"""Cross-check the shipped projection from the pinned public metadata."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

base, projection = map(Path, sys.argv[1:])
sj = base / "compiler/m2/frozen/A1/addenda/SJ"
def j(p):
    return json.loads(p.read_bytes())

starts = {f"SJ{i}": sj / "starts" / f"SJ{i}.json" for i in (1,2,3,4)}
modes = ["development", "production"]
obs = ["linked-exact", "ordinary"]
rows = j(projection)["obligations"]
controls = j(sj / "CONTROLS.json")["rows"]
receipt = j(sj / "RECEIPTS.json")
edge = j(sj / "EDGES.json")
assert not edge["edges"]
assert len(rows) == len(controls) == len(receipt) == len(edge["reach"]) == 16
for i, (mode, s, o) in enumerate(itertools.product(modes, starts, obs)):
    k = f"healthy/{s}/{o}/{mode}"
    v = rows[i]
    [c] = [raw for raw in controls if raw["receipt"] == k]
    [e] = [raw for raw in edge["reach"] if raw["receipt"] == k]
    st = j(starts[s])
    r = receipt[k]
    assert v["receipt"] == k
    assert v["key"] == [f"B3/{s}", None, f"healthy/{s}", o, mode]
    assert v["source_sha256"] == hashlib.sha256(starts[s].read_bytes()).hexdigest()
    assert (v["grant"], v["selected_occurrence"], v["reach_point"]) == (st["grant"], st["selection"], e["points"][0])
    assert (v["terminal_class"], v["O8_jumps"], v["O9_activation_ids"]) == (c["terminal_class"], c["account"]["O8_jumps"], c["account"]["O9_frames"])
    assert (v["stop"], v["after_hold"], v["last_expected_commit"]) == (c["stop"], c["after_hold"], c["last_expected_commit"])
    assert (v["configuration"], v["expected_stream_sha256"], v["raw_reference_stream_sha256"]) == (r["configuration"], r["stream"]["sha256"], e["source"]["stream_sha256"])
    assert v["compiled_receipt"] == "NOT RUN"
print("Projection cross-check: 16 of 16 rows; 16 of 16 compiled NOT RUN")
print("Author audit of static labels only; no reference or compiled replay")

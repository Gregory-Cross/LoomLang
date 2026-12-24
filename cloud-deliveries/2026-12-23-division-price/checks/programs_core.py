"""Runs one start and works out the price of every event again under each change."""
import json, collections
from loom import run
from prices import work, SETS
def measure(ev, doc, want=None):
    lines = [json.loads(l) for l in run(ev, doc).decode().splitlines()]
    tot = collections.Counter(); share = collections.Counter(); n = 0
    for l in lines:
        if not l.get("debit_attempted"): continue
        w = l["event_debit"][0]; n += 1
        e = next((f["e4_price"] for f in l["fragments"] if "e4_price" in f), None)
        if e and "wrong" not in e["route"]:
            row, a, b = e["route"], e["a"], e["b"]; x0 = row == "shl.natural" and l["fragments"][0]["operand_headers"][0]["width"] == 1 and l["committed_pair"] and e.get("a") == 1 and _zero(l)
            assert work(row, a, b) == w, (row, a, b, w)
            for k, c in SETS: tot[k] += work(row, a, b, x0, frozenset(c))
            share[row] += w
        else:
            for k, _ in SETS: tot[k] += w
            share["old rows"] += w
    end = lines[-1]["projection"]; assert "stop" not in end, end
    if want is not None: assert str(end.get("result")) == str(want), (end, want)
    return tot, share, n, end.get("result")
def _zero(l):
    return any(f.get("phase") == "Stage" and f.get("width") == 1 and f.get("natural") == 0 for f in l["fragments"])

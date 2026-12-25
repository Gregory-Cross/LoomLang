#!/usr/bin/env python3
"""The answers by hand in gaps.py against evaluators.   python3 hand.py [REFERENCE]      ev.py, and the reference evaluator byte for byte with it
Then each start must notice the trials that it is for."""
import json, subprocess, sys
import ev, gaps, mis, trials
def seen(code, text):
    """exit, end, what is left"""
    if code: return (code, None, None)
    last = json.loads(text.split("\n")[-2])
    if last["kind"] == "pre-entry": return 0, ("ground", last["report"]["cause"]), None
    p = last["projection"]; end = next((k, p[k]) for k in ("result", "stop", "failure") if k in p)
    if end[0] == "failure": end = "failure", end[1]["payload"]["arguments"]
    return 0, end, json.loads(text.split("\n")[-3]).get("settled") or json.loads(text.split("\n")[-3])["available"]
bad = 0
for name, for_, why, d, hand in gaps.ROWS:
    raw = (json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    both = {o: ev.record(raw, o) for o in ("ordinary", "linked-exact")}
    got = seen(*both["linked-exact"])
    if got != hand: bad += 1; print("HAND", name, "by hand", str(hand)[:200], "| ev.py", str(got)[:200], both["linked-exact"][1][:100] if got[0] else "")
    if len(sys.argv) > 1:
        for o, (c, t) in both.items():
            r = subprocess.run([sys.argv[1], f"{d['batch']}/{d['start']}", o, "program-stdin", str(len(raw))], input=raw, capture_output=True)
            if r.returncode != c or c == 0 and r.stdout != t.encode() or c == 2 and r.stdout: bad += 1; print("REFERENCE", name, o, r.returncode, c, r.stderr[:200], t[:80] if c else "")
    trials.DOCS = [(name, raw, [(o, c, t if c == 0 else "") for o, (c, t) in both.items()])]
    for k in for_.split():
        m = next(m for m in mis.M if m[0] == k); r = trials.trial(m)
        if r[2] != 1 or r[4] and hand[0] != 2:             # a document let in that must be refused may break the changed program bad += 1; print("MISSED", name, k, m[1], r[2:])
print(len(gaps.ROWS), "starts,", bad, "wrong")

"""Run the 26 reports and 12 interruptions of byte-cases.json, both observers. Reports: the exact line. The four range causes are named.
Interruptions: exit, and the public projection line where the file gives it."""
import json
from common import *
J = json.load(open(REPO + "/compiler/m2/editions/E3/byte-cases.json"))
RANGE = {"root-case-number-out-of-range", "case-number-out-of-range", "branch-number-out-of-range", "pattern-alternative-out-of-range"}
SEL = {"visit-zero", "unknown-occurrence", "structural-selection"}
bad = 0; seen = set()
for c in J["reports"]:
    d = c["offer"]; key = d["batch"] + "/" + d["start"]; want = c["expected_line"].encode(); rep = json.loads(want)["report"]; seen.add(rep["cause"])
    for obs in ("ordinary", "linked-exact"):
        b = enc(d) + b"\n"; code, out, err = raw_run([key, obs, "program-stdin", str(len(b))], b)
        if obs == c["observer"]: ok = (code, out) == (c["exit"], want)
        elif rep["cause"] in SEL: ok = code == 0 and b'"pre-entry"' not in out and b"public-projection" in out
        else: ok = (code, out) == (0, want.replace(b'"observer":"ordinary"', b'"observer":"linked-exact"'))
        bad += not ok; print(d["start"], obs, "exit", code, rep["cause"], json.dumps(rep["locus"]), "RANGE CAUSE" if rep["cause"] in RANGE else "", "ok" if ok else "DIFFERS " + err + out.decode()[:300])
print("keys of an interruption", sorted(J["interruptions"][0]))
for c in J["interruptions"]:
    d = c["offer"]; key = d["batch"] + "/" + d["start"]
    for obs in ("ordinary", "linked-exact"):
        b = enc(d) + b"\n"; code, out, err = raw_run([key, obs, "program-stdin", str(len(b))], b); last = out.splitlines(True)[-1] if out else b""
        p = json.loads(last)["projection"] if last else {}
        lines = [v for k, v in c.items() if isinstance(v, str) and v.startswith("{") and json.loads(v).get("kind") == "public-projection" and json.loads(v).get("observer") == obs]
        ok = code == 0 and set(p.get("stop", {})) == {"cause"} and all(l.encode() == last for l in lines)
        bad += not ok; print(d["start"], obs, "exit", code, "stop", p.get("stop"), "line compared" if lines else "no line given", "ok" if ok else "DIFFERS " + err)
print("reports", len(J["reports"]), "distinct causes", len(seen), "range causes", sorted(seen & RANGE), "bad", bad)

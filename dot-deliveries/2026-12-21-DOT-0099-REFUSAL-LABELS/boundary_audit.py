"""Independent structural checks on the supplied synthetic packet, not repo execution."""
import hashlib
import json
from pathlib import Path

def check(ok, label):
    if not ok:
        raise SystemExit(label)
    print("PASS", label)

def read(path):
    with Path(path).open("rb") as f:
        raw = f.read(1_048_577)
    if len(raw) > 1_048_576:
        raise SystemExit("CAPPED audit input")
    return json.loads(raw)

pack = read("FIXTURES.json")
cases = {c["name"]: c for c in pack["cases"]}
results = read("RESULTS.json")
check(len(cases) == len(results) == 41, "unique 41-case population")
check(all(max(c[k].count("\n") for k in ("actual", "healthy")) <= 8
          for c in cases.values()), "stream line limit")
a, b = (cases[f"pair-{i}"]["identity"] for i in (116, 118))
check(a["control"] == b["control"] == "A6"
      and a["observer"] == b["observer"] == "ordinary"
      and a["first_detector_phase"] == b["first_detector_phase"]
      and a["fixture_key"] != b["fixture_key"] and a["source"]["sha256"] != b["source"]["sha256"],
      "A6 equal abstract phase and distinct fixture/source labels")
a = cases["pair-122"]
b = cases["a8-same-prefix-wrong-healthy-reader"]
def split(c):
    lines = c["healthy"].encode().splitlines(keepends=True)
    return b"".join(lines[:-1]), lines[-1]
a_prefix, a_final = split(a)
b_prefix, b_final = split(b)
check(a_prefix == b_prefix == a["actual"].encode() == b["actual"].encode() and a_final != b_final,
      "A8 same prefix bytes, distinct healthy reader records")
check(hashlib.sha256(a_prefix + a_final).digest() != hashlib.sha256(b_prefix + b_final).digest(),
      "A8 whole healthy stream binding separates the toy collision")
m = [r for r in results if not r["name"].startswith("pair-")]
check(sum(r["first"] != "accept" for r in m) == 27, "27 composite refusals")
check(sum(r["first"] == "accept" and r["whole_changed_equal"] is False for r in m) == 4,
      "4 detector-accepted but changed-stream-unequal mutations")
check(sum(r["first"] != "accept" and r["bare"] == "accept" and r["whole_changed_equal"]
          for r in m) == 5, "5 independent binding refusals despite unchanged actual bytes")

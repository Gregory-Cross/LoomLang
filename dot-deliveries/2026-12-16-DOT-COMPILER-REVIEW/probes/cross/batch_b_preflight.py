"""Static separating case using only pinned public Batch B files; no launch."""
import hashlib
import json
import resource
import sys
from pathlib import Path

resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
root = Path(sys.argv[1]) / "compiler/m2/frozen/A1/batch-B"
def load(name):
    return json.loads((root / (name + ".json")).read_bytes())

def bound(obj):
    raw = (root / obj["path"]).read_bytes()
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == (obj["bytes"], obj["sha256"])
    return raw

rows = load("CONTROLS")["rows"]
controls = {row["receipt"]: row for row in rows}
observations, receipts = load("OBSERVATIONS"), load("RECEIPTS")
assert len(rows) == len(controls) == 168
assert set(controls) == set(observations) == set(receipts)
assert all(receipts[k]["selection"] == k
           and receipts[k]["compiled_receipt"].startswith("NOT RUN")
           and receipts[k]["image_binding"] == controls[k]["image_binding"] for k in receipts)
good, bad = "healthy/CB4/ordinary/development", "A431/CB4/ordinary/development"
a, b = controls[good], controls[bad]
for key in ("emitted_offer", "reference_input", "stream"):
    assert bound(a[key]) == bound(b[key]), key
assert receipts[good]["formal"] == receipts[bad]["formal"]
assert a["image_binding"] != b["image_binding"]
assert a["account"]["raw_S2"] == b["account"]["raw_S2"]
assert (a["account"]["held_before_close"], b["account"]["held_before_close"]) == (0, 1)
assert (a["account"]["backstop_releases"], b["account"]["backstop_releases"]) == (0, 1)
assert (a["account"]["cleanup"], b["account"]["cleanup"]) == ("PASS", "FAIL")
assert observations[good]["hooks"] == []
hook, = observations[bad]["hooks"]
assert hook["cell"] == "frame2.p0" and hook["occurrences"] == 1
assert hook["survivor"]["activation"] == 2
print("168 joined full receipt keys; all compiled receipts NOT RUN")
print("CB4 pair: same input, offer, expected stream, both formal digests and final counts")
print("CB4 pair: distinct image recipes; healthy S1 PASS vs A431 S1 FAIL; one required observation while activation 2 is live")
print("Executed static comparison only; no replay or admission verdict")

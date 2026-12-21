"""Independent, narrow text sanity check for the two pinned literals."""
import hashlib
import json
import re
from pathlib import Path

d = Path("delivery")
t = Path("inputs/compiler/m2")
rows = json.loads((d / "PLANT-ORDER.json").read_bytes())["rows"]
lines = (t / "development/a1_recording.py").read_text(encoding="utf-8").splitlines()
test = (t / "development/test_a1_recording.py").read_text(encoding="utf-8").splitlines()
public_starts = [r["path"] for r in json.loads((d / "INPUT_BINDINGS.json").read_bytes())["members"]
                 if r["path"].startswith("compiler/m2/frozen/A1/")]
assert len(public_starts) == 12
by_hash = {hashlib.sha256((Path("inputs") / name).read_bytes()).hexdigest(): name
           for name in public_starts}
assert len(by_hash) == len(public_starts)


def members(body):
    return [None if token == "None" else json.loads(token)
            for token in body.removesuffix(",").split(", ")]


seen = []
for i, line in enumerate(lines[6:18], 7):
    key, values, label = re.fullmatch(r'    "([a-f0-9]{64})": \(([^()]*)\),  # ([A-Z0-9]+)', line).groups()
    assert Path(by_hash[key]).stem == label
    seen.append((by_hash[key], members(values), i, key))
assert seen == [(r["path"], r["plants"], r["source_line"], r["sha256"]) for r in rows]
cases = {}
aliases = {"AG01": "batch-A/starts/AG01.json", "G08": "batch-B/starts/G08.json"}
for i, line in enumerate(test[19:29], 20):
    label, values = re.fullmatch(r'    \((AG01|G08|"[^"]+"), \(([^()]*)\)\),', line).groups()
    path = "compiler/m2/frozen/A1/" + (aliases[label] if label in aliases else json.loads(label))
    assert path not in cases
    cases[path] = (members(values), i)
for path, values, line, _key in seen:
    if path in cases:
        assert cases[path][0] == values
    else:
        assert Path(path).stem in {"LET3", "LET4"} and values == [None]
    print(f"{line}\t{Path(path).stem}\t{json.dumps(values)}\t{cases.get(path, (None, None))[1]}")
assert sum(len(x[1]) for x in seen) == 17 and sum(len(v[0]) for v in cases.values()) == 15
print("PASS separate text and raw-file corroboration of 12 rows/17 pairs and CASES 10/15.")

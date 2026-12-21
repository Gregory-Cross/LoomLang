"""Show and cross-check the two independently derived anchor layouts."""
import json
from pathlib import Path

with Path("POSITIONS.json").open("rb") as f:
    raw = f.read(512 * 1024 + 1)
if len(raw) > 512 * 1024:
    raise SystemExit("CAPPED: position-file byte bound")
rows = json.loads(raw)["rows"]
if len(rows) > 125:
    raise SystemExit("CAPPED: position-file layout bound")
samples = {
    "A=SP,B=SP,C=SP": {
        "d0.body.arg[0]": [16, 1, 17], "d0.body.arg[2]": [27, 1, 28],
        "d1.name": [34, 1, 35], "d1.body.head": [39, 1, 40],
        "d1.definition:end": [44, 1, 45], "eof": [47, 2, 1],
    },
    "A=CRLF,B=TAB,C=CR": {
        "d0.body.arg[0]": [17, 2, 13], "d0.body.arg[2]": [28, 2, 24],
        "d1.name": [35, 3, 5], "d1.body.head": [40, 3, 10],
        "d1.definition:end": [45, 3, 15], "eof": [48, 4, 1],
    },
}
seen = set()
for row in rows:
    if row["id"] not in samples:
        continue
    seen.add(row["id"])
    if len(row["spans"]) > 64 or row["source_bytes"] > 128:
        raise SystemExit("CAPPED: example span or byte bound")
    actual = {"eof": row["eof"]}
    print(row["id"], "bytes", row["source_bytes"], "EOF", row["eof"])
    for span in row["spans"]:
        actual[span["role"]] = span["start"]
        actual[span["role"] + ":end"] = span["end"]
        print(" ", span["role"], span["start"], span["end"], repr(span["slice"]))
    for name, expected in samples[row["id"]].items():
        assert actual[name] == expected, (row["id"], name, expected, actual[name])
assert seen == set(samples)
print("PASS 12 independently derived sample coordinate checks")

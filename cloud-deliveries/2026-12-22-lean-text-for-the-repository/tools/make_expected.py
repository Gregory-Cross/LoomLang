#!/usr/bin/env python3
"""Write checks/starts.jsonl and checks/expected.jsonl from the branch claude/cloud-2026-12-22-tests-for-the-freeze.

    make_expected.py FOLDER_OF_THAT_DELIVERY

The full records under the decided rule are set/records-frozen.jsonl.gz; their digests are compared with
set/EXPECTED.jsonl, then they are cut down by the function `cut` of checks/compare.py."""
import gzip, hashlib, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
CHECKS = Path(__file__).resolve().parents[3] / "reference/lean/E3/checks"
sys.path.insert(0, str(CHECKS))
import compare
SET = Path(sys.argv[1]) / "set"
records = {(n, o): t for n, o, t in map(json.loads, gzip.open(SET / "records-frozen.jsonl.gz", "rt", encoding="utf-8"))}
starts, out = [], []
for r in map(json.loads, open(SET / "EXPECTED.jsonl", encoding="utf-8")):
    raw = (SET / (r["name"] + ".json")).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == r["document_sha256"] and b"\n" not in raw and b"\r" not in raw, r["name"]
    got = []
    for o in compare.OBSERVERS:
        w = r["frozen"][o]
        if w["exit"] == 0:
            text = records[r["name"], o]
            assert hashlib.sha256(text.encode()).hexdigest() == w["sha256"], r["name"]
            got.append(compare.cut([json.loads(l) for l in text.split("\n") if l], o))
        else:
            assert w["exit"] == 2
            got.append({"grounds": w["grounds"]} if w["grounds"] else {"refused": True})
    starts.append(raw.decode())
    out.append(json.dumps({"name": r["name"], "sha256": r["document_sha256"], **compare.both(*got)}, ensure_ascii=False, separators=(",", ":")))
(CHECKS / "starts.jsonl").write_text("\n".join(starts) + "\n", encoding="utf-8", newline="\n")
(CHECKS / "expected.jsonl").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print(len(starts), "documents,", sum(len(x) for x in starts), "and", sum(len(x) for x in out), "characters")

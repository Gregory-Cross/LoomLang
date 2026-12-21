#!/usr/bin/env python3
"""Desk-census checks and an inert TSV readout; no import of the author model."""
from collections import Counter
import json
from pathlib import Path
import resource
import sys

assert resource.getrlimit(resource.RLIMIT_AS)[0] in range(1, 2**30 + 1)
public_inputs = Path(sys.argv[1])
if len(sys.argv) != 2:
    raise SystemExit("Usage: audit_readout.py EXTRACTED_PUBLIC_INPUTS")


def bounded(path, size):
    with path.open("rb") as source:
        readout = source.read(size + 1)
    if len(readout) > size:
        print("CAPPED:", path.name, file=sys.stderr)
        raise SystemExit(2)
    return readout


report = json.loads(bounded(Path("HEADERS.json"), 2**19))
alpha = report["families"]["alphabet"]
tag_rows = alpha["classes_by_first_byte_hex"]
assert len(tag_rows) == 13 and tag_rows["empty"]["labels"] == 5
nonempty_per_tag = 5 * sum(12**k for k in range(4))
assert all(row["labels"] == nonempty_per_tag for tag, row in tag_rows.items() if tag != "empty")
assert tag_rows["53"]["Reserved_sequence"] == nonempty_per_tag
assert sum(row["Unknown_kind"] for row in tag_rows.values()) == 8 * nonempty_per_tag
for tag, n in (("4e", 4 + 3 * 4), ("54", 1 + 1 + 3), ("4f", 1)):
    assert tag_rows[tag]["ok"] == n

for l in range(5):
    row = alpha["classes_by_length"][str(l)]
    ok = (0, 0, 1, 4 + 5, 3 * 4)[l]
    per_tag = 0 if l == 0 else 5 * 12**(l-1)
    assert row == {
        "labels": 5 * 12**l, "ok": ok, "Reserved_sequence": per_tag,
        "Unknown_kind": 8 * per_tag, "Malformed_frame": 5 * 12**l - ok - 9 * per_tag,
    }

first = report["families"]["first-byte"]["classes_by_first_byte_hex"]
assert len(first) == 256 and all(row["labels"] == 1 for row in first.values())
for i in range(256):
    class_ = {ord("O"): "ok", ord("S"): "Reserved_sequence", ord("N"): "Malformed_frame",
              ord("T"): "Malformed_frame"}.get(i, "Unknown_kind")
    assert first[f"{i:02x}"][class_] == 1

cases_path = public_inputs / "compiler/fixtures/values/cases.tsv"
expected_path = public_inputs / "compiler/fixtures/values/expected.tsv"
cases = [line.split("\t") for line in bounded(cases_path, 2**17).decode("utf-8").splitlines()]
expected = [line.split("\t") for line in bounded(expected_path, 2**17).decode("utf-8").splitlines()]
assert len(cases) == len(expected) == 112
assert all(len(case) == 5 and len(outcome) == 2 and case[0] == outcome[0]
           for case, outcome in zip(cases, expected))
frames = [(n, case[0], outcome[1]) for n, (case, outcome) in enumerate(zip(cases, expected), 1)
          if case[1] == "frame"]
assert [n for n, _, _ in frames] == list(range(92, 111))
assert Counter(outcome for _, _, outcome in frames) == {
    "ok": 4, "reserved-sequence": 3, "unknown-kind": 1, "malformed": 11
}
print("Closed-form cross-check PASS: five lengths, 12 alphabet first bytes + empty, 256 single-byte prefixes")
print("Inert TSV readout: 112 matched identifiers; frame lines 92–110 only; no fixture execution")
for row in frames:
    print(*row, sep="\t")

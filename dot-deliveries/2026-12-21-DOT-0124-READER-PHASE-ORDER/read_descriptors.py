"""Summarize bounded, inert fixture metadata from stdin, without building any fixture."""
from collections import Counter
from pathlib import Path
import json
import resource
import sys

MEMORY = 1 << 30
MAX_METADATA_BYTES = 65536
EXACT_ROWS = 93

soft, _ = resource.getrlimit(resource.RLIMIT_AS)
if soft == resource.RLIM_INFINITY or soft > MEMORY:
    raise SystemExit("NOT RUN: set the address-space cap to at most 1 GiB")
blob = sys.stdin.buffer.read(MAX_METADATA_BYTES + 1)
if len(blob) > MAX_METADATA_BYTES:
    raise SystemExit("CAPPED: descriptor bytes exceed 65536")
lines = blob.splitlines()
if len(lines) != EXACT_ROWS:
    raise SystemExit(f"Descriptor mismatch: {len(lines)} rows, expected {EXACT_ROWS}")
rows = []
seen = set()
for i, line in enumerate(lines, 1):
    row = json.loads(line)
    if row["id"] in seen:
        raise SystemExit(f"Repeated descriptor ID at line {i}")
    seen.add(row["id"])
    representations = {"text", "hex", "depth", "missing"} & row.keys()
    if len(representations) != 1:
        raise SystemExit(f"Unexpected descriptor input kind on line {i}")
    kind, = representations
    expected = row["expect"]
    label = expected.split("|", 1)[0].split("@", 1)[0]
    code = "ok" if label == "eof" or label.startswith("depth=") else label
    rows.append({"line": i, "id": row["id"], "descriptor_kind": kind,
                 "explicit_entry": row.get("entry"), "explicit_view": row.get("view"),
                 "explicit_limit": row.get("limit"), "expected_code": code,
                 "declared_expectation": expected})


def counts(field):
    return dict(sorted(Counter(row[field] or "(not specified)" for row in rows).items()))


report = {"scope": "Descriptor metadata only; no generated inputs or referenced files opened",
          "descriptor_bytes": len(blob), "descriptor_count": len(rows),
          "descriptor_kind_counts": counts("descriptor_kind"),
          "explicit_entry_counts": counts("explicit_entry"),
          "explicit_view_counts": counts("explicit_view"),
          "expected_code_counts": counts("expected_code"), "rows": rows}
path = Path(__file__).resolve().parent / "FIXTURE-CENSUS.json"
with path.open("w", encoding="utf-8", newline="\n") as out:
    out.write(json.dumps(report, indent=2, ensure_ascii=True) + "\n")
print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))

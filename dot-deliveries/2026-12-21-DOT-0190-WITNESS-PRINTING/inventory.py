"""Scan only the two bound historic start documents, never execute a compiler."""
import collections
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1]) / "reference" / "ocaml"
b6 = json.loads((root / "b6-program-starts.json").read_bytes())
b16 = json.loads((root / "b16-admission-starts.json").read_bytes())
out = {
    "B6": {
        "rows": len(b6),
        "unique_start_ids": len({r["start"] for r in b6}),
        "profiles": dict(collections.Counter(r["context"]["descriptors"]["profile"] for r in b6)),
        "expected_answer_member_rows": sum(any(k in r for k in ("expected", "answer", "records", "expected_bytes")) for r in b6),
        "rows_with_nonempty_tuple_catalogue": sum(any(isinstance(v,list) and v[0]=="tuple" and v[1] for v in r["pool"].values()) for r in b6),
        "rows_with_tuple_site": sum(any(n[0]=="tuple" for f in r["program"]["definitions"].values() for n in f["sites"].values()) for r in b6),
        "rows_with_scheduled_interrupt": sum(r["context"]["schedule"]!="no-external-interruption" for r in b6),
        "largest_catalogue_natural": max(v for r in b6 for v in r["pool"].values() if type(v) is int),
        "maximum_declared_choice_utf8_bytes": max(len(n.encode()) for r in b6 for n,k in (r["declarations"].items() if isinstance(r["declarations"],dict) else r["declarations"])),
        "output_execution": "NOT RUN",
    },
    "B16": {
        "rows": len(b16["starts"]),
        "variants": sum(len(r["variants"]) for r in b16["starts"]),
        "mode": b16["common"]["mode"],
        "observers": b16["common"]["observers"],
        "output_execution": "NOT RUN",
    },
    "E3_expected_printer_streams": "not inputs; not read"
}
print(json.dumps(out, indent=2, sort_keys=True))

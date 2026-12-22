"""Held-page scope and row identity check. No execution or derivation of B16 decisions."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

here = Path(__file__).resolve().parent
rel = "docs/spec/evaluator/CASES-ADMISSION.md"
raw = (here.parent / "inputs" / rel).read_bytes()
page_lines = raw.decode("utf-8").splitlines()
starts = json.loads((here.parent / "inputs" / "reference/ocaml/b16-admission-starts.json").read_bytes())
ref = starts["page_sources"]["CASES-ADMISSION.md"]
digest = sha256(raw).hexdigest()
assert ref == {"path": rel, "sha256": digest}
rows = {}
for line, text in enumerate(page_lines, 1):
    match = re.fullmatch(r"\| (G[0-9]{2}) \| (P[0-9]{2}) \| (E[0-9]{2}) \|", text)
    if match:
        id_, program, store = match.groups()
        assert id_ not in rows
        rows[id_] = (line, program, store)
assert list(rows) == [item["id"] for item in starts["starts"]]
for item in starts["starts"]:
    _, prog, store = rows[item["id"]]
    assert (prog, store) == (item["program"], item["store"])
for case in starts["case_rows"]:
    assert rows[case["id"]] == (case["line"], case["program"], case["store"])
    assert case["family"] == "B16"
    assert not (set(case) & {"expected", "verdict", "report", "record", "outcome"})
    assert any(v["name"] == case["variant"] and v["tuple_mapping"] == case["tuple_mapping"]
               for v in next(s["variants"] for s in starts["starts"] if s["id"] == case["id"]))
result = {
    "page": rel, "sha256": digest, "edition_tag": starts["case_rows"][0]["edition"],
    "common": starts["common"], "page_start_ids_matching_schedule": len(rows),
    "concrete_rows_matching_page_and_variants": len(starts["case_rows"]),
    "variants_by_id": {id_: n for id_, n in Counter(c["id"] for c in starts["case_rows"]).items() if n > 1},
    "scheduled_purchases_only": sum(len(c["tracks"])*len(c["purchases"]) for c in starts["case_rows"]),
    "classifications_metadata": dict(Counter(c["classification"] for c in starts["case_rows"])),
    "contains_expected_outcome_fields_in_case_rows": False,
    "contains_expected_edition_report_section": False,
    "comparable_E3_reveal_offers": 0,
    "B16_evaluations": 0,
}
print(json.dumps(result, indent=2))

"""Summarize bounded mutation records into the human-reviewable requirement map."""
from collections import defaultdict
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (HERE/"logs/mutation.jsonl").read_text().splitlines()]
source = (HERE/"REQUIREMENTS.md").read_text()
index = {
    row: text for row, text in re.findall(r"^\| ([DWGRSO][0-9]{2}) \| ([^|]+) \|", source, flags=re.M)
}
by_row = defaultdict(list)
for r in rows:
    for k in r["inventory_row"].split("/"):
        by_row[k].append(r)

limits = {
    "D03": "Preservation is tested. Invalid UTF-8 input and byte-offset diagnostics are not a production or near-boundary test.",
    "D06": "Model distinguishes small rejected numerals; its boolean token discrimination is not separately observable from shape rejection on these offers.",
    "D08": "Export/scope representative; exact external context identity binding is not certified.",
    "D09": "Named forbidden members all have controls. Layered illegal syntax witnesses include W07 and W12, not automatic coverage of every vector position.",
    "D16": "Width and high-bit comparisons separately mutated. Digit alphabet remains exercised as a baseline shape check.",
    "D21": "Canonical refusal-vs-document priority is exercised with unused site; no exact stderr ordering asserted.",
    "D24": "External descriptor digest, prerequisite/row mutation and legacy routing not observable in the E3 bounded corpus (genuine untested premise).",
    "D25": "Small framing/lexical discriminator only in D02–07. Production cap, empty-opener/65th-opener decision, physical transport/storage, exact byte offset and JSON Pointer are not modelled/replayed.",
    "D26": "Exact disjoint count below caps exercised in G10. 100,000/100,001 thresholds, fresh-label accounting and transport/storage failure remain documentary.",
    "W09": "The explicit cycles guard is redundant with reachable no-sharing plus no-disconnection checks for the exit/row boundary.",
    "W10": "One admission traversal (H19); two actual evaluations, debit and trace are out of scope.",
    "W14": "Order of tuple contents, branch and rule vectors can matter. A definitions-object reorder has no required winner when several grounds exist.",
    "G07": "Model treats unavailable declared count as ambiguous, not missing (see H11); no tested full legacy route.",
    "G13": "Unknown-count duplicate report extras are not publicly purchasable in any well-shaped E3 offer: an independent missing/ambiguous ground already coexists.",
    "G20": "Nested ordinary case disproves a legacy formation guard; compatibility with external legacy descriptor and runtime behavior not claimed.",
    "R03": "All single-ground causes exercised; branch count omission on unresolved choice is structurally unobservable in singleton records.",
    "R06": "Literal Unicode and key sorting distinguished in output; raw input grammar does not supply quote/backslash string characters for testing their output escapes.",
    "R07": "Removing sifting of analysis operands only in a3a-pair is equivalent once all-written missing-row checks enforce the zero-ground precondition.",
    "S03": "Core operands and counterexamples replayed. No claim about actual event order, value access, exact diagnostic string or production B14.",
    "O01": "Pin and read external descriptor, S3 clauses and exact offer/capture with explicit approval; otherwise no verification.",
    "O02": "Obtain a purchased exact probe/syntax trace with corresponding expectations to compare read order; no synthetic E3 aggregate-ground order.",
    "O03": "Bounded complete proposed offers in WITNESSES.json. Acceptance under literal model is marked inference, not settled spec.",
    "O04": "Post-reveal page is a different trial; see logs/reveal.json.",
    "O05": "Stop the model at admission-to-entry. Compiled/runtime behavior is not executable evidence in this card.",
    "O06": "No resource-abuse, near-limit, installed-image, or security test performed.",
}
header = """# 0188 | Mutation coverage, first separating observations

**INFERENCE/test evidence:** Each mutant replaces exactly one uniquely anchored fragment of the frozen paper model. It sees every baseline offer; the additional targeted cases were not in the blind freeze. ‘Public’ means a different paper admission outcome, gate allowance, exact ground count or canonical record, not a replay on Loom. ‘Model’ means only a local diagnostic or internal bookkeeping changed. First detector is the first by frozen case order, then the targeted list, not a precedence claim about the compiler. Exact substitutions: `mutation.py`. Full first observations and all affected cases: `logs/mutation.jsonl`. Case bytes: `logs/corpus.jsonl`. A form shown unchanged below with canonical changed means a field/byte change inside the same cause.

| Requirement | Mutant and first detector | First observation or excluded premise |
|---|---|---|
"""
lines = [header]
for row in index:
    entries = by_row.get(row, [])
    if not entries:
        lines.append(f"| {row} | No bounded mutant for whole premise | {limits.get(row, 'See inventory and scope.')} |")
        continue
    for r in entries:
        p = r["first_public"] or r["first_model_only"]
        if p is None:
            note = limits.get(row, "No difference observed in this corpus.")
            test = f'{r["mutation"]}: none'
        else:
            kind = "public" if r["first_public"] else "model"
            keys = list(p.get("first_observable", {})) or p["changed_fields"]
            note = f'{kind}: `{p["from"]}` → `{p["to"]}` ({", ".join(keys)})'
            test = f'{r["mutation"]}: {p["case"]}'
        lines.append(f"| {row} | {test} | {note} |")
    if row in limits:
        lines.append(f"| {row} · limit | — | {limits[row]} |")
(HERE/"COVERAGE.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
print(json.dumps({"inventory_rows":len(index),"row_ids_with_mutation":len(by_row),
                  "open_or_documentary_rows":[row for row in index if row not in by_row]}, indent=2))

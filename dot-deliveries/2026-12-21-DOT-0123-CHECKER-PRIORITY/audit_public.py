#!/usr/bin/env python3
"""Inventory the sealed 82 JSONL fixtures as data; never construct or run their programs."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import resource

FIXTURE_SHA = "4e263bc90bb6449d0a17f13d296f0b393eaab91daad1b0c0e1e90f9c17d418c2"
BYTE_CAP = 1 << 16
ROW_CAP = 82

# Read from the stated source and expectation fields, not from a replay.
# "Masked" means a later/conditional failure recognizable in another pass/branch;
# it is never a claim that the native checker produced a second diagnostic.
PRIORITY = {
    1: ("P-reserved-global", "Reserved global in declaration 0 before entry", ["missing entry main"]),
    31: ("global.reserved.def", "Reserved global in declaration 1 before entry", ["missing entry main"]),
    35: ("global.reserved.add", "Reserved global in declaration 1 before entry", ["missing entry main"]),
    39: ("global.reserved.sub", "Reserved global in declaration 1 before entry", ["missing entry main"]),
    43: ("global.reserved.mul", "Reserved global in declaration 1 before entry", ["missing entry main"]),
    47: ("global.reserved.tuple", "Reserved global in declaration 1 before entry", ["missing entry main"]),
    51: ("call.keyword", "Bad head role before child", ["unbound bare ghost at d0:[0,0]"]),
    52: ("call.local-before-children", "Bad head role before children",
         ["unbound bare missing at d0:[0,0]", "unknown ghost head at d0:[0,1]"]),
    55: ("ref.unbound-before-entry", "Body before wrong-role entry", ["entry tuple has constructor role"]),
    56: ("globals.first-occurrence", "Earlier duplicate during global collection",
         ["reserved global tuple at d3 name", "missing entry main"]),
    57: ("order.duplicate-before-body", "Global collection before bodies",
         ["unbound bogus in earlier d0 root", "missing entry main"]),
    58: ("order.collect-before-count", "Reserved global before any counts",
         ["earlier d0 bad has zero parameters", "missing entry main"]),
    59: ("order.counts-before-binders", "Later two-parameter declaration before earlier reserved binder",
         ["reserved tuple binder at d0", "missing entry main"]),
    64: ("order.binders-before-bodies", "Later binder before any bodies",
         ["unknown head in earlier d0 root"]),
    65: ("order.binder-first", "Earlier invalid binder wins within binder pass",
         ["second binder first collides with d0 global"]),
    66: ("order.definition-bodies", "Earlier declaration with bad body wins",
         ["unknown ghost head at d1:[]", "missing entry main"]),
    67: ("order.children-left-to-right", "Earliest bad subtree in preorder",
         ["unknown right head at d0:[1]", "unbound bare z at d0:[2]"]),
    68: ("order.unknown-before-child", "Unknown head before its bad child", ["unbound bare bad at d0:[0,0]"]),
    69: ("order.primitive-before-children", "Primitive arity before its bad child",
         ["unknown ghost head at d0:[1,0]"]),
    70: ("order.named-before-children", "Named arity before its bad children",
         ["unknown ghost head at d1:[0,0]", "unbound bare no at d1:[0,1]"]),
}

FEATURES = {
    2: "Simple duplicate, first index 0 and second 1.",
    3: "Zero parameters at the first declaration.",
    4: "Two parameters at the first declaration.",
    5: "Reserved binder and declaration-level location.",
    6: "Own global collides with binder.",
    7: "Bare unbound at root, real empty path.",
    8: "Unknown head at root with otherwise bound argument.",
    9: "Local in callable role at root.",
    10: "Bare later global in local role at root, not an unbound name.",
    11: "Primitive with one operand.",
    12: "Named arity zero with no child to mask.",
    13: "Missing ordinary entry with a valid body.",
    14: "Missing ordinary entry with no definitions.",
    15: "Wrong-role entry with valid body.",
    16: "All bodies checked, including an unselected definition.",
    17: "Zero fuel field declared; no invocation transport/evaluation was run.",
    20: "Resolved mixed first-order shape and nonzero selected entry.",
    21: "Forward call resolves to index 1.",
    22: "Self-call resolves to index 0; expectation stops at admission.",
    23: "Mutual call target indices 1 and 0, selected entry 1.",
    24: "Valid unreachable definition admitted alongside selected entry.",
    25: "Wrong runtime kind not part of checker rejection.",
    26: "Ordered children in resolved carrier.",
    27: "row usable as an ordinary global.",
    28: "row usable as an ordinary local.",
    29: "Case-sensitive ordinary spellings.",
    30: "Adjacent tokens in the fixture source; no reading replay.",
    53: "Binding scope excludes another declaration's local.",
    54: "row is not a constructor alias when absent.",
    60: "Selected definition wrong count.",
    61: "Unused declaration with zero parameters still refused.",
    62: "Later global collides with earlier binder, global_index=1.",
    63: "Earlier global collides with later binder, global_index=0.",
    71: "Primitive arity zero.",
    72: "Primitive excessive arity.",
    73: "Forward-call named arity at root with two valid children.",
    74: "Child path index 12; beyond the synthetic program's node budget.",
    75: "Deep nested path with CRLF position expectation.",
    76: "Asymmetric deeper child path.",
    77: "LF anchor expectation.",
    78: "CR anchor expectation.",
    79: "CRLF anchor expectation.",
    80: "Saved expectation is unknown_call; fixture ID alone does not establish mutation or harness behavior.",
    81: "Depth-30,000 metadata; expanded source/runner and native execution were not inspected or run.",
    82: "Depth-12,000 metadata; expanded source/runner and native execution were not inspected or run.",
}

COMPARISONS = {
    "existing": [
        {"selection": "Cube D first over competing causes", "rows": [2, 56, 57, 58],
         "scope": "Global pass and original-index anchor; control differs in combined faults."},
        {"selection": "Cube C over B even when entry is missing", "rows": [59],
         "scope": "Exactly later bad count vs earlier reserved binder plus absent main entry. Row 59 uses 2 parameters; cube uses 0."},
        {"selection": "Cube B over H; body before entry", "rows": [55, 64, 66],
         "scope": "Binder beats unknown body; earlier unbound body beats wrong-role/missing entry in public examples."},
        {"selection": "C01/C02/C03/C08/C13", "rows": [10, 21, 22, 56, 62],
         "scope": "Late collision, forward/self target, bare global root and duplicate before later reserved global."},
        {"selection": "C04-C07 and C09-C11 rule classes", "rows": [67, 68, 70, 73, 75, 76],
         "scope": "Head-before-child, named-arity-before-child, preorder and deeper paths, under other anchors or shapes."},
        {"selection": "C14-C16 rule classes", "rows": [13, 15, 50, 55, 66],
         "scope": "Entry-only and body-before-entry coverage, with other body causes for the masking entries."},
    ],
    "novel_exact_controls_in_this_census": [
        {"selection": "32-run crossing and C/B pair", "scope": "One fixed LF baseline, all five independent edits; holds B and later zero count fixed while changing only entry in masks 6 and 22."},
        {"selection": "C04/C05", "scope": "Same unbound child; root head only changed, with [] to [0]."},
        {"selection": "C06/C07", "scope": "Forward named call: unbound first child immediately below excess-arity head; remove the second argument only."},
        {"selection": "C09/C10/C11", "scope": "Two bad direct siblings of one nested tuple, reversed then left repaired; explicit wrong reason/path competitors."},
        {"selection": "C12", "scope": "Duplicate's original index is nonzero (1), unlike rows 2, 56, 57."},
        {"selection": "C15/C16", "scope": "Identical later-root unknown-head source under missing and constructor-role entry words; compare pure C14."},
    ],
    "indeterminate_or_not_run": [
        {"rows": [17], "scope": "Fixture evidence for an invocation-fuel control is data only; no driver/reader/runtime claim."},
        {"rows": [74], "scope": "Wide path expectation is readable; its program exceeds the bounded synthetic node selection."},
        {"rows": [77, 78, 79], "scope": "Reader CR/CRLF normalization not checked by ASCII/LF-only synthetic fixtures."},
        {"rows": [80], "scope": "Label and ordinary saved expectation do not establish a planted-failure experiment."},
        {"rows": [81, 82], "scope": "Only fixture parameters and expected output read, not expanded or run."},
    ],
}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("public_jsonl")
    cli.add_argument("report_json")
    args = cli.parse_args()
    mem, _ = resource.getrlimit(resource.RLIMIT_AS)
    if not 0 < mem <= 1 << 30:
        raise SystemExit("NOT RUN: no verified <=1 GiB address-space limit")
    with Path(args.public_jsonl).open("rb") as stream:
        original = stream.read(BYTE_CAP + 1)
    if len(original) > BYTE_CAP:
        raise SystemExit("CAPPED: public fixture bytes")
    if hashlib.sha256(original).hexdigest() != FIXTURE_SHA:
        raise SystemExit("STOP: public fixture digest mismatch")
    lines = original.splitlines()
    if len(lines) > ROW_CAP:
        raise SystemExit("CAPPED: public fixture rows")
    if len(lines) < ROW_CAP:
        raise SystemExit("NOT RUN: one or more selected public fixture rows missing")
    analysis = []
    for line, raw in enumerate(lines, 1):
        item = json.loads(raw)
        expect = item["expect"]
        bits = expect.split("|")
        fact_strings = bits[2:] if bits[0] != "ok" else []
        winner = bits[1][3:] if bits[1].startswith("at=") else None
        row = {"line": line, "id": item["id"], "source_form": "inline" if "source" in item else "generated-metadata",
               "fixture_expected_code": bits[0], "fixture_expected_winning_location": winner,
               "fixture_expected_facts": dict(part.split("=", 1) for part in fact_strings),
               "native_execution": "NOT RUN"}
        if line in FEATURES:
            row["note"] = FEATURES[line]
        if line in PRIORITY:
            ident, why, masked = PRIORITY[line]
            if item["id"] != ident:
                raise SystemExit("STOP: public fixture ID/ordinal drift")
            row["priority_comparison"] = {"winning_obligation": why, "masked_or_conditional_obligations": masked}
        analysis.append(row)
    codes = Counter(row["fixture_expected_code"] for row in analysis)
    counts = {"rows_read_as_data": len(analysis), "inline_source_rows": sum("source" in json.loads(raw) for raw in lines),
              "generated_metadata_rows": sum(row["source_form"] == "generated-metadata" for row in analysis),
              "declared_admissions": codes["ok"], "declared_refusals": len(analysis) - codes["ok"],
              "explicit_competing_cause_rows_annotated": len(PRIORITY), "native_or_public_fixture_replays": 0}
    result = {"standing": "Author data census only; expectation is not executed evidence.",
              "counts": counts, "declarations_by_expected_code": dict(codes), "comparison": COMPARISONS, "rows": analysis}
    Path(args.report_json).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"PASS (data audit): {counts}")


if __name__ == "__main__":
    main()

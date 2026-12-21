#!/usr/bin/env python3
"""Finite author check: pinned meter-source bytes and direct projection models only."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import resource
import sys

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
METER_SHA256 = "8f0f8152ff60fa9b8124b203381f40c9ba6dd44201cf6ec3c1b4f513d01dc3a1"
MEMORY_BYTES = 1 << 30
SOURCE_BYTES = 64 * 1024
JSON_BYTES = 64 * 1024
SOURCE_LINES = 512
MATCH_LINES = 16
CAUSES = ("Insufficient", "Bound_unavailable")
STRUCTURAL = ("Entry", "Literal", "Variable", "Call", "Return")
OPERATIONS = {"Add": "add", "Sub": "sub", "Mul": "mul"}
EVENTS = (
    tuple(("Structural", item) for item in STRUCTURAL)
    + (("Tuple", None),)
    + tuple(("Arithmetic", item) for item in OPERATIONS)
    + tuple(("Wrong_kind", item) for item in OPERATIONS)
)
ENTRY_COMPATIBLE = {
    ("Structural", "Entry"), ("Structural", "Literal"),
    ("Structural", "Variable"), ("Structural", "Call"),
}


class CheckError(Exception):
    pass


class Capped(CheckError):
    pass


def need(condition, message):
    if not condition:
        raise CheckError(message)


def cap_memory():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    limited = [x for x in (MEMORY_BYTES, soft, hard) if x != resource.RLIM_INFINITY]
    effective = min(limited)
    resource.setrlimit(resource.RLIMIT_AS, (effective, hard))
    print(f"RLIMIT_AS soft: {effective} bytes")


def read_bounded(stream, cap, label):
    data = stream.read(cap + 1)
    if len(data) > cap:
        raise Capped(f"{label} exceeds {cap} bytes")
    return data


def file_bytes(path):
    with path.open("rb") as stream:
        return read_bounded(stream, JSON_BYTES, path.name)


def source_lines(source):
    if len(source) > SOURCE_BYTES:
        raise Capped("source byte cap")
    lines = source.split(b"\n")
    if len(lines) > SOURCE_LINES:
        raise Capped("source line cap")
    return lines


def stop_code_arms(source):
    """Read the whole small match, not string occurrences outside it.

    The only accepted body is one single-line literal clause per constructor.
    This is a fail-closed recognizer for the bound source, not an OCaml parser.
    """
    lines = source_lines(source)
    starts = [i for i, line in enumerate(lines) if re.match(rb"let[ \t]+stop_code\b", line)]
    need(len(starts) == 1, "expected exactly one top-level stop_code declaration")
    start = starts[0]
    need(re.fullmatch(rb"let[ \t]+stop_code[ \t]*=[ \t]*function[ \t]*", lines[start]),
         "ambiguous stop_code header")
    ends = [i for i in range(start + 1, len(lines)) if re.match(rb"let[ \t]+pay\b", lines[i])]
    need(len(ends) == 1, "expected a unique following pay boundary")
    end = ends[0]
    if end - start > MATCH_LINES:
        raise Capped("stop_code match span cap")
    arms = {}
    for i in range(start + 1, end):
        if not lines[i].strip():
            continue
        match = re.fullmatch(
            rb'[ \t]+\|[ \t]+(Insufficient|Bound_unavailable)[ \t]+_[ \t]+'
            rb'->[ \t]+"([A-Za-z0-9_.-]+)"[ \t]*', lines[i]
        )
        need(match, f"unsupported or ambiguous stop_code arm at source line {i + 1}")
        constructor = match.group(1).decode("ascii")
        need(constructor not in arms, f"duplicate {constructor} arm")
        arms[constructor] = (i + 1, match.group(2))
    need(set(arms) == set(CAUSES), "missing stop_code arm")
    return arms


def expected_literals(arms, predictions):
    for cause in CAUSES:
        raw = arms[cause][1]
        expected = predictions["causes"][cause]
        need(raw == bytes.fromhex(expected["code_ascii_hex"])
             == expected["code"].encode("ascii")
             and len(raw) == expected["code_byte_count"],
             f"case-sensitive ASCII mismatch for {cause}: {raw!r}")


def entry_invoice(source):
    rows = [line for line in source_lines(source) if re.match(rb"[ \t]+Entry_row,", line)]
    need(len(rows) == 1, "expected exactly one Entry price row")
    match = re.fullmatch(
        rb"[ \t]+Entry_row,[ \t]+\((Zero|One),[ \t]*(Zero|One),[ \t]*(Zero|One),"
        rb"[ \t]*(Zero|One)\);[ \t]*", rows[0]
    )
    need(match, "unrecognized Entry price components")
    components = [int(term == b"One") for term in match.groups()]
    need(sum(components) > 0, "Entry invoice is not positive")
    return {key: str(value) for key, value in zip(
        ("A", "R", "T", "W", "total"), (*components, sum(components))
    )}


def projected_code(raw):
    return {"code": raw.decode("ascii"), "code_ascii_hex": raw.hex(" "), "code_byte_count": len(raw)}


def direct_projection(cause, event, invoice, reason, choose_code):
    """Source-transcribed field projection, not whole record encoding or execution."""
    kind, operand = event
    facts = {"failed_operation_debit": "0"}
    if kind == "Structural":
        facts["event"] = operand.lower()
    elif kind == "Tuple":
        facts["event"] = "tuple"
    elif kind == "Arithmetic":
        facts["event"] = OPERATIONS[operand]
    elif kind == "Wrong_kind":
        facts.update(event="wrong-kind", operation=OPERATIONS[operand])
    else:
        raise CheckError(f"unsupported event model: {event!r}")
    known = cause == "Insufficient"
    if not known:
        need(cause == "Bound_unavailable" and reason.strip(), "invalid unavailable fixture")
        facts["reason"] = reason
    label = kind if operand is None else f"{kind}.{operand}"
    return {
        "cause": cause,
        "input_event": label,
        **projected_code(choose_code(cause, event)),
        "status": "out_of_fuel",
        "normal_exit": 2,
        "invoice": invoice if known else None,
        "invoice_present": known,
        "reason_present": not known,
        "facts": facts,
        "formatter_only_with_current_quote_inputs": not known or event not in ENTRY_COMPATIBLE,
    }


def predictions_for_all_cells(predictions):
    rows = {}
    for cause, expected in predictions["causes"].items():
        for event in predictions["events"]:
            label = event["input_event"]
            key = (cause, label)
            need(key not in rows, f"duplicate predicted cell: {key!r}")
            facts = {"event": event["event"], "failed_operation_debit": predictions["failed_operation_debit"]}
            if event["operation"] is not None:
                facts["operation"] = event["operation"]
            if expected["reason_present"]:
                facts["reason"] = predictions["unavailable_reason"]
            rows[key] = {
                "cause": cause,
                "input_event": label,
                **expected,
                "invoice": predictions["entry_invoice"] if expected["invoice_present"] else None,
                "facts": facts,
                "formatter_only_with_current_quote_inputs":
                    not (expected["invoice_present"] and event["entry_invoice_fits_current_quote"]),
            }
    need(len(rows) == 24, f"expected exactly 24 hand-predicted cells, got {len(rows)}")
    return rows


def code_mismatches(choose_code, invoice, reason, expected):
    count = 0
    for cause in CAUSES:
        for event in EVENTS:
            row = direct_projection(cause, event, invoice, reason, choose_code)
            prediction = expected[(cause, row["input_event"])]
            count += any(row[key] != prediction[key] for key in projected_code(b"").keys())
    return count


def run_controls(source, arms, invoice, reason, predictions, expected):
    first, second = CAUSES
    base = {cause: arms[cause][1] for cause in CAUSES}
    first_literal, second_literal = base[first], base[second]
    lines = source_lines(source)
    a, b = arms[first][0] - 1, arms[second][0] - 1

    # Mutations affect copies of the two code lines; neither checked source nor artifacts are altered.
    swapped = lines.copy()
    swapped[a] = swapped[a].replace(first_literal, second_literal, 1)
    swapped[b] = swapped[b].replace(second_literal, first_literal, 1)
    misspelled = lines.copy()
    changed = b"F" + first_literal[1:]
    need(sum(x != y for x, y in zip(changed, first_literal)) == 1,
         "spelling control must change exactly one byte")
    misspelled[a] = misspelled[a].replace(first_literal, changed, 1)
    tested = {}
    for label, card in (("swapped_arm_outputs", swapped), ("one_byte_spelling", misspelled)):
        mutated = stop_code_arms(b"\n".join(card))
        try:
            expected_literals(mutated, predictions)
        except CheckError:
            pass
        else:
            raise CheckError(f"{label} was not rejected by literal comparison")
        tested[label] = code_mismatches(lambda cause, _event: mutated[cause][1], invoice, reason, expected)

    tested["constant_caller"] = code_mismatches(lambda _cause, _event: base[first], invoice, reason, expected)
    tested["event_selected_code"] = code_mismatches(
        lambda _cause, event: base[second] if event[0] == "Wrong_kind" else base[first],
        invoice, reason, expected
    )
    need(tested == predictions["mutation_mismatch_counts"], f"mutation mismatches differ: {tested!r}")
    for label, count in tested.items():
        print(f"NEGATIVE {label}: rejected ({count}/24 differing code projections)")

    header = min(a, b) - 1
    invalid = {
        "missing_arm": lines[:b] + lines[b + 1:],
        "duplicate_arm": lines[:a] + [lines[a]] + lines[a:],
        "ambiguous_or_pattern": lines[:a] + [
            b'  | Insufficient _ | Bound_unavailable _ -> "fuel.insufficient"'
        ] + lines[b + 1:],
        "duplicate_definition": lines[:header] + lines[header:b + 1] + [b""] + lines[header:],
    }
    need(list(invalid) == predictions["invalid_arm_shapes"], "shape-control selection changed")
    for label, card in invalid.items():
        try:
            stop_code_arms(b"\n".join(card))
        except Capped:
            raise
        except CheckError as exc:
            print(f"NEGATIVE {label}: rejected ({exc})")
        else:
            raise CheckError(f"recognizer accepted invalid arm shape: {label}")
    return tested


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write-codes", type=Path)
    mode.add_argument("--check-codes", type=Path)
    args = parser.parse_args()
    cap_memory()
    print(f"Bounds: source {SOURCE_BYTES} bytes/{SOURCE_LINES} lines; match {MATCH_LINES} lines; "
          f"JSON {JSON_BYTES} bytes/file; 24 baseline cells; 4 x 24 negative code cells; "
          "4 invalid-shape attempts; serial")
    source = read_bounded(sys.stdin.buffer, SOURCE_BYTES, "meter.ml")
    need(hashlib.sha256(source).hexdigest() == METER_SHA256, "STOP: pinned meter.ml digest mismatch")
    predictions = json.loads(file_bytes(Path(__file__).with_name("PREDICTIONS.json")))
    arms = stop_code_arms(source)
    expected_literals(arms, predictions)
    for cause in CAUSES:
        line, raw = arms[cause]
        print(f"CLAUSE compiler/src/meter.ml:{line} {cause}: {raw.decode('ascii')} ({raw.hex(' ')})")
    invoice = entry_invoice(source)
    need(invoice == predictions["entry_invoice"], f"Entry invoice mismatch: {invoice!r}")
    reason = predictions["unavailable_reason"]
    expected = predictions_for_all_cells(predictions)
    rows = [
        direct_projection(cause, event, invoice, reason, lambda c, _e: arms[c][1])
        for cause in CAUSES for event in EVENTS
    ]
    keys = {(row["cause"], row["input_event"]) for row in rows}
    need(len(rows) == 24 and keys == set(expected), "direct projection grid changed")
    for row in rows:
        key = (row["cause"], row["input_event"])
        need(row == expected[key], f"direct projection mismatch at {key!r}")
    formatter_only = sum(row["formatter_only_with_current_quote_inputs"] for row in rows)
    need(formatter_only == predictions["formatter_only_with_current_quote_inputs"],
         "formatter-only count differs")
    for cause in CAUSES:
        same_cause = [row for row in rows if row["cause"] == cause]
        need(len(same_cause) == 12 and {row["code"] for row in same_cause} == {arms[cause][1].decode("ascii")},
             f"event dependence or grid error for {cause}")
    print(f"GRID: 24/24, including 12/event-independent rows per cause; {formatter_only} formatter-only "
          f"with current quote inputs, {len(rows) - formatter_only} quote-compatible synthetic rows")
    wrong = {r["cause"]: r["facts"] for r in rows if r["input_event"] == "Wrong_kind.Mul"}
    arithmetic = {r["cause"]: r["facts"] for r in rows if r["input_event"] == "Arithmetic.Mul"}
    need(all(wrong[c]["event"] == "wrong-kind" and wrong[c]["operation"] == "mul"
             and arithmetic[c]["event"] == "mul" and "operation" not in arithmetic[c] for c in CAUSES),
         "wrong-kind multiplication distinction lost")
    print("MUL: both causes preserve event=wrong-kind, operation=mul versus event=mul, no operation")
    mutations = run_controls(source, arms, invoice, reason, predictions, expected)
    payload = {
        "schema": "loom-dot-0138-code-projection/1",
        "standing": "Synthetic direct projections, not a full record, compiler execution or reachability evidence.",
        "public_pin": PIN,
        "known_invoice": {"source": "compiler/src/meter.ml:35,64-81", "event": "Structural.Entry", "payload": invoice},
        "unavailable_reason": reason,
        "extracted_clauses": [
            {"cause": cause, "path": "compiler/src/meter.ml", "line": arms[cause][0],
             **projected_code(arms[cause][1])} for cause in CAUSES
        ],
        "rows": rows,
        "negative_code_mismatch_counts": mutations,
    }
    encoded = (json.dumps(payload, ensure_ascii=True, indent=2) + "\n").encode("ascii")
    if len(encoded) > JSON_BYTES:
        raise Capped("output JSON byte cap")
    if args.write_codes is not None:
        with args.write_codes.open("xb") as out:
            out.write(encoded)
        print(f"ARTIFACT: wrote {args.write_codes.name} ({len(encoded)} bytes)")
    else:
        need(file_bytes(args.check_codes) == encoded, "CODES.json byte mismatch")
        print(f"ARTIFACT: replay matched {args.check_codes.name} ({len(encoded)} bytes)")
    print("PASS: two exact clauses, one Entry quote, 24 direct projections, 8/8 controls; 0 CAPPED.")


if __name__ == "__main__":
    try:
        main()
    except Capped as exc:
        print(f"CAPPED: {exc}", file=sys.stderr)
        sys.exit(2)
    except (CheckError, ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)

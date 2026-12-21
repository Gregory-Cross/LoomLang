"""Compare frozen integer predictions with an independent bounded limb model.

This executes no LoomLang code. The OCaml source was read to transcribe the
Natural parser and printer; all inputs and fault injections are synthetic.
"""
import hashlib
import json
import resource
import unicodedata
from pathlib import Path

B = 1 << 30
D = 1_000_000_000
MAX_BYTES = 64
MAX_LIMBS = 8
MAX_DIVISIONS = 8
LIMIT_AS = 1 << 30
EXPECTED_COUNT = 42
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
VIEW_KEYS = ("accepted", "error_branch", "error_message", "exact_value_decimal",
             "canonical_text", "canonical_utf8_hex")
ASCII_DIGITS = b"0123456789"
CONTROL_CASES = {
    "reject-leading-zeroes": (18, ("zero.zero3", "one.zero3")),
    "admit-unicode-digits": (1, ("invalid.fullwidth1",)),
    "drop-zero-groups": (22, ("k1.at.canonical", "k1.sparse.canonical")),
    "omit-final-pad": (24, ("k1.above.canonical", "k1.sparse.canonical")),
    "reverse-groups": (16, ("k1.at.canonical", "k1.sparse.canonical")),
    "zero-print-empty": (2, ("zero.canonical",)),
}


def check(condition, context):
    if not condition:
        raise ValueError(context)


def cap(condition, context):
    if not condition:
        raise SystemExit("CAPPED: " + context)


def parse_blob(path):
    check(path.stat().st_size <= 131072, f"unexpectedly large fixed input {path.name}")
    data = path.read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def normalize(owned_digits):
    while owned_digits and owned_digits[-1] == 0:
        owned_digits.pop()
    return owned_digits


def natural_value(le_digits):
    check(all(0 <= x < B for x in le_digits) and (not le_digits or le_digits[-1] != 0),
          "non-normalized native-digit vector in model")
    return sum(limb << (30 * i) for i, limb in enumerate(le_digits))


def parse_model(raw, fault=None):
    cap(len(raw) <= MAX_BYTES, "model input exceeds 64 bytes")
    stats = {"scanned_input_bytes": len(raw), "digit_updates": 0,
             "multiply_limb_steps": 0, "max_significant_limbs": 0,
             "max_work_limbs": 0, "max_decimal_input_part": 0}
    if not raw:
        return None, "empty", "empty decimal natural", stats
    valid = True
    for b in raw:
        if b not in ASCII_DIGITS:
            valid = False
    if not valid and fault == "admit-unicode-digits":
        # Fault only in the admission step; the limb recurrence is unchanged.
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = ""
        if text.isdecimal():
            raw = bytes(48 + unicodedata.decimal(c) for c in text)
            valid = True
    if not valid:
        return None, "not-ascii-decimal", "expected only ASCII decimal digits", stats
    if fault == "reject-leading-zeroes" and len(raw) > 1 and raw[0] == 48:
        return None, "leading-zero", "leading zeroes are not accepted", stats

    digits = []
    for byte in raw:
        n = len(digits)
        cap(n + 1 <= MAX_LIMBS, "model decimal scratch vector exceeds eight limbs")
        result = [0] * (n + 1)
        initial_digit = ASCII_DIGITS.index(byte)
        carry = initial_digit
        for i, limb in enumerate(digits):
            part = 10 * limb + carry
            check(0 <= part < 10 * B, "model decimal input part out of bound")
            stats["max_decimal_input_part"] = max(stats["max_decimal_input_part"], part)
            result[i] = part & (B - 1)
            carry = part >> 30
        result[n] = carry
        digits = normalize(result)
        stats["multiply_limb_steps"] += n
        stats["digit_updates"] += 1
        stats["max_significant_limbs"] = max(stats["max_significant_limbs"], len(digits))
        stats["max_work_limbs"] = max(stats["max_work_limbs"], n + 1)
    return digits, None, None, stats


def divide_decimal_group(le_digits):
    cap(len(le_digits) <= MAX_LIMBS, "model division vector exceeds eight limbs")
    quotient = [0] * len(le_digits)
    remainder = 0
    max_combined = 0
    for i in range(len(le_digits) - 1, -1, -1):
        combined = remainder * B + le_digits[i]
        check(0 <= combined < D * B, "model division numerator out of bound")
        max_combined = max(max_combined, combined)
        quotient[i] = combined // D
        remainder = combined % D
        check(0 <= quotient[i] < B, "model division produced an out-of-range limb")
    quotient = normalize(quotient)
    before, after = natural_value(le_digits), natural_value(quotient)
    check(before == D * after + remainder and 0 <= remainder < D and after < before,
          "model division lacks the Euclidean identity or does not decrease")
    return quotient, remainder, max_combined


def print_model(digits, fault=None):
    if not digits:
        return (b"" if fault == "zero-print-empty" else b"0"), [], [], 0
    low_first = []
    remaining = digits
    max_combined = 0
    while remaining:
        cap(len(low_first) < MAX_DIVISIONS, "model print exceeds eight divisions")
        quotient, remainder, combined = divide_decimal_group(remaining)
        max_combined = max(max_combined, combined)
        low_first.append({"step": len(low_first) + 1, "dividend_limbs_le30": remaining,
                          "remainder": remainder, "quotient_limbs_le30": quotient,
                          "quotient_decimal": str(natural_value(quotient))})
        remaining = quotient

    groups = [d["remainder"] for d in reversed(low_first)]
    if fault == "drop-zero-groups":
        groups = [x for x in groups if x != 0]
    elif fault == "reverse-groups":
        groups.reverse()

    output_groups = [
        str(g) if i == 0 or (fault == "omit-final-pad" and i + 1 == len(groups))
        else f"{g:09d}" for i, g in enumerate(groups)
    ]
    return "".join(output_groups).encode("ascii"), low_first, output_groups, max_combined


def evaluate(raw, fault=None):
    digits, branch, message, stats = parse_model(raw, fault)
    view = {"accepted": digits is not None, "error_branch": branch, "error_message": message,
            "exact_value_decimal": None, "canonical_text": None, "canonical_utf8_hex": None}
    if digits is None:
        return view, None, stats
    output, divs, groups, max_combined = print_model(digits, fault)
    view.update(exact_value_decimal=str(natural_value(digits)), canonical_text=output.decode("ascii"),
                canonical_utf8_hex=output.hex())
    trace = {"parsed_limbs_le30": digits, "low_first_divisions": divs,
             "most_significant_first_output_groups": groups, "max_division_numerator": max_combined}
    return view, trace, stats


def run_controls(rows):
    controls = []
    for fault, (expected_count, selected_labels) in CONTROL_CASES.items():
        changed, examples = [], []
        for row in rows:
            raw = bytes.fromhex(row["input_utf8_hex"])
            mutated, _, _ = evaluate(raw, fault)
            original = row["actual_model"]
            if mutated != original:
                changed.append(row["label"])
                if row["label"] in selected_labels:
                    examples.append({"label": row["label"], "input_text": row["input_text"],
                                     "input_utf8_hex": row["input_utf8_hex"],
                                     "expected": original, "mutated_model": mutated})
        check(len(changed) == expected_count, f"{fault}: surprising mismatch count {len(changed)}")
        check(set(selected_labels) == {x["label"] for x in examples},
              f"{fault}: missing discriminating witness")
        controls.append({"mutation": fault, "tested": len(rows), "mismatches": len(changed),
                         "mismatch_labels": changed, "witnesses": examples})
    return controls


def main():
    address_space, _ = resource.getrlimit(resource.RLIMIT_AS)
    check(0 < address_space <= LIMIT_AS, "NOT RUN: invoke with at most 1 GiB RLIMIT_AS")
    fixtures, fixture_sha = parse_blob(Path("FIXTURES.json"))
    oracle, prediction_sha = parse_blob(Path("PREDICTIONS.json"))
    check(fixtures["schema"] == "dot-0137-fixtures-v1" and fixtures["D"] == D and
          oracle["schema"] == "dot-0137-oracle-v1" and oracle["pin"] == PIN and
          oracle["fixtures_sha256"] == fixture_sha, "fixture and frozen oracle are not bound")
    inputs = fixtures["cases"]
    expected_rows = oracle["cases"]
    check(len(inputs) == len(expected_rows) == EXPECTED_COUNT and
          len({r["label"] for r in inputs}) == EXPECTED_COUNT and
          len({r["input_utf8_hex"] for r in inputs}) == EXPECTED_COUNT,
          "missing or duplicate selections")

    cases = []
    for fixture, expected_record in zip(inputs, expected_rows, strict=True):
        label = fixture["label"]
        check(label == expected_record["label"], f"{label}: missing ordered prediction")
        raw = bytes.fromhex(fixture["input_utf8_hex"])
        check(raw == fixture["input_text"].encode("utf-8"), f"{label}: fixture display differs")
        expected = {key: expected_record[key] for key in VIEW_KEYS}
        actual, trace, parse_stats = evaluate(raw)
        check(expected == actual, f"{label}: observational mismatch: {actual!r} != {expected!r}")
        reparse = None
        if actual["accepted"]:
            printed = bytes.fromhex(actual["canonical_utf8_hex"])
            divisions = trace["low_first_divisions"]
            arithmetic_trace = [{key: d[key] for key in ("step", "remainder", "quotient_decimal")}
                                for d in divisions]
            check(arithmetic_trace == expected_record["low_first_divisions"],
                  f"{label}: quotient or remainder mismatch")
            groups = trace["most_significant_first_output_groups"]
            if divisions:
                check(groups and groups[0][0] != "0" and all(len(g) == 9 for g in groups[1:]),
                      f"{label}: noncanonical group widths")
            else:
                check(printed == b"0" and not groups, f"{label}: wrong zero special case")
            reparsed, category, message, reparse_stats = parse_model(printed)
            equal = (category is None and message is None and
                     reparsed == trace["parsed_limbs_le30"])
            check(equal and equal == expected_record["canonical_reparse_equal"],
                  f"{label}: canonical reparse differs")
            reparse = {"equal_normalized_limbs": equal, "limbs_le30": reparsed,
                       "parse_stats": reparse_stats}
        else:
            check(trace is None and expected_record["low_first_divisions"] is None and
                  expected_record["canonical_reparse_equal"] is None and
                  parse_stats["digit_updates"] == 0,
                  f"{label}: rejection incorrectly reaches number conversion")
        cases.append({**fixture, "expected": expected, "actual_model": actual,
                      "primary_parse_stats": parse_stats, "model_trace": trace,
                      "canonical_reparse": reparse, "passed": True})

    valid = [row for row in cases if row["actual_model"]["accepted"]]
    stats = [row["primary_parse_stats"] for row in cases] + [
        row["canonical_reparse"]["parse_stats"] for row in valid]
    divisions = [d for row in valid for d in row["model_trace"]["low_first_divisions"]]
    controls = run_controls(cases)
    totals = {
        "selected": len(cases), "compared": len(cases), "passed": len(cases),
        "accepted": len(valid), "rejected_empty": sum(c["actual_model"]["error_branch"] == "empty" for c in cases),
        "rejected_not_ascii_decimal": sum(c["actual_model"]["error_branch"] == "not-ascii-decimal" for c in cases),
        "canonical_reparse_equal": len(valid), "primary_inputs_max_bytes": max(
            len(bytes.fromhex(c["input_utf8_hex"])) for c in cases),
        "max_canonical_bytes": max(len(bytes.fromhex(c["actual_model"]["canonical_utf8_hex"])) for c in valid),
        "max_normalized_limbs": max(s["max_significant_limbs"] for s in stats),
        "max_parser_work_limbs": max(s["max_work_limbs"] for s in stats),
        "max_divisions_per_print": max(len(c["model_trace"]["low_first_divisions"]) for c in valid),
        "total_primary_divisions": len(divisions),
        "total_primary_division_limb_steps": sum(len(d["dividend_limbs_le30"]) for d in divisions),
        "maximum_division_numerator": str(max(c["model_trace"]["max_division_numerator"] for c in valid)),
        "parse_passes_primary_plus_reparse": len(stats),
        "validation_bytes_primary_plus_reparse": sum(s["scanned_input_bytes"] for s in stats),
        "digit_updates_primary_plus_reparse": sum(s["digit_updates"] for s in stats),
        "parse_limb_steps_primary_plus_reparse": sum(s["multiply_limb_steps"] for s in stats),
        "mutation_replays": sum(c["tested"] for c in controls),
        "mutation_replays_changed": sum(c["mismatches"] for c in controls),
        "caps_hit": 0,
    }
    check((totals["accepted"], totals["rejected_empty"], totals["rejected_not_ascii_decimal"],
           totals["total_primary_divisions"], totals["max_divisions_per_print"],
           totals["max_normalized_limbs"], totals["primary_inputs_max_bytes"]) ==
          (36, 1, 5, 114, 6, 6, 49), "closed-form desk count mismatch")

    result = {"schema": "dot-0137-groups-v1", "pin": PIN,
              "standing": "Author evidence: whole-integer oracle versus a Python source model, not native results.",
              "fixtures_sha256": fixture_sha, "predictions_sha256": prediction_sha,
              "limits": {"address_space_bytes": address_space, "input_bytes": MAX_BYTES,
                         "limbs": MAX_LIMBS, "divisions_per_print": MAX_DIVISIONS},
              "totals": totals, "cases": cases, "fault_controls": controls}
    with Path("GROUPS.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=True, indent=2)
        f.write("\n")
    print("PASS: 42/42 bounded model comparisons; 36/36 canonical reparses; 6/6 mutation classes found.")
    print(json.dumps(totals, sort_keys=True))
    for c in controls:
        print(f"detected {c['mutation']}: {c['mismatches']}/{c['tested']}")
    print("NOT RUN: native OCaml, repository corpus/fixtures, compiler or reader paths, independent review.")


if __name__ == "__main__":
    main()

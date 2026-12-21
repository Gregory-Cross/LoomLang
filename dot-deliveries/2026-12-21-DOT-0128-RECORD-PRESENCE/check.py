#!/usr/bin/env python3
"""Compare frozen hand predictions to a Python field model; never run Loom."""

import argparse
import copy
import hashlib
import json
import resource
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BYTE_LIMIT = 8192
ADDRESS_LIMIT = 1024**3
IDS = ("I0", "I1", "I2", "U0", "U1", "U2", "P0", "R0")
EXITS = {"returned": 0, "out_of_fuel": 2, "refused": 3, "tool_error": 4}


class Capped(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_cap(raw, label):
    if len(raw) > BYTE_LIMIT:
        raise Capped(f"{label}: >{BYTE_LIMIT} bytes")


def bounded_read(path):
    with path.open("rb") as stream:
        raw = stream.read(BYTE_LIMIT + 1)
    check_cap(raw, path.name)
    return raw


def unique_object(pairs):
    members = {}
    for key, value in pairs:
        if key in members:
            raise ValueError(f"duplicate member: {key}")
        members[key] = value
    return members


def no_constant(value):
    raise ValueError(f"non-JSON number: {value}")


def strict_object(raw):
    check_cap(raw, "decoder input")
    tree = json.loads(raw.decode("utf-8", errors="strict"),
                      object_pairs_hook=unique_object, parse_constant=no_constant,
                      parse_float=Decimal, strict=True)
    require(type(tree) is dict, "JSON root is not an object")
    return tree


def compact(tree):
    raw = json.dumps(tree, ensure_ascii=False, separators=(",", ":"),
                     allow_nan=False).encode("utf-8", errors="strict")
    check_cap(raw, "constructor output")
    return raw


def difference(expected, actual, path="$"):
    if type(expected) is not type(actual):
        return f"{path}: expected {type(expected).__name__}, got {type(actual).__name__}"
    if type(expected) is dict:
        if expected.keys() != actual.keys():
            return f"{path}: unexpected/missing keys {sorted(expected.keys() ^ actual.keys())}"
        for key in expected:
            fail = difference(expected[key], actual[key], f"{path}.{key}")
            if fail:
                return fail
    elif type(expected) is list:
        if len(expected) != len(actual):
            return f"{path}: expected length {len(expected)}, got {len(actual)}"
        for index, (left, right) in enumerate(zip(expected, actual)):
            fail = difference(left, right, f"{path}[{index}]")
            if fail:
                return fail
    elif expected != actual:
        return f"{path}: expected {expected!r}, got {actual!r}"
    return None


def optional_decimal(value):
    if value is None:
        return None
    require(type(value) is int and value >= 0, "fixture decimal must be a natural")
    return str(value)


def project_site(site):
    if site is None:
        return dict(definition_index=None, expr_path=None, source_offset=None)
    path = site["path"]
    return dict(definition_index=optional_decimal(site["definition"]),
                expr_path=None if path is None else [optional_decimal(i) for i in path],
                source_offset=optional_decimal(site["offset"]))


def specialized(spec, case):
    kind = case["kind"]
    if kind == "returned":
        carrier = spec["return_carrier"]
        require(carrier["sort"] == "natural", "only the natural-carrier case was selected")
        return ("returned", "value.returned", None,
                dict(root="0", nodes=[dict(id="0", kind="natural", decimal=carrier["decimal"])]),
                {})
    if kind == "pre_entry":
        return ("refused", "invoke.arguments.missing_flag", None, None,
                dict(flag=spec["pre_entry"]["absent_flag"]))
    require(kind in ("insufficient", "unavailable"), "unexpected fixture kind")
    event = spec["event"]
    require(event["kind"] == "wrong-kind" and event["primitive"] == "mul"
            and event["failed_debit"] == 0, "fixture event/debit differs")
    facts = dict(event=event["kind"], failed_operation_debit=optional_decimal(event["failed_debit"]),
                 operation=event["primitive"])
    cause = spec[kind]
    if kind == "insufficient":
        numbers = cause["invoice"]
        require(sum(numbers[k] for k in "artw") == numbers["total"], "invoice fixture sum")
        require(numbers["total"] > spec["meter_accounting"]["remaining"], "bill is affordable")
        invoice = {k.upper() if k != "total" else k: optional_decimal(numbers[k])
                   for k in ("a", "r", "t", "w", "total")}
    else:
        invoice = None
        facts["reason"] = cause["reason"]
    # The interface specifies no literal stop codes. The test fixes a synthetic
    # result of the delegated Meter.stop_code call, not an actual implementation.
    return ("out_of_fuel", cause["code_parameter"], invoice, None, facts)


def construct(spec, case):
    fixed = spec["source"]
    after_entry = case["kind"] != "pre_entry"
    if after_entry:
        accounting = spec["meter_accounting"]
        require(accounting["budget"] == fixed["budget"]
                and accounting["used"] + accounting["remaining"] == fixed["budget"]
                and spec["stopped_accounting"] == accounting, "fixture account mismatch")
        used, remaining = accounting["used"], accounting["remaining"]
    else:
        used, remaining = 0, fixed["budget"]
    status, code, invoice, value, facts = specialized(spec, case)
    # All fields come from independently transcribed rules and fixture inputs.
    # No expected field is loaded from a prediction file.
    report = dict(schema="loom-b-report/1-candidate", status=status, code=code,
                  profile="milestone-b-forms/1-candidate", meter="milestone-b-ARTW/1-candidate")
    report.update(contract_manifest_sha256=fixed["contract_identity"],
                  build_snapshot_sha256=fixed["build_identity"],
                  source_sha256=fixed["source_identity"] if after_entry else None,
                  source_bytes=optional_decimal(fixed["source_bytes"]) if after_entry else None)
    report["entry"] = dict(name=fixed["entry"],
                           definition_index=optional_decimal(fixed["entry_index"]) if after_entry else None)
    report["input"] = fixed["input"]
    report["checking"] = dict.fromkeys(("reading", "resolving", "checking"), "unmetered")
    report["reporting"] = "unmetered"
    report["limits"] = dict(source_bytes=fixed["source_limit"], value_bytes=fixed["value_limit"])
    report["execution"] = dict(started=after_entry, budget=optional_decimal(fixed["budget"]),
                               used=optional_decimal(used), remaining=optional_decimal(remaining))
    report["at"] = project_site(case["site"])
    report.update(invoice=invoice, value=value, facts=facts)
    return report, EXITS[status]


def patch(tree, path, changed_value):
    altered = copy.deepcopy(tree)
    parent = altered
    for key in path[:-1]:
        parent = parent[key]
    require(path[-1] in parent, "mutation must replace an existing field")
    parent[path[-1]] = changed_value
    return altered


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def run(materialize):
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    ceiling = min(n for n in (soft, hard, ADDRESS_LIMIT) if n != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS, (ceiling, hard))
    print(f"START {utc()} Python {sys.version.split()[0]} RLIMIT_AS={ceiling} object_max={BYTE_LIMIT}")
    spec = strict_object(bounded_read(ROOT / "fixtures.json"))
    require(tuple(c["id"] for c in spec["cases"]) == IDS, "exactly the eight frozen cases required")
    identities = [spec["source"][k] for k in ("contract_identity", "build_identity", "source_identity")]
    require(len(set(identities)) == 3 and all(len(s) == 64 and set(s) <= set("0123456789abcdef")
                                             for s in identities), "identity placeholders")
    models, predictions, model_bytes = {}, {}, {}
    length_max = 0
    for case in spec["cases"]:
        key = case["id"]
        expected, exit_value = construct(spec, case)
        predicted = bounded_read(ROOT / "predictions" / f"{key}.json")
        generated = compact(expected)
        expected_decoded, actual_decoded = strict_object(predicted), strict_object(generated)
        typed = difference(expected_decoded, actual_decoded)
        require(typed is None, f"{key}: decoded mismatch {typed}")
        require(difference(expected, actual_decoded) is None, f"{key}: model serialization changed types")
        require(predicted == generated, f"{key}: byte mismatch")
        require(exit_value == case["exit"], f"{key}: exit mapping differs")
        models[key], predictions[key], model_bytes[key] = expected, predicted, generated
        length_max = max(length_max, len(generated))
        print(f"{key} BYTE=PASS DECODED=PASS EXIT={exit_value} SIZE={len(generated)} "
              f"SHA256={hashlib.sha256(generated).hexdigest()}")

    changes = [
        ("I0", ("at", "expr_path"), [], "absent path to empty"),
        ("I1", ("at", "expr_path"), None, "empty path to absent"),
        ("I1", ("at", "source_offset"), 0, "quoted zero to number"),
        ("U2", ("invoice",), models["I2"]["invoice"], "invent invoice"),
        ("U1", ("facts", "operation"), "add", "change operation"),
        ("I2", ("execution", "started"), 1, "boolean true to number one"),
    ]
    for key, path, value, label in changes:
        expected = strict_object(predictions[key])
        changed = strict_object(compact(patch(expected, path, value)))
        fail = difference(expected, changed)
        location = "$." + ".".join(path)
        require(fail is not None and fail.startswith(location + ":"), f"{key}: did not reject {label} at {location}")
        print(f"MUTATION REJECTED {key} {label}: {fail}")

    needle = b'"event":"wrong-kind"'
    require(predictions["I0"].count(needle) == 1, "duplicate probe anchor")
    raw_reason = compact(dict(reason=spec["unavailable"]["reason"]))
    require(raw_reason.count(b"\\n") == 1 and raw_reason.count("é".encode()) == 1, "reason probe anchors")
    rejected = [
        ("duplicate nested key", predictions["I0"].replace(needle, b'"event":"planted",' + needle),
         "duplicate member: event"),
        ("non-JSON number", b'{"n":NaN}', "non-JSON number: NaN"),
        ("literal LF inside string", raw_reason.replace(b"\\n", b"\n"), "Invalid control character"),
        ("invalid UTF-8", raw_reason.replace("é".encode(), b"\xff"), "invalid start byte"),
    ]
    for label, raw, fragment in rejected:
        try:
            strict_object(raw)
        except ValueError as error:
            require(fragment in str(error), f"{label}: wrong rejection: {error}")
            print(f"DECODER REJECTED {label}: {error}")
        else:
            raise ValueError(f"decoder accepted {label}")
    reordered = compact(dict(reversed(tuple(models["I1"].items()))))
    require(reordered != predictions["I1"]
            and difference(strict_object(predictions["I1"]), strict_object(reordered)) is None,
            "order control failed")
    print("ORDER I1: decoded fields equal, raw bytes differ")
    print(f"ESCAPING reason payload hex={raw_reason.hex()}")

    output = ROOT / "constructed"
    if materialize:
        output.mkdir(exist_ok=False)
        for key in IDS:
            with (output / f"{key}.json").open("xb") as stream:
                stream.write(model_bytes[key])
        print("CONSTRUCTED 8 synthetic objects materialized (no Loom bytes)")
    elif output.exists():
        for key in IDS:
            require(bounded_read(output / f"{key}.json") == model_bytes[key], f"{key}: materialized bytes differ")
    print(f"END {utc()} byte=8/8 decoded=8/8 standalone_exit_mapping=8/8 "
          f"mutations_rejected={len(changes)}/{len(changes)} decoder_rejected={len(rejected)}/{len(rejected)} "
          f"order=1/1 max={length_max}/{BYTE_LIMIT} CAPPED=0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--materialize", action="store_true", help="write new constructed/ bytes once")
    opts = parser.parse_args()
    try:
        run(opts.materialize)
    except Capped as error:
        print(f"CAPPED: {error}", file=sys.stderr)
        sys.exit(2)
    except FileNotFoundError as error:
        print(f"NOT RUN: required artifact missing: {error.filename}", file=sys.stderr)
        sys.exit(3)
    except (ValueError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)

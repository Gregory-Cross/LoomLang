#!/usr/bin/env python3
"""Bounded author check of direct refusal projections. No repository runtime."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import resource
import sys

HERE = Path(__file__).resolve().parent
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
MEMORY_CAP = 1024**3
FILE_CAP = 64 * 1024
FACT_CAP = 6
PATH_CAP = 4
NUMBER_CAP = 4096
CASES = 13
CONTROLS = 17


class Capped(Exception):
    pass


def must(condition, message):
    if not condition:
        raise ValueError(message)


def limit_address_space():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    hard = MEMORY_CAP if hard == resource.RLIM_INFINITY else min(hard, MEMORY_CAP)
    soft = hard if soft == resource.RLIM_INFINITY else min(soft, hard)
    resource.setrlimit(resource.RLIMIT_AS, (soft, hard))
    return soft


def object_no_repeat(pairs):
    obj = {}
    for key, value in pairs:
        must(key not in obj, f"duplicate JSON member: {key}")
        obj[key] = value
    return obj


def read_bytes(name):
    with (HERE / name).open("rb") as f:
        data = f.read(FILE_CAP + 1)
    if len(data) > FILE_CAP:
        raise Capped(f"{name}: more than {FILE_CAP} bytes")
    return data


def load(name):
    def reject_constant(text):
        raise ValueError(f"non-JSON constant: {text}")
    return json.loads(read_bytes(name).decode("utf-8"), object_pairs_hook=object_no_repeat,
                      parse_constant=reject_constant)


def number(value):
    must(type(value) is int and value >= 0, f"expected natural, got {value!r}")
    if value > NUMBER_CAP:
        raise Capped(f"natural exceeds {NUMBER_CAP}")
    return value


def spelling(value):
    must(type(value) is str and value != "", f"expected nonempty string, got {value!r}")
    return value


def path(value):
    if value is None:
        return None
    must(type(value) is list, f"path must be a list or None, got {value!r}")
    if len(value) > PATH_CAP:
        raise Capped(f"path length exceeds {PATH_CAP}")
    return [number(item) for item in value]


# Source model, written from checker.ml:60–88; does not use the expected table.
def role_name(role):
    match role:
        case "Local":
            return "local"
        case "Definition":
            return "definition"
        case "Primitive":
            return "primitive"
        case "Constructor":
            return "constructor"
        case "Keyword":
            return "keyword"
        case _:
            raise ValueError(f"unknown role: {role}")


def required_name(role):
    match role:
        case "Need_local":
            return "local"
        case "Need_callable":
            return "callable"
        case _:
            raise ValueError(f"unknown required role: {role}")


def describe(cause):
    def n(key, value):
        return (key, str(number(value)))

    def name(value):
        return ("name", spelling(value))

    def arity(call_name, expected, actual):
        return [name(call_name), n("expected", expected), n("actual", actual)]

    tag = cause["tag"]
    payload = {key: value for key, value in cause.items() if key != "tag"}
    match tag, payload:
        case "Reserved_global", {"name": word, "declaration_index": index, **rest} if not rest:
            return "check.reserved_global", [name(word), n("declaration_index", index)]
        case "Duplicate_global", {"name": word, "first_index": first, "second_index": second, **rest} if not rest:
            return "check.duplicate_global", [name(word), n("first_index", first), n("second_index", second)]
        case "Unsupported_definition_arity", {"name": word, "actual": count, **rest} if not rest:
            return "check.unsupported_definition_arity", [name(word), n("actual", count)]
        case "Reserved_binder", {"name": word, "definition_index": owner, **rest} if not rest:
            return "check.reserved_binder", [name(word), n("definition_index", owner)]
        case "Binder_global_collision", {"name": word, "definition_index": owner, "global_index": other, **rest} if not rest:
            return "check.binder_global_collision", [name(word), n("definition_index", owner), n("global_index", other)]
        case "Unbound_variable", {"name": word, **rest} if not rest:
            return "resolve.unbound_variable", [name(word)]
        case "Unknown_call", {"name": word, **rest} if not rest:
            return "resolve.unknown_call", [name(word)]
        case "Wrong_role", {"name": word, "actual_role": actual, "required_role": required, **rest} if not rest:
            return "resolve.wrong_role", [name(word), ("actual_role", role_name(actual)), ("required_role", required_name(required))]
        case "Primitive_arity", {"call_name": word, "expected": expected, "actual": actual, **rest} if not rest:
            return "resolve.primitive_arity", arity(word, expected, actual)
        case "Named_arity", {"call_name": word, "expected": expected, "actual": actual, **rest} if not rest:
            return "resolve.named_arity", arity(word, expected, actual)
        case "Entry_missing", {"name": word, **rest} if not rest:
            return "invoke.entry_missing", [name(word)]
        case "Entry_wrong_role", {"name": word, "actual_role": actual, **rest} if not rest:
            return "invoke.entry_wrong_role", [name(word), ("actual_role", role_name(actual))]
        case _:
            raise ValueError(f"unexpected constructor or payload shape: {tag}")


def checker_error(fixture):
    # driver.ml:99–108; run_record.ml:38–39 and 61–68. No encode step.
    must(set(fixture) == {"id", "error", "cause", "at"} and fixture["error"] == "Refused",
         "only direct Refused fixtures are in scope")
    match fixture["at"]:
        case {"tag": "Entry_argument", **rest} if not rest:
            at = {"definition": None, "path": None, "offset": None}
        case {"tag": "In_definition", "definition_index": idx, "expr_path": expr,
              "position": {"source_offset": offset, "line": line, "column": col, **pos_rest},
              **rest} if not rest and not pos_rest:
            must(len({number(offset), number(line), number(col)}) == 3,
                 "indistinguishable offset, line, or column")
            at = {"definition": number(idx), "path": path(expr), "offset": number(offset)}
        case _:
            raise ValueError("unknown or malformed location")
    code, facts = describe(fixture["cause"])
    return {"status": "Refused", "code": code, "at": at, "invoice": None, "value": None, "facts": facts}


def same_value(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, list):
        return len(left) == len(right) and all(same_value(a, b) for a, b in zip(left, right))
    return left == right


def fact_map(pairs, differences):
    must(type(pairs) is list, "modeled facts must be a list of pairs before normalization")
    if len(pairs) > FACT_CAP:
        raise Capped(f"fact count exceeds {FACT_CAP}")
    values = {}
    for key, value in pairs:
        must(type(key) is str and key != "", f"invalid fact key: {key!r}")
        if key in values:
            differences.add(f"facts.duplicate.{key}")
        if type(value) is not str:
            differences.add(f"facts.type.{key}")
        values.setdefault(key, value)
    return values


def differences(actual, expected):
    tags = set()
    outcome_fields = {"status", "code", "at", "invoice", "value", "facts"}
    location_fields = {"definition", "path", "offset"}
    must(set(expected) == outcome_fields and set(expected["at"]) == location_fields,
         "unexpected handwritten outcome or location shape")
    if set(actual) != outcome_fields:
        tags.add("outcome.fields")
    for key in ("status", "code", "invoice", "value"):
        if key not in actual or not same_value(actual[key], expected[key]):
            tags.add(key)
    at = actual.get("at", {})
    if set(at) != location_fields:
        tags.add("at.fields")
    for key in location_fields:
        if key not in at or not same_value(at[key], expected["at"][key]):
            tags.add(f"at.{key}")
    expected_facts = expected["facts"]
    must(type(expected_facts) is dict and all(type(v) is str for v in expected_facts.values()),
         "handwritten facts must be named strings")
    if len(expected_facts) > FACT_CAP:
        raise Capped(f"handwritten fact count exceeds {FACT_CAP}")
    actual_facts = fact_map(actual.get("facts", []), tags)
    for key in expected_facts.keys() - actual_facts.keys():
        tags.add(f"facts.missing.{key}")
    for key in actual_facts.keys() - expected_facts.keys():
        tags.add(f"facts.extra.{key}")
    for key in actual_facts.keys() & expected_facts.keys():
        value = actual_facts[key]
        if type(value) is str and value != expected_facts[key]:
            tags.add(f"facts.value.{key}")
    return sorted(tags)


def set_fact(record, field, value):
    indices = [i for i, pair in enumerate(record["facts"]) if pair[0] == field]
    must(len(indices) == 1, f"not exactly one mutation target for fact {field}")
    record["facts"][indices[0]] = (field, value)


def swap_facts(record, a, b):
    values = dict(record["facts"])
    set_fact(record, a, values[b])
    set_fact(record, b, values[a])


def mutate(record, mutation, fixture):
    copy = deepcopy(record)
    if mutation == "swap_duplicate_indices":
        swap_facts(copy, "first_index", "second_index")
    elif mutation == "drop_global_index":
        copy["facts"] = [pair for pair in copy["facts"] if pair[0] != "global_index"]
    elif mutation in ("swap_roles_local_requirement", "swap_roles_callable_requirement"):
        swap_facts(copy, "actual_role", "required_role")
    elif mutation == "collapse_arity_code":
        copy["code"] = "resolve.primitive_arity"
    elif mutation == "collapse_arity_expected":
        set_fact(copy, "expected", "2")
    elif mutation == "reverse_path":
        copy["at"]["path"].reverse()
    elif mutation == "assign_entry_location":
        copy["at"]["offset"] = 0
    elif mutation == "offset_from_line":
        copy["at"]["offset"] = fixture["at"]["position"]["line"]
    elif mutation == "offset_from_column":
        copy["at"]["offset"] = fixture["at"]["position"]["column"]
    elif mutation == "erase_root_path":
        copy["at"]["path"] = None
    elif mutation == "invent_binder_path":
        copy["at"]["path"] = []
    elif mutation == "duplicate_fact":
        copy["facts"].append(("name", dict(copy["facts"])["name"]))
    elif mutation == "numeric_fact_as_integer":
        set_fact(copy, "actual", fixture["cause"]["actual"])
    elif mutation == "wrong_status":
        copy["status"] = "Tool_error"
    elif mutation == "wrong_definition":
        copy["at"]["definition"] = fixture["cause"]["global_index"]
    elif mutation == "reverse_fact_order":
        copy["facts"].reverse()
    else:
        raise ValueError(f"unknown control: {mutation}")
    must(copy != record, f"{mutation} did not change the modeled outcome")
    return copy


# Predeclared targets and exact expected diagnostics; no readback from observed results.
CONTROLS_PLAN = (
    ("swap_duplicate_indices", "DG", ("facts.value.first_index", "facts.value.second_index")),
    ("drop_global_index", "BGC", ("facts.missing.global_index",)),
    ("swap_roles_local_requirement", "WRL", ("facts.value.actual_role", "facts.value.required_role")),
    ("swap_roles_callable_requirement", "WRC", ("facts.value.actual_role", "facts.value.required_role")),
    ("collapse_arity_code", "NA", ("code",)),
    ("collapse_arity_expected", "NA", ("facts.value.expected",)),
    ("reverse_path", "UC", ("at.path",)),
    ("assign_entry_location", "EM", ("at.offset",)),
    ("offset_from_line", "RG", ("at.offset",)),
    ("offset_from_column", "DG", ("at.offset",)),
    ("erase_root_path", "UV", ("at.path",)),
    ("invent_binder_path", "RB", ("at.path",)),
    ("duplicate_fact", "NA", ("facts.duplicate.name",)),
    ("numeric_fact_as_integer", "UDA", ("facts.type.actual",)),
    ("wrong_status", "RG", ("status",)),
    ("wrong_definition", "BGC", ("at.definition",)),
    ("reverse_fact_order", "BGC", ()),
)

# Enumerated independently of the fixtures from checker.mli:22–34.
EXPECTED_CONSTRUCTORS = Counter({
    "Reserved_global": 1, "Duplicate_global": 1, "Unsupported_definition_arity": 1,
    "Reserved_binder": 1, "Binder_global_collision": 1, "Unbound_variable": 1,
    "Unknown_call": 1, "Wrong_role": 2, "Primitive_arity": 1, "Named_arity": 1,
    "Entry_missing": 1, "Entry_wrong_role": 1,
})


def run():
    fixtures = load("FIXTURES.json")["cases"]
    expected = load("EXPECTED.json")["rows"]
    if len(fixtures) > CASES or len(expected) > CASES or len(CONTROLS_PLAN) > CONTROLS:
        raise Capped("fixture, expected-row, or control case count exceeds its bound")
    must(len(fixtures) == CASES == len(expected), "expected exactly 13 fixtures and expected rows")
    must(len(CONTROLS_PLAN) == CONTROLS, "wrong control count")
    ids = [case["id"] for case in fixtures]
    must(len(set(ids)) == CASES and set(ids) == set(expected), "fixture and expected IDs differ")
    fixture_by_id = {f["id"]: f for f in fixtures}
    counted = Counter(f["cause"]["tag"] for f in fixtures)
    roles = Counter(f["cause"]["required_role"] for f in fixtures if f["cause"]["tag"] == "Wrong_role")
    must(counted == EXPECTED_CONSTRUCTORS and roles == Counter({"Need_local": 1, "Need_callable": 1}),
         "constructor or Wrong_role split coverage is wrong")
    records, source_records, coverage = [], {}, Counter()
    for fixture in fixtures:
        fixture_id = fixture["id"]
        actual = checker_error(fixture)
        mismatch = differences(actual, expected[fixture_id])
        must(not mismatch, f"{fixture_id}: baseline mismatch {mismatch}")
        source_records[fixture_id] = actual
        at = actual["at"]
        category = ("entry" if at["definition"] is None else "declaration_or_binder" if at["path"] is None
                    else "body_nested" if at["path"] else "body_root")
        coverage[category] += 1
        records.append({
            "id": fixture_id,
            "constructor": fixture["cause"]["tag"],
            "required_role_input": fixture["cause"].get("required_role"),
            "standing": "direct_fixture",
            "outcome": {**actual, "facts": dict(actual["facts"])},
            "implementation_fact_order": [key for key, _ in actual["facts"]],
            "comparison": "MATCH",
        })

    names = {row["outcome"]["facts"]["name"] for row in records}
    must(len(names) == CASES, "fixture spellings must be distinct")
    must(coverage == Counter(entry=2, declaration_or_binder=5, body_root=3, body_nested=3),
         f"unexpected location coverage: {coverage}")
    must(any(row["outcome"]["at"]["path"] == [1, 0] for row in records), "path [1,0] absent")
    total_facts = sum(len(row["implementation_fact_order"]) for row in records)
    max_facts = max(len(row["implementation_fact_order"]) for row in records)
    max_path = max(len(row["outcome"]["at"]["path"] or []) for row in records)
    must((total_facts, max_facts, max_path) == (29, 3, 4), "predicted fact/path counts differ")

    control_results = []
    for name, row, predicted in CONTROLS_PLAN:
        record = mutate(source_records[row], name, fixture_by_id[row])
        observed = differences(record, expected[row])
        must(observed == list(predicted), f"{name}: expected {list(predicted)}, got {observed}")
        control_results.append({
            "id": name, "row": row, "predicted_differences": predicted,
            "actual_differences": observed, "result": "DETECTED" if observed else "MATCH",
        })

    return {
        "scope": "Synthetic Checker.Refused to pre-encoding outcome only; not CLI JSON or compiler evidence.",
        "loomlang_commit": PIN,
        "absence": "null represents None; [] represents Some [] in at.path.",
        "fact_order": "Named contract comparison is unordered; implementation_fact_order records the modeled input pair order.",
        "limits": {"fixture_count": CASES, "control_count": CONTROLS, "facts_per_row": FACT_CAP,
                   "path_length": PATH_CAP, "natural": NUMBER_CAP, "file_bytes": FILE_CAP,
                   "address_space_bytes": MEMORY_CAP},
        "summary": {
            "fixture_comparisons": len(records), "fixture_matches": len(records), "constructors": len(counted),
            "wrong_role_requirements": dict(roles), "location_coverage": dict(coverage),
            "total_fact_pairs": total_facts, "max_fact_pairs": max_facts, "max_path_length": max_path,
            "negative_controls_detected": sum(r["result"] == "DETECTED" for r in control_results),
            "positive_controls_accepted": sum(r["result"] == "MATCH" for r in control_results),
            "capped": 0,
        },
        "rows": records,
        "controls": control_results,
    }


def main():
    memory = limit_address_space()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-facts", action="store_true",
                        help="write the evidence artifact; by default compare to it without writing")
    args = parser.parse_args()
    try:
        evidence = run()
        result = (json.dumps(evidence, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if len(result) > FILE_CAP:
            raise Capped(f"FACTS.json evidence exceeds {FILE_CAP} bytes")
        if args.write_facts:
            (HERE / "FACTS.json").write_bytes(result)
        else:
            must(read_bytes("FACTS.json") == result, "FACTS.json differs from reproduced result")
        for label, count in evidence["summary"].items():
            print(f"{label}: {count}")
        for control in evidence["controls"]:
            print(f"{control['result']} {control['row']}/{control['id']}: {control['actual_differences']}")
        print(f"FACTS.json bytes: {len(result)}; address space limit: {memory} bytes")
        return 0
    except (Capped, MemoryError) as exc:
        print(f"CAPPED: {exc}", file=sys.stderr)
        return 2
    except (KeyError, OSError, ValueError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

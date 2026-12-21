#!/usr/bin/env python3
"""Finite functional argv model. Never launch loom-b or use argv values as paths."""

import json
import re
import resource
import sys
from collections import deque
from pathlib import Path

MIB = 1 << 20
MAX_ADDRESS_SPACE = 1024 * MIB
MAX_FIXTURE_BYTES = 32 * 1024
MAX_TOKENS = 12
MAX_TOKEN_BYTES = 64  # The admitted fixture alphabet is ASCII.
NUM_VECTORS = 14

REQUIRED = ("--program", "--entry", "--input", "--fuel")
SOURCE, VALUE = "--max-source-bytes", "--max-value-bytes"
LIMITS = (SOURCE, VALUE)
KNOWN = frozenset(REQUIRED + LIMITS)
DEFAULT = "1048576"  # DRIVER.md:13; Reader's definition is not a selected input.
ARGUMENT = "invoke.arguments."
WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
NAT = re.compile(r"0|[1-9][0-9]*")
OBSERVABLES = (
    "kind", "code", "facts", "entry", "input", "budget", "source_limit",
    "value_limit", "return_tuple", "collected",
)
VARIANTS = (
    "count_pairs_as_indices", "swallow_following_flag", "keep_last_duplicate",
    "scan_beyond_error", "limits_in_argv_order", "zero_budget_absent",
    "zero_input_absent", "zero_source_override_absent", "zero_value_override_absent",
    "missing_value_before_duplicate",
)
ZERO_DROP = {
    "zero_budget_absent": "--fuel",
    "zero_input_absent": "--input",
    "zero_source_override_absent": SOURCE,
    "zero_value_override_absent": VALUE,
}


class Capped(Exception):
    """The selected check cannot finish inside its published bound."""


class NotRun(Exception):
    """A selected fixture is missing."""


def no_duplicate_object_keys(items):
    fields = {}
    for key, value in items:
        if key in fields:
            raise ValueError(f"duplicated fixture JSON key: {key}")
        fields[key] = value
    return fields


def read_corpus():
    with Path(__file__).with_name("FLAGS.json").open("rb") as fixture:
        raw = fixture.read(MAX_FIXTURE_BYTES + 1)
    if len(raw) > MAX_FIXTURE_BYTES:
        raise Capped("fixture byte bound")
    corpus = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_object_keys)
    if corpus["schema"] != "dot-flag-parser-fixtures/1":
        raise ValueError("fixture schema")
    vectors = corpus["vectors"]
    if len(vectors) < NUM_VECTORS:
        raise NotRun(f"{NUM_VECTORS - len(vectors)} selected vectors missing")
    if len(vectors) > NUM_VECTORS:
        raise Capped("selected vector bound")
    if len({item["id"] for item in vectors}) != NUM_VECTORS:
        raise ValueError("fixture labels are not unique")
    for item in vectors:
        argv = item["argv"]
        if argv[:1] != ["loom-b"]:
            raise ValueError(f"{item['id']}: executable token")
        if len(argv[1:]) > MAX_TOKENS:
            raise Capped(f"{item['id']}: argv token count")
        if any(not isinstance(token, str) or not token.isascii() for token in argv):
            raise ValueError(f"{item['id']}: non-ASCII literal in finite corpus")
        if any(len(token) > MAX_TOKEN_BYTES for token in argv):
            raise Capped(f"{item['id']}: token byte bound")
        if set(item["prediction"]) != set(OBSERVABLES):
            raise ValueError(f"{item['id']}: missing or extra expected field")
    return vectors


def check_corpus_layout(vectors):
    prefix = ["--entry", "_x", "--input", "-1", "--fuel", "0", SOURCE, "0"]
    suffixes = (["--bogus", VALUE, "0"], ["--entry", "--bogus"],
                ["--program", "--bogus"], ["--entry", "z"])
    four = ["--program", "-", "--entry", "9x", "--input", "01", "--fuel", "-1"]
    current = four + [VALUE, "01", SOURCE, "-1"]
    selected = [prefix + tail for tail in suffixes]
    selected.extend(four[: 2 * n] for n in range(4))
    selected.append(current.copy())
    for index, value in ((3, "f"), (5, "0"), (7, "2"), (11, "0"), (9, "0")):
        current[index] = value
        selected.append(current.copy())
    for item, tokens in zip(vectors, selected, strict=True):
        if item["argv"] != ["loom-b"] + tokens:
            raise ValueError(f"{item['id']}: vector differs from selected sequence")
    return len(selected)


def scan(argv, variant=None):
    pending = deque(enumerate(argv[1:]))
    taken = {}
    collected = []
    fault = None
    iterations = 0
    while pending:
        iterations += 1
        if iterations > MAX_TOKENS:
            raise Capped("scanner iteration bound")
        index, flag = pending.popleft()
        def missing_value():
            return not pending or (
                pending[0][1].startswith("--") and variant != "swallow_following_flag"
            )

        repeated = flag in taken
        if flag not in KNOWN:
            current_fault = ("unknown_flag", "token")
        elif variant == "missing_value_before_duplicate" and missing_value():
            current_fault = ("missing_value", "flag")
        elif repeated:
            current_fault = ("duplicate_flag", "flag")
        elif missing_value():
            current_fault = ("missing_value", "flag")
        else:
            _, value = pending.popleft()
            taken[flag] = value
            collected.append([index, flag, value])
            continue

        if fault is None:
            name, key = current_fault
            at = len(collected) if variant == "count_pairs_as_indices" else index
            fault = (ARGUMENT + name, [[key, flag], ["argv_index", str(at)]])
        if variant == "keep_last_duplicate" and repeated and not missing_value():
            # Retain the duplicate refusal but overwrite the projected value.
            taken[flag] = pending[0][1]
        if variant != "scan_beyond_error":
            break
        # Deliberately keep the first error but continue collecting the suffix.

    def retained(flag, pattern):
        value = taken.get(flag)
        if value is None or not pattern.fullmatch(value):
            return None
        return None if value == "0" and ZERO_DROP.get(variant) == flag else value

    name = retained("--entry", WORD)
    input_digits = retained("--input", NAT)
    budget = retained("--fuel", NAT)
    source_limit = retained(SOURCE, NAT)
    value_limit = retained(VALUE, NAT)

    if fault is None:
        missing = next((key for key in REQUIRED if key not in taken), None)
        if missing is not None:
            fault = (ARGUMENT + "missing_flag", [["flag", missing]])
        else:
            required_validation = (
                (name, "--entry", ARGUMENT + "malformed_entry"),
                (input_digits, "--input", "invoke.bad_input"),
                (budget, "--fuel", "invoke.bad_fuel"),
            )
            for retained_value, flag, code in required_validation:
                if retained_value is None:
                    fault = (code, [["token", taken[flag]]])
                    break
        if fault is None:
            ordered = tuple(flag for flag in taken if flag in LIMITS) if variant == "limits_in_argv_order" else LIMITS
            for flag in ordered:
                if flag in taken and not NAT.fullmatch(taken[flag]):
                    fault = (ARGUMENT + "bad_tool_limit", [["flag", flag], ["token", taken[flag]]])
                    break

    code, facts = fault if fault is not None else (None, [])
    return {
        "kind": "Error" if fault is not None else "Ok",
        "code": code,
        "facts": facts,
        "entry": name,
        "input": input_digits,
        "budget": budget,
        "source_limit": DEFAULT if source_limit is None else source_limit,
        "value_limit": DEFAULT if value_limit is None else value_limit,
        "return_tuple": None if fault is not None else [taken[flag] for flag in REQUIRED],
        "collected": collected,
    }, iterations


def compare(expected, actual):
    return {key: {"expected": expected[key], "actual": actual[key]}
            for key in OBSERVABLES if expected[key] != actual[key]}


def check():
    current_soft, current_hard = resource.getrlimit(resource.RLIMIT_AS)
    limit = min(v for v in (current_soft, current_hard, MAX_ADDRESS_SPACE)
                if v != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    print(f"Address-space cap: {limit} bytes. Serial checks only.", file=sys.stderr)
    vectors = read_corpus()
    layout_count = check_corpus_layout(vectors)
    actual_rows = []
    for item in vectors:
        actual, iterations = scan(item["argv"])
        actual_rows.append({"id": item["id"], "actual": actual,
                            "scan_iterations": iterations,
                            "differences": compare(item["prediction"], actual)})
    controls = []
    for variant in VARIANTS:
        witnesses = []
        for item in vectors:
            actual, _ = scan(item["argv"], variant)
            differences = compare(item["prediction"], actual)
            if differences:
                witnesses.append({"id": item["id"], "differences": differences})
        controls.append({"variant": variant, "checks": len(vectors),
                         "changes": len(witnesses),
                         "changed_vectors": [item["id"] for item in witnesses],
                         "first_witness": witnesses[0] if witnesses else None})

    accepted = sum(not item["differences"] for item in actual_rows)
    caught = sum(item["first_witness"] is not None for item in controls)
    totals = {
        "layout_match": layout_count,
        "vector_rows": len(vectors),
        "tokens_after_executable": sum(len(item["argv"]) - 1 for item in vectors),
        "max_tokens_after_executable": max(len(item["argv"]) - 1 for item in vectors),
        "baseline_scan_iterations": sum(item["scan_iterations"] for item in actual_rows),
        "baseline_collected_pairs": sum(len(item["actual"]["collected"]) for item in actual_rows),
        "baseline_matches": accepted,
        "baseline_parser_ok": sum(item["actual"]["kind"] == "Ok" for item in actual_rows),
        "baseline_parser_errors": sum(item["actual"]["kind"] == "Error" for item in actual_rows),
        "controls_caught": caught,
        "controls_defined": len(VARIANTS),
        "total_scan_calls": len(vectors) * (1 + len(VARIANTS)),
    }
    passed = accepted == len(vectors) and caught == len(VARIANTS)
    print(json.dumps({"verdict": "PASS" if passed else "FAIL", "counts": totals,
                      "base": actual_rows, "controls": controls}, indent=2))
    print(f"Baseline {accepted}/{len(vectors)} exact matches; "
          f"{caught}/{len(VARIANTS)} controls caught in {totals['total_scan_calls']} model scans.",
          file=sys.stderr)
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(check())
    except Capped as exc:
        print(f"CAPPED: {exc}", file=sys.stderr)
        sys.exit(2)
    except (NotRun, FileNotFoundError) as exc:
        print(f"NOT RUN: {exc}", file=sys.stderr)
        sys.exit(2)

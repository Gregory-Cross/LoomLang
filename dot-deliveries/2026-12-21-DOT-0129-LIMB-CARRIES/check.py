"""Replay the pinned radix loops on the frozen finite inputs using Python only.

Usage: python3 -I -B check.py FIXTURE_SHA256 PREDICTIONS_SHA256
Run from a directory holding FIXTURES.json and PREDICTIONS.json. Writes new evidence only.
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import resource
import sys


BITS = 30
B = 1 << BITS
MASK = B - 1
ZERO = []
KS = (1, 2, 3, 4)
POSITIONS = range(7)
PAIRS = 196
OPS = 392
MAX_INPUT = 5
MAX_PRODUCT = 10
MAX_CELLS = 25
MEMORY_LIMIT = 1 << 30
MAX_INPUT_BYTES = 256 << 10  # per frozen JSON input to this standalone checker


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def bound_memory():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    require(0 < soft <= MEMORY_LIMIT and 0 < hard <= MEMORY_LIMIT,
            f"memory limit must be at most {MEMORY_LIMIT} bytes; got {soft}, {hard}")
    print(f"RLIMIT_AS soft={soft} hard={hard} bytes")


def verify_load(name, expected_hash):
    path = Path(name)
    with path.open("rb") as handle:
        payload = handle.read(MAX_INPUT_BYTES + 1)
    require(len(payload) <= MAX_INPUT_BYTES, f"CAPPED: {name} exceeds {MAX_INPUT_BYTES} bytes")
    digest = hashlib.sha256(payload).hexdigest()
    require(digest == expected_hash, f"digest mismatch: {name}: {digest}")
    print(f"frozen {name} {len(payload)} bytes sha256={digest}")
    return json.loads(payload)


def encode(obj, indent=None):
    return (json.dumps(obj, indent=indent, ensure_ascii=True,
                       separators=(",", ":") if indent is None else None) + "\n").encode("utf-8")


def write_new(path, data):
    with Path(path).open("xb") as handle:
        handle.write(data)
    print(f"{path} {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")


def check_canonical(digits, maximum):
    require(len(digits) <= maximum, "nonfinite limb length")
    require(all(type(d) is int and 0 <= d < B for d in digits), "limb outside radix")
    require(not digits or digits[-1] != 0, "redundant high zero limb")


def representation(digits, maximum):
    check_canonical(digits, maximum)
    # Model the top-limb count by shifts. The affine expression gives the
    # mathematical bit count at <=10 limbs, not a port of the Natural helpers.
    if not digits:
        return {"digits": digits, "length": 0, "bit_length": 0}
    top, local_bits = digits[-1], 0
    while top > 0:
        local_bits += 1
        top >>= 1
    return {"digits": digits, "length": len(digits),
            "bit_length": BITS * (len(digits) - 1) + local_bits}


def normalize(owned):
    # natural.ml:31–38, on private output storage only.
    n = len(owned)
    while n > 0 and owned[n - 1] == 0:
        n -= 1
    return ZERO if n == 0 else owned if n == len(owned) else owned[:n]


def compare(left, right):
    # natural.ml:82–93: lengths, then most significant differing limb.
    nl, nr = len(left), len(right)
    if nl != nr:
        return -1 if nl < nr else 1
    i = nl - 1
    while i >= 0 and left[i] == right[i]:
        i -= 1
    return 0 if i < 0 else -1 if left[i] < right[i] else 1


def multiply(left, right, drop_final_carry=False):
    # natural.ml:133–154. Host-capacity checks are not modeled.
    nl, nr = len(left), len(right)
    require(nl <= MAX_INPUT and nr <= MAX_INPUT, "multiply operand limit")
    expected_cells = nl * nr
    require(expected_cells <= MAX_CELLS and nl + nr <= MAX_PRODUCT, "multiply cell or width limit")
    if not nl or not nr:
        return ZERO, {"path": "zero", "cells": 0, "row_final_carries": [],
                      "max_part": None, "before_normalize": None, "trimmed": 0}
    result = [0] * (nl + nr)
    touched = [False] * len(result)
    row_carries, peak = [], None
    cells, peak_value = 0, -1
    for i in range(nl):
        carry = 0
        for j in range(nr):
            cells += 1
            col = i + j
            a, b, old_digit, carry_in = left[i], right[j], result[col], carry
            part = a * b + old_digit + carry_in
            require(0 <= part <= B * B - 1, "multiply part outside proved interval")
            digit = part & MASK
            carry = part >> BITS
            result[col] = digit
            touched[col] = True
            if part > peak_value:
                peak_value = part
                # Keep part as exact hex text (no JSON 53-bit rounding).
                peak = {"i": i, "j": j, "destination": col, "left_limb": a,
                        "right_limb": b, "stored_limb_in": old_digit,
                        "carry_in": carry_in, "part": hex(part),
                        "digit_out": digit, "carry_out": carry}
        destination = i + nr
        require(not touched[destination] and result[destination] == 0,
                "row-final carry destination already touched")
        stored = None
        if not drop_final_carry:  # mutant removes only the line-152 store
            result[destination] = carry
            touched[destination] = True
            stored = carry
        row_carries.append({"row": i, "destination": destination,
                            "carry": carry, "stored": stored})
    require(cells == expected_cells, "multiply loop coverage")
    output = normalize(result)
    return output, {"path": "loop", "cells": cells, "row_final_carries": row_carries,
                    "max_part": peak, "before_normalize": result,
                    "trimmed": len(result) - len(output)}


def subtract(left, right, mutant=None):
    # natural.ml:112–131.
    cmp = compare(left, right)
    if cmp <= 0 and not (mutant == "wrap_negative" and cmp < 0):
        return ZERO, {"path": "equal" if cmp == 0 else "underflow", "compare": cmp,
                      "steps": [], "longest_borrow": None, "final_borrow": None,
                      "before_normalize": None, "trimmed": 0}
    n, nr = len(left), len(right)
    require(n <= MAX_INPUT and nr <= MAX_INPUT, "subtract operand limit")
    result = [0] * n
    borrow, run_start, longest = 0, None, None
    steps = []
    for i in range(n):
        a, b, borrow_in = left[i], right[i] if i < nr else 0, borrow
        part = a - b - borrow_in
        require(-B <= part <= B - 1, "subtract part outside proved interval")
        if part < 0:
            result[i] = part + B
            borrow = 1
            if mutant == "drop_borrow_through_zero" and a == b == 0 and borrow_in == 1:
                # Emit the correct digit here but forget to propagate the debt.
                borrow = 0
        else:
            result[i] = part
            borrow = 0
        if borrow:
            if run_start is None:
                run_start = i
            length = i + 1 - run_start
            if longest is None or length > longest["length"]:
                longest = {"start": run_start, "end_inclusive": i, "length": length}
        else:
            run_start = None
        steps.append({"index": i, "left_limb": a, "right_limb": b,
                      "borrow_in": borrow_in, "part": part,
                      "digit_out": result[i], "borrow_out": borrow})
    if cmp > 0 and mutant is None:
        require(borrow == 0, "positive-difference path left an outgoing borrow")
    output = normalize(result)
    return output, {"path": "loop" if cmp > 0 else "wrapped_underflow",
                    "compare": cmp, "steps": steps, "longest_borrow": longest,
                    "final_borrow": borrow, "before_normalize": result,
                    "trimmed": len(result) - len(output)}


def measure(function, left, right, **changes):
    # Capture by value; the two original list identities are retained.
    before = [list(left), list(right)]
    answer, trace = function(left, right, **changes)
    after = [list(left), list(right)]
    require(before == after, f"model changed an operand: {before!r} -> {after!r}")
    maximum = MAX_PRODUCT if function is multiply else MAX_INPUT
    require(bool(answer) or answer is ZERO, "zero not canonical model object")
    return {"result": representation(answer, maximum), "left_is_right": left is right,
            "inputs_before": before, "inputs_after": after, **trace}


def cases(fixtures, predictions):
    require(fixtures["radix"] == predictions["radix"] == B, "frozen radix")
    matrix = fixtures["batches"]
    expected_rows = predictions["rows"]
    require(len(matrix) == len(KS) and len(expected_rows) == PAIRS, "frozen size")
    ordered = []
    for k, batch in zip(KS, matrix, strict=True):
        # These are digit shapes, not the oracle's positional integer conversion.
        shapes = ([], [1], [MASK], [MASK] * k, [0] * k + [1],
                  [1] + [0] * (k - 1) + [1], [MASK] * (k + 1))
        names = ("0", "1", "B-1", "B^k-1", "B^k", "B^k+1", "B^(k+1)-1")
        require(batch["k"] == k and len(batch["positions"]) == len(POSITIONS), "k group")
        objects = []
        for p, (entry, shape) in enumerate(zip(batch["positions"], shapes, strict=True)):
            require(entry == {"position": p, "expression": names[p],
                              **representation(shape, MAX_INPUT)}, "position encoding")
            objects.append(list(entry["digits"]))
        require(len({id(x) for x in objects}) == len(POSITIONS), "position object reuse")
        for lp in POSITIONS:
            for rp in POSITIONS:
                ordinal = len(ordered) + 1
                key = [k, lp, rp]
                predicted = expected_rows[ordinal - 1]
                require(predicted["ordinal"] == ordinal and predicted["key"] == key,
                        "dropped, duplicated or reordered prediction pair")
                left, right = objects[lp], objects[rp]
                require((left is right) == (lp == rp), f"alias policy failed at {key}")
                ordered.append((ordinal, key, left, right, predicted))
    require(len(ordered) == PAIRS, "case cross-product size")
    return ordered


def update_bound(bounds, label, value, witness, minimum=False):
    old = bounds.get(label)
    if old is None or (value < old[0] if minimum else value > old[0]):
        bounds[label] = (value, witness)


def check_good(ordered):
    stats = Counter()
    per_k = {k: Counter() for k in KS}
    bounds, actual = {}, []
    for ordinal, key, left, right, expected in ordered:
        row = {"ordinal": ordinal, "key": key}
        kstats = per_k[key[0]]
        stats["diagonal_alias_pairs"] += int(left is right)
        stats["equal_distinct_pairs"] += int(left is not right and left == right)
        for operation, function in (("multiply", multiply), ("subtract", subtract)):
            trace = measure(function, left, right)
            require(trace["result"] == expected[operation],
                    f"{key} {operation}: {trace['result']!r} != {expected[operation]!r}")
            row[operation] = trace
            stats["exact_matches"] += 1
            stats[f"{operation}_matches"] += 1
            stats["unchanged_operand_occurrences"] += 2
            stats["canonical_results"] += 1
            stats["aliased_operations"] += int(trace["left_is_right"])
            stats["canonical_zero_results"] += int(trace["result"]["length"] == 0)
            category = f"{operation}_{trace['path']}"
            stats[category] += 1
            kstats[category] += 1
            kstats["matches"] += 1
            stats[f"{operation}_trimmed_limb_total"] += trace["trimmed"]
            stats[f"{operation}_normalizations_with_trim"] += int(trace["trimmed"] > 0)
            update_bound(bounds, f"{operation}_result_limb_max",
                         trace["result"]["length"], key)
            update_bound(bounds, f"{operation}_result_bit_max",
                         trace["result"]["bit_length"], key)
            if operation == "multiply":
                stats["multiply_cells"] += trace["cells"]
                kstats["multiply_cells"] += trace["cells"]
                update_bound(bounds, "multiply_cells_per_pair_max", trace["cells"], key)
                peak = trace["max_part"]
                if peak is not None:
                    update_bound(bounds, "multiply_part_max", int(peak["part"], 16),
                                 {"key": key, "cell": peak})
                for carry in trace["row_final_carries"]:
                    stats["multiply_row_final_stores"] += 1
                    stats["multiply_nonzero_row_final_stores"] += int(carry["carry"] != 0)
                    update_bound(bounds, "multiply_row_final_carry_max", carry["carry"],
                                 {"key": key, **carry})
            else:
                stats["subtract_steps"] += len(trace["steps"])
                kstats["subtract_steps"] += len(trace["steps"])
                stats["subtract_borrow_steps"] += sum(s["borrow_out"] for s in trace["steps"])
                if trace["longest_borrow"] is not None:
                    chain = trace["longest_borrow"]
                    update_bound(bounds, "subtract_longest_borrow_chain", chain["length"],
                                 {"key": key, **chain})
                for step in trace["steps"]:
                    witness = {"key": key, "step": step}
                    update_bound(bounds, "subtract_part_min", step["part"], witness, minimum=True)
                    update_bound(bounds, "subtract_part_max", step["part"], witness)
        actual.append(row)
    require(len(actual) == PAIRS and stats["exact_matches"] == OPS, "healthy run not complete")
    return actual, {
        "verdict": "PASS",
        "pairs": PAIRS,
        "counts": dict(stats),
        "per_k": {str(k): dict(per_k[k]) for k in KS},
        "observed_extrema": {
            label: {"value": hex(value) if label == "multiply_part_max" else value,
                    "first_witness": witness}
            for label, (value, witness) in bounds.items()
        },
    }


def check_mutants(ordered):
    controls = (
        ("drop_row_final_store", "multiply", multiply, {"drop_final_carry": True}),
        ("drop_borrow_through_zero", "subtract", subtract, {"mutant": "drop_borrow_through_zero"}),
        ("wrap_negative", "subtract", subtract, {"mutant": "wrap_negative"}),
    )
    rows = []
    for name, operation, function, changes in controls:
        compared = detected = 0
        first = None
        for ordinal, key, left, right, expected in ordered:
            mutant = measure(function, left, right, **changes)
            compared += 1
            if mutant["result"] != expected[operation]:
                detected += 1
                if first is None:
                    first = {"ordinal": ordinal, "key": key,
                             "predicted": expected[operation], "mutant": mutant}
        require(compared == PAIRS and first is not None, f"mutation not detected: {name}")
        rows.append({"mutation": name, "operation": operation, "compared": compared,
                     "detected": detected, "unchanged": compared - detected,
                     "first_witness": first})
    return rows


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: check.py FIXTURE_SHA256 PREDICTIONS_SHA256")
    bound_memory()
    fixtures = verify_load("FIXTURES.json", sys.argv[1])
    predictions = verify_load("PREDICTIONS.json", sys.argv[2])
    ordered = cases(fixtures, predictions)
    actual, summary = check_good(ordered)
    controls = check_mutants(ordered)
    write_new("ACTUAL.jsonl", b"".join(encode(row) for row in actual))
    write_new("SUMMARY.json", encode(summary, indent=2))
    write_new("MUTATIONS.json", encode({"controls": controls}, indent=2))
    print(json.dumps(summary, separators=(",", ":")))
    for row in controls:
        witness = row["first_witness"]
        print(f"mutation={row['mutation']} compared={row['compared']} detected={row['detected']} "
              f"first_ordinal={witness['ordinal']} first_key={witness['key']}")
    print("fixed selection exhausted; no cap reached; original corpus and native code NOT RUN")


if __name__ == "__main__":
    main()

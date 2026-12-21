"""Emit the finite fixtures and integer-oracle predictions, without the model."""

import hashlib
import json
from pathlib import Path
import resource


B = 2 ** 30
K = range(1, 5)
COUNT = 196
LIMIT = 1 << 30


def natural_record(number, maximum):
    original = number
    digits = []
    if not 0 <= number < B ** maximum:
        raise ValueError("integer oracle value outside the finite limb bound")
    while number:
        number, digit = divmod(number, B)
        digits.append(digit)
    return {"digits": digits, "length": len(digits), "bit_length": original.bit_length()}


def emit(name, obj):
    payload = (json.dumps(obj, indent=2, ensure_ascii=True) + "\n").encode("utf-8")
    with Path(name).open("xb") as handle:
        handle.write(payload)
    print(f"{name} {len(payload)} bytes sha256={hashlib.sha256(payload).hexdigest()}")


def main():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if not 0 < soft <= LIMIT or not 0 < hard <= LIMIT:
        raise SystemExit(f"memory limit must be at most {LIMIT} bytes; got {soft}, {hard}")
    print(f"RLIMIT_AS soft={soft} hard={hard} bytes")
    batches = []
    predictions = []
    for k in K:
        q = B ** k
        values = (0, 1, B - 1, q - 1, q, q + 1, B * q - 1)
        names = ("0", "1", "B-1", "B^k-1", "B^k", "B^k+1", "B^(k+1)-1")
        positions = [
            {"position": p, "expression": names[p], **natural_record(n, 5)}
            for p, n in enumerate(values)
        ]
        batches.append({"k": k, "positions": positions})
        for lp, left in enumerate(values):
            for rp, right in enumerate(values):
                predictions.append({
                    "ordinal": len(predictions) + 1,
                    "key": [k, lp, rp],
                    "multiply": natural_record(left * right, 10),
                    "subtract": natural_record(max(0, left - right), 5),
                })
    if len(predictions) != COUNT:
        raise ValueError("incorrect prediction selection count")
    emit("FIXTURES.json", {
        "radix": B,
        "order": "k ascending; left position ascending; right position ascending",
        "positions_are": "zero-based; repeated positions retained; diagonal reuses one operand object",
        "batches": batches,
    })
    emit("PREDICTIONS.json", {
        "radix": B,
        "digits": "canonical, least significant first; zero is []",
        "oracle": "Python integers: left * right, max(0, left - right), divmod by radix, bit_length",
        "rows": predictions,
    })
    print(f"positions={sum(len(b['positions']) for b in batches)} pairs={len(predictions)} "
          f"predictions={2 * len(predictions)}")


if __name__ == "__main__":
    main()

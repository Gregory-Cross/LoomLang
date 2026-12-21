"""Freeze the fixture and whole-integer oracle, without importing the limb model."""
import hashlib
import json
import resource
from pathlib import Path

D = 10**9
MAX_INPUT = 64
MAX_DIVISIONS = 8
MAX_ADDRESS_SPACE = 1 << 30
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"


def require_memory_limit():
    soft, _ = resource.getrlimit(resource.RLIMIT_AS)
    if not 0 < soft <= MAX_ADDRESS_SPACE:
        raise SystemExit("NOT RUN: set RLIMIT_AS to at most 1073741824 bytes")


def save_new(name, obj):
    data = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode("utf-8")
    with Path(name).open("xb") as handle:
        handle.write(data)
    return hashlib.sha256(data).hexdigest()


def cases():
    values = []
    for k in range(1, 5):
        pivot = D**k
        values.extend((
            (f"k{k}.below", f"D^{k}-1", pivot - 1),
            (f"k{k}.at", f"D^{k}", pivot),
            (f"k{k}.above", f"D^{k}+1", pivot + 1),
            (f"k{k}.sparse", f"7*D^{k+1}+3", 7 * D**(k + 1) + 3),
        ))
    values += [("zero", "0", 0), ("one", "1", 1)]

    rows = []
    for label, formula, n in values:
        for variant, prefix in (("canonical", ""), ("zero3", "000")):
            s = prefix + str(n)
            rows.append({"label": f"{label}.{variant}", "family_formula": formula,
                         "variant": variant, "input_text": s,
                         "input_utf8_hex": s.encode("ascii").hex()})
    for label, text in (("empty", ""), ("plus1", "+1"), ("minus0", "-0"),
                        ("space1", " 1"), ("underscore", "1_0"),
                        ("fullwidth1", "\uff11")):
        rows.append({"label": "invalid." + label, "family_formula": None,
                     "variant": "invalid", "input_text": text,
                     "input_utf8_hex": text.encode("utf-8").hex()})
    if len(rows) != 42 or len({x["label"] for x in rows}) != 42 or \
            len({x["input_utf8_hex"] for x in rows}) != 42:
        raise ValueError("wrong fixture selections")
    return rows


def predict(row):
    raw = bytes.fromhex(row["input_utf8_hex"])
    if len(raw) > MAX_INPUT:
        raise SystemExit(f"CAPPED: {row['label']}: more than {MAX_INPUT} bytes")
    accepted = bool(raw) and all(0x30 <= b <= 0x39 for b in raw)
    if not accepted:
        error = (("empty", "empty decimal natural") if not raw else
                 ("not-ascii-decimal", "expected only ASCII decimal digits"))
        return {"label": row["label"], "accepted": False,
                "error_branch": error[0], "error_message": error[1],
                "exact_value_decimal": None, "canonical_text": None,
                "canonical_utf8_hex": None, "low_first_divisions": None,
                "canonical_reparse_equal": None}

    # Positional polynomial, not the limb engine's multiply-small loop.
    n = sum((b - 0x30) * 10**i for i, b in enumerate(reversed(raw)))
    canonical = str(n)
    # Direct whole-integer D quotients; no limb arrays or limb normalizer.
    divs = []
    m = n
    while m:
        if len(divs) >= MAX_DIVISIONS:
            raise SystemExit(f"CAPPED: {row['label']}: more than {MAX_DIVISIONS} divisions")
        q, r = divmod(m, D)
        divs.append({"step": len(divs) + 1, "remainder": r,
                     "quotient_decimal": str(q)})
        m = q
    return {"label": row["label"], "accepted": True,
            "error_branch": None, "error_message": None,
            "exact_value_decimal": canonical, "canonical_text": canonical,
            "canonical_utf8_hex": canonical.encode("ascii").hex(),
            "low_first_divisions": divs, "canonical_reparse_equal": True}


def main():
    require_memory_limit()
    rows = cases()
    predictions = [predict(row) for row in rows]
    valid = sum(p["accepted"] for p in predictions)
    if valid != 36:
        raise ValueError("wrong valid case count")
    fixture_sha = save_new("FIXTURES.json", {"schema": "dot-0137-fixtures-v1",
                            "D": D, "cases": rows})
    prediction_sha = save_new("PREDICTIONS.json", {
        "schema": "dot-0137-oracle-v1", "pin": PIN, "fixtures_sha256": fixture_sha,
        "fixed_before_limb_check": True, "cases": predictions})
    print(f"FROZEN: {len(rows)} cases, {valid} accepted, {len(rows) - valid} rejected")
    print(f"fixture_sha256={fixture_sha}\nprediction_sha256={prediction_sha}")


if __name__ == "__main__":
    main()

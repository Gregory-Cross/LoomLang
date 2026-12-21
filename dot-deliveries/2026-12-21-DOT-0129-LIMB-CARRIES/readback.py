"""Author-side check of the emitted evidence bytes; imports neither author script."""

import json
from pathlib import Path
import resource


B = 1 << 30
LIMIT = 1 << 30
FILE_CAP = 1 << 20


def need(test, message):
    if not test:
        raise AssertionError(message)


def read(name):
    with Path(name).open("rb") as stream:
        data = stream.read(FILE_CAP + 1)
    need(len(data) <= FILE_CAP, f"CAPPED: {name} exceeds {FILE_CAP} bytes")
    return data


def value(record, width):
    d = record["digits"]
    need(len(d) <= width and all(type(x) is int and 0 <= x < B for x in d)
         and (not d or d[-1] != 0), "noncanonical low-first digits")
    number = sum(limb * (B ** i) for i, limb in enumerate(d))
    need(record["length"] == len(d) and record["bit_length"] == number.bit_length(),
         "record annotation mismatch")
    return number


def main():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    need(0 < soft <= LIMIT and 0 < hard <= LIMIT, "not memory capped")
    print(f"RLIMIT_AS soft={soft} hard={hard} bytes")
    fixtures = json.loads(read("FIXTURES.json"))["batches"]
    predictions = json.loads(read("PREDICTIONS.json"))["rows"]
    actual = [json.loads(line) for line in read("ACTUAL.jsonl").splitlines()]
    summary = json.loads(read("SUMMARY.json"))
    controls = json.loads(read("MUTATIONS.json"))["controls"]
    need(len(fixtures) == 4 and len(predictions) == len(actual) == 196, "frozen sizes")
    matches, canonical_zeros, snapshots, alias_operations = 0, 0, 0, 0
    for ix, (pred, result) in enumerate(zip(predictions, actual, strict=True)):
        group, local = divmod(ix, 49)
        lp, rp = divmod(local, 7)
        k = group + 1
        key = [k, lp, rp]
        need(pred["key"] == result["key"] == key and
             pred["ordinal"] == result["ordinal"] == ix + 1, "row identity")
        positions = fixtures[group]["positions"]
        need(fixtures[group]["k"] == k and len(positions) == 7, "fixture group")
        n, m = value(positions[lp], 5), value(positions[rp], 5)
        for op, expected, width in (("multiply", n * m, 10), ("subtract", max(0, n - m), 5)):
            trace = result[op]
            need(value(pred[op], width) == value(trace["result"], width) == expected,
                 f"{ix + 1}: {op} positional value")
            need(trace["result"] == pred[op], "result record differs")
            ins = [positions[lp]["digits"], positions[rp]["digits"]]
            need(trace["inputs_before"] == trace["inputs_after"] == ins, "input snapshot")
            need(trace["left_is_right"] is (lp == rp), "alias flag")
            matches += 1
            canonical_zeros += int(expected == 0)
            snapshots += 2
            alias_operations += int(lp == rp)
    counts = summary["counts"]
    need(matches == counts["exact_matches"] == 392 and
         canonical_zeros == counts["canonical_zero_results"] == 165 and
         snapshots == counts["unchanged_operand_occurrences"] == 784 and
         alias_operations == counts["aliased_operations"] == 56, "summary count")
    manual = [
        ("drop_row_final_store", 17, [1, 2, 2], [1, B - 2], [1]),
        ("drop_borrow_through_zero", 79, [2, 4, 1], [B - 1, B - 1], [B - 1, B - 1, 1]),
        ("wrap_negative", 10, [1, 1, 2], [], [2]),
    ]
    need(len(controls) == 3, "mutation control count")
    for c, (name, ordinal, key, good, bad) in zip(controls, manual, strict=True):
        w, op = c["first_witness"], c["operation"]
        frozen = predictions[ordinal - 1]
        need(c["mutation"] == name and w["ordinal"] == ordinal and w["key"] == key
             and frozen["key"] == key and w["predicted"] == frozen[op]
             and w["predicted"]["digits"] == good and w["mutant"]["result"]["digits"] == bad,
             "first mutation witness")
    print(f"author-side readback: records={matches} snapshots={snapshots} "
          f"zero_results={canonical_zeros} alias_operations={alias_operations} "
          f"mutation_witnesses={len(controls)}; no cap reached")


if __name__ == "__main__":
    main()

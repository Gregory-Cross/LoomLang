#!/usr/bin/env python3
"""Author-side file consistency check; does not import or rerun the model."""
from pathlib import Path
import json

CONTENTS = {"none": "none", "zero": 0, "one": 1, "empty": [],
            "single_none": ["none"], "extra": [1], "pair_01": [0, 1],
            "pair_10": [1, 0], "pair_00": [0, 0], "restored_01": [0, 1],
            "shared": [[0, 1], [0, 1]], "split": [[0, 1], [1, 0]]}
ORDERS = {"A": ["zero", "one", "empty", "single_none", "pair_01",
                "pair_10", "pair_00", "restored_01", "shared"],
          "B": ["one", "zero", "extra", "empty", "single_none", "pair_01",
                "pair_10", "pair_00", "restored_01", "shared", "split"]}
PHASES = {"catalog_complete": [0, 1], "swap.before_intern": [1, 0],
          "swap.after_intern": [1, 0], "repeat.before_intern": [0, 0],
          "repeat.after_intern": [0, 0], "restore.before_intern": [0, 1],
          "restore.after_intern": [0, 1], "final": [0, 1]}
NUMBERS = {"A": [0, 1, 2, 3, 4, 5], "B": [0, 2, 1, 4, 5, 6]}


def read(path):
    with Path(path).open("rb") as file:
        data = file.read((1 << 17) + 1)
    assert len(data) <= 1 << 17
    return json.loads(data)


def key(value):
    return json.dumps(value, separators=(",", ":"))


def observe(data, name, positions):
    content = CONTENTS[name]
    assert data["content"] == content
    assert data["number"] == positions[key(content)]
    width = len(content) if isinstance(content, list) else None
    assert data["width"] == width
    for i in (-1, 0, 1, 2):
        field = content[i] if width is not None and 0 <= i < width else "none"
        assert data["fields"][str(i)] == {"content": field, "number": positions[key(field)]}


snap = read("SNAPSHOTS.json")
identity = [[col == row for col in range(6)] for row in range(6)]
assert snap["matrix"] == {"A_to_B": identity, "B_to_A": identity}
assert [r["equal"] for r in snap["auxiliary_cross_comparisons"]] == [
    False, False, True, True, False, False]
queries, snapshots = 0, 0
for store, nodes in snap["catalog"].items():
    assert [r["number"] for r in nodes] == NUMBERS[store]
    assert [r["content"] for r in nodes] == [CONTENTS[r["name"]] for r in nodes]
    positions = {key("none"): 0}
    got, phases, tuple_names = [], [], []
    for event in snap["store_history"][store]:
        if event["type"] == "builtin":
            assert event["count"] == 1 and event["attempts"] == 0
            observe(event["returned"], "none", positions)
            queries += 4
        elif event["type"] == "construct":
            name = event["name"]
            content = CONTENTS[name]
            encoded = key(content)
            before = len(positions)
            first = encoded not in positions
            positions.setdefault(encoded, before)
            assert event["count_before"] == before
            assert event["candidate_number"] == before
            assert event["reuse"] is (not first)
            assert event["count_after"] == len(positions)
            observe(event["returned"], name, positions)
            queries += 4
            got.append(name)
            if isinstance(content, list):
                tuple_names.append(name)
        elif event["type"] == "reread":
            phase = event["event"].split(".", 1)[1]
            phases.append(phase)
            assert event["count"] == len(positions)
            assert event["input_array"] == [
                {"content": n, "number": positions[key(n)]} for n in PHASES[phase]]
            assert list(event["earlier_tuples"]) == tuple_names
            for name, entry in event["earlier_tuples"].items():
                observe(entry, name, positions)
                queries += 4
            snapshots += 1
        else:
            raise AssertionError(event)
    assert got == ORDERS[store] and phases == list(PHASES)
    total = snap["totals"]["stores"][store]
    assert len(got) == total["attempts"]
    assert len(positions) == total["final_count"]
    assert len(got) - len(positions) + 1 == total["hits"] == 1
    assert len(positions) - 1 == total["misses"]
assert queries == snap["totals"]["field_lookups"] == 420
assert snapshots == snap["totals"]["snapshots"] == 16
assert len(snap["matrix_number_counterexamples"]["matching_content_different_numbers"]) == 5
assert len(snap["matrix_number_counterexamples"]["different_content_matching_number"]) == 4

mutants = read("MUTANTS.json")
assert len(mutants["trials"]) == mutants["detected"] == 9
assert all(record["status"] == "DETECTED" for record in mutants["trials"])
assert len({record["first_at"] for record in mutants["trials"]}) == 9
assert all(record["expected"] != record["actual"] for record in mutants["trials"])
aggregate = 72 + len(snap["auxiliary_cross_comparisons"]) + sum(
    row["cross_comparisons"] for row in mutants["trials"])
assert aggregate == snap["totals"]["aggregate_cross_comparisons"] == 98

source = read("SOURCE_FIXTURE_IDS.json")
assert len(source["rows"]) == 112 and len({row["id"] for row in source["rows"]}) == 112
assert all(row["case_line"] == row["expected_line"] == i
           for i, row in enumerate(source["rows"], 1))
print("PASS recorded bytes: 72 matrix cells, 6 auxiliary outcomes, 16 rereads, "
      "420 field results, 9 distinguishing records, 112 joined IDs")
print("No new store comparisons or compiler/fixture execution.")

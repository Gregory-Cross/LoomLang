#!/usr/bin/env python3
"""Read-only structural check of the synthetic evidence, without importing CHECK.py."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import resource
import sys

GIB = 1 << 30
soft, hard = resource.getrlimit(resource.RLIMIT_AS)
cap = min(n for n in (GIB, soft, hard) if n != resource.RLIM_INFINITY)
resource.setrlimit(resource.RLIMIT_AS, (cap, cap))

def read_lines(path):
    return [json.loads(line) for line in Path(path).read_bytes().splitlines()]

def index(rows, field):
    result = {row[field]: row for row in rows}
    assert len(result) == len(rows), field
    return result

def signature(path):
    b = path.read_bytes()
    assert not b.startswith(b"\xef\xbb\xbf") and b"\r" not in b
    b.decode("utf-8")
    return len(b), sha256(b).hexdigest()

def main():
    pairs = json.loads(Path("PAIRS.json").read_bytes())["pairs"]
    predicted = index(read_lines("PREDICTED.jsonl"), "id")
    baselines = index(read_lines("BASELINES.jsonl"), "id")
    assert len(pairs) == 79 and len(predicted) == len(baselines) == 158
    with Path("MATRIX.csv").open(encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    matrix = index(csv_rows, "id")
    detail_rows = read_lines("DETECTIONS.jsonl")
    detail = {(x["id"], x["change"]): x for x in detail_rows}
    assert len(detail_rows) == len(detail) == 492
    assert list(predicted) == list(baselines) == list(matrix)
    changes = list(csv_rows[0])[1:]
    assert len(changes) == 12 and len(set(changes)) == 12
    groups = {}
    for pair in pairs:
        for funding in ("exact", "one-less"):
            k = pair["descriptors"][funding]["id"]
            assert k not in groups
            groups[k] = pair["group"]
            base = baselines[k]["record"]
            assert base == predicted[k]["record"]
            assert base["budget"] == pair["starting_budgets"][funding]
            assert (base["status"] == "return") == (funding == "exact")
    assert set(groups) == set(predicted)
    assert Counter(groups.values()) == {
        "zero, one and floor":30, "radix 2^30 boundaries":120, "beyond-word product":8}
    for k, row in matrix.items():
        for m in changes:
            value = row[m]
            if value == "-":
                assert (k, m) not in detail
                continue
            x = detail[k, m]
            lead = "R" if x["result"] else "S" if x["status"] else "A"
            assert value == f"{lead}:{x['first_observable']}"
            assert x["full"] and (x["result"] or x["status"]) == x["optional_return_value"]
            assert x["record_changes"][0]["field"] == x["first_observable"]
            assert x["first_changed_attempt"] == 4 and x["first_changed_event"].startswith("arithmetic.")
    summary = json.loads(Path("SUMMARY.json").read_bytes())
    vectors = {
        "result": [18,14,8,21,0,0,0,0,0,0,0,0],
        "status": [0,0,0,0,15,13,23,19,27,79,79,0],
        "full": [18,14,8,21,30,26,46,38,54,79,79,79],
    }
    for projection, expectation in vectors.items():
        counts = Counter(x["change"] for x in detail_rows if x[projection])
        assert [counts[m] for m in changes] == expectation
        assert all(summary["by_mutant"][m][projection] == counts[m] for m in changes)
        singleton = Counter()
        for k in matrix:
            touched = [m for m in changes if (k,m) in detail and detail[k,m][projection]]
            if len(touched) == 1:
                singleton[touched[0]] += 1
        assert singleton == Counter({m:len(ids) for m, ids in summary["singleton_rows"][projection].items()})
        expected_singletons = {"result": {changes[0]:18,changes[1]:14,changes[3]:13},
                               "status": {changes[9]:15,changes[10]:62},
                               "full": {changes[10]:7}}
        assert singleton == expected_singletons[projection]
    subsets = summary["subsets"]
    assert len(subsets) == 8 and len({tuple(s["retained"]) for s in subsets}) == 8
    assert sum(s["baselines_recomputed"] for s in subsets) == 632
    assert sum(s["mutants_recomputed"] for s in subsets) == 7584
    for s in subsets:
        for projection in vectors:
            assert set(s["detected"][projection]) == {
                x["change"] for x in detail_rows if groups[x["id"]] in s["retained"] and x[projection]}
    grid = index(read_lines("GRID_FIXTURES.jsonl"), "id")
    atoms = (0, 1, 2, 3, 7, 8, 1073741823, 1073741824)
    assert set(grid) == {f"grid.{op}.{x}.{y}.{f}" for op,x,y,f in
                         product(("add","sub","mul"),atoms,atoms,("exact","one-less"))}
    assert all(not any(x["detected_by_projection"].values()) for x in grid.values())
    one = grid["grid.sub.2.2.one-less"]["baseline"]
    two = grid["grid.sub.1.7.one-less"]["baseline"]
    for field in ("status", "budget", "remaining", "used", "site"):
        assert one[field] == two[field]
    assert one["invoice"]["total"] == two["invoice"]["total"] == 8
    assert list(one["invoice"].values()) == [4,2,0,2,8]
    assert list(two["invoice"].values()) == [4,1,0,3,8]
    for path in Path(".").iterdir():
        if path.is_file():
            signature(path)
    if "--sealed" in sys.argv:
        output = Path("OUTPUT_BINDINGS.json")
        seal = json.loads(output.read_bytes())
        out_files = {p.name for p in Path(".").iterdir() if p.is_file() and p != output}
        assert {row["path"] for row in seal["files"]} == out_files
        for row in seal["files"]:
            assert signature(Path(row["path"])) == (row["bytes"], row["sha256"])
        inputs = json.loads(Path("INPUT_BINDINGS.json").read_bytes())
        assert len(inputs["files"]) == 8 and all(x["path"].startswith("compiler/") for x in inputs["files"])
        print("SEAL PASS: public-only input list and every other packet file bound.")
    print("PACKET PASS: dimensions, cell/sidecar join, desk counts, singletons, subset unions, complete grid, "
          "same-total control, UTF-8/LF.")
if __name__ == "__main__":
    main()

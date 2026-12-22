"""Recheck deterministic packet bytes, exact allowances, ranks and controls."""
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess
import sys

from build_pack import Pack, G, L, T, doc, write
from meter import evaluate, load
from staged_comparison import run

HERE = Path(__file__).resolve().parent


def inputs_independent(t):
    # Every permutation splits into unordered pairs and then an unordered
    # matching. Canonicalize both layers; independently sort by edge tuples.
    edges = sorted({
        tuple(sorted(tuple(sorted(q[i:i+2])) for i in range(0, t, 2)))
        for q in permutations(range(t))
    })
    inputs = []
    for pairs in edges:
        mates = [None] * t
        for x, y in pairs:
            mates[x], mates[y] = y, x
        inputs.append(tuple(mates))
    return inputs


def connected(a, b):
    reached = {0}
    todo = [0]
    for v in todo:
        for w in (a[v], b[v]):
            if w not in reached:
                reached.add(w)
                todo.append(w)
    return int(len(reached) == len(a))


def reference(t):
    inputs = inputs_independent(t)
    words = [[connected(a, b) for b in inputs] for a in inputs]
    span = {0}
    for row in words:
        vector = sum(x << j for j, x in enumerate(row))
        span = span | {s ^ vector for s in span}
    assert len(span) in (4, 16)
    return words, len(span).bit_length() - 1


def sep_docs(out):
    def small(name, expr):
        d = doc(4, False, False, True, False, name)
        p = Pack()
        zero = p.pool_ref(0)
        e = p.definition("main", ("input",), expr)
        d["program"]["definitions"] = {"main": e}
        d["declarations"] = {}
        d["pool"] = p.pool
        d["admissions"] = {"h0": zero}
        d["selection"] = ["main", e["root"], 1]
        r = evaluate(d)
        d["grant"] = r["debit"]
        write(out / "comparison" / (name + ".json"), d)
    small("TOP-ENTRY-SEPARATOR", L(0))
    small("FORMATION-SEPARATOR", G(T(L(0)), L(0)))
    small("CATALOGUE-SEPARATOR", G(L((0,)), L(0)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=HERE / "RESULTS.json")
    p.add_argument("--write-separators", action="store_true")
    a = p.parse_args()
    if a.write_separators:
        sep_docs(HERE)
    docs = sorted((*((HERE / "programs").glob("*.json")),
                   *((HERE / "comparison").glob("*.json"))))
    with TemporaryDirectory(prefix="check-", dir=HERE) as tmp_name:
        tmp = Path(tmp_name)
        subprocess.run([sys.executable, "-B", "build_pack.py", "--out", str(tmp)],
                       check=True, cwd=HERE)
        sep_docs(tmp)
        regenerated = sorted(tmp.glob("*/*.json"))
        assert len(regenerated) == len(docs) == 13
        for path in regenerated:
            target = HERE / path.relative_to(tmp)
            assert target.read_bytes() == path.read_bytes(), target.name

    references = {t: reference(t) for t in (4, 6)}
    signatures = {name: (value, n, w, c, depth) for name, value, n, w, c, depth in (
        ("H4-FORM", 2, 1009, 4460, 346, 5),
        ("H4-LITERAL", 2, 988, 4391, 318, 5),
        ("H6-FORM", 4, 30255, 146731, 10929, 17),
        ("H6-LITERAL", 4, 30144, 146308, 10799, 17),
        ("H4-TABLE-ONLY", 2, 970, 4272, 325, 5),
        ("H6-TABLE-ONLY", 4, 30216, 146539, 10907, 17),
        ("H6-BAD-XOR", 99, 37, 198, 17, 2),
        ("TOP-ENTRY-SEPARATOR", 0, 2, 2, 0, 1),
        ("FORMATION-SEPARATOR", 0, 5, 9, 2, 1),
        ("CATALOGUE-SEPARATOR", 0, 4, 6, 0, 1),
    )}
    outputs = {}
    nr_edges = 0
    for file in docs:
        d = load(file)
        r = evaluate(d)
        name = d["start"]
        outputs[name] = r
        assert r["status"] != "CAPPED"
        assert r["greatest_open_frames"] <= 64 and r["node_reaches"] <= 100_000
        if name.endswith("-FORM"):
            assert all(type(v) is int for v in d["pool"].values())
        if name.endswith("-LITERAL"):
            assert any(type(v) is list and len(v[1]) in (3, 15) for v in d["pool"].values())
            assert sum(type(v) is list and len(v[1]) == 2 for v in d["pool"].values()) >= 3
        matrix = r["model_matrix_in_cons_order"]
        if matrix is not None:
            t = int(name[1])
            ref, rank = references[t]
            assert matrix == [list(reversed(row)) for row in reversed(ref)]
            nr_edges += sum(map(len, matrix))
            if name in signatures:
                assert r["answer"] == rank
        if name in signatures:
            value, n, w, c, depth = signatures[name]
            assert (r["answer"], r["paid_steps"], r["debit"]["W"], r["debit"]["C"],
                    r["greatest_open_frames"]) == (value, n, w, c, depth)
            assert r["status"] == "returned" and r["available"] == {"W": 0, "C": 0}
        else:
            assert name in ("H4-SHORT-W", "H4-SHORT-C", "H4-SHORT-WC")
            stop = r["first_stop"]
            assert r["status"] == "allowance-stop" and r["paid_steps"] == 1008
            assert [*stop["site"], stop["visit"]] == d["selection"]
            assert stop["op"] == "add" and stop["after"] == stop["before"]
            assert r["linked_exact_sample"]["selected_debit"] == [0, 0]
            if name.endswith("-C"):
                assert stop["axis"] == "construction" and stop["deficit"] == [0, 1]
                assert stop["sizing"] == "work-held" and stop["released"] == [28, 0]
            else:
                assert stop["axis"] == "work" and stop["deficit"] == [1, None]
                assert stop["sizing"] == "unreached"
                assert stop["construction_deficit_image"] == (
                    [1, 2] if name.endswith("-WC") else [0, 1])
    good_h6 = load(HERE / "programs/H6-LITERAL.json")
    bad_h6 = load(HERE / "programs/H6-BAD-XOR.json")
    assert good_h6["program"] == bad_h6["program"]
    pool_changes = [k for k in good_h6["pool"] if good_h6["pool"][k] != bad_h6["pool"].get(k)]
    # Interning canonical IDs can merge/move references. Compare literal
    # contents at the table's authored operand rather than a map diff by ID.
    def table(d):
        definition = d["program"]["definitions"]["main"]
        s = next(x for x in definition["sites"].values() if x[:2] == ["call", "check"])
        def value(ref):
            v = d["pool"][ref]
            return v if type(v) is int else [value(x) for x in v[1]]
        return value(definition["sites"][s[2][0]][1])
    assert table(good_h6) == [[0, 1], [1, 0]]
    assert table(bad_h6) == [[0, 1], [1, 1]]
    assert outputs["H6-BAD-XOR"]["table_check_number"] == 1
    assert outputs["H6-BAD-XOR"]["model_matrix_in_cons_order"] is None
    assert outputs["H6-BAD-XOR"]["paid_by_operation"].get("compare") == 4
    parts = [run(t) for t in (4, 6)]
    for t, r, raw, depth in zip((4, 6), parts, (745, 23811), (5, 17), strict=True):
        assert r["host_normalized_matrix"] == references[t][0]
        assert r["without_semantic_entry"] == raw and r["depth_including_host"] == depth
        assert r["with_one_semantic_entry"] == raw + 1
        nr_edges += sum(map(len, r["host_normalized_matrix"]))
    assert json.loads((HERE / "STAGED-COMPARISON.json").read_bytes()) == parts
    res = {"required_starts": 4, "fault_starts": 4, "comparisons": 5,
           "matrix_entries_rechecked": nr_edges,
           "untested": ["installed a3b profile", "compiler/native runs", "delivery interruption"],
           "source_scope": "paper author checks only",
           "xor_catalogue_ref_changes_diagnostic_only": pool_changes,
           "by_start": outputs}
    a.out.write_bytes((json.dumps(res, indent=2, sort_keys=True) + "\n").encode("ascii"))
    for name, r in sorted(outputs.items()):
        print(name, r["status"], r["answer"], r["paid_steps"], r["debit"]["W"], r["debit"]["C"],
              r["greatest_open_frames"], r["node_reaches"])
    print("verified matrix entries:", nr_edges, "; regenerated and replayed", len(docs), "documents")


if __name__ == "__main__":
    main()

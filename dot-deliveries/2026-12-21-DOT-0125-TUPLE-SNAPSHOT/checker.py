#!/usr/bin/env python3
"""Serial finite model and static TSV ID audit; no repository code is run."""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import resource
import sys

LIMIT_BYTES = 1 << 30
MAX_INPUT = 64 << 10
MAX_ATTEMPTS = 32
MAX_TUPLE_DEPTH = 4
MAX_CROSS = 128
INDICES = (-1, 0, 1, 2)
NONE = ("none",)


class Capped(Exception):
    pass


class NotRun(Exception):
    pass


class Difference(Exception):
    def __init__(self, at, expected, actual):
        self.data = {"first_at": at, "expected": expected, "actual": actual}
        super().__init__(str(self.data))


def check(at, expected, actual):
    if expected != actual:
        raise Difference(at, expected, actual)


def cap_memory():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    cap = min([LIMIT_BYTES] + [n for n in (soft, hard) if n >= 0])
    resource.setrlimit(resource.RLIMIT_AS, (cap, hard))
    return cap


def read_limited(path):
    with path.open("rb") as handle:
        data = handle.read(MAX_INPUT + 1)
    if len(data) > MAX_INPUT:
        raise Capped(f"input size above {MAX_INPUT} bytes")
    return data.decode("utf-8")


def write_json(path, obj):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


# Oracle: immutable tagged trees with ordinary value equality. No store
# handles, mutable input array, pending pairs, or number-based equality.
def tree_tuple(children):
    return ("tuple", tuple(children))


def show_tree(tree):
    tag = tree[0]
    if tag == "none":
        return "none"
    if tag == "natural":
        return tree[1]
    return [show_tree(part) for part in tree[1]]


def tree_fields(tree):
    return tree[1] if tree[0] == "tuple" else ()


def tree_field(tree, index):
    fields = tree_fields(tree)
    return fields[index] if 0 <= index < len(fields) else NONE


def register(pool, tree):
    """Derive bookkeeping separately from tree equality, by append-on-miss."""
    if tree in pool:
        return pool, pool.index(tree)
    return pool + (tree,), len(pool)


def depth(tree):
    if tree[0] != "tuple":
        return 0
    return 1 + max((depth(t) for t in tree[1]), default=0)


# Model: actual local handles with ordered child references and per-invocation
# visit memo. No fingerprint, host allocator, table implementation, or imports.
@dataclass(eq=False)
class Node:
    number: int
    tag: str
    data: object = None


BUILTIN = Node(0, "none")


def model_content(node, remaining=MAX_TUPLE_DEPTH):
    if node.tag == "none":
        return "none"
    if node.tag == "natural":
        return node.data
    if remaining == 0:
        raise Capped("model tuple depth above limit")
    return [model_content(c, remaining - 1) for c in node.data]


def structural_equal(left, right, *, variant="", trace=None):
    if variant == "local_number_only":
        return left.number == right.number
    if variant == "local_number_accept" and left.number == right.number:
        return True
    pending, visited = [], set()
    a, b = left, right
    while True:
        if a is b:
            pass
        elif a.tag != b.tag:
            return False
        elif a.tag == "natural":
            if a.data != b.data:
                return False
        elif a.tag == "tuple":
            if len(a.data) != len(b.data):
                return False
            pair = (a.number, b.number)
            key = a.number if variant == "visited_left_only" else pair
            if key not in visited:
                visited.add(key)
                if trace is not None:
                    trace.append(["schedule", list(pair), len(a.data)])
                pending.append((a.data, b.data, 0, pair))
            elif trace is not None:
                trace.append(["visited", list(pair)])
        # Advance one corresponding position, keeping a resume index.
        while pending and pending[-1][2] == len(pending[-1][0]):
            pending.pop()
        if not pending:
            return True
        xs, ys, i, parent = pending[-1]
        pending[-1] = (xs, ys, i + 1, parent)
        if trace is not None:
            trace.append(["field", list(parent), i])
        a, b = xs[i], ys[i]


class Store:
    def __init__(self, variant):
        self.variant = variant
        self.nodes = [BUILTIN]
        self.attempts = self.local_comparisons = self.hits = self.misses = 0

    def get(self, node, index):
        if node.tag == "tuple":
            lowest = -len(node.data) if self.variant == "wrap_negative_index" else 0
            if lowest <= index < len(node.data):
                return node.data[index]
        return BUILTIN

    def construct(self, kind, payload):
        if self.attempts >= MAX_ATTEMPTS:
            raise Capped("construction attempts above per-store limit")
        self.attempts += 1
        if kind == "tuple":
            if self.variant == "collapse_empty" and not payload:
                return BUILTIN
            if self.variant == "retain_array":
                saved = payload
            elif self.variant == "sort_fields":
                saved = tuple(sorted(payload, key=lambda n: (n.tag, repr(model_content(n)))))
            elif self.variant == "deduplicate_fields":
                numbers, kept = set(), []
                for child in payload:
                    if child.number not in numbers:
                        numbers.add(child.number)
                        kept.append(child)
                saved = tuple(kept)
            else:
                saved = tuple(payload)
        else:
            saved = payload
        candidate = Node(len(self.nodes), kind, saved)
        for old in self.nodes:
            self.local_comparisons += 1
            if structural_equal(old, candidate):
                self.hits += 1
                if self.variant == "count_reuse":
                    self.nodes.append(candidate)
                return old
        self.misses += 1
        self.nodes.append(candidate)
        return candidate

    def totals(self):
        return {"attempts": self.attempts, "hits": self.hits,
                "misses": self.misses, "final_count": len(self.nodes),
                "local_candidate_comparisons": self.local_comparisons}


class Budget:
    def __init__(self):
        self.cross = 0

    def consume(self):
        if self.cross >= MAX_CROSS:
            raise Capped("aggregate cross-store comparisons above limit")
        self.cross += 1


class Trial:
    def __init__(self, fixture, budget, variant=""):
        self.f, self.budget, self.variant = fixture, budget, variant
        self.s = {k: Store(variant) for k in ("A", "B")}
        self.nodes = {k: {"none": BUILTIN} for k in self.s}
        self.terms = {k: {"none": NONE} for k in self.s}
        self.pool = {k: (NONE,) for k in self.s}
        self.array = {}
        self.history = {k: [] for k in self.s}
        self.matrices, self.aux = {}, []
        self.cross = self.queries = self.max_depth = self.snapshot_count = 0

    def observe_fields(self, event, k, name, node, tree):
        result = {}
        for i in INDICES:
            expected = tree_field(tree, i)
            t = self.s[k].get(node, i)
            actual = model_content(t)
            self.queries += 1
            check(f"{event}/{name}.field[{i}]", show_tree(expected), actual)
            result[str(i)] = {"number": t.number, "content": actual}
        return result

    def details(self, event, name, node, tree, fields):
        width = len(node.data) if node.tag == "tuple" else None
        expected_width = len(tree_fields(tree)) if tree[0] == "tuple" else None
        check(f"{event}/{name}.kind", tree[0], node.tag)
        check(f"{event}/{name}.width", expected_width, width)
        check(f"{event}/{name}.content", show_tree(tree), model_content(node))
        return {"number": node.number, "kind": node.tag, "width": width,
                "content": model_content(node), "fields": fields}

    def construct(self, k, event, name, kind, raw, array=False):
        if name in self.nodes[k]:
            raise NotRun(f"duplicate synthetic name: {event}/{name}")
        if kind == "natural":
            if type(raw) is not int or raw not in (0, 1):
                raise NotRun("synthetic naturals limited to 0 and 1")
            want, payload = ("natural", raw), raw
        else:
            if len(raw) > 2:
                raise NotRun("synthetic tuple width above 2")
            want = tree_tuple(self.terms[k][item] for item in raw)
            supplied = [self.nodes[k][item] for item in raw]
            if array and k in self.array:
                payload = self.array[k]
                if any(a is not b for a, b in zip(payload, supplied, strict=True)):
                    raise NotRun(f"array and selected children disagree at {event}")
            else:
                payload = supplied
                if array:
                    self.array[k] = payload
        self.max_depth = max(self.max_depth, depth(want))
        if self.max_depth > MAX_TUPLE_DEPTH:
            raise Capped("oracle tuple depth above limit")
        old_count = len(self.pool[k])
        check(f"{event}/count_before", old_count, len(self.s[k].nodes))
        pool, number = register(self.pool[k], want)
        node = self.s[k].construct(kind, payload)
        fields = self.observe_fields(event, k, name, node, want)
        check(f"{event}/count_after", len(pool), len(self.s[k].nodes))
        check(f"{event}/returned_number", number, node.number)
        self.terms[k][name], self.nodes[k][name], self.pool[k] = want, node, pool
        details = self.details(event, name, node, want, fields)
        self.history[k].append({
            "event": event, "type": "construct", "name": name,
            "input": raw, "uses_reused_array": array,
            "candidate_number": old_count, "count_before": old_count,
            "count_after": len(pool), "reuse": len(pool) == old_count,
            "returned": details,
        })

    def snapshot(self, k, event):
        self.snapshot_count += 1
        check(f"{event}/count", len(self.pool[k]), len(self.s[k].nodes))
        tuples = {}
        for name, tree in self.terms[k].items():
            if tree[0] == "tuple":
                node = self.nodes[k][name]
                fields = self.observe_fields(event, k, name, node, tree)
                tuples[name] = self.details(event, name, node, tree, fields)
        self.history[k].append({
            "event": event, "type": "reread", "count": len(self.s[k].nodes),
            "input_array": [{"number": c.number, "content": model_content(c)}
                            for c in self.array[k]],
            "earlier_tuples": tuples,
        })

    def setup(self):
        for k in self.s:
            check(f"{k}.builtin/count", 1, len(self.s[k].nodes))
            check(f"{k}.builtin/attempts", 0, self.s[k].attempts)
            f = self.observe_fields(f"{k}.builtin", k, "none", BUILTIN, NONE)
            self.history[k].append({
                "event": f"{k}.builtin", "type": "builtin", "count": 1,
                "attempts": 0, "returned": self.details(f"{k}.builtin", "none",
                                                       BUILTIN, NONE, f),
            })
            for name, kind, raw in self.f["store_orders"][k]:
                self.construct(k, f"{k}.setup.{name}", name,
                               "tuple" if kind == "array" else kind, raw, kind == "array")
            self.snapshot(k, f"{k}.catalog_complete")

    def catalog(self):
        return {k: [{"name": name, "number": self.nodes[k][name].number,
                     "content": model_content(self.nodes[k][name])}
                    for name in self.f["catalog_order"]] for k in self.s}

    def compare(self, at, a, x, b, y, trace=None):
        if a == b:
            raise NotRun(f"non-cross-store selection at {at}")
        self.budget.consume()
        self.cross += 1
        expected = self.terms[a][x] == self.terms[b][y]
        actual = structural_equal(self.nodes[a][x], self.nodes[b][y],
                                  variant=self.variant, trace=trace)
        check(at, expected, actual)
        return actual

    def matrix(self, a, b):
        order = self.f["catalog_order"]
        result = [[self.compare(f"matrix.{a}_{b}/{x}/{y}", a, x, b, y)
                   for y in order] for x in order]
        self.matrices[f"{a}_to_{b}"] = result

    def compare_extras(self, key):
        for name, a, x, b, y in self.f[key]:
            trace = []
            actual = self.compare(f"cross.{name}", a, x, b, y, trace)
            self.aux.append({"name": name, "from": [a, x], "to": [b, y],
                             "equal": actual, "model_pending_trace": trace})

    def mutate_and_nest(self):
        for k in self.s:
            for action, raw, new_name in self.f["mutations"]:
                self.array[k][:] = [self.nodes[k][item] for item in raw]
                self.snapshot(k, f"{k}.{action}.before_intern")
                self.construct(k, f"{k}.{action}.intern", new_name, "tuple", raw, True)
                self.snapshot(k, f"{k}.{action}.after_intern")
            for name, raw in self.f["nested"][k]:
                self.construct(k, f"{k}.nested.{name}", name, "tuple", raw)
        for k in self.s:
            self.snapshot(k, f"{k}.final")

    def run(self):
        self.setup()
        if self.variant in ("", "local_number_only", "local_number_accept"):
            self.matrix("A", "B")
            self.matrix("B", "A")
        if not self.variant:
            self.compare_extras("extra_cross")
        self.mutate_and_nest()
        if self.variant in ("", "visited_left_only"):
            self.compare_extras("nested_cross")


# Frozen desk predictions, also laid out with premises in PREDICTIONS.md.
PREDICT = {
    "retain_array": ("A.swap.before_intern/pair_01.field[0]", 0, 1, 0),
    "sort_fields": ("A.swap.intern/pair_10.field[0]", 1, 0, 0),
    "deduplicate_fields": ("A.repeat.intern/pair_00.field[1]", 0, "none", 0),
    "local_number_only": ("matrix.A_B/zero/zero", True, False, 8),
    "local_number_accept": ("matrix.A_B/zero/one", False, True, 9),
    "count_reuse": ("A.restore.intern/count_after", 8, 9, 0),
    "collapse_empty": ("A.setup.empty/count_after", 4, 3, 0),
    "wrap_negative_index": ("A.setup.pair_01/pair_01.field[-1]", "none", 1, 0),
    "visited_left_only": ("cross.split_AB", False, True, 3),
}


def effects(catalog, rows):
    sequences = {"matching_content_different_numbers": [],
                 "different_content_matching_number": []}
    for i, left in enumerate(catalog["A"]):
        for j, right in enumerate(catalog["B"]):
            same_number = left["number"] == right["number"]
            if rows[i][j] != same_number:
                key = ("matching_content_different_numbers" if rows[i][j]
                       else "different_content_matching_number")
                sequences[key].append({"A": left, "B": right})
    return sequences


def run(fixture, out_dir, mem):
    f = json.loads(read_limited(fixture))
    check("fixture.version", "tuple-snapshot-fixture/1", f["format"])
    check("fixture.catalog_order", ["none", "zero", "one", "empty", "single_none",
                                   "pair_01"], f["catalog_order"])
    check("fixture.indices", list(INDICES), f["field_indices"])
    check("fixture.mutants", list(PREDICT), f["mutants"])
    budget = Budget()
    baseline = Trial(f, budget)
    baseline.run()
    for k, expected in {"A": (9, 1, 8, 9), "B": (11, 1, 10, 11)}.items():
        total = baseline.s[k].totals()
        check(f"totals.{k}", expected, tuple(total[x] for x in (
            "attempts", "hits", "misses", "final_count")))
    for k, matrix in baseline.matrices.items():
        check(f"prediction.matrix.{k}", [[i == j for j in range(6)] for i in range(6)], matrix)
    check("prediction.aux", [False, False, True, True, False, False],
          [entry["equal"] for entry in baseline.aux])
    check("prediction.depth", 2, baseline.max_depth)
    check("prediction.baseline_cross", 78, baseline.cross)

    mutants = []
    for variant in f["mutants"]:
        trial = Trial(f, budget, variant)
        try:
            trial.run()
        except Difference as diff:
            at, expected, actual, cross_n = PREDICT[variant]
            check(f"mutant.{variant}.prediction",
                  (at, expected, actual, cross_n),
                  (diff.data["first_at"], diff.data["expected"], diff.data["actual"], trial.cross))
            mutants.append({"variant": variant, "status": "DETECTED", **diff.data,
                            "cross_comparisons": trial.cross,
                            "field_lookups_reached": trial.queries,
                            "attempts": {k: trial.s[k].attempts for k in trial.s}})
        else:
            raise Difference(f"mutant.{variant}", "first difference", "SURVIVED")
    check("prediction.aggregate_cross", 98, budget.cross)
    catalog = baseline.catalog()
    result = {
        "format": "tuple-snapshots/1", "standing": "synthetic author model only",
        "limits": {"memory_bytes": mem, "construction_attempts_per_store": MAX_ATTEMPTS,
                   "tuple_depth": MAX_TUPLE_DEPTH, "aggregate_cross_comparisons": MAX_CROSS},
        "catalog_order": f["catalog_order"], "field_indices": list(INDICES),
        "catalog": catalog, "matrix": baseline.matrices,
        "matrix_number_counterexamples": effects(catalog, baseline.matrices["A_to_B"]),
        "auxiliary_cross_comparisons": baseline.aux,
        "store_history": baseline.history,
        "totals": {
            "stores": {k: baseline.s[k].totals() for k in baseline.s},
            "tuple_depth": baseline.max_depth, "snapshots": baseline.snapshot_count,
            "field_lookups": baseline.queries, "cross_comparisons": baseline.cross,
            "aggregate_cross_comparisons": budget.cross,
        },
    }
    write_json(out_dir / "SNAPSHOTS.json", result)
    write_json(out_dir / "MUTANTS.json", {"format": "tuple-model-mutants/1",
                                        "detected": len(mutants), "trials": mutants})
    print("PASS baseline 72 matrix + 6 auxiliary; 9/9 planted mutants; "
          f"{budget.cross}/{MAX_CROSS} cross-store comparisons total")
    print(json.dumps(result["totals"], sort_keys=True))
    for row in mutants:
        print(json.dumps(row, sort_keys=True))


def audit(cases_path, expected_path, out_path):
    def read(path, columns):
        lines = read_limited(path).splitlines()
        check(f"{path.name}.row_count", 112, len(lines))
        rows = []
        for n, line in enumerate(lines, 1):
            values = line.split("\t")
            check(f"{path.name}.line{n}.cols", columns, len(values))
            rows.append((n, values))
        unique = len({row[0] for _, row in rows})
        check(f"{path.name}.unique_ids", 112, unique)
        return rows

    cases = read(cases_path, 5)
    expected = read(expected_path, 2)
    expect_at = {cols[0]: n for n, cols in expected}
    row_map = []
    for line, row in cases:
        id_, op = row[:2]
        if id_ not in expect_at:
            raise NotRun(f"no static expectation for case ID {id_}")
        check(f"{id_}.position", line, expect_at[id_])
        row_map.append({"id": id_, "operation": op,
                        "case_line": line, "expected_line": expect_at[id_]})
    types = dict(sorted(Counter(row["operation"] for row in row_map).items()))
    check("operation_counts", {"encoding": 10, "equal": 40, "field": 9, "frame": 19,
                               "hash": 10, "intern": 7, "kind": 3, "natural": 4,
                               "shared-chain": 2, "snapshot": 3, "width": 5}, types)
    write_json(out_path, {"format": "tuple-source-id-audit/1", "rows": row_map,
                          "operation_counts": types, "status": "STATIC_ID_JOIN_ONLY"})
    print("PASS static TSV ID join: 112 unique in each file, 112 line-aligned; 0 executed")
    print(json.dumps(types, sort_keys=True))


def main():
    cap = cap_memory()
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    model = sub.add_parser("run")
    model.add_argument("fixture", type=Path)
    model.add_argument("out_dir", type=Path)
    tsv = sub.add_parser("audit")
    tsv.add_argument("cases", type=Path)
    tsv.add_argument("expected", type=Path)
    tsv.add_argument("out", type=Path)
    args = ap.parse_args()
    print(f"memory_cap_bytes={cap}")
    try:
        if args.action == "run":
            run(args.fixture, args.out_dir, cap)
        else:
            audit(args.cases, args.expected, args.out)
    except (Capped, MemoryError) as problem:
        print(f"CAPPED: {problem}", file=sys.stderr)
        return 2
    except (NotRun, OSError, KeyError, ValueError) as problem:
        print(f"NOT RUN: {problem}", file=sys.stderr)
        return 3
    except Difference as problem:
        print(f"DIFFERENCE: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

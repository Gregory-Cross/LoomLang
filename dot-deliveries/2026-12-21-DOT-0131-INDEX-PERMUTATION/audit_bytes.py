"""Read-only author cross-check, using literal offsets and the inverse written order."""
import json
from pathlib import Path
import sys

MAX_BYTES = 262144
ORDERS = ("MRS", "MSR", "RMS", "RSM", "SMR", "SRM")
WORDS = {"M": "main", "R": "row", "S": "row1"}
NAMES = {v: k for k, v in WORDS.items()}
# Each fixed ASCII line contributes its own half-open offsets before permutation.
DECLS = {
    "M": ("def main[x]=tuple[row[x],row1[x]]", (4, 8), (9, 10)),
    "R": ("def row[x]=row1[x]", (4, 7), (8, 9)),
    "S": ("def row1[x]=x", (4, 8), (9, 10)),
}
OFFSETS = {
    "M": [
        ([], (12, 33), (12, 17)), ([0], (18, 24), (18, 21)),
        ([0, 0], (22, 23), (22, 23)), ([1], (25, 32), (25, 29)),
        ([1, 0], (30, 31), (30, 31)),
    ],
    "R": [([], (11, 18), (11, 15)), ([0], (16, 17), (16, 17))],
    "S": [([], (12, 13), (12, 13))],
}


def load(name):
    with Path(name).open("rb") as data:
        raw = data.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        print(f"CAPPED {name}: file ceiling {MAX_BYTES}", file=sys.stderr)
        sys.exit(3)
    return json.loads(raw)


def require(test, what):
    if not test:
        raise ValueError(what)


def by_selection(name):
    rows = load(name)["selections"]
    require(len(rows) == 36, f"{name}: wrong number of rows")
    table = {(row["fixture"], row["entry_word"]): row for row in rows}
    require(len(table) == 36, f"{name}: duplicate selection")
    return table


def main():
    fixtures = load("FIXTURES.json")["fixtures"]
    edges = by_selection("EDGES.json")
    predictions = by_selection("PREDICTIONS.json")
    spans = load("SOURCE-SPANS.json")["fixtures"]
    require(len(fixtures) == len(spans) == 12, "wrong source/spans count")
    counts = {"selections": 0, "nodes": 0, "spans": 0}
    for expected_variant, batch in zip(("shared", "renamed"), (fixtures[:6], fixtures[6:]), strict=True):
        for expect_order, fixture in zip(ORDERS, batch, strict=True):
            name = fixture["fixture"]
            expect_name = expected_variant + "-" + expect_order
            lines = fixture["source"].splitlines(keepends=True)
            seen_order = [NAMES[line[4:].split("[", 1)[0]] for line in lines]
            require(seen_order == list(expect_order) and name == expect_name, f"{name}: unexpected source order")
            index = {identity: i for i, identity in enumerate(seen_order)}
            m, r, s = (index[k] for k in "MRS")
            tables = {
                "M": [[m, [], "tuple", [[0], [1]], None, None],
                      [m, [0], "call", [[0, 0]], None, r],
                      [m, [0, 0], "local", [], 0, None],
                      [m, [1], "call", [[1, 0]], None, s],
                      [m, [1, 0], "local", [], 0, None]],
                "R": [[r, [], "call", [[0]], None, s], [r, [0], "local", [], 0, None]],
                "S": [[s, [], "local", [], 0, None]],
            }
            table = [node for identity in seen_order for node in tables[identity]]
            for label, entry in WORDS.items():
                observed = edges[(name, entry)]
                predicted = predictions[(name, entry)]
                require(observed["outcome"] == "admitted", "unexpected refusal")
                for record in (observed, predicted):
                    require(record["entry_index"] == index[label], "different entry")
                    require(record["index_to_identity"] == seen_order, "different indexed owner table")
                    require(record["nodes"] == table and record["expression_visits"] == 8, "different indexed expression table")
                counts["nodes"] += len(table)
                counts["selections"] += 1

            offset, definition_spans, expression_spans = 0, [], []
            for i, (identity, line) in enumerate(zip(seen_order, lines, strict=True)):
                written, name_offs, parameter_offs = DECLS[identity]
                if expected_variant == "renamed":
                    written = written.replace("x", {"M": "u", "R": "v", "S": "w"}[identity])
                require(line == written + "\n", f"{name}: different source bytes")
                def shift(pair):
                    return [[offset + q, i + 1, q + 1] for q in pair]
                definition_spans.append([i, shift((0, len(written))), shift(name_offs), shift(parameter_offs)])
                expression_spans.extend([i, path, shift(expr), shift(word)] for path, expr, word in OFFSETS[identity])
                offset += len(line)
            want_spans = {"fixture": name, "source_bytes": offset,
                          "definition_spans": definition_spans, "expression_spans": expression_spans}
            seen_spans = [row for row in spans if row["fixture"] == name]
            require(seen_spans == [want_spans], f"{name}: span table disagreement")
            counts["spans"] += 3 * len(definition_spans) + 2 * len(expression_spans)
    require(counts == {"selections": 36, "nodes": 288, "spans": 300}, "wrong final cross-check count")
    print("BYTE CROSS-CHECK OK:", json.dumps(counts, sort_keys=True), "against both tables; spans compared separately")


if __name__ == "__main__":
    main()

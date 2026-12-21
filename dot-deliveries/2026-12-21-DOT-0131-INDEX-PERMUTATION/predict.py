"""Write the fixed-identity prediction and inputs, without reading subject data."""
import itertools
import json
from pathlib import Path
import sys

IDS = ("M", "R", "S")
WORDS = ("main", "row", "row1")
# Exact source text as requested; every rendered declaration gets one LF.
LINES = {
    "shared": (
        "def main[x]=tuple[row[x],row1[x]]",
        "def row[x]=row1[x]",
        "def row1[x]=x",
    ),
    "renamed": (
        "def main[u]=tuple[row[u],row1[u]]",
        "def row[v]=row1[v]",
        "def row1[w]=w",
    ),
}
# A hand-specified graph, keyed by identity and occurrence, not source parsing.
# Owner, ordered path, form, ordered child paths, slot, named destination.
GRAPH = (
    ("M", (), "tuple", ((0,), (1,)), None, None),
    ("M", (0,), "call", ((0, 0),), None, "R"),
    ("M", (0, 0), "local", (), 0, None),
    ("M", (1,), "call", ((1, 0),), None, "S"),
    ("M", (1, 0), "local", (), 0, None),
    ("R", (), "call", ((0,),), None, "S"),
    ("R", (0,), "local", (), 0, None),
    ("S", (), "local", (), 0, None),
)
ROW_FIELDS = [
    "body_owner_index", "path", "form", "ordered_child_paths", "local_slot",
    "call_destination_index",
]
VISIT_LIMIT = 16


def write_records(path, key, data, records):
    if path.exists():
        raise FileExistsError(f"won't overwrite {path.name}")
    # One complete, compact record per line, with conventional JSON syntax.
    with path.open("x", encoding="utf-8", newline="\n") as target:
        target.write("{\n")
        for field, value in data.items():
            target.write(f"  {json.dumps(field)}: {json.dumps(value)},\n")
        target.write(f"  {json.dumps(key)}: [\n")
        target.write(",\n".join("    " + json.dumps(row, separators=(",", ":")) for row in records))
        target.write("\n  ]\n}\n")


def main():
    expected = tuple(Path(p) for p in ("FIXTURES.json", "PREDICTIONS.json"))
    if any(p.exists() for p in expected):
        raise FileExistsError("predictions and fixtures must be sealed in a fresh directory")
    fixtures, selections = [], []
    for variant, lines in LINES.items():
        for order in itertools.permutations(IDS):
            permutation = "".join(order)
            fixture = f"{variant}-{permutation}"
            rename = {identity: order.index(identity) for identity in IDS}
            source = "".join(lines[IDS.index(identity)] + "\n" for identity in order)
            fixtures.append({
                "fixture": fixture, "variant": variant, "source": source, "entry_words": WORDS,
            })
            for identity, word in zip(IDS, WORDS):
                predicted = []
                visits = 0
                for owner, path, kind, children, slot, target in GRAPH:
                    if visits == VISIT_LIMIT:
                        print(f"CAPPED prediction {fixture}/{word} at {VISIT_LIMIT} expressions", file=sys.stderr)
                        return 3
                    visits += 1
                    predicted.append((
                        rename[owner], path, kind, children, slot,
                        None if target is None else rename[target],
                    ))
                predicted.sort(key=lambda row: (row[0], row[1]))
                selections.append({
                    "fixture": fixture, "entry_word": word,
                    "entry_index": rename[identity], "index_to_identity": order,
                    "expression_visits": visits, "nodes": predicted,
                })
    if (len(fixtures), len(selections)) != (12, 36):
        raise ValueError("not the fixed 12x3 design")
    write_records(
        expected[0], "fixtures",
        {"schema": "loom-0131.synthetic-fixtures.v1", "source_format": "ASCII/UTF-8, LF after each of three declarations; no top-level commas"},
        fixtures,
    )
    write_records(
        expected[1], "selections",
        {"schema": "loom-0131.predictions.v1", "word_to_identity": dict(zip(WORDS, IDS)),
         "node_fields": ROW_FIELDS, "fixed_identity_graph": GRAPH, "visit_limit": VISIT_LIMIT},
        selections,
    )
    print("PREDICTED 12 sources, 36 selections, 288 expression visits (8 per selection, limit 16)")


if __name__ == "__main__":
    sys.exit(main())

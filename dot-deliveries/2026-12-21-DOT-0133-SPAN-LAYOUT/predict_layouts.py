"""Build bounded synthetic ASCII fixtures and their fragment-derived predictions."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re

GAPS = (
    ("SP", b" "), ("TAB", b"\t"), ("LF", b"\n"),
    ("CR", b"\r"), ("CRLF", b"\r\n"),
)
BREAK = re.compile(rb"\r\n|\r|\n")
MAX_LAYOUTS, MAX_BYTES, MAX_SPANS = 125, 128, 64

# Widths and semantic ranges originate in this written partition, not in a lexer.
PARTITION = (
    ("def0", b"def"), ("A", None), ("f1", b"f1"), ("p0open", b"["),
    ("x", b"x"), ("p0close", b"]"), ("eq0", b"="),
    ("outer", b"tuple"), ("outeropen", b"["), ("seven0", b"7"), ("comma0", b","),
    ("B", None), ("inner", b"tuple"), ("inneropen", b"["), ("innerclose", b"]"),
    ("comma1", b","), ("seven1", b"7"), ("outerclose", b"]"),
    ("C", None), ("def1", b"def"), ("fixedspace", b" "), ("g2", b"g2"),
    ("p1open", b"["), ("p1close", b"]"), ("eq1", b"="),
    ("x9", b"_x9"), ("x9open", b"["), ("x9close", b"]"),
    ("trailtab", b"\t"), ("trailline", b"\r\n"),
)

FORMS = [
    {"name": "f1", "parameters": ["x"],
     "body": ["Apply", "tuple", [
         ["Literal", "7"], ["Apply", "tuple", []], ["Literal", "7"],
     ]]},
    {"name": "g2", "parameters": [], "body": ["Apply", "_x9", []]},
]

# (Observable role, kind, first and last inclusive fragment labels.)
SPAN_PLAN = (
    ("d0.definition", "definition", "def0", "outerclose"),
    ("d0.def_kw", "keyword_word", "def0", "def0"),
    ("d0.name", "name_word", "f1", "f1"),
    ("d0.param[0]", "parameter_word", "x", "x"),
    ("d0.body", "apply", "outer", "outerclose"),
    ("d0.body.head", "head_word", "outer", "outer"),
    ("d0.body.arg[0]", "literal", "seven0", "seven0"),
    ("d0.body.arg[1]", "apply", "inner", "innerclose"),
    ("d0.body.arg[1].head", "head_word", "inner", "inner"),
    ("d0.body.arg[2]", "literal", "seven1", "seven1"),
    ("d1.definition", "definition", "def1", "x9close"),
    ("d1.def_kw", "keyword_word", "def1", "def1"),
    ("d1.name", "name_word", "g2", "g2"),
    ("d1.body", "apply", "x9", "x9close"),
    ("d1.body.head", "head_word", "x9", "x9"),
)


def compact_json(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))


def predict(layout):
    labels = [name for name, _ in layout]
    vals = dict(zip("ABC", (data for _, data in layout), strict=True))
    view = {k: (start, end) for k, start, end in fragment_offsets(vals)}
    source = b"".join(vals[k] if data is None else data for k, data in PARTITION)
    if len(source) > MAX_BYTES or len(SPAN_PLAN) > MAX_SPANS:
        raise SystemExit("CAPPED: a source or span plan exceeded the bound")

    def at(offset):
        # A span endpoint can be before CRLF or after it, never between CR and LF.
        if offset and source[offset - 1:offset + 1] == b"\r\n":
            raise AssertionError("endpoint inside CRLF")
        count, last_end = 0, 0
        for match in BREAK.finditer(source[:offset]):
            count += 1
            last_end = match.end()
        return [offset, count + 1, offset - last_end + 1]

    records = []
    for role, kind, first, last in SPAN_PLAN:
        lo, hi = view[first][0], view[last][1]
        records.append({"role": role, "kind": kind, "start": at(lo), "end": at(hi),
                        "slice": source[lo:hi].decode("ascii")})
    key = ",".join(f"{axis}={choice}" for axis, choice in zip("ABC", labels, strict=True))
    fixture = {"id": key, "gaps": labels, "source_ascii": source.decode("ascii"),
               "source_hex": source.hex()}
    row = {**fixture, "source_bytes": len(source), "forms": FORMS,
           "spans": records, "eof": at(len(source))}
    return fixture, row


def fragment_offsets(vals):
    offset = 0
    for label, chunk in PARTITION:
        width = len(vals[label] if chunk is None else chunk)
        yield label, offset, offset + width
        offset += width


def main():
    fixtures, rows = [], []
    for layout in product(GAPS, repeat=3):
        if len(fixtures) == MAX_LAYOUTS:
            raise SystemExit("CAPPED: layout bound exceeded")
        fixture, row = predict(layout)
        fixtures.append(compact_json(fixture))
        # Keep each row compact while keeping one span per physical line.
        records = row.pop("spans")
        prefix = compact_json(row)[:-1]
        rows.append("    " + prefix + ',\n      "spans":[\n' +
                    ",\n".join("        " + compact_json(record) for record in records) +
                    "\n      ]\n    }")
    assert len(fixtures) == 125
    Path("FIXTURES.jsonl").write_bytes(("\n".join(fixtures) + "\n").encode("utf-8"))
    meta = {
        "schema": "loom-reader-layout-positions-v1",
        "position_fields": ["source_offset", "line", "column"],
        "index_base": [0, 1, 1],
        "span_end": "exclusive",
        "span_order": "definition preorder; lexical def included",
        "layout_order": [name for name, _ in GAPS],
        "limits": {"layouts": MAX_LAYOUTS, "source_bytes_per_layout": MAX_BYTES,
                   "span_records_per_layout_excluding_eof": MAX_SPANS},
    }
    header = json.dumps(meta, ensure_ascii=True, indent=2)[:-2]
    Path("POSITIONS.json").write_bytes(
        (header + ',\n  "rows": [\n' + ",\n".join(rows) + "\n  ]\n}\n").encode("utf-8")
    )
    print("PREDICTED", len(fixtures), "layouts,", len(SPAN_PLAN), "span records per row, 1 EOF each")
    print("source lengths:", dict(sorted(Counter(
        len(bytes.fromhex(json.loads(line)["source_hex"])) for line in fixtures
    ).items())))
    print("bounds not exhausted: exactly the stipulated product was enumerated")


if __name__ == "__main__":
    main()

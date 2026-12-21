"""Compare frozen layout predictions to a bounded ASCII byte walker and parser.

Run from this delivery directory. Never imports or runs repository code.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path

LIMIT_LAYOUTS = 125
LIMIT_SOURCE_BYTES = 128
LIMIT_SPANS = 64
LIMIT_TOKENS = 129  # 128 possible one-byte tokens plus EOF.
LIMIT_DEPTH = 8
LABELS = ("SP", "TAB", "LF", "CR", "CRLF")
GAP = (b" ", b"\x09", b"\x0a", b"\x0d", b"\x0d\x0a")
WORD_STREAM = [b"def", b"f1", b"x", b"tuple", b"tuple", b"def", b"g2", b"_x9"]
CONTROLS = (
    "crlf_one_reported_byte", "crlf_two_breaks", "eight_column_tab_stops",
    "share_first_literal_location", "last_definition_ends_at_eof",
)


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def cap(condition, detail):
    if not condition:
        raise SystemExit("CAPPED: " + detail)


def bounded_read(path, limit):
    with Path(path).open("rb") as stream:
        data = stream.read(limit + 1)
    cap(len(data) <= limit, str(path) + " exceeds file byte bound")
    return data


def json_stream(path, max_bytes, max_records):
    lines = bounded_read(path, max_bytes).splitlines()
    cap(len(lines) <= max_records, str(path) + " exceeds record bound")
    return [json.loads(line) for line in lines]


def coordinates(data, mutation=None):
    """Walk original bytes; track original and reported offsets separately."""
    place = {0: [0, 1, 1]}
    i, reported, line, col = 0, 0, 1, 1
    while i < len(data):
        c = data[i]
        if c == 13 and i + 1 < len(data) and data[i + 1] == 10:
            i += 2
            reported += 1 if mutation == "crlf_one_reported_byte" else 2
            line += 2 if mutation == "crlf_two_breaks" else 1
            col = 1
        else:
            i += 1
            reported += 1
            if c in (10, 13):
                line += 1
                col = 1
            elif c == 9 and mutation == "eight_column_tab_stops":
                col = ((col - 1) // 8 + 1) * 8 + 1
            else:
                col += 1
        place[i] = [reported, line, col]
    return place


@dataclass(frozen=True)
class Lexeme:
    kind: str
    raw: bytes
    low: int
    high: int


def word_start(b):
    return b == 95 or 65 <= b <= 90 or 97 <= b <= 122


def digit(b):
    return 48 <= b <= 57


def scan(data):
    tokens = []
    i = 0
    while i < len(data):
        b = data[i]
        if b in (9, 10, 13, 32):
            i += 1
            continue
        low = i
        i += 1
        if word_start(b):
            while i < len(data) and (word_start(data[i]) or digit(data[i])):
                i += 1
            kind = "Word"
        elif digit(b):
            while i < len(data) and digit(data[i]):
                i += 1
            require(i == low + 1 or b != 48, "canonical literal required in this model")
            kind = "Digits"
        else:
            require(b in b"[],=", ("unexpected byte in success-only model", low, b))
            kind = chr(b)
        tokens.append(Lexeme(kind, data[low:i], low, i))
        cap(len(tokens) < LIMIT_TOKENS, "lexeme bound")
    tokens.append(Lexeme("EOF", b"", len(data), len(data)))
    return tokens


@dataclass(frozen=True)
class Expr:
    form: str
    token: Lexeme
    args: tuple
    end: int


@dataclass(frozen=True)
class Definition:
    keyword: Lexeme
    name: Lexeme
    params: tuple
    body: Expr


def parse(tokens):
    i = 0

    def peek():
        return tokens[i].kind

    def take(kind):
        nonlocal i
        token = tokens[i]
        require(token.kind == kind, ("unexpected token in success-only desk parse", kind, token))
        i += 1
        return token

    def expression(depth):
        cap(depth <= LIMIT_DEPTH, "expression nesting bound")
        if peek() == "Digits":
            token = take("Digits")
            return Expr("Literal", token, (), token.high)
        token = take("Word")
        if peek() != "[":
            return Expr("Reference", token, (), token.high)
        take("[")
        argv = []
        if peek() != "]":
            argv.append(expression(depth + 1))
            while peek() == ",":
                take(",")
                argv.append(expression(depth + 1))
        end = take("]").high
        return Expr("Apply", token, tuple(argv), end)

    definitions = []
    while peek() != "EOF":
        keyword = take("Word")
        require(keyword.raw == b"def", ("unexpected definition introducer", keyword))
        name = take("Word")
        take("[")
        params = []
        if peek() != "]":
            params.append(take("Word"))
            while peek() == ",":
                take(",")
                params.append(take("Word"))
        take("]")
        take("=")
        body = expression(0)
        definitions.append(Definition(keyword, name, tuple(params), body))
    eof = take("EOF").low
    require(i == len(tokens), "unaccounted token")
    return definitions, eof


def explain_shape(expr):
    word = expr.token.raw.decode("ascii")
    if expr.form != "Apply":
        return [expr.form, word]
    return ["Apply", word, [explain_shape(a) for a in expr.args]]


def describe(definitions):
    """Reader observations as (role, kind, low byte, high byte)."""
    locations = []
    forms = []
    for di, definition in enumerate(definitions):
        origin = f"d{di}"
        keyword, name, params, body = (
            definition.keyword, definition.name, definition.params, definition.body
        )
        forms.append({
            "name": name.raw.decode("ascii"),
            "parameters": [p.raw.decode("ascii") for p in params],
            "body": explain_shape(body),
        })
        locations.append((origin + ".definition", "definition", keyword.low, body.end))
        locations.append((origin + ".def_kw", "keyword_word", keyword.low, keyword.high))
        locations.append((origin + ".name", "name_word", name.low, name.high))
        for pi, param in enumerate(params):
            locations.append((f"{origin}.param[{pi}]", "parameter_word", param.low, param.high))
        stack = [(origin + ".body", body)]
        while stack:
            path, expr = stack.pop()
            t = expr.token
            locations.append((path, expr.form.lower(), t.low, expr.end))
            if expr.form in ("Apply", "Reference"):
                suffix = ".head" if expr.form == "Apply" else ".word"
                kind = "head_word" if expr.form == "Apply" else "reference_word"
                locations.append((path + suffix, kind, t.low, t.high))
            for ai in range(len(expr.args) - 1, -1, -1):
                stack.append((f"{path}.arg[{ai}]", expr.args[ai]))
            cap(len(locations) <= LIMIT_SPANS, "span record bound")
    return forms, locations


def payload(data, descriptions, eof, mutation=None):
    points = coordinates(data, mutation)
    spans = []
    first_literal = None
    for role, kind, low, high in descriptions:
        if mutation == "share_first_literal_location" and kind == "literal":
            if first_literal is None:
                first_literal = (low, high)
            else:
                low, high = first_literal
        if mutation == "last_definition_ends_at_eof" and role == "d1.definition":
            high = eof
        spans.append({"role": role, "kind": kind, "start": points[low], "end": points[high],
                      "slice": data[low:high].decode("ascii")})
    return spans, points[eof]


def effects(expected, found, good_eof, bad_eof):
    """All first-boundary ties plus useful details; order on good byte offsets."""
    diffs = []
    for good, bad in zip(expected, found, strict=True):
        require(good["role"] == bad["role"] and good["kind"] == bad["kind"], "mutation changed roles")
        for which in ("start", "end"):
            if good[which] != bad[which]:
                diffs.append({"boundary": good["role"] + "." + which,
                              "correct": good[which], "mutated": bad[which]})
    if good_eof != bad_eof:
        diffs.append({"boundary": "eof", "correct": good_eof, "mutated": bad_eof})
    return sorted(diffs, key=lambda item: item["correct"][0])


def first_ties(diffs):
    return [item for item in diffs if item["correct"][0] == diffs[0]["correct"][0]]


def reconstruct_fixture(choice):
    a, b, c = map(GAP.__getitem__, choice)
    return (
        b"def" + a + b"f1[x]=tuple[7," + b + b"tuple[],7]" + c + b"def g2[]=_x9[]\x09\x0d\x0a"
    )


def check_fixture_overlap(path, fixture_bytes):
    """Inspect original table data only (no test execution or indirect references)."""
    table = json_stream(path, 128 * 1024, 128)
    direct, matches = 0, []
    relevant = []
    ids = {
        "whitespace", "ident.case", "tuple.empty", "tuple.order", "calls.forward-self",
        "calls.spaced", "decl.accounting", "decl.unchecked", "decl.no-terminator",
        "literal.intern", "spans.lf", "spans.crlf", "spans.cr", "spans.empty",
    }
    for number, row in enumerate(table, 1):
        if row["id"] in ids:
            relevant.append({"id": row["id"], "line": number})
        if "text" in row:
            original = row["text"].encode("utf-8")
        elif "hex" in row:
            original = bytes.fromhex(row["hex"])
        else:
            continue
        direct += 1
        if original in fixture_bytes:
            matches.append({"id": row["id"], "line": number})
    require(len(relevant) == len(ids), "expected fixture comparison rows absent")
    require(not matches, ("synthetic source matches existing direct fixture", matches))
    return {"table_rows_inspected": len(table), "direct_byte_entries": direct,
            "byte_identical_overlap": matches, "selected_related_rows": relevant,
            "executed": 0}


def shape_control():
    observed = []
    for data, wanted in ((b"def f[]=_x9", ["Reference", "_x9"]),
                         (b"def f[]=_x9[]", ["Apply", "_x9", []])):
        definitions, eof = parse(scan(data))
        forms, descriptions = describe(definitions)
        require(len(forms) == 1 and not forms[0]["parameters"], "shape control parameters")
        require(forms[0]["body"] == wanted, ("shape-control problem", forms))
        spans, ending = payload(data, descriptions, eof)
        observed.append({"source_ascii": data.decode("ascii"), "form": wanted,
                         "body_span": next(s for s in spans if s["role"] == "d0.body"),
                         "eof": ending})
    return observed


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reader-fixtures", help="optional pinned public fixture-table path for static overlap")
    cli.add_argument("--results", help="write structured checked counts and controls to this file")
    args = cli.parse_args()

    fixtures = json_stream("FIXTURES.jsonl", 64 * 1024, LIMIT_LAYOUTS)
    predictions = json.loads(bounded_read("POSITIONS.json", 512 * 1024))
    require(predictions["schema"] == "loom-reader-layout-positions-v1", "wrong prediction schema")
    require(predictions["position_fields"] == ["source_offset", "line", "column"], "position fields")
    require(predictions["index_base"] == [0, 1, 1], "wrong coordinate origins")
    require(predictions["span_end"] == "exclusive", "wrong end convention")
    require(predictions["layout_order"] == list(LABELS), "wrong layout order")
    require(predictions["limits"] == {"layouts": LIMIT_LAYOUTS,
                                     "source_bytes_per_layout": LIMIT_SOURCE_BYTES,
                                     "span_records_per_layout_excluding_eof": LIMIT_SPANS},
            "unexpected prediction bounds")
    rows = predictions["rows"]
    cap(len(rows) <= LIMIT_LAYOUTS, "prediction row bound")
    require(len(rows) == len(fixtures) == 125, "missing layouts")

    lengths, eof_lines, span_kinds, lexeme_kinds = Counter(), Counter(), Counter(), Counter()
    sizes = Counter()
    mutation_results = {name: {"differing_layouts": 0, "first": None, "first_non_eof": None}
                        for name in CONTROLS}
    original_sources = set()
    first_form = None
    for choice, fixture, row in zip(product(range(5), repeat=3), fixtures, rows, strict=True):
        labels = [LABELS[i] for i in choice]
        key = ",".join(axis + "=" + gap for axis, gap in zip("ABC", labels, strict=True))
        data = reconstruct_fixture(choice)
        cap(len(data) <= LIMIT_SOURCE_BYTES, "source byte bound")
        cap(len(row["spans"]) <= LIMIT_SPANS, "prediction span bound")
        require(data not in original_sources, ("repeated layout bytes", key))
        original_sources.add(data)
        base = {"id": key, "gaps": labels, "source_ascii": data.decode("ascii"), "source_hex": data.hex()}
        require(fixture == base, ("synthetic fixture differs from requested source", key))

        tokens = scan(data)
        require([t.raw for t in tokens if t.kind == "Word"] == WORD_STREAM,
                ("nonmaximal or unordered words", key))
        require(len(tokens) == 25, ("wrong token count incl. EOF", key))
        definitions, eof = parse(tokens)
        forms, descriptions = describe(definitions)
        if first_form is None:
            first_form = forms
        require(forms == first_form, ("layout changed ordered forms", key))
        spans, ending = payload(data, descriptions, eof)
        actual = {**base, "source_bytes": len(data), "forms": forms, "spans": spans, "eof": ending}
        require(row == actual, ("full prediction/walk mismatch", key, row, actual))
        by_role = {span["role"]: span for span in spans}
        require(len(by_role) == len(spans) == 15, ("span role or count mismatch", key))
        literals = [s for s in spans if s["kind"] == "literal"]
        require(len(literals) == 2 and all(s["slice"] == "7" for s in literals) and
                literals[0]["end"][0] <= literals[1]["start"][0], ("repeated literal locations", key))
        require(ending[0] == len(data) and ending[2] == 1 and
                data[by_role["d1.definition"]["end"][0]:ending[0]] == b"\x09\x0d\x0a" and
                by_role["d1.body"]["end"] == by_role["d1.definition"]["end"], ("EOF/tail split", key))
        sizes[len(spans)] += 1
        lengths[len(data)] += 1
        eof_lines[ending[1]] += 1
        span_kinds.update(s["kind"] for s in spans)
        lexeme_kinds.update(t.kind for t in tokens)

        for name, result in mutation_results.items():
            mutated_spans, mutated_eof = payload(data, descriptions, eof, name)
            diffs = effects(spans, mutated_spans, ending, mutated_eof)
            if not diffs:
                require(spans == mutated_spans, ("slice differs without position difference", key, name))
                continue
            result["differing_layouts"] += 1
            if result["first"] is None:
                result["first"] = {"id": key, "endpoints": first_ties(diffs)}
            non_eof = [d for d in diffs if d["boundary"] != "eof"]
            if non_eof and result["first_non_eof"] is None:
                result["first_non_eof"] = {"id": key, "endpoints": first_ties(non_eof)}
            if name == "share_first_literal_location":
                require([r["slice"] for r in mutated_spans if r["kind"] == "literal"] == ["7", "7"],
                        ("coalescing should leave both literal spellings intact", key))

    expected_counts = [125, 125, 61, 125, 125]
    expected_first = [
        ("A=SP,B=SP,C=SP", "eof", [47, 2, 1], [46, 2, 1]),
        ("A=SP,B=SP,C=SP", "eof", [47, 2, 1], [47, 3, 1]),
        ("A=SP,B=SP,C=TAB", "d1.definition.start", [30, 1, 31], [30, 1, 33]),
        ("A=SP,B=SP,C=SP", "d0.body.arg[2].start", [27, 1, 28], [16, 1, 17]),
        ("A=SP,B=SP,C=SP", "d1.definition.end", [44, 1, 45], [47, 2, 1]),
    ]
    for (name, result), count, (key, boundary, correct, faulty) in zip(
        mutation_results.items(), expected_counts, expected_first, strict=True
    ):
        require(result["differing_layouts"] == count, ("control count", name, result))
        require(result["first"]["id"] == key and result["first"]["endpoints"][0] == {
            "boundary": boundary, "correct": correct, "mutated": faulty
        }, ("control first difference", name, result))

    for name, alternate in (("crlf_one_reported_byte", [30, 2, 1]),
                            ("crlf_two_breaks", [31, 3, 1])):
        first_body = mutation_results[name]["first_non_eof"]
        require(first_body["id"] == "A=SP,B=SP,C=CRLF" and first_body["endpoints"] == [
            {"boundary": "d1.definition.start", "correct": [31, 2, 1], "mutated": alternate},
            {"boundary": "d1.def_kw.start", "correct": [31, 2, 1], "mutated": alternate},
        ], ("control non-EOF first difference", name, first_body))
    require(lengths == {47: 64, 48: 48, 49: 12, 50: 1}, "length histogram")
    require(eof_lines == {2: 8, 3: 36, 4: 54, 5: 27}, "EOF line histogram")
    require(span_kinds == {"definition": 250, "keyword_word": 250, "name_word": 250,
                           "parameter_word": 125, "apply": 375, "head_word": 375,
                           "literal": 250}, "semantic/lexical span histogram")
    require(lexeme_kinds == {"Word": 1000, "Digits": 250, "[": 625, "]": 625,
                             "=": 250, ",": 250, "EOF": 125}, "lexeme histogram")
    count_spans = sum(span_kinds.values())
    checked = {
        "status": "PASS_BOUNDED_AUTHOR_DESK_MODELS",
        "layouts": len(rows),
        "source_bytes_total": sum(length * n for length, n in lengths.items()),
        "source_length_distribution": dict(sorted(lengths.items())),
        "eof_line_distribution": dict(sorted(eof_lines.items())),
        "eof_count": len(rows),
        "spans_total": count_spans,
        "spans_per_layout": dict(sizes),
        "span_kinds": dict(span_kinds),
        "position_triplets_compared": 2 * count_spans + len(rows),
        "lexeme_kinds": dict(lexeme_kinds),
        "trailing_tab_crlf_and_distinct_literals": len(rows),
        "model_mutation_layout_comparisons": len(rows) * len(CONTROLS),
        "model_mutation_differences": sum(expected_counts),
        "model_only_mutations": mutation_results,
        "small_shape_only_controls_outside_product": shape_control(),
        "pinned_fixture_table": (check_fixture_overlap(args.reader_fixtures, original_sources)
                                 if args.reader_fixtures else "NOT RUN (optional static inspection only)"),
        "compiled_reader": "NOT RUN",
    }
    print("PASS", checked["status"], "layouts", checked["layouts"], "spans", count_spans,
          "EOFs", len(rows), "triplets", checked["position_triplets_compared"])
    print("source lengths", checked["source_length_distribution"], "EOF line histogram",
          checked["eof_line_distribution"])
    print("checked span types:", checked["span_kinds"])
    print("lexeme counts:", checked["lexeme_kinds"])
    for name, result in mutation_results.items():
        print(name, repr(result))
    print("two separate tiny shape-only cases:", checked["small_shape_only_controls_outside_product"])
    print("fixture overlap (inspection, no executions):", checked["pinned_fixture_table"])
    print("compiled reader, original suites and external independent review: NOT RUN")
    if args.results:
        Path(args.results).write_bytes(
            (json.dumps(checked, ensure_ascii=True, indent=2) + "\n").encode("utf-8")
        )


if __name__ == "__main__":
    main()

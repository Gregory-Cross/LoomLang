"""Standalone bounded syntax/name-resolution model; no Loom imports or execution."""
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import permutations
import json
from pathlib import Path
import re
import sys

VISIT_LIMIT = 16
SOURCE_BYTES_LIMIT = 256
MODEL_FILE_BYTES_LIMIT = 256 * 1024
TOKEN_LIMIT = 128
DEPTH_LIMIT = 8
ENTRY_WORDS = ("main", "row", "row1")
VARIANTS = ("shared", "renamed")
LABEL = {"main": "M", "row": "R", "row1": "S"}
RESERVED = frozenset({"def", "add", "sub", "mul", "tuple"})
MODES = (
    "sorted-globals", "stale-indices", "row-reserved",
    "shared-binders-rejected", "reversed-tuple-children",
)
OUT_NAMES = ("EDGES.json", "SOURCE-SPANS.json", "WITNESSES.json")
ROW_FIELDS = [
    "body_owner_index", "path", "form", "ordered_child_paths", "local_slot",
    "call_destination_index",
]
TOKEN = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|[\[\]=,]| +")
WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


class Capped(Exception):
    pass


class Rejection(Exception):
    def __init__(self, refusal):
        self.refusal = refusal


def require(condition, message):
    if not condition:
        raise ValueError(message)


def position(starts, offset):
    line = bisect_right(starts, offset)
    return [offset, line, 1 + offset - starts[line - 1]]


def span(starts, start, end):
    return [position(starts, start), position(starts, end)]


class Meter:
    def __init__(self, label):
        self.label, self.visits = label, 0

    def tick(self):
        if self.visits == VISIT_LIMIT:
            raise Capped(f"{self.label}: expression visit limit {VISIT_LIMIT}")
        self.visits += 1


@dataclass(frozen=True)
class Token:
    spelling: str
    begin: int
    end: int


@dataclass(frozen=True)
class Expression:
    head: Token
    children: tuple | None
    end: int


@dataclass(frozen=True)
class Definition:
    begin: int
    name: Token
    parameters: tuple
    body: Expression


@dataclass(frozen=True)
class ParsedSource:
    definitions: tuple
    line_starts: tuple
    reader_visits: int
    source_bytes: int


class LineReader:
    def __init__(self, tokens, meter):
        self.tokens = tokens
        self.meter = meter
        self.cursor = 0

    def at(self, word):
        return self.cursor < len(self.tokens) and self.tokens[self.cursor].spelling == word

    def take(self, expected=None):
        require(self.cursor < len(self.tokens), f"expected {expected or 'word'} before LF")
        word = self.tokens[self.cursor]
        self.cursor += 1
        require(
            WORD.fullmatch(word.spelling) if expected is None else word.spelling == expected,
            f"expected {expected or 'word'} at byte {word.begin}, got {word.spelling}",
        )
        return word

    def expression(self, depth):
        if depth > DEPTH_LIMIT:
            raise Capped(f"desk reader: depth limit {DEPTH_LIMIT}")
        self.meter.tick()
        head = self.take()
        if not self.at("["):
            return Expression(head, None, head.end)
        self.take("[")
        children = []
        if not self.at("]"):
            children.append(self.expression(depth + 1))
            while self.at(","):
                self.take(",")
                children.append(self.expression(depth + 1))
        return Expression(head, tuple(children), self.take("]").end)

    def definition(self):
        begin = self.take("def").begin
        name = self.take()
        self.take("[")
        parameters = []
        if not self.at("]"):
            parameters.append(self.take())
            while self.at(","):
                self.take(",")
                parameters.append(self.take())
        self.take("]")
        self.take("=")
        body = self.expression(0)
        require(self.cursor == len(self.tokens), "trailing tokens before declaration LF")
        return Definition(begin, name, tuple(parameters), body)


def read_desk_source(source, label):
    raw = source.encode("ascii")
    if len(raw) > SOURCE_BYTES_LIMIT:
        raise Capped(f"{label}: source byte limit {SOURCE_BYTES_LIMIT}")
    lines = source.split("\n")
    require(len(lines) == 4 and lines[-1] == "", f"{label}: need three lines each terminated by one LF")
    starts, definitions, token_count = [0], [], 0
    meter = Meter(f"{label} desk reader")
    for line in lines[:-1]:
        begin = starts[-1]
        tokens, cursor = [], 0
        while cursor < len(line):
            match = TOKEN.match(line, cursor)
            require(match is not None, f"{label}: token at byte {begin + cursor}")
            spelling = match.group(0)
            if not spelling.startswith(" "):
                token_count += 1
                if token_count > TOKEN_LIMIT:
                    raise Capped(f"{label}: token limit {TOKEN_LIMIT}")
                tokens.append(Token(spelling, begin + cursor, begin + match.end()))
            cursor = match.end()
        definitions.append(LineReader(tokens, meter).definition())
        starts.append(begin + len(line) + 1)
    return ParsedSource(tuple(definitions), tuple(starts), meter.visits, len(raw))


def resolve(program, fixture, entry, mode=None):
    meter = Meter(f"{fixture}/{entry}/{mode or 'ordinary'} resolver")
    definitions = program.definitions
    starts = program.line_starts
    reserved = RESERVED | {"row"} if mode == "row-reserved" else RESERVED
    if mode == "sorted-globals":
        definitions = tuple(sorted(definitions, key=lambda decl: decl.name.spelling))

    def reject(code, index, path, token, facts):
        raise Rejection({
            "code": code, "definition_index": index,
            "path": None if path is None else list(path),
            "word_span": None if token is None else span(starts, token.begin, token.end),
            "facts": facts,
        })

    try:
        globals_ = {}
        for i, definition in enumerate(definitions):
            name = definition.name.spelling
            if name in reserved:
                reject("check.reserved_global", i, None, definition.name, {"name": name, "declaration_index": i})
            if name in globals_:
                reject("check.duplicate_global", i, None, definition.name, {"name": name, "first_index": globals_[name], "second_index": i})
            globals_[name] = i
        if mode == "stale-indices":
            globals_ = {word: i for i, word in enumerate(ENTRY_WORDS)}

        for i, definition in enumerate(definitions):
            n = len(definition.parameters)
            if n != 1:
                reject("check.unsupported_definition_arity", i, None, definition.name, {"name": definition.name.spelling, "actual": n})
        previous_binder = {}
        for i, definition in enumerate(definitions):
            binder = definition.parameters[0]
            name = binder.spelling
            if name in reserved:
                reject("check.reserved_binder", i, None, binder, {"name": name, "definition_index": i})
            if name in globals_:
                reject("check.binder_global_collision", i, None, binder, {"name": name, "definition_index": i, "global_index": globals_[name]})
            if mode == "shared-binders-rejected" and name in previous_binder:
                # Deliberately planted and not a Loom diagnostic.
                reject("synthetic.duplicate_binder_across_bodies", i, None, binder, {"name": name, "previous_definition_index": previous_binder[name]})
            previous_binder[name] = i

        nodes, expression_spans, definition_spans = [], [], []

        def visit(i, parameter, path, expr):
            meter.tick()
            word = expr.head
            name = word.spelling
            is_local = name == parameter
            children = expr.children
            slot, destination = None, None
            if children is None:
                if not is_local:
                    code = "resolve.wrong_role" if name in globals_ or name in reserved else "resolve.unbound_variable"
                    reject(code, i, path, word, {"name": name})
                kind, slot, children = "local", 0, ()
            elif is_local or name == "def":
                reject("resolve.wrong_role", i, path, word, {"name": name})
            elif name == "tuple":
                kind = "tuple"
                if mode == "reversed-tuple-children":
                    children = tuple(reversed(children))
            elif name in globals_:
                kind, destination = "call", globals_[name]
                if len(children) != 1:
                    reject("resolve.named_arity", i, path, word, {"name": name, "expected": 1, "actual": len(children)})
            else:
                # No other constructors or primitives on this declared domain.
                if name in reserved:
                    raise ValueError(f"{fixture}: outside the desk model's expression domain at byte {word.begin}")
                reject("resolve.unknown_call", i, path, word, {"name": name})

            edges = [path + [j] for j in range(len(children))]
            nodes.append([i, path, kind, edges, slot, destination])
            expression_spans.append([i, path, span(starts, word.begin, expr.end), span(starts, word.begin, word.end)])
            for child_path, child in zip(edges, children):
                visit(i, parameter, child_path, child)

        for i, definition in enumerate(definitions):
            name, binder = definition.name, definition.parameters[0]
            definition_spans.append([
                i, span(starts, definition.begin, definition.body.end),
                span(starts, name.begin, name.end), span(starts, binder.begin, binder.end),
            ])
            visit(i, binder.spelling, [], definition.body)

        if entry in reserved:
            reject("invoke.entry_wrong_role", None, None, None, {"name": entry})
        if entry not in globals_:
            reject("invoke.entry_missing", None, None, None, {"name": entry})
        result = {
            "fixture": fixture, "entry_word": entry, "outcome": "admitted",
            "entry_index": globals_[entry],
            "index_to_identity": [LABEL[d.name.spelling] for d in definitions],
            "expression_visits": meter.visits, "nodes": nodes,
        }
        provenance = {
            "fixture": fixture, "source_bytes": program.source_bytes,
            "definition_spans": definition_spans, "expression_spans": expression_spans,
        }
        return result, provenance
    except Rejection as error:
        return {
            "fixture": fixture, "entry_word": entry, "outcome": "refused",
            "expression_visits": meter.visits, "refusal": error.refusal,
        }, None


def first_difference(expected, actual):
    if actual["outcome"] != "admitted":
        return {"field": "outcome", "expected": "admitted", "actual": "refused", "refusal": actual["refusal"]}
    if expected["entry_index"] != actual["entry_index"]:
        return {"field": "entry_index", "expected": expected["entry_index"], "actual": actual["entry_index"]}
    for i, (old, new) in enumerate(zip(expected["index_to_identity"], actual["index_to_identity"], strict=True)):
        if old != new:
            return {"field": "index_to_identity", "definition_index": i, "expected": old, "actual": new}
    if len(expected["nodes"]) != len(actual["nodes"]):
        return {"field": "node_count", "expected": len(expected["nodes"]), "actual": len(actual["nodes"])}
    for old, new in zip(expected["nodes"], actual["nodes"]):
        for field, left, right in zip(ROW_FIELDS, old, new, strict=True):
            if left != right:
                return {
                    "field": field, "body_owner_index": old[0], "path": old[1],
                    "expected": left, "actual": right,
                }
    return None


def assert_identity_projection(expected, actual):
    layout = actual["index_to_identity"]
    translate = []
    for owner, path, kind, children, slot, destination in actual["nodes"]:
        translate.append([layout[owner], path, kind, children, slot, None if destination is None else layout[destination]])
    translate.sort(key=lambda row: (row[0], row[1]))
    require(translate == expected["fixed_identity_graph"], f"{actual['fixture']}: changed identity graph")
    require(layout[actual["entry_index"]] == expected["word_to_identity"][actual["entry_word"]], "changed selected identity")


def load(path):
    with Path(path).open("rb") as source:
        data = source.read(MODEL_FILE_BYTES_LIMIT + 1)
    if len(data) > MODEL_FILE_BYTES_LIMIT:
        raise Capped(f"{path}: JSON size limit {MODEL_FILE_BYTES_LIMIT}")
    return json.loads(data)


def write_records(path, key, header, rows):
    with Path(path).open("x", encoding="utf-8", newline="\n") as output:
        output.write("{\n")
        for name, value in header.items():
            output.write(f"  {json.dumps(name)}: {json.dumps(value)},\n")
        output.write(f"  {json.dumps(key)}: [\n")
        output.write(",\n".join("    " + json.dumps(row, separators=(",", ":")) for row in rows))
        output.write("\n  ]\n}\n")


def main():
    require(not any(Path(name).exists() for name in OUT_NAMES), "evidence files already exist")
    design, expected = load("FIXTURES.json"), load("PREDICTIONS.json")
    asked = [(variant, order) for variant in VARIANTS for order in permutations("MRS")]
    require(len(design["fixtures"]) == len(asked) == 12, "wrong source census")
    require(len(expected["selections"]) == 36, "wrong selection census")
    require(expected["node_fields"] == ROW_FIELDS, "different node schema")
    require(expected["visit_limit"] == VISIT_LIMIT, "different caps")
    prediction_by_key = {(r["fixture"], r["entry_word"]): r for r in expected["selections"]}
    require(len(prediction_by_key) == 36, "duplicate prediction")
    counts = Counter()
    successes, provenance, mutant_summaries = [], {}, []
    pending_cases = []

    for fixture, (variant, order) in zip(design["fixtures"], asked, strict=True):
        name = variant + '-' + ''.join(order)
        require(fixture["fixture"] == name and fixture["variant"] == variant, "wrong source-order label")
        require(tuple(fixture["entry_words"]) == ENTRY_WORDS, "missing or reordered entry words")
        parsed = read_desk_source(fixture["source"], name)
        require(tuple(LABEL[d.name.spelling] for d in parsed.definitions) == order, f"{name}: wrong written order")
        require(tuple(d.parameters[0].spelling for d in parsed.definitions) ==
                (("x",) * 3 if variant == "shared" else tuple({"M":"u","R":"v","S":"w"}[i] for i in order)),
                f"{name}: binder not attached to identity")
        counts["source_parses"] += 1
        counts["source_parse_visits"] += parsed.reader_visits
        counts["max_parse_visits_per_source"] = max(counts["max_parse_visits_per_source"], parsed.reader_visits)
        for entry in ENTRY_WORDS:
            key = name, entry
            require(key in prediction_by_key, f"NOT RUN: missing prediction for {key}")
            prediction = prediction_by_key[key]
            observation, locations = resolve(parsed, name, entry)
            difference = first_difference(prediction, observation)
            require(difference is None, f"{key}: {difference}")
            assert_identity_projection(expected, observation)
            require(observation["expression_visits"] == prediction["expression_visits"] == 8, f"{key}: unexpected expression visit count")
            require(provenance.get(name, locations) == locations, f"{name}: entry changed source provenance")
            provenance[name] = locations

            counts["selections"] += 1
            counts["entries_matched"] += 1
            counts["identity_projections_matched"] += 1
            counts["definition_owners_matched"] += len(observation["index_to_identity"])
            counts["indexed_expression_rows_matched"] += len(observation["nodes"])
            counts["ordered_child_links_matched"] += sum(len(row[3]) for row in observation["nodes"])
            counts["tuple_child_links_matched"] += sum(len(row[3]) for row in observation["nodes"] if row[2] == "tuple")
            counts["call_arguments_matched"] += sum(len(row[3]) for row in observation["nodes"] if row[2] == "call")
            counts["local_slots_matched"] += sum(row[4] is not None for row in observation["nodes"])
            counts["call_destinations_matched"] += sum(row[5] is not None for row in observation["nodes"])
            counts["ordinary_resolution_visits"] += observation["expression_visits"]
            counts["prediction_visits"] += prediction["expression_visits"]
            counts["max_resolution_visits_per_selection"] = max(counts["max_resolution_visits_per_selection"], observation["expression_visits"])
            successes.append(observation)
            pending_cases.append((name, entry, parsed, prediction))

    for mode in MODES:
        summary = Counter()
        witness, entry_witness = None, None
        for name, entry, parsed, prediction in pending_cases:
            observation, locations = resolve(parsed, name, entry, mode)
            difference = first_difference(prediction, observation)
            expected_disagreement = {
                "sorted-globals": not name.endswith("-MRS"),
                "stale-indices": not name.endswith("-MRS"),
                "row-reserved": True,
                "shared-binders-rejected": name.startswith("shared-"),
                "reversed-tuple-children": True,
            }[mode]
            require((difference is not None) == expected_disagreement, f"{mode}/{name}/{entry}: misstated detection pattern")
            summary["checks"] += 1
            summary["visits"] += observation["expression_visits"]
            summary["maximum_visits"] = max(summary["maximum_visits"], observation["expression_visits"])
            summary["detected" if expected_disagreement else "unchanged"] += 1
            if difference is not None:
                record = {"fixture": name, "entry_word": entry, "difference": difference}
                if locations is not None and "path" in difference:
                    for where in ("baseline", "mutant"):
                        provenance_table = provenance[name] if where == "baseline" else locations
                        found = [row for row in provenance_table["expression_spans"]
                                 if row[:2] == [difference["body_owner_index"], difference["path"]]]
                        if found:
                            record[where + "_word_span"] = found[0][3]
                if witness is None:
                    witness = record
                if entry_witness is None and difference["field"] == "entry_index":
                    entry_witness = record
        mutant_summaries.append({
            "mode": mode, "checks": summary["checks"], "detected": summary["detected"],
            "unchanged": summary["unchanged"], "visits": summary["visits"],
            "maximum_visits": summary["maximum_visits"], "first_difference": witness,
            "first_entry_index_difference": entry_witness,
        })

    counts["separate_span_records"] = sum(3 * len(s["definition_spans"]) + 2 * len(s["expression_spans"]) for s in provenance.values())
    counts["mutation_checks"] = sum(row["checks"] for row in mutant_summaries)
    counts["mutation_differences"] = sum(row["detected"] for row in mutant_summaries)
    counts["mutation_unchanged"] = sum(row["unchanged"] for row in mutant_summaries)
    counts["mutation_resolution_visits"] = sum(row["visits"] for row in mutant_summaries)
    write_records(
        OUT_NAMES[0], "selections",
        {"schema": "loom-0131.edges.v1", "standing": "Python author desk model, not OCaml checker or evaluator output",
         "node_fields": ROW_FIELDS, "word_to_identity": LABEL, "counts": dict(counts)},
        successes,
    )
    write_records(
        OUT_NAMES[1], "fixtures",
        {"schema": "loom-0131.synthetic-source-spans.v1",
         "standing": "Python model provenance, not a native reader capture; excluded from semantic comparison",
         "position_fields": ["zero_based_byte_offset", "one_based_line", "one_based_column"],
         "span_convention": "half-open [start,end]; declaration ends before its LF",
         "definition_span_fields": ["definition_index", "declaration_span", "global_name_span", "parameter_span"],
         "expression_span_fields": ["definition_index", "path", "expression_span", "head_or_reference_word_span"]},
        provenance.values(),
    )
    write_records(
        OUT_NAMES[2], "mutations",
        {"schema": "loom-0131.synthetic-mutations.v1", "standing": "mutations of desk model only",
         "first_difference_order": ["fixture as listed", "entry main,row,row1", "admission", "entry index", "owner array", "preorder node fields"]},
        mutant_summaries,
    )
    print("VERIFIED", json.dumps(dict(counts), sort_keys=True))
    for row in mutant_summaries:
        print("MUTATION", json.dumps(row, sort_keys=True))
    print("CAPPED=0 NOT RUN=0 for requested Python model selections; native reader/checker/evaluator and existing suite NOT RUN")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Capped as error:
        print(f"CAPPED {error}", file=sys.stderr)
        sys.exit(3)
    except FileNotFoundError as error:
        print(f"NOT RUN {error}", file=sys.stderr)
        sys.exit(4)

"""Bounded functional model of the pinned read_bytes phases. No repository code is loaded."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import resource

HERE = Path(__file__).resolve().parent
MAX_SOURCE = 128
MAX_DECISIONS = 108
MAX_JSON = 512 * 1024
MEMORY = 1 << 30
MUTANTS = ("first_byte_order", "prefix_truncation", "crlf_two_lines", "encoded_byte_columns")
PUNCTUATION = {b"[": "[", b"]": "]", b",": ",", b"=": "="}


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def bounded_json(name):
    with (HERE / name).open("rb") as inp:
        raw = inp.read(MAX_JSON + 1)
    if len(raw) > MAX_JSON:
        raise SystemExit(f"CAPPED: {name} exceeds {MAX_JSON} bytes")
    return json.loads(raw)


@dataclass(frozen=True)
class Point:
    offset: int = 0
    line: int = 1
    column: int = 1

    def record(self):
        return {"source_offset": self.offset, "line": self.line, "column": self.column}


class Cursor:
    """Incremental reader-side position, independent of the prefix oracle."""

    def __init__(self, raw, pair=True, bytes_col=False):
        self.raw, self.pair, self.bytes_col = raw, pair, bytes_col
        self.at = Point()

    def step_scalar(self, width):
        at = self.at
        if self.raw[at.offset] in (10, 13):
            nbytes = 2 if self.pair and self.raw[at.offset:at.offset+2] == b"\r\n" else 1
            self.at = Point(at.offset + nbytes, at.line + 1, 1)
        else:
            self.at = Point(at.offset + width, at.line, at.column + (width if self.bytes_col else 1))

    def advance_ascii_token(self, width):
        at = self.at
        self.at = Point(at.offset + width, at.line, at.column + width)


def one_scalar(raw, i):
    """Explicit byte predicates, not the builtin used by the oracles."""
    b = raw[i]
    if b < 0x80:
        return b, 1
    if 0xC2 <= b <= 0xDF:
        width, code, minimum = 2, b & 0x1F, 0x80
    elif 0xE0 <= b <= 0xEF:
        width, code, minimum = 3, b & 0x0F, 0x800
    elif 0xF0 <= b <= 0xF4:
        width, code, minimum = 4, b & 0x07, 0x10000
    else:
        return None
    if i + width > len(raw):
        return None
    for tail in raw[i+1:i+width]:
        if (tail & 0xC0) != 0x80:
            return None
        code = (code << 6) | (tail & 0x3F)
    if code < minimum or 0xD800 <= code <= 0xDFFF or code > 0x10FFFF:
        return None
    return code, width


def source_refusal(phase, code, point, **facts):
    return {"status": "source_refusal", "phase": phase, "code": code,
            "position": point.record(), "facts": facts}


def encoding(raw, pair, bytes_col):
    cursor = Cursor(raw, pair, bytes_col)
    while cursor.at.offset < len(raw):
        scalar = one_scalar(raw, cursor.at.offset)
        if scalar is None:
            return source_refusal("decode", "read.encoding", cursor.at)
        cursor.step_scalar(scalar[1])
    return None


@dataclass(frozen=True)
class Tok:
    kind: str
    spelling: str
    at: Point


def is_alpha(b):
    return 65 <= b <= 90 or 97 <= b <= 122 or b == 95


def is_digit(b):
    return 48 <= b <= 57


def digit_or_word(b):
    return is_digit(b) or is_alpha(b)


def tokenize(raw, pair, bytes_col):
    cursor = Cursor(raw, pair, bytes_col)
    tokens = []
    refusal = None
    while cursor.at.offset < len(raw):
        start = cursor.at
        n = start.offset
        b = raw[n]
        if b in (9, 10, 13, 32):
            cursor.step_scalar(1)
            continue
        if is_alpha(b) or is_digit(b):
            accepts = digit_or_word if is_alpha(b) else is_digit
            end = n + 1
            while end < len(raw) and accepts(raw[end]):
                end += 1
            spelling = raw[n:end].decode("ascii")
            is_word = is_alpha(b)
            if not is_word and b == 48 and end - n > 1:
                refusal = source_refusal("tokenize", "read.noncanonical_natural", start, token=spelling)
                break
            tokens.append(Tok("word" if is_word else "digits", spelling, start))
            cursor.advance_ascii_token(end - n)
        elif raw[n:n+1] in PUNCTUATION:
            spelling = PUNCTUATION[raw[n:n+1]]
            tokens.append(Tok(spelling, spelling, start))
            cursor.advance_ascii_token(1)
        else:
            scalar = one_scalar(raw, n)
            require(scalar is not None, "tokenizer got malformed encoding")
            refusal = source_refusal("tokenize", "read.character", start, code_point=scalar[0])
            break
    # At a refusal this is only a virtual boundary for the byte-order mutant.
    tokens.append(Tok("eof", "", cursor.at))
    return tokens, refusal


class SyntaxFailure(Exception):
    def __init__(self, record):
        super().__init__(record)
        self.record = record


def parse(tokens):
    """Observes read-level structure, not stored values or interning."""
    i = 0
    definitions = []

    def peek():
        return tokens[i]

    def take():
        nonlocal i
        tok = tokens[i]
        require(tok.kind != "eof", "parser tried to consume EOF")
        i += 1
        return tok

    def refuse(expected):
        t = peek()
        actual = {"kind": "End_of_source"} if t.kind == "eof" else {
            "kind": "Token", "spelling": t.spelling}
        raise SyntaxFailure(source_refusal("parse", "read.syntax", t.at,
                                          expected=expected, actual=actual))

    def expect(kind, expected):
        if peek().kind != kind:
            refuse(expected)
        return take()

    def expr(expected, depth=0):
        require(depth <= MAX_SOURCE, "source-sized recursion bound exceeded")
        t = peek()
        if t.kind == "digits":
            take()
        elif t.kind == "word":
            take()
            if peek().kind != "[":
                return
            take()
            if peek().kind != "]":
                expr("expression or ]", depth + 1)
                while peek().kind != "]":
                    expect(",", ", or ]")
                    expr("expression", depth + 1)
            expect("]", "]")
        else:
            refuse(expected)

    try:
        while peek().kind != "eof":
            if (peek().kind, peek().spelling) != ("word", "def"):
                refuse("def")
            take()
            name = expect("word", "word").spelling
            expect("[", "[")
            if peek().kind != "]":
                expect("word", "word or ]")
                while peek().kind != "]":
                    expect(",", ", or ]")
                    expect("word", "word")
            expect("]", "]")
            expect("=", "=")
            expr("expression")
            definitions.append(name)
    except SyntaxFailure as error:
        return error.record
    return {"status": "ok", "phase": "parse", "code": "ok",
            "eof": peek().at.record(), "definitions": definitions}


def decide(raw, limit, mode="correct"):
    if len(raw) > limit:
        if mode != "prefix_truncation":
            return {"status": "tool_fault", "phase": "read", "code": "tool.source_limit",
                    "facts": {"limit": limit, "observed_at_least": limit + 1}}
        raw = raw[:limit]
    pair = mode != "crlf_two_lines"
    bytes_col = mode == "encoded_byte_columns"
    enc = encoding(raw, pair, bytes_col)
    if mode != "first_byte_order":
        if enc is not None:
            return enc
        tokens, lex = tokenize(raw, pair, bytes_col)
        return lex if lex is not None else parse(tokens)
    # Deliberately incorrect: consider concrete tokens before any later bad
    # byte, instead of refusing first in the earliest applicable phase.
    n = enc["position"]["source_offset"] if enc is not None else len(raw)
    tokens, lex = tokenize(raw[:n], pair, bytes_col)
    syn = parse(tokens)
    candidates = [v for v in (enc, lex) if v is not None]
    if syn["code"] == "read.syntax":
        # A boundary fabricated by clipping at a known fault is not real EOF.
        if syn["facts"]["actual"]["kind"] != "End_of_source" or not candidates:
            candidates.append(syn)
    if not candidates:
        return syn
    return min(candidates, key=lambda row: row["position"]["source_offset"])


def prefix_position_oracle(raw, offset):
    """Independent strict-decode/segment/count computation; no cursor calls."""
    prefix = raw[:offset].decode("utf-8", errors="strict")
    logical_lines = re.split(r"\r\n|\r|\n", prefix)
    return {"source_offset": offset, "line": len(logical_lines),
            "column": 1 + len(logical_lines[-1])}


def validate_with_oracles(raw, limit, result, sid):
    if result["status"] == "tool_fault":
        require(len(raw) > limit, f"{sid}: spurious limit fault")
        require(result["facts"] == {"limit": limit, "observed_at_least": limit + 1},
                f"{sid}: tool limit facts")
        require("position" not in result and "eof" not in result, f"{sid}: tool fault should have no locus")
        return False
    require(len(raw) <= limit, f"{sid}: processed over-limit bytes")
    start = None
    try:
        raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        start = error.start
    encoding_wins = result["code"] == "read.encoding"
    require(encoding_wins == (start is not None), f"{sid}: builtin strict-decode standing")
    point = result["eof"] if result["status"] == "ok" else result["position"]
    offset = point["source_offset"]
    require(0 <= offset <= len(raw), f"{sid}: byte coordinate outside original input")
    require(point == prefix_position_oracle(raw, offset), f"{sid}: independent position projection")
    if encoding_wins:
        require(offset == start, f"{sid}: first malformed-sequence start")
    if result["status"] == "ok" or (
            result["code"] == "read.syntax" and result["facts"]["actual"]["kind"] == "End_of_source"):
        require(offset == len(raw), f"{sid}: EOF does not equal original byte length")
    return True


def load_cases():
    source_file = bounded_json("SYNTHETIC.json")
    pred_file = bounded_json("PREDICTIONS.json")
    phases = bounded_json("PHASES.json")
    require(source_file["schema_version"] == pred_file["schema_version"] ==
            phases["schema_version"] == 1, "unsupported schema")
    require(phases["pass_order"] == ["read", "decode", "tokenize", "parse"], "PHASES pass order")
    require(phases["bounds"] == {"max_source_bytes": MAX_SOURCE, "max_decision_pairs": MAX_DECISIONS,
                                 "maximum_address_space_bytes": MEMORY}, "PHASES bounds")

    rows = source_file["sources"]
    decisions = pred_file["decisions"]
    if len(rows) > MAX_DECISIONS or len(decisions) > MAX_DECISIONS:
        raise SystemExit("CAPPED: too many source or decision rows")
    source_rows = {}
    for row in rows:
        sid = row["id"]
        require(sid not in source_rows, f"{sid}: repeated source id")
        hexdigits = row["bytes_hex"]
        if len(hexdigits) > 2 * MAX_SOURCE:
            raise SystemExit(f"CAPPED: {sid} exceeds {MAX_SOURCE} source bytes")
        raw = bytes.fromhex(hexdigits)
        require(raw.hex() == hexdigits, f"{sid}: noncanonical hex")
        require(row["size"] == len(raw), f"{sid}: byte count")
        require(sha256(raw).hexdigest() == row["sha256"], f"{sid}: synthetic SHA-256")
        role = row["role"]
        require(role in ("matrix", "additional"), f"{sid}: unknown role")
        source_rows[sid] = (role, raw)

    # Recreate the required cube as a hex product, separate from the builder
    # and the reference-model scanner.
    delimiter_hex = {"lf": "0a", "cr": "0d", "crlf": "0d0a", "tab": "09"}
    body_hex = {"valid": "79", "syntax": "5d", "zero": "3031"}
    suffix_hex = {"empty": "", "at": "40", "eacute": "c3a9", "incomplete": "c3"}
    mandated = {}
    for a, b, c in product(delimiter_hex, body_hex, suffix_hex):
        key = f"M.{a}.{b}.{c}"
        raw = bytes.fromhex("64656620665b785d3d78" + delimiter_hex[a] +
                            "64656620675b795d3d" + body_hex[b] + "20" + suffix_hex[c])
        mandated[key] = (raw, a, b, c)
    matrix = {r["id"]: r for r in rows if r["role"] == "matrix"}
    require(set(matrix) == set(mandated), "cube does not have exactly the required 48 labels")
    for sid, (expected, a, b, c) in mandated.items():
        require(source_rows[sid][1] == expected, f"{sid}: cube byte identity")
        require((matrix[sid]["separator"], matrix[sid]["fragment"], matrix[sid]["suffix"]) ==
                (a, b, c), f"{sid}: cube axis labels")
    require(6 <= len(rows) - len(matrix) <= 12, "outside additional-source domain")
    require(len({raw for _, raw in source_rows.values()}) == len(rows), "duplicate byte string")

    positions = defaultdict(set)
    decision_ids = set()
    for decision in decisions:
        sid, limit, did = decision["source_id"], decision["limit"], decision["id"]
        require(sid in source_rows and did not in decision_ids, "unbound or duplicate decision id")
        require(type(limit) is int and 0 <= limit <= MAX_SOURCE, f"{did}: unsupported test limit")
        role, raw = source_rows[sid]
        require(limit not in positions[sid], f"{did}: repeated source/limit pair")
        positions[sid].add(limit)
        if role == "matrix":
            tag = "exact" if limit == len(raw) else "one_less"
            require(did == f"{sid}/{tag}", f"{did}: unexpected matrix decision id")
        decision_ids.add(did)
    for sid, (role, raw) in source_rows.items():
        if role == "matrix":
            require(positions[sid] == {len(raw), len(raw) - 1}, f"{sid}: matrix limits")
        else:
            require(len(positions[sid]) == 1, f"{sid}: one additional decision required")
    return source_rows, decisions, pred_file["expected_counts"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write-results", action="store_true",
                    help="write deterministic RESULTS.json alongside this checker")
    options = ap.parse_args()
    soft, _ = resource.getrlimit(resource.RLIMIT_AS)
    if soft == resource.RLIM_INFINITY or soft > MEMORY:
        raise SystemExit("NOT RUN: set the address-space cap to at most 1 GiB")

    source_rows, decisions, expected_counts = load_cases()
    groups = defaultdict(Counter)
    differences = Counter({name: 0 for name in MUTANTS})
    first_differences = {}
    checked_loci = 0
    outcomes = []
    for decision in decisions:
        sid, limit, did = decision["source_id"], decision["limit"], decision["id"]
        role, raw = source_rows[sid]
        base = decide(raw, limit)
        expect = decision["expected"]
        require(base == expect, f"{did}: prediction {expect!r} disagreed with {base!r}")
        checked_loci += int(validate_with_oracles(raw, limit, base, did))
        group = "additional" if role == "additional" else did.split("/", 1)[1] + "_matrix"
        groups[group][base["code"]] += 1
        divergent = {}
        for name in MUTANTS:
            mutant = decide(raw, limit, name)
            if mutant != base:
                divergent[name] = mutant
                differences[name] += 1
                first_differences.setdefault(name, did)
        outcomes.append({"id": did, "source_id": sid, "limit": limit, "reference_model": base,
                         "different_mutations": divergent})
    counts = sum(groups.values(), Counter())
    require(dict(counts) == expected_counts, "aggregate prediction mismatch")
    summary = {
        "sources": len(source_rows), "matrix_sources": 48, "decision_pairs": len(decisions),
        "matrix_input_limit_pairs": sum(1 for d in decisions if source_rows[d["source_id"]][0] == "matrix"),
        "prediction_matches": len(outcomes), "largest_source_bytes": max(len(raw) for _, raw in source_rows.values()),
        "position_oracle_checks": checked_loci, "strict_decode_oracle_checks": checked_loci,
        "tool_limit_invariant_checks": len(decisions) - checked_loci,
        "counts_by_group": {k: dict(v) for k, v in groups.items()},
        "code_counts": dict(counts), "mutant_comparisons": len(decisions) * len(MUTANTS),
        "mutation_differences": dict(differences), "first_divergence": first_differences,
        "surviving_mutations": [name for name in MUTANTS if not differences[name]],
        "search_status": "COMPLETE_FIXED_SET_NOT_CAPPED",
        "native_reader": "NOT RUN",
    }
    if options.write_results:
        target = HERE / "RESULTS.json"
        data = {
            "schema_version": 1,
            "standing": "Author functional-model evidence only; not an execution of Reader.Make.",
            "interpretation": "Each row is one original source/limit decision. An absent mutation key means its modeled result equals the reference-model result.",
            "summary": summary, "decisions": outcomes,
        }
        with target.open("w", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(data, indent=2, ensure_ascii=True) + "\n")
    print(json.dumps(summary, sort_keys=True))
    if summary["surviving_mutations"]:
        raise SystemExit("FAIL: at least one required deliberately wrong model was not distinguished")


if __name__ == "__main__":
    main()

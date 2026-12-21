"""Standing: independent author test models, not Loom or OCaml execution."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import resource
import sys
from typing import NamedTuple
import platform

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
DESCRIPTORS_SHA = "c2eb504de3a307ff8e9c986650c8eb6cb413dc2fa517660b0a9b7619f224c28d"
ALPHABET = bytes.fromhex("00 20 7f 80 8f 90 9f a0 bf c0 e0 ed ef f0 f4 ff")
BOUNDS = (0x0800, 0xD7FF, 0x10000, 0x10FFFF)
PREFIXES = (("empty", b""), ("def-crlf-tab", b"def f[x]=x\r\n\t"))
SIZES = {
    "all1": 256,
    "all2": 65_536,
    "alphabet3": 16**3,
    "alphabet4": 16**4,
    "scalar_bounds": len(BOUNDS),
    "bom": 1,
}
MAX_LABELS, MAX_BYTES, MAX_AS = 280_000, 24, 1024**3
META_MAX_BYTES = 131_072
EXPECTED_LABELS = len(PREFIXES) * sum(SIZES.values())

Pos = tuple[int, int, int]
ENCODING = "read.encoding"
CHARACTER = "read.character"
NONCANONICAL = "read.noncanonical_natural"


class Finding(NamedTuple):
    code: str
    position: Pos
    fact: str | None = None


class Projection(NamedTuple):
    code: str
    offset: int
    facts: tuple[tuple[str, str], ...]


class Result(NamedTuple):
    character_gate: Finding | None
    lexer: Finding | None
    decoded_end: Pos | None
    driver: Projection | None


def text_oracle(source: bytes) -> Result:
    """CPython's strict decoder, regex token spans, re-encoded Unicode prefixes."""
    def linecol(prefix: str) -> tuple[int, int]:
        lines = prefix.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        return len(lines), 1 + len(lines[-1])

    try:
        text = source.decode("utf-8", "strict")
    except UnicodeDecodeError as error:
        byte = error.start
        line, column = linecol(source[:byte].decode("utf-8", "strict"))
        refusal = Finding(ENCODING, (byte, line, column))
        return Result(refusal, None, None, Projection(ENCODING, byte, ()))

    def pos(index: int) -> Pos:
        prefix = text[:index]
        return (len(prefix.encode("utf-8", "strict")), *linecol(prefix))

    bad = FORBIDDEN.search(text)
    character = None
    if bad is not None:
        character = Finding(CHARACTER, pos(bad.start()), str(ord(bad.group())))
    noncanonical = next(
        (
            m for m in ASCII_WORD_OR_DIGITS.finditer(text)
            if m.lastgroup == "digits" and len(m.group()) > 1 and m.group()[0] == "0"
        ),
        None,
    )
    if noncanonical is not None and (bad is None or noncanonical.start() < bad.start()):
        token = Finding(NONCANONICAL, pos(noncanonical.start()), noncanonical.group())
    else:
        token = character
    projected = None
    if token is not None:
        token_fact = "code_point" if token.code == CHARACTER else "token"
        projected = Projection(token.code, token.position[0], ((token_fact, token.fact),))
    return Result(character, token, pos(len(text)), projected)


FORBIDDEN = re.compile(r"[^ \t\r\nA-Za-z_0-9\[\],=]")
ASCII_WORD_OR_DIGITS = re.compile(r"(?P<word>[A-Za-z_][A-Za-z_0-9]*)|(?P<digits>[0-9]+)")


def scalar_at(source: bytes, index: int, variant: str) -> tuple[int | None, int]:
    """Byte-only recognition: return (scalar, width), or (None, failure_byte)."""
    lead = source[index]
    if lead <= 0x7F:
        return lead, 1
    if (0xC2 <= lead <= 0xDF) or (variant == "accept_overlong" and lead in (0xC0, 0xC1)):
        width, payload = 2, lead & 0x1F
    elif 0xE0 <= lead <= 0xEF:
        width, payload = 3, lead & 0x0F
    elif 0xF0 <= lead <= 0xF4:
        width, payload = 4, lead & 0x07
    else:
        return None, index

    second_min = 0xA0 if lead == 0xE0 else 0x90 if lead == 0xF0 else 0x80
    if variant == "accept_overlong":
        second_min = 0x80
    if lead == 0xED and variant != "accept_surrogates":
        second_max = 0x9F
    elif lead == 0xF4 and variant != "lose_upper_bound":
        second_max = 0x8F
    else:
        second_max = 0xBF

    for j in range(index + 1, index + width):
        lower, upper = (second_min, second_max) if j == index + 1 else (0x80, 0xBF)
        if j == len(source) or not lower <= source[j] <= upper:
            return None, j
        payload = (payload << 6) | (source[j] & 0x3F)
    return payload, width


def ascii_letter_or_underscore(cp: int) -> bool:
    return cp == 95 or 65 <= cp <= 90 or 97 <= cp <= 122


def ascii_digit(cp: int) -> bool:
    return 48 <= cp <= 57


def byte_model(source: bytes, variant: str = "") -> Result:
    """Scan original bytes with an offset/line/column machine and integer lexer."""
    def allowed(cp: int) -> bool:
        return (
            cp in (9, 10, 13, 32, 44, 61, 91, 93)
            or ascii_letter_or_underscore(cp)
            or ascii_digit(cp)
            or (variant == "bom_whitespace" and cp == 0xFEFF)
        )

    def project(finding: Finding | None) -> Projection | None:
        if finding is None:
            return None
        if finding.code == ENCODING or (finding.code == CHARACTER and variant == "character_as_encoding"):
            return Projection(ENCODING, finding.position[0], ())
        label = "code_point" if finding.code == CHARACTER else "token"
        return Projection(finding.code, finding.position[0], ((label, finding.fact),))

    i, line, column = 0, 1, 1
    scalars: list[tuple[int, Pos]] = []
    first_character = None
    while i < len(source):
        cp, size_or_bad = scalar_at(source, i, variant)
        at = (i, line, column)
        if cp is None:
            if variant == "wrong_error_byte":
                at = (size_or_bad, line, column)
            q = Finding(ENCODING, at)
            return Result(q, None, None, project(q))
        scalars.append((cp, at))
        if first_character is None and not allowed(cp):
            first_character = Finding(CHARACTER, at, str(cp))
            if variant == "lex_before_decode":
                return Result(first_character, first_character, None, project(first_character))
        if source[i] in (10, 13):
            if source[i : i+2] == b"\r\n" and variant != "double_crlf":
                i += 2
            else:
                i += 1
            line, column = line + 1, 1
        else:
            i += size_or_bad
            if variant == "wide_tab" and cp == 9:
                column += 8
            else:
                column += size_or_bad if variant == "byte_columns" else 1

    token = None
    j = 0
    while j < len(scalars):
        cp, at = scalars[j]
        if not allowed(cp):
            token = Finding(CHARACTER, at, str(cp))
            break
        if ascii_letter_or_underscore(cp):
            j += 1
            while j < len(scalars) and (
                ascii_letter_or_underscore(scalars[j][0]) or ascii_digit(scalars[j][0])
            ):
                j += 1
        elif ascii_digit(cp):
            start = j
            j += 1
            while j < len(scalars) and ascii_digit(scalars[j][0]):
                j += 1
            if cp == 48 and j > start + 1:
                raw = "".join(chr(digit) for digit, _ in scalars[start:j])
                token = Finding(NONCANONICAL, at, raw)
                break
        else:
            j += 1
    return Result(first_character, token, (i, line, column), project(token))


def bodies(family: str):
    if family == "all1":
        yield from (n.to_bytes(1, "big") for n in range(SIZES[family]))
    elif family == "all2":
        yield from (n.to_bytes(2, "big") for n in range(SIZES[family]))
    elif family in ("alphabet3", "alphabet4"):
        yield from map(bytes, product(ALPHABET, repeat=int(family[-1])))
    elif family == "scalar_bounds":
        yield from (chr(n).encode("utf-8", "strict") for n in BOUNDS)
    elif family == "bom":
        yield b"\xef\xbb\xbf"
    else:
        raise ValueError(family)


def gate(r: Result) -> str:
    if r.character_gate is None:
        return "allowed"
    return "encoding" if r.character_gate.code == ENCODING else "character"


def dump(r: Result) -> dict:
    def finding(x: Finding | None) -> dict | None:
        return None if x is None else {"code":x.code, "position":list(x.position), "fact":x.fact}
    return {
        "gate_class": gate(r),
        "character_gate": finding(r.character_gate),
        "token_scan": "NOT REACHED" if gate(r) == "encoding" else finding(r.lexer) or "allowed",
        "decoded_end": list(r.decoded_end) if r.decoded_end is not None else None,
        "driver_projection": None if r.driver is None else {
            "status":"Refused", "code":r.driver.code,
            "at":{"source_offset":r.driver.offset}, "facts":dict(r.driver.facts),
        },
    }


def shift(at: Pos | list[int], prefix: str) -> Pos:
    offset, line, column = at
    if prefix == "empty":
        return offset, line, column
    return offset + 13, line + 1, column + (line == 1)


def shifted(r: Result, prefix: str) -> Result:
    def f(x: Finding | None):
        return None if x is None else Finding(x.code, shift(x.position, prefix), x.fact)
    driver = r.driver
    if driver is not None and prefix != "empty":
        driver = Projection(driver.code, driver.offset + 13, driver.facts)
    return Result(
        f(r.character_gate), f(r.lexer),
        None if r.decoded_end is None else shift(r.decoded_end, prefix),
        driver,
    )


def compare_fixture(spec: dict, prefix: str, actual: Result) -> bool:
    category = spec["gate"]
    if gate(actual) != category:
        return False
    if category != "allowed":
        code = ENCODING if category == "encoding" else CHARACTER
        if actual.character_gate != Finding(code, shift(spec["at"], prefix), spec.get("decimal")):
            return False
        if actual.lexer != (actual.character_gate if category == "character" else None):
            return False
        projected_code = spec.get("driver_code", code)
        facts = (("code_point", spec["decimal"]),) if projected_code == CHARACTER else ()
        return actual.driver == Projection(projected_code, shift(spec["at"], prefix)[0], facts)

    if actual.decoded_end != shift(spec["end"], prefix):
        return False
    if "token" not in spec:
        return actual.driver is None and actual.lexer is None
    at = shift(spec["token_at"], prefix)
    token = spec["token"]
    return actual.lexer == Finding(NONCANONICAL, at, token) and actual.driver == Projection(
        NONCANONICAL, at[0], (("token", token),),
    )


def read_bounded(path: Path) -> bytes:
    with path.open("rb") as source:
        data = source.read(META_MAX_BYTES + 1)
    if len(data) > META_MAX_BYTES:
        raise ValueError("CAPPED: metadata over 131072 bytes")
    return data


def descriptor_audit(path: Path | None) -> dict:
    if path is None:
        return {"status": "NOT RUN", "reason": "no public case descriptor path selected"}
    raw = read_bounded(path)
    sha = hashlib.sha256(raw).hexdigest()
    if sha != DESCRIPTORS_SHA:
        raise ValueError("pinned descriptor SHA-256 mismatch")
    kinds = Counter()
    relevant = []
    boundary_bytes = {f"U+{n:04X}": chr(n).encode("utf-8") for n in (*BOUNDS, 0xFEFF)}
    boundary_mentions: dict[str, list[dict]] = {name: [] for name in boundary_bytes}
    for line, encoded in enumerate(raw.splitlines(), 1):
        d = json.loads(encoded)
        expectation = d["expect"]
        kind = re.split("[@|=]", expectation, maxsplit=1)[0]
        kinds[kind] += 1
        if kind in (ENCODING, CHARACTER, NONCANONICAL) or d["id"].startswith(("spans.", "limit.before-")):
            relevant.append({
                "line": line, "id": d["id"], "entry_as_written": d.get("entry"),
                "expected_as_written": expectation,
            })
        if "hex" in d:
            described_bytes = bytes.fromhex(d["hex"])
        elif "text" in d:
            described_bytes = d["text"].encode("utf-8", "strict")
        else:
            continue
        for name, needle in boundary_bytes.items():
            if needle in described_bytes:
                boundary_mentions[name].append({
                    "line": line, "id": d["id"], "offset": described_bytes.find(needle),
                })
    return {
        "status": "INSPECTED AS INERT METADATA; NOT RUN",
        "path": "compiler/fixtures/reader/cases.jsonl",
        "sha256": sha,
        "row_count": sum(kinds.values()),
        "expected_kind_counts": dict(kinds),
        "relevant_expectations": relevant,
        "explicit_boundary_byte_mentions": boundary_mentions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, required=True)
    parser.add_argument("--descriptors", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if soft < 0 or soft > MAX_AS:
        parser.error("set a virtual-memory limit no greater than 1 GiB before running")
    if EXPECTED_LABELS > MAX_LABELS or len(PREFIXES[1][1]) != 13:
        parser.error("generator premises invalid or CAPPED before scanning")

    descriptors = descriptor_audit(args.descriptors)
    pred = json.loads(read_bounded(args.fixtures))
    specs = pred["fixtures"]
    byid = {s["id"]: s for s in specs}
    picks: dict[tuple[str, str, str], list[dict]] = {}
    for s in specs:
        for prefix_id, _ in PREFIXES:
            picks.setdefault((s["family"], s["hex"], prefix_id), []).append(s)

    observed = {}
    families = {}
    total_gate, total_lexer = Counter(), Counter()
    count = max_len = disagreements = prefix_disagreements = 0
    smallest = None
    failures = []
    capped = False
    for family in SIZES:
        h = hashlib.sha256()
        per_prefix = {name: {k: 0 for k in ("encoding", "character", "allowed", "canonicality_refusals")}
                      for name, _ in PREFIXES}
        firsts = {name: {} for name, _ in PREFIXES}
        actual_labels = 0
        for ordinal, body in enumerate(bodies(family)):
            for prefix_id, prefix in PREFIXES:
                source = prefix + body
                if count >= MAX_LABELS or len(source) > MAX_BYTES:
                    capped = True
                    break
                count += 1
                actual_labels += 1
                max_len = max(max_len, len(source))
                label = f"{family}/{ordinal:06d}/{prefix_id}"
                k = body.hex()
                a, b = text_oracle(source), byte_model(source)
                if prefix_id == "empty":
                    old_a, old_b = a, b
                elif a != shifted(old_a, prefix_id) or b != shifted(old_b, prefix_id):
                    prefix_disagreements += 1
                if a != b:
                    disagreements += 1
                    sortkey = (len(source), source, label)
                    if smallest is None or sortkey < smallest[0]:
                        smallest = (sortkey, {"label": label, "source_hex": source.hex(),
                                              "strict": dump(a), "range": dump(b)})
                row = {"label":label, "payload_hex":k, "source_hex":source.hex(), "result":dump(a)}
                canonical = json.dumps(row, separators=(",", ":"), sort_keys=True, ensure_ascii=True)
                h.update(canonical.encode("ascii") + b"\n")
                g = gate(a)
                total_gate[g] += 1
                per_prefix[prefix_id][g] += 1
                firsts[prefix_id].setdefault(g, row)
                lex = "not_reached" if g == "encoding" else "allowed" if a.lexer is None else a.lexer.code
                total_lexer[lex] += 1
                if lex == NONCANONICAL:
                    per_prefix[prefix_id]["canonicality_refusals"] += 1
                    firsts[prefix_id].setdefault("noncanonical", row)
                for s in picks.get((family, k, prefix_id), ()):
                    ok = compare_fixture(s, prefix_id, a) and compare_fixture(s, prefix_id, b)
                    observed[s["id"], prefix_id] = (ok, row, a)
                    if not ok:
                        failures.append(f"fixture {s['id']}/{prefix_id}")
            if capped:
                break
        families[family] = {
            "labels": actual_labels,
            "by_prefix": per_prefix,
            "first_witnesses_by_prefix": firsts,
            "ordered_sha256": h.hexdigest(),
        }
        if capped:
            break
        p = pred["per_prefix_family_predictions"][family]
        for prefix_id, _ in PREFIXES:
            for key, value in per_prefix[prefix_id].items():
                if value != p[key]:
                    failures.append(f"{family}/{prefix_id}: count {key}")
            if {g: row["payload_hex"] for g, row in firsts[prefix_id].items()} != p["first_hex"]:
                failures.append(f"{family}/{prefix_id}: first witnesses")
        if actual_labels != len(PREFIXES) * SIZES[family]:
            failures.append(f"{family}: label count")

    missing, targeted, mutants = [], {}, {}
    mutations_run = 0
    for fixture in specs:
        chosen = {}
        for prefix, _ in PREFIXES:
            saved = observed.get((fixture["id"], prefix))
            if saved is None:
                missing.append(f"{fixture['id']}/{prefix}")
                chosen[prefix] = {"status": "NOT RUN"}
            else:
                ok, row, _ = saved
                chosen[prefix] = {"status": "MATCH" if ok else "MISMATCH", **row}
        targeted[fixture["id"]] = chosen
    for m in pred["mutation_predictions"]:
        s = byid[m["fixture"]]
        entries = {}
        for prefix, _ in PREFIXES:
            saved = observed.get((s["id"], prefix))
            if saved is None:
                entries[prefix] = {"status": "NOT RUN"}
                continue
            _, row, baseline = saved
            raw = bytes.fromhex(row["source_hex"])
            changed = byte_model(raw, m["id"])
            mutations_run += 1
            exp = m.get("expected", m.get("expected_by_prefix", {}).get(prefix))
            expected_ok = compare_fixture(exp, prefix if "expected" in m else "empty", changed)
            entries[prefix] = {
                "status": "MATCH" if expected_ok else "MISMATCH",
                "detected": changed != baseline, "label": row["label"],
                "baseline": dump(baseline), "mutant": dump(changed),
            }
            if not expected_ok:
                failures.append(f"mutation expectation {m['id']}/{prefix}")
        if not any(v.get("detected") for v in entries.values()):
            failures.append(f"mutation not detected {m['id']}")
        mutants[m["id"]] = entries

    if not capped and count != EXPECTED_LABELS:
        failures.append("total label count")
    if prefix_disagreements:
        failures.append("prefix coordinate checks")
    status = "CAPPED" if capped else "MISMATCH" if disagreements or failures or missing else "MODEL AGREEMENT"
    out = {
        "schema": "loom-dot-0148-utf8-v1", "pin": PIN, "status": status,
        "scope": {
            "implementation": "Author models only; native OCaml decoder, reader, driver and grammar NOT RUN",
            "decoder_assumption": "Strict Unicode scalar UTF-8 with first malformed sequence starting at the next undecodable offset",
            "python": platform.python_implementation() + " " + platform.python_version(),
            "labels_bound": MAX_LABELS, "bytes_each_bound": MAX_BYTES, "serial": True,
            "virtual_memory_limit_bytes": [soft, hard], "metadata_input_limit_bytes": META_MAX_BYTES,
        },
        "generator": {
            "family_order": list(SIZES), "body_counts": SIZES,
            "all1_and_2": "unsigned big-endian fixed-width ascending integers",
            "alphabet_hex": ALPHABET.hex(" "),
            "alphabet_products": "ordered Cartesian powers, lexicographic by the given ascending octets",
            "scalar_bounds": [f"U+{n:04X}" for n in BOUNDS],
            "scalar_controls": "strict UTF-8 encode, in listed order; keep duplicate labels",
            "prefixes": [{"name": name, "hex": raw.hex()} for name, raw in PREFIXES],
            "suffix_hex": "", "bom_payload_hex": "efbbbf",
            "row_order": "family order, then body ordinal from zero, then prefix order",
            "label": "family/6-digit-decimal-body-ordinal/prefix-name",
            "digest": "SHA-256 per family over streamed ASCII JSON lines; outer row label,payload_hex,source_hex,result; sorted keys, separators comma/colon, LF after each row; digest stores strict path, every range row compared before counting",
        },
        "actual": {
            "expected_labels": EXPECTED_LABELS, "labels": count, "max_bytes": max_len,
            "disagreements": disagreements, "minimum_disagreement_by_length_bytes_label": None if smallest is None else smallest[1],
            "prefix_pairs": count // 2, "prefix_disagreements": prefix_disagreements,
            "character_gate": dict(total_gate), "token_scan": dict(total_lexer),
            "fixture_expectations_matched": sum(ok for ok, _, _ in observed.values()),
            "fixture_expectations_planned": 2 * len(specs), "fixture_expectations_missing": missing,
            "mutant_trials": mutations_run,
            "mutant_trials_differing": sum(e.get("detected", False) for mut in mutants.values() for e in mut.values()),
            "model_changes_detected": sum(any(e.get("detected") for e in mut.values()) for mut in mutants.values()),
            "prediction_failures": failures,
        },
        "families": families,
        "fixtures_actual": targeted,
        "mutation_trials": mutants,
        "descriptor_metadata": descriptors,
    }
    with args.out.open("w", encoding="utf-8", newline="\n") as out_file:
        json.dump(out, out_file, sort_keys=True, indent=2, ensure_ascii=True)
        out_file.write("\n")
    print(json.dumps({"status":status, **out["actual"]}, sort_keys=True))
    return 0 if status == "MODEL AGREEMENT" else 1


if __name__ == "__main__":
    sys.exit(main())

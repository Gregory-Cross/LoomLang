#!/usr/bin/env python3
"""Bounded local-frame grammar/model comparison. No repository imports or execution."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import resource
import sys

MIB = 1024 * 1024
MAX_LABELS = 114_000
MAX_BYTES = 64
MAX_CHILDREN = 10
CLASSES = ("ok", "Malformed_frame", "Reserved_sequence", "Unknown_kind")
# These are mathematical content keys for the *model*, not pointers or store identifiers.
NONE = ("none",)
SEVEN = ("natural", 7)
INITIAL = (SEVEN, NONE)
SEED = frozenset(INITIAL)
EVENTS = (
    "decimal.parse", "decimal.fold", "natural.construct", "tuple.construct",
    "tuple.snapshot", "intern.candidate", "intern.lookup", "intern.insert",
)
N_LANGUAGE = re.compile(rb"N(0|[1-9][0-9]*)\n")
T_LANGUAGE = re.compile(rb"T(0|[1-9][0-9]*)\n")
RESERVATION_LANGUAGE = re.compile(rb"S[\x00-\xff]*")
UNKNOWN_LANGUAGE = re.compile(rb"[^NOTS][\x00-\xff]*")
N_PARSER_GATE_LANGUAGE = re.compile(rb"N(?:[\x00-\xff]|[^0][\x00-\xff]+)\n")
OK, BAD, RESERVED, UNKNOWN = CLASSES


class Capped(Exception):
    pass


def need(condition, detail):
    if not condition:
        raise AssertionError(detail)


def natural_content(n):
    return "natural", n


def tuple_content(children):
    return "tuple", tuple(children)


def child_content(names):
    if any(name not in ("none", 7) for name in names):
        raise ValueError("Synthetic children are restricted to none and seven")
    return tuple(NONE if name == "none" else SEVEN for name in names)


def natural_decimal_model(payload, events):
    # Two passes: no arithmetic result is constructed when any byte is invalid.
    events.append("decimal.parse")
    if not payload or any(byte < 48 or byte > 57 for byte in payload):
        return None
    events.append("decimal.fold")
    value = 0
    for byte in payload:
        value = 10 * value + byte - 48
    return value


def encode_local(value):
    kind = value[0]
    if kind == "none":
        return b"O\n"
    if kind == "natural":
        return b"N" + str(value[1]).encode("ascii") + b"\n"
    return b"T" + str(len(value[1])).encode("ascii") + b"\n"


class Store:
    """Observe calls separately from membership, abstracting the index by content."""
    def __init__(self):
        self.nodes = set(INITIAL)
        self.events = []

    def snapshot(self):
        return tuple(sorted(self.nodes))

    def lookup(self, value):
        self.events.append("intern.lookup")
        return value in self.nodes

    def intern(self, value):
        self.events.append("intern.candidate")
        if not self.lookup(value):
            self.events.append("intern.insert")
            self.nodes.add(value)
        return value

    def natural(self, n):
        self.events.append("natural.construct")
        return self.intern(natural_content(n))

    def tuple(self, children):
        self.events.extend(("tuple.construct", "tuple.snapshot"))
        return self.intern(tuple_content(children))


def branch_decode(data, children, store, change=None):
    """Ordered branches transcribed from value.ml:116–133; optional synthetic changes."""
    if change == "crlf" and data.endswith(b"\r\n"):
        data = data[:-2] + b"\n"
    length, width = len(data), len(children)
    if not length:
        return BAD, None
    tag = data[0]
    if tag == 83:  # S
        if change == "reserved-precedence" and data[-1] != 10:
            return BAD, None
        if change == "lookup-refusal":
            store.lookup(NONE)
        return RESERVED, None
    if tag == 79:  # O
        permitted = data == b"O\n"
        if change == "trailing-data":
            permitted = data.startswith(b"O\n")
        return (OK, NONE) if width == 0 and permitted else (BAD, None)
    if tag == 84:  # T
        permitted = data == b"T" + str(width).encode("ascii") + b"\n"
        if change in ("tuple-leading-zero", "wrong-width") and data[-1] == 10:
            numeral = data[1:-1]
            if numeral and all(48 <= byte <= 57 for byte in numeral):
                if change == "tuple-leading-zero":
                    permitted |= int(numeral) == width
                elif len(numeral) == 1 or numeral[0] != 48:
                    permitted = True
        if not permitted:
            return BAD, None
        return OK, store.tuple(children[::-1] if change == "reverse-children" else children)
    if tag == 78:  # N
        if change == "construct-refusal" and length < 3:
            store.natural(7)  # preseeded, so there is a lookup and no insertion
        if width != 0 or length < 3 or data[-1] != 10:
            return BAD, None
        if length > 3 and data[1] == 48 and change != "natural-leading-zero":
            return BAD, None
        payload = data[1:-1]
        if change == "embedded-nul":
            payload = payload.replace(b"\0", b"")
        n = natural_decimal_model(payload, store.events)
        return (BAD, None) if n is None else (OK, store.natural(n))
    return UNKNOWN, None


def recognize_language(data, children):
    """Whole-byte languages: no extraction of state from the branch decoder."""
    if RESERVATION_LANGUAGE.fullmatch(data):
        return RESERVED, None
    if UNKNOWN_LANGUAGE.fullmatch(data):
        return UNKNOWN, None
    if not children and data == b"O\n":
        return OK, NONE
    natural = N_LANGUAGE.fullmatch(data)
    if natural is not None and len(children) == 0:
        return OK, ("natural", int(natural[1]))
    width = T_LANGUAGE.fullmatch(data)
    if width is not None and int(width[1]) == len(children):
        return OK, ("tuple", children)
    return BAD, None


def modeled_call(data, children, store, change=None):
    before = store.snapshot()
    store.events.clear()
    status, content = branch_decode(data, children, store, change)
    after = store.snapshot()
    return {
        "class": status,
        "trace": tuple(store.events),
        "content": content,
        "encoded_hex": None if content is None else encode_local(content).hex(),
        "counts": (len(before), len(after)),
        "members_before": before,
        "members_after": after,
    }


def expected_call(data, children, recognized, before):
    status, content = recognized
    trace = []
    new_members = before
    if len(children) == 0 and N_PARSER_GATE_LANGUAGE.fullmatch(data):
        trace.append("decimal.parse")
    if status == OK and content[0] in ("natural", "tuple"):
        trace += ["decimal.fold", "natural.construct"] if content[0] == "natural" else [
            "tuple.construct", "tuple.snapshot"]
        trace += ["intern.candidate", "intern.lookup"]
        if content not in before:
            trace.append("intern.insert")
            new_members = before | {content}
    return {
        "class": status,
        "trace": tuple(trace),
        "content": content,
        "encoded_hex": data.hex() if status == OK else None,
        "counts": (len(before), len(new_members)),
        "members_before": tuple(sorted(before)),
        "members_after": tuple(sorted(new_members)),
    }


def encoding_variants(data):
    return {
        "original": data,
        "minus-lf": data[:-1],
        "extra-lf": data + b"\n",
        "crlf": data[:-1] + b"\r\n",
        "leading-zero": data[:1] + b"0" + data[1:],
        "append-nul": data + b"\0",
    }


def cases(fixture, alphabet, child_vectors):
    for length in range(fixture["alphabet_max_length"] + 1):
        for bytes_ in product(alphabet, repeat=length):
            header = bytes(bytes_)
            for i, children in enumerate(child_vectors):
                yield "alphabet", f"alphabet/{length}/{header.hex()}/{i}", header, children
    lo, hi = fixture["first_byte_interval_inclusive"]
    for first in range(lo, hi + 1):
        yield "first-byte", f"first-byte/{first:02x}", bytes([first]) + bytes.fromhex(
            fixture["first_byte_suffix_hex"]), ()
    for tag, nums in (("N", fixture["natural_decimal"]), ("T", fixture["tuple_widths_all_none"])):
        for numeral in nums:
            header = f"{tag}{numeral}\n".encode("ascii")
            children = (NONE,) * numeral if tag == "T" else ()
            variants = encoding_variants(header)
            for variant in fixture["canonical_variant_order"]:
                yield "canonical", f"canonical/{tag}/{numeral}/{variant}", variants[variant], children


def bump_counts(counter, status):
    counter["labels"] += 1
    counter[status] += 1


def classes(counter):
    return {name: counter[name] for name in ("labels", *CLASSES)}


def events(counter):
    return {name: counter[name] for name in EVENTS}


def record_family():
    return {
        "counts": Counter(), "digest": sha256(), "lengths": defaultdict(Counter),
        "first_bytes": defaultdict(Counter), "first_trace": Counter(), "repeat_trace": Counter(),
        "ok_by_carrier": Counter(), "duplicate_labels": 0, "refusals_with_parser_call": 0,
        "max_header_bytes": 0, "max_children": 0,
    }


def digest_bytes(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n").encode("utf-8")


def summary(f):
    return {
        **classes(f["counts"]),
        "ordered_result_sha256": f["digest"].hexdigest(),
        "classes_by_length": {k: classes(v) for k, v in f["lengths"].items()},
        "classes_by_first_byte_hex": {k: classes(v) for k, v in f["first_bytes"].items()},
        "first_trace_totals": events(f["first_trace"]),
        "repeat_trace_totals": events(f["repeat_trace"]),
        "success_carriers": {name: f["ok_by_carrier"][name] for name in ("natural", "tuple", "none")},
        "refusals_with_first_decimal_parse": f["refusals_with_parser_call"],
        "labels_repeating_an_earlier_byte_children_pair": f["duplicate_labels"],
        "observed_max_header_bytes": f["max_header_bytes"],
        "observed_max_supplied_children": f["max_children"],
    }


def track(f, data, children, actual, repeat, duplicate, serialized):
    status = actual["class"]
    bump_counts(f["counts"], status)
    bump_counts(f["lengths"][str(len(data))], status)
    bump_counts(f["first_bytes"][data[:1].hex() or "empty"], status)
    f["digest"].update(serialized)
    f["first_trace"].update(actual["trace"])
    if repeat is not None:
        f["repeat_trace"].update(repeat["trace"])
        f["ok_by_carrier"][actual["content"][0]] += 1
    if status != OK and "decimal.parse" in actual["trace"]:
        f["refusals_with_parser_call"] += 1
    f["duplicate_labels"] += int(duplicate)
    f["max_header_bytes"] = max(f["max_header_bytes"], len(data))
    f["max_children"] = max(f["max_children"], len(children))


def check_change(change, data, children, row):
    clean = row["first"]
    changed = modeled_call(data, children, Store(), change["name"])
    why = change["expect"]
    need(changed["class"] == change["changed_class"], (change, changed))
    if why == "class":
        detected = clean["class"] != changed["class"]
    elif why == "order":
        detected = (
            clean["class"] == changed["class"] == OK
            and clean["encoded_hex"] == changed["encoded_hex"] == data.hex()
            and clean["content"][1] == children
            and changed["content"][1] == children[::-1] != children
        )
    else:
        detected = all(clean[key] == changed[key] for key in (
            "class", "content", "encoded_hex", "counts", "members_before", "members_after"))
        need(not clean["trace"], ("clean refusal unexpectedly visited operations", change, clean))
        detected &= changed["trace"] == (
            ("natural.construct", "intern.candidate", "intern.lookup")
            if why == "construction" else ("intern.lookup",))
    need(detected, ("change not detected by its named effect", change, row, changed))
    return {
        "class": why,
        "status": "DETECTED",
        "label": row["label"],
        "header_hex": data.hex(),
        "children": children,
        "clean": clean,
        "changed": changed,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixtures", type=Path, default=Path("FIXTURES.json"))
    parser.add_argument("--output", type=Path, default=Path("HEADERS.json"))
    args = parser.parse_args()
    address_space = resource.getrlimit(resource.RLIMIT_AS)
    if address_space[0] == resource.RLIM_INFINITY or address_space[0] > 1024 * MIB:
        raise Capped("A shell address-space ceiling at or below 1 GiB is required")
    with args.fixtures.open("rb") as handle:
        raw_config = handle.read(16_384 + 1)
    if len(raw_config) > 16_384:
        raise Capped("Fixture configuration exceeds 16 KiB")
    fixture = json.loads(raw_config)
    alphabet = tuple(bytes.fromhex(item)[0] for item in fixture["alphabet_hex"])
    vectors = tuple(child_content(names) for names in fixture["children_in_order"])
    need(len(alphabet) == len(set(alphabet)) == 12 and len(vectors) == len(set(vectors)) == 5,
         "Unexpected fixture alphabet or child roster")
    need(fixture["alphabet_max_length"] == 4 and fixture["first_byte_interval_inclusive"] == [0, 255],
         "Unexpected fixture domain")
    vocab = frozenset(alphabet)
    supplemental_seen = set()
    changes_by_case = defaultdict(list)
    for change in fixture["changes"]:
        changes_by_case[(bytes.fromhex(change["header_hex"]), child_content(change["children"]))].append(change)
    changes_seen = {}
    result_families = {family: record_family() for family in ("alphabet", "first-byte", "canonical")}
    total = record_family()
    smallest = {}
    contrast_row = None
    contrast_hex = fixture["standalone_decimal"]["header_hex"]
    mutation_calls = 0
    for ordinal, (family, label, data, children) in enumerate(cases(fixture, alphabet, vectors), 1):
        if ordinal >= MAX_LABELS or len(data) > MAX_BYTES or len(children) > MAX_CHILDREN:
            raise Capped(f"Limit reached at label {ordinal}: {len(data)} bytes, {len(children)} children")
        recognized = recognize_language(data, children)
        store = Store()
        actual = modeled_call(data, children, store)
        predicted = expected_call(data, children, recognized, SEED)
        need(actual == predicted, (label, predicted, actual))
        repeat = None
        if recognized[0] == OK:
            repeat = modeled_call(data, children, store)
            expected_repeat = expected_call(data, children, recognized, SEED | {recognized[1]})
            need(repeat == expected_repeat, (label, expected_repeat, repeat))
            need(repeat["counts"][0] == repeat["counts"][1], (label, repeat))
        row = {
            "label": label,
            "header_hex": data.hex(),
            "children": children,
            "first": actual,
            "repeat": repeat,
        }
        rank = (len(data), len(children), data, vectors.index(children) if children in vectors else 5, ordinal)
        witness_key = recognized[1][0] + "_ok" if recognized[0] == OK else recognized[0]
        if witness_key not in smallest or rank < smallest[witness_key][0]:
            smallest[witness_key] = (rank, row)
        if data.hex() == contrast_hex and not children and contrast_row is None:
            contrast_row = row
        if family == "alphabet":
            duplicate = False
            for change in changes_by_case.get((data, children), ()):
                need(change["name"] not in changes_seen, ("duplicate change", change))
                changes_seen[change["name"]] = check_change(change, data, children, row)
                mutation_calls += 1
        else:
            key = (data, children)
            in_alphabet_family = (
                len(data) <= fixture["alphabet_max_length"]
                and all(byte in vocab for byte in data)
                and children in vectors
            )
            duplicate = in_alphabet_family or key in supplemental_seen
            supplemental_seen.add(key)
        serialized = digest_bytes(row)
        track(result_families[family], data, children, actual, repeat, duplicate, serialized)
        track(total, data, children, actual, repeat, duplicate, serialized)

    need(set(changes_seen) == {change["name"] for change in fixture["changes"]}, "Missing change witness")
    need(contrast_row is not None, "Missing direct decimal/header contrast")
    sample = fixture["standalone_decimal"]
    decimal_trace = []
    decimal = natural_decimal_model(bytes.fromhex(sample["payload_hex"]), decimal_trace)
    decimal_hex = str(decimal).encode("ascii").hex()
    need(decimal == 0 and decimal_hex == sample["canonical_decimal_hex"], ("standalone decimal", decimal))
    need(contrast_row["first"]["class"] == BAD and contrast_row["first"]["trace"] == (),
         ("leading zero frame wasn't refused before parsing", contrast_row))
    expected_counts = {
        "alphabet": (113105, 22, 28258, 9425, 75400),
        "first-byte": (256, 1, 2, 1, 252),
        "canonical": (66, 11, 55, 0, 0),
    }
    for family, expected in expected_counts.items():
        observed = classes(result_families[family]["counts"])
        need(tuple(observed.values()) == expected, (family, expected, observed))
    need(total["counts"]["labels"] == 113427 and total["duplicate_labels"] == 44,
         ("label/accounting counts", classes(total["counts"]), total["duplicate_labels"]))
    need(total["max_header_bytes"] == 22 and total["max_children"] == 10, "unexpected observed bounds")
    need(events(total["first_trace"]) == dict(zip(EVENTS, (160, 22, 22, 10, 10, 32, 32, 32))),
         ("first operation ledger", events(total["first_trace"])))
    need(events(total["repeat_trace"]) == dict(zip(EVENTS, (22, 22, 22, 10, 10, 32, 32, 0))),
         ("repeat operation ledger", events(total["repeat_trace"])))
    need(total["refusals_with_parser_call"] == 138, "unexpected parser calls on refusal")
    artifact = {
        "schema": "DOT-0153.synthetic-local-header-audit.v1",
        "scope": "Python standard library model-vs-model; no OCaml execution",
        "verdict": "PASS",
        "caps": {
            "labels": MAX_LABELS, "bytes_per_label": MAX_BYTES, "children_per_label": MAX_CHILDREN,
            "address_space_bytes": address_space[0], "cap_reached": False,
        },
        "ordering": {
            "family_order": ["alphabet", "first-byte", "canonical"],
            "alphabet": "Increasing length, fixture alphabet product order, then fixture child roster order",
            "first_byte": "Ascending numeric byte; LF and zero children",
            "canonical": "Fixture natural values then fixture tuple widths, in variant order",
            "digest": "SHA-256 of ordered compact sorted-key JSON row bytes, ASCII-escaped UTF-8 + LF each row; no concatenation separators beyond LF",
            "row_schema": "label,header_hex,children,first,repeat; observations carry class,trace,content,encoded_hex,counts,members_before,members_after",
        },
        "families": {name: summary(f) for name, f in result_families.items()},
        "total": summary(total),
        "execution_counts": {
            "recognizer_label_calls": total["counts"]["labels"],
            "clean_first_decodes": total["counts"]["labels"],
            "clean_repeat_decodes": total["counts"][OK],
            "difference_model_decodes_on_existing_labels": mutation_calls,
            "standalone_decimal_calls": 1,
            "branch_decoder_total_all_phases": total["counts"]["labels"] + total["counts"][OK] + mutation_calls,
        },
        "smallest_witness_rank": "Header length, supplied child count, unsigned bytes lexicographically, child roster order, then stream ordinal",
        "smallest_witnesses": {key: pair[1] for key, pair in smallest.items()},
        "change_detections": changes_seen,
        "natural_leading_zero_contrast": {
            "standalone_decimal": {
                "input_hex": sample["payload_hex"], "content": decimal,
                "canonical_decimal_hex": decimal_hex, "trace": decimal_trace,
            },
            "local_frame": contrast_row,
        },
    }
    args.output.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print("PASS", json.dumps(artifact["execution_counts"], sort_keys=True))
    for family, stats in result_families.items():
        print(family, json.dumps(classes(stats["counts"]), sort_keys=True), stats["digest"].hexdigest())
    print("all", total["digest"].hexdigest(), "max_bytes", total["max_header_bytes"],
          "max_children", total["max_children"])
    print("changes_detected", len(changes_seen), "cap_reached=false")


if __name__ == "__main__":
    try:
        main()
    except Capped as error:
        print(f"CAPPED: {error}", file=sys.stderr)
        sys.exit(2)

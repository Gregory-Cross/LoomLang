#!/usr/bin/env python3
"""Finite standalone author check, not an import, build or execution of Loom."""
import argparse
from collections import deque
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import resource
import sys

MAX_NODES, MAX_FIELDS, MAX_BYTES = 32, 64, 4096
MAX_METADATA_BYTES, AS_LIMIT = 65_536, 1_073_741_824
MAX_OCCURRENCES = MAX_NODES + MAX_FIELDS
LABELS = ("zero", "minimum_minus_one", "minimum", "L_minus_one", "L", "L_plus_one")


class Capped(Exception):
    pass


class Stop(Exception):
    def __init__(self, stage, event, **detail):
        self.stage, self.event, self.detail = stage, event, detail


@dataclass(frozen=True)
class Value:
    kind: str
    decimal: str = ""
    fields: tuple = ()


def load(path):
    with open(path, "rb") as stream:
        data = stream.read(MAX_METADATA_BYTES + 1)
    if len(data) > MAX_METADATA_BYTES:
        raise Capped(f"metadata bytes: {path}")
    return json.loads(data), hashlib.sha256(data).hexdigest()


def make_store(spec):
    """Dense local interner tokens are equivalence keys, not Graph IDs."""
    entries, symbols, tokens = [], {}, {}
    if len(spec) > MAX_NODES:
        raise Capped("fixture catalogue entries")
    if sum(len(row.get("fields", [])) for row in spec.values()) > MAX_FIELDS:
        raise Capped("fixture catalogue field positions")
    for name, row in spec.items():  # fixtures list children before constructors
        kind = row["kind"]
        if kind == "natural":
            digits = row["decimal"]
            assert digits and all("0" <= d <= "9" for d in digits)
            assert len(digits) == 1 or digits[0] != "0"
            value = Value(kind, decimal=digits)
        elif kind == "none":
            value = Value(kind)
        else:
            assert kind == "tuple"
            value = Value(kind, fields=tuple(tokens[slot] for slot in row["fields"]))
        if value not in symbols:
            symbols[value] = len(entries)
            entries.append(value)
        tokens[name] = symbols[value]
    return tuple(entries), tokens


def independent_path_oracle(store, root):
    """Unfold into paths, find least path per content, and encode with json."""
    occurrences = []

    def unfold(token, path):
        if len(occurrences) == MAX_OCCURRENCES:
            raise Capped("path-oracle occurrences")
        occurrences.append((path, token))
        fields = store[token].fields
        for i in reversed(range(len(fields))):  # not the desired ID traversal
            unfold(fields[i], path + (i,))

    unfold(root, ())
    first = {}
    for path, token in sorted(occurrences):
        first.setdefault(token, path)
    ids = {token: str(i) for i, token in enumerate(first)}
    rows = []
    count_fields = 0
    predicted_length = 23 + len(first) - 1
    for token, id_text in ids.items():
        v = store[token]
        row = {"id": id_text, "kind": v.kind}
        if v.kind == "tuple":
            references = [ids[child] for child in v.fields]
            row["fields"] = references
            count_fields += len(references)
            predicted_length += (36 + len(id_text)
                                 + sum(len(ref) + 2 for ref in references)
                                 + max(0, len(references) - 1))
        elif v.kind == "natural":
            row["decimal"] = v.decimal
            predicted_length += 39 + len(id_text) + len(v.decimal)
        else:
            assert v.kind == "none"
            predicted_length += 23 + len(id_text)
        rows.append(row)
    if len(rows) > MAX_NODES or count_fields > MAX_FIELDS or predicted_length > MAX_BYTES:
        raise Capped("path-oracle nodes, fields or bytes")
    payload = json.dumps({"root": "0", "nodes": rows}, separators=(",", ":")).encode("utf-8")
    assert len(payload) == predicted_length
    return first, count_fields, payload, len(occurrences)


def graph(store, root, ceiling, mode="source"):
    """Source-shaped model: discover first, then append one source chunk at a time."""
    assert 0 <= ceiling <= MAX_BYTES
    output, ids, order = bytearray(), {}, []
    counts = {"new_node": 0, "field": 0}

    def count(event, path):
        maximum = MAX_NODES if event == "new_node" else MAX_FIELDS
        if counts[event] == maximum:
            raise Capped("discovery " + event)
        completed = sum(counts.values())
        if completed >= ceiling:
            raise Stop("discovery", event, path=list(path), attempted_count=completed + 1)
        counts[event] += 1

    def emit(chunk, name):
        attempted = len(output) + len(chunk)
        if attempted > MAX_BYTES:
            raise Capped("payload bytes")
        if attempted > ceiling or (mode == "reject_equality" and attempted == ceiling):
            raise Stop("emission", name, chunk_bytes=len(chunk), attempted_bytes=attempted)
        output.extend(chunk)

    def key(token, path):
        return path if mode == "fresh_ids" else token

    def id_bytes(number):
        return b'"' + str(number).encode("ascii") + b'"'

    try:
        pending = deque([("visit", root, (), -1)])
        while pending:
            event, token, path, i = pending.popleft() if mode == "breadth_first" else pending.pop()
            if event == "visit":
                k = key(token, path)
                if k in ids:
                    continue
                count("new_node", path)
                ids[k] = len(order)
                order.append((token, path))
                if mode == "breadth_first":
                    pending.extend(("field", token, path, i) for i in range(len(store[token].fields)))
                elif store[token].fields:
                    pending.append(("field", token, path, 0))
            else:
                child_path = path + (i,)
                count("field", child_path)
                fields = store[token].fields
                if mode != "breadth_first" and i + 1 < len(fields):
                    pending.append(("field", token, path, i + 1))
                pending.append(("visit", fields[i], child_path, -1))

        emit(b'{"root":"0","nodes":[', "graph_open")
        for number, (token, path) in enumerate(order):
            if number > 0:
                emit(b",", "node_separator")
            emit(b'{"id":', "node_open")
            emit(id_bytes(number), "node_id")
            v = store[token]
            if v.kind == "natural":
                emit(b',"kind":"natural","decimal":"', "natural_open")
                emit(v.decimal.encode("ascii"), "decimal")
                emit(b'"', "decimal_close")
            elif v.kind == "none":
                emit(b',"kind":"none"', "none")
            else:
                assert v.kind == "tuple"
                emit(b',"kind":"tuple","fields":[', "tuple_open")
                emitted = set()
                for i, child in enumerate(v.fields):
                    ref = ids[key(child, path + (i,))]
                    if mode == "omit_repeated_fields" and ref in emitted:
                        continue
                    if emitted:
                        emit(b",", "field_separator")
                    emit(id_bytes(ref), "field_id")
                    emitted.add(ref)
                emit(b"]", "tuple_close")
            emit(b"}", "node_close")
        emit(b"]}", "graph_close")
        if mode == "charge_newline":
            emit(b"\n", "transport_lf")
    except Stop as failure:
        stage, failed_event, detail, payload = failure.stage, failure.event, failure.detail, None
    except Capped as failure:
        stage, failed_event, detail, payload = "CAPPED", str(failure), {}, None
    else:
        stage, failed_event, detail, payload = "success", None, {}, bytes(output)
    return {
        "stage": stage,
        "nodes_counted": counts["new_node"],
        "fields_counted": counts["field"],
        "counts_completed": sum(counts.values()),
        "bytes_buffered": len(output),
        "failed_event": failed_event,
        "failure": detail or None,
        "returned_byte_length": None if payload is None else len(payload),
        "payload_utf8": None if payload is None else payload.decode("utf-8"),
    }


def offset(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y),
                None if len(a) == len(b) else min(len(a), len(b)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path, help="write a new JSON file")
    args = p.parse_args()
    assert __debug__, "run without -O"
    memory = resource.getrlimit(resource.RLIMIT_AS)
    assert all(0 < v <= AS_LIMIT for v in memory), f"RLIMIT_AS must be at most {AS_LIMIT} bytes"
    directory = Path(__file__).resolve().parent
    fixtures, fixtures_sha = load(directory / "FIXTURES.json")
    predictions, predictions_sha = load(directory / "PREDICTIONS.json")
    assert len(fixtures["roots"]) == 4 == len(predictions["roots"])
    store, token_of = make_store(fixtures["values"])
    roots, checks, mismatches, controls = {}, [], [], []
    for row in fixtures["roots"]:
        name, term = row["name"], row["term"]
        pred = predictions["roots"][name]
        root = token_of[name]
        first, f, expected, occurrences = independent_path_oracle(store, root)
        assert list(first.items()) == [(token_of[key], tuple(path)) for key, path in pred["ids"]], name
        assert (len(first), f, len(first) + f, len(expected)) == (pred["n"], pred["f"], pred["minimum"], pred["length"])
        assert expected == pred["payload_utf8"].encode("utf-8"), name
        roots[name] = {"term": term, "n": len(first), "f": f, "minimum": len(first) + f,
                       "length": len(expected), "payload_utf8": expected.decode("utf-8"),
                       "unfolded_path_oracle_occurrences": occurrences}
        required_limits = (0, pred["minimum"] - 1, pred["minimum"], len(expected) - 1, len(expected), len(expected) + 1)
        assert len(pred["checks"]) == len(LABELS)
        for i, (label, limit, stage, count, length, event) in enumerate(pred["checks"]):
            assert (label, limit) == (LABELS[i], required_limits[i])
            actual = graph(store, root, limit)
            outcome = (actual["stage"], actual["counts_completed"], actual["bytes_buffered"], actual["failed_event"])
            matches = outcome == (stage, count, length, event)
            payload = actual["payload_utf8"]
            matches &= (payload.encode("utf-8") if payload is not None else None) == (expected if stage == "success" else None)
            if not matches:
                mismatches.append(f"{name}/{label}")
            checks.append({"root": name, "label": label, "limit": limit, "predicted_L": len(expected),
                           "lower_bound": pred["minimum"], "matches": bool(matches), **actual})

    for mode, root_name, ceiling in (
        ("breadth_first", "U", MAX_BYTES),
        ("fresh_ids", "U", MAX_BYTES),
        ("omit_repeated_fields", "U", MAX_BYTES),
        ("charge_newline", "E", roots["E"]["length"]),
        ("reject_equality", "E", roots["E"]["length"]),
    ):
        root = token_of[root_name]
        healthy = graph(store, root, ceiling)
        mutant = graph(store, root, ceiling, mode=mode)
        matched_healthy = healthy["stage"] == "success" and healthy["payload_utf8"] == roots[root_name]["payload_utf8"]
        if mode in {"breadth_first", "fresh_ids", "omit_repeated_fields"}:
            witness = {
                "breadth_first": ["1", "1", "2", "3"],
                "fresh_ids": ["1", "4", "7", "8"],
                "omit_repeated_fields": ["1", "2", "4"],
            }[mode]
            wrong_fields = (json.loads(mutant["payload_utf8"])["nodes"][0]["fields"]
                            if mutant["stage"] == "success" else None)
            caught = matched_healthy and wrong_fields == witness and mutant["payload_utf8"] != healthy["payload_utf8"]
        else:
            failed_event, bytes_buffered, attempted_bytes = (
                ("transport_lf", ceiling, ceiling + 1) if mode == "charge_newline"
                else ("graph_close", ceiling - 2, ceiling)
            )
            caught = (matched_healthy and mutant["stage"] == "emission" and mutant["payload_utf8"] is None
                      and mutant["failed_event"] == failed_event and mutant["bytes_buffered"] == bytes_buffered
                      and mutant["failure"]["attempted_bytes"] == attempted_bytes)
        if not caught:
            mismatches.append(f"control/{mode}")
        a, b = healthy["payload_utf8"], mutant["payload_utf8"]
        first_diff = None if a is None or b is None else offset(a.encode("utf-8"), b.encode("utf-8"))
        controls.append({"mutation": mode, "root": root_name, "limit": ceiling, "caught": caught,
                         "healthy_byte_length": healthy["returned_byte_length"],
                         "first_differing_byte_0_based": first_diff,
                         "healthy": healthy, "mutant": mutant})
    stages = {stage: sum(c["stage"] == stage for c in checks)
              for stage in ("discovery", "emission", "success", "CAPPED")}
    all_renders = checks + [c[k] for c in controls for k in ("healthy", "mutant")]
    summary = {
        "path_oracle_cross_checks": len(roots), "labelled_checks": len(checks), "labelled_stages": stages,
        "mutation_controls": len(controls), "mutants_caught": sum(c["caught"] for c in controls),
        "render_calls": len(all_renders), "capped_render_calls": sum(c["stage"] == "CAPPED" for c in all_renders),
        "max_nodes_counted": max(c["nodes_counted"] for c in all_renders),
        "max_fields_counted": max(c["fields_counted"] for c in all_renders),
        "max_payload_bytes_buffered": max(c["bytes_buffered"] for c in all_renders),
        "mismatches": mismatches,
    }
    result = {"schema": "loom-graph-desk-results/1",
              "bindings": {"FIXTURES.json": fixtures_sha, "PREDICTIONS.json": predictions_sha},
              "limits": {"nodes": MAX_NODES, "fields": MAX_FIELDS, "payload_bytes": MAX_BYTES,
                         "path_oracle_occurrences": MAX_OCCURRENCES, "metadata_bytes": MAX_METADATA_BYTES,
                         "process_address_space_soft": memory[0], "process_address_space_hard": memory[1]},
              "roots": roots, "checks": checks, "controls": controls, "summary": summary}
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(sys.version.splitlines()[0], flush=True)
    print(json.dumps(summary, sort_keys=True), flush=True)
    return bool(mismatches or summary["capped_render_calls"])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Capped as failure:
        print(f"CAPPED: {failure}", file=sys.stderr)
        sys.exit(2)

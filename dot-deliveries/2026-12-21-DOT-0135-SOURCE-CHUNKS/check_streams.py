#!/usr/bin/env python3
"""Reproduce the 49 byte-stream comparisons without importing the forecast or Loom."""

import argparse
import hashlib
import json
import resource
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MEMORY_LIMIT = 1024 * 1024 * 1024
MAX_READS = 8200
CHUNK_BYTES = 8192
ALPHABET = b"ABCDEFGHIJKLMNOPQRSTUVW"
CAPS = {"unlimited": None, "one": (1,), "cycle-3-8191-2": (3, 8191, 2)}


class SimulatedIO(Exception):
    pass


class SimulatedDigest(Exception):
    pass


class FirstDisallowed(Exception):
    pass


class MutantStop(Exception):
    pass


class Capped(Exception):
    pass


class MemoryStream:
    def __init__(self, original, caps, failure):
        self.original = original
        self.caps = caps
        self.failure = failure
        self.position = 0
        self.calls = 0
        self.delivered = bytearray()

    def open(self):
        if self.failure == "open":
            raise SimulatedIO("open", "simulated open failure")

    def input(self, w):
        assert 1 <= w <= CHUNK_BYTES
        if self.calls >= MAX_READS:
            raise Capped
        remaining = len(self.original) - self.position
        step = self.calls
        self.calls += 1
        if (self.failure == "second_read" and self.calls == 2
                or self.failure == "eof_probe" and remaining == 0):
            raise SimulatedIO("read", "simulated read failure")
        n = min(w, remaining)
        if self.caps is not None:
            n = min(n, self.caps[step % len(self.caps)])
        data = self.original[self.position:self.position + n]
        self.position += n
        self.delivered.extend(data)
        assert data or remaining == 0
        return data


def span(data):
    return {"count": len(data), "ascii": bytes(data).decode("ascii")}


def model(spec, mutant=None):
    limit, n_input = spec["ceiling"], spec["length"]
    original = (ALPHABET * ((n_input + len(ALPHABET) - 1) // len(ALPHABET)))[:n_input]
    stream = MemoryStream(original, CAPS[spec["schedule"]], spec["failure"])
    trace = []
    retained = bytearray()
    event_order = ["phase_read", "open_attempt"]
    result = {"outcome": None, "phase": "read", "fault_family": None,
              "reported_source_limit": str(limit), "chunk_bytes": None,
              "initial_buffer_capacity": None, "request_count": 0,
              "last_request": None, "last_response": None, "consumed": None, "retained": None,
              "eof_observed": False, "close_attempts": 0,
              "source_bytes": None, "source_sha256": None, "source_sha256_available": False,
              "digest_attempts": 0, "limit_facts": None, "io_facts": None,
              "first_disallowed": None, "reader_offer": None, "event_order": event_order}
    try:
        stream.open()
        event_order.append("channel_open")
        try:
            chunk = bytearray(CHUNK_BYTES)
            result["chunk_bytes"] = len(chunk)
            result["initial_buffer_capacity"] = min(limit, len(chunk))
            while True:
                size = len(retained)
                left = limit - size
                assert left >= 0
                if mutant == "reject_equality" and left == 0:
                    event_order.append("reject_at_equality")
                    raise MutantStop("mutant_premature_limit")
                if mutant == "no_excess_probe":
                    wanted = min(left, len(chunk))
                    if wanted == 0:
                        # Do not turn a zero-byte request into a claimed true EOF,
                        # or compute a digest on the mutant's assumed prefix.
                        event_order.append("assume_eof_without_excess_probe")
                        raise MutantStop("mutant_eof_without_excess_probe")
                else:
                    wanted = left + 1 if left < len(chunk) else len(chunk)
                if len(trace) >= MAX_READS:
                    raise Capped
                result["last_request"] = wanted
                try:
                    response = stream.input(wanted)
                except SimulatedIO:
                    trace.append(f"{wanted}:E")
                    result["last_response"] = {"kind": "error", "count": None, "ascii": None}
                    event_order.append("read_fault")
                    raise
                got = len(response)
                trace.append(f"{wanted}:{got}")
                result["last_response"] = {"kind": "bytes" if got else "eof", **span(response)}
                chunk[:got] = response
                if got == 0:
                    result["eof_observed"] = True
                    event_order.append("eof_observed")
                    if mutant != "length_after_hash":
                        result["source_bytes"] = str(size)
                        event_order.append("publish_source_bytes")
                    snapshot = bytes(retained)
                    event_order.append("immutable_snapshot")
                    break
                if got > left:
                    # No part of the rejected response is appended.
                    result["limit_facts"] = {"limit": str(limit), "observed_at_least": str(size + left + 1)}
                    result["first_disallowed"] = {"offset": size + left, "value": chunk[left],
                                                  "last_response_index": left}
                    event_order.append("first_disallowed")
                    raise FirstDisallowed
                # Sys.max_string_length is not approached by any selected row.
                retained.extend(chunk[:got])
                if mutant == "short_read_eof" and got < wanted:
                    event_order.append("assume_eof_after_positive_short_read")
                    raise MutantStop("mutant_positive_short_read_as_eof")
        finally:
            event_order.append("close_attempt")
            result["close_attempts"] += 1

        result["digest_attempts"] += 1
        event_order.append("digest_attempt")
        if spec["failure"] == "digest":
            event_order.append("digest_fault")
            raise SimulatedDigest
        # Use standard SHA-256 only after actual EOF of this in-memory stream;
        # do not hash speculative/unfinished data even in a mutation witness.
        assert result["eof_observed"] and stream.position == len(original)
        assert len(snapshot) == stream.position
        result["source_sha256"] = hashlib.sha256(snapshot).hexdigest()
        result["source_sha256_available"] = True
        event_order.append("publish_source_sha256")
        if mutant == "length_after_hash":
            result["source_bytes"] = str(len(snapshot))
            event_order.append("publish_source_bytes")
        result["reader_offer"] = {**span(snapshot), "ceiling": str(limit)}
        result["outcome"] = "reader_handoff"
        event_order.append("reader_handoff")
    except SimulatedIO as exc:
        operation, error_text = exc.args
        result["outcome"] = operation + "_fault"
        result["fault_family"] = "Source_io"
        result["io_facts"] = {"operation": operation, "system_error": error_text}
        if operation == "open":
            event_order.append("open_fault")
        event_order.append("driver_fault")
    except FirstDisallowed:
        result["outcome"] = "source_limit"
        result["fault_family"] = "Source_limit"
        event_order.append("driver_fault")
    except SimulatedDigest:
        result["outcome"] = "digest_fault"
        result["fault_family"] = "Internal_error"
        event_order.append("driver_fault")
    except MutantStop as exc:
        result["outcome"], = exc.args
    except Capped:
        result["outcome"] = "CAPPED"
        event_order.append("read_bound_reached")

    assert len(trace) == stream.calls <= MAX_READS
    result["request_count"] = stream.calls
    result["consumed"] = span(stream.delivered)
    result["retained"] = span(retained)
    return result, trace


def no_duplicate_keys(pairs):
    content = {}
    for k, v in pairs:
        if k in content:
            raise ValueError(f"duplicate JSON key: {k}")
        content[k] = v
    return content


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)


def wire(x):
    # Exact typed comparison for null, bool, integers, decimal strings, and nested records.
    return json.dumps(x, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def differences(expected, actual):
    return sorted(k for k in expected.keys() | actual.keys()
                  if k not in expected or k not in actual or wire(expected[k]) != wire(actual[k]))


def first_divergence(expected, actual):
    for i in range(max(len(expected), len(actual))):
        a = expected[i] if i < len(expected) else None
        b = actual[i] if i < len(actual) else None
        if a != b:
            return {"one_based_read": i + 1, "expected": a, "modelled": b}
    return None


def validate_fixtures(raw):
    assert raw["schema"] == "loom-dot-0135-fixtures/1"
    assert raw["read_bound"] == MAX_READS
    assert raw["schedule_caps"] == {k: list(v) if v is not None else None for k, v in CAPS.items()}
    rows = raw["rows"]
    assert len(rows) == 49 and len({r["id"] for r in rows}) == 49
    axes = {"below": -1, "equal": 0, "above": 1}
    wanted = {(L, p, max(0, L + off), c, None)
              for c in CAPS for L in (0, 1, 8191, 8192, 8193) for p, off in axes.items()}
    wanted |= {(8192, "equal", 8192, "one", f) for f in ("open", "second_read", "eof_probe", "digest")}
    assert {(r["ceiling"], r["position"], r["length"], r["schedule"], r["failure"]) for r in rows} == wanted
    for r in rows:
        tag = (f"fail-{r['failure']}" if r["failure"] is not None else f"{r['position']}-{r['schedule']}")
        assert r["id"] == f"L{r['ceiling']:05}-{tag}"
    return rows


def no_prefix_identity(observed):
    if not observed["eof_observed"]:
        assert observed["source_bytes"] is None
        assert observed["source_sha256"] is None and not observed["source_sha256_available"]
        assert observed["digest_attempts"] == 0 and observed["reader_offer"] is None
    if observed["source_sha256"] is not None:
        assert observed["eof_observed"] and observed["source_sha256_available"]
        assert observed["retained"] == observed["consumed"]
        assert observed["source_bytes"] == str(observed["retained"]["count"])
        assert observed["reader_offer"] is not None
    if observed["reader_offer"] is not None:
        assert observed["source_sha256"] is not None
        assert {k: v for k, v in observed["reader_offer"].items() if k != "ceiling"} == observed["retained"]


class BytePool:
    def __init__(self):
        self.entries = []
        self.lookup = {}

    def record(self, x):
        if not isinstance(x, dict):
            return x
        view = {}
        for k, v in x.items():
            if k != "ascii":
                view[k] = self.record(v)
            elif v is None:
                view["ascii_ref"] = None
            else:
                if v not in self.lookup:
                    self.lookup[v] = len(self.entries)
                    self.entries.append({"ref": self.lookup[v], "length": len(v), "ascii": v})
                view["ascii_ref"] = self.lookup[v]
        return view


def replay():
    rows = validate_fixtures(read_json("FIXTURES.json"))
    raw = read_json("PREDICTIONS.json")
    assert raw["schema"] == "loom-dot-0135-arithmetic-forecasts/1"
    assert [p["id"] for p in raw["rows"]] == [r["id"] for r in rows]
    predictions = {p["id"]: p for p in raw["rows"]}
    pool = BytePool()
    comparisons = []
    for spec in rows:
        p = predictions[spec["id"]]
        expected = p["observation"]
        expected_trace = p["read_trace"].split(",") if p["read_trace"] else []
        assert 0 <= len(expected_trace) == expected["request_count"] <= MAX_READS
        actual, trace = model(spec)
        no_prefix_identity(actual)
        fields = differences(expected, actual)
        divergence = first_divergence(expected_trace, trace)
        compared = min(len(expected_trace), len(trace))
        comparisons.append({"fixture": spec, "all_fields_equal": not fields,
                            "differing_fields": fields, "full_trace_equal": divergence is None,
                            "request_response_pairs_compared": compared,
                            "first_trace_difference": divergence,
                            "predicted": pool.record(expected), "modelled": pool.record(actual)})

    targets = (
        ("short_read_eof", "L00001-equal-one", "mutant_positive_short_read_as_eof", "eof_observed", 2),
        ("reject_equality", "L00000-equal-unlimited", "mutant_premature_limit", "source_bytes", 1),
        ("no_excess_probe", "L00000-above-unlimited", "mutant_eof_without_excess_probe", "first_disallowed", 1),
        ("length_after_hash", "L08192-fail-digest", "digest_fault", "source_bytes", None),
    )
    by_id = {r["id"]: r for r in rows}
    witnesses = []
    for mutation, case, terminal, field, at_read in targets:
        pred = predictions[case]
        expected = pred["observation"]
        actual, trace = model(by_id[case], mutant=mutation)
        no_prefix_identity(actual)
        fields = differences(expected, actual)
        divergence = first_divergence(pred["read_trace"].split(","), trace)
        detected = (actual["outcome"] == terminal and field in fields
                    and (divergence["one_based_read"] if divergence else None) == at_read)
        witnesses.append({"mutation": mutation, "fixture_id": case, "detected": detected,
                          "required_changed_field": field, "differing_fields": fields,
                          "first_trace_difference": divergence,
                          "predicted": pool.record(expected), "modelled_mutant": pool.record(actual)})

    running = [x["modelled"] for x in comparisons]
    stats = {
        "comparisons": len(comparisons), "baseline_cases": sum(x["failure"] is None for x in rows),
        "simulated_failure_cases": sum(x["failure"] is not None for x in rows),
        "matching_all_fields_and_full_trace": sum(c["all_fields_equal"] and c["full_trace_equal"] for c in comparisons),
        "request_response_pairs_compared": sum(c["request_response_pairs_compared"] for c in comparisons),
        "baseline_and_simulated_failure_read_attempts": sum(x["request_count"] for x in running),
        "max_read_attempts_in_one_comparison": max(x["request_count"] for x in running),
        "handoffs": sum(x["reader_offer"] is not None for x in running),
        "source_limit_stops": sum(x["outcome"] == "source_limit" for x in running),
        "eof_observed": sum(x["eof_observed"] for x in running),
        "close_attempts": sum(x["close_attempts"] for x in running),
        "present_source_counts": sum(x["source_bytes"] is not None for x in running),
        "present_zero_source_counts": sum(x["source_bytes"] == "0" for x in running),
        "present_source_sha256s": sum(x["source_sha256_available"] for x in running),
        "digest_attempts": sum(x["digest_attempts"] for x in running),
        "read_cap_outcomes": sum(x["outcome"] == "CAPPED" for x in running),
        "mutation_witnesses_detected": sum(w["detected"] for w in witnesses),
        "mutation_witnesses": len(witnesses),
        "mutation_read_attempts": sum(w["modelled_mutant"]["request_count"] for w in witnesses),
        "prefix_identity_outcomes": sum(not x["eof_observed"] and (x["source_bytes"] is not None
                                        or x["source_sha256_available"] or x["reader_offer"] is not None)
                                        for x in running),
    }
    return {"schema": "loom-dot-0135-source-streams/1", "read_bound_per_case": MAX_READS,
            "standing": "Synthetic author evidence; no Loom, OS fault, or reader execution.",
            "byte_pool_encoding": "ascii_ref indexes exact ASCII bytes in byte_pool; null is absent, not empty.",
            "trace_comparison": "Every predicted request/response pair was compared; traces are in PREDICTIONS.json.",
            "counts": stats, "comparisons": comparisons, "mutation_witnesses": witnesses,
            "byte_pool": pool.entries}


def main():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    ceiling = MEMORY_LIMIT if soft == resource.RLIM_INFINITY else min(MEMORY_LIMIT, soft)
    resource.setrlimit(resource.RLIMIT_AS, (ceiling, hard))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="recompute and compare the saved STREAMS.json without writing")
    args = parser.parse_args()
    evidence = replay()
    serialized = json.dumps(evidence, indent=2, ensure_ascii=True) + "\n"
    if args.verify:
        assert (ROOT / "STREAMS.json").read_bytes() == serialized.encode("utf-8"), "saved evidence drift"
    else:
        with (ROOT / "STREAMS.json").open("w", encoding="utf-8", newline="\n") as out:
            out.write(serialized)
    counts = evidence["counts"]
    print(wire(counts))
    assert counts["read_cap_outcomes"] == counts["prefix_identity_outcomes"] == 0
    assert counts["comparisons"] == counts["matching_all_fields_and_full_trace"] == 49
    assert counts["mutation_witnesses"] == counts["mutation_witnesses_detected"] == 4
    print("PASS synthetic comparisons only" + ("; saved evidence byte-identical" if args.verify else ""))


if __name__ == "__main__":
    main()

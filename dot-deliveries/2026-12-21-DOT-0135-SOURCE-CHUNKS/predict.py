#!/usr/bin/env python3
"""Independent arithmetic forecast. No simulated stream or buffer loop."""

import hashlib
import json
import resource
from pathlib import Path


MAX_MEMORY = 1 << 30
CHUNK = 8192
READ_BOUND = 8200
ROOT = Path(__file__).resolve().parent
SCHEDULES = ("unlimited", "one", "cycle-3-8191-2")


def fixture_rows():
    rows = []
    for limit in (0, 1, 8191, 8192, 8193):
        for position, length in (("below", max(0, limit - 1)), ("equal", limit),
                                 ("above", limit + 1)):
            for schedule in SCHEDULES:
                rows.append({"id": f"L{limit:05}-{position}-{schedule}", "ceiling": limit,
                             "length": length, "position": position,
                             "schedule": schedule, "failure": None})
    for failure in ("open", "second_read", "eof_probe", "digest"):
        rows.append({"id": f"L08192-fail-{failure}", "ceiling": 8192, "length": 8192,
                     "position": "equal", "schedule": "one", "failure": failure})
    return rows


def capacity_after(k, schedule):
    """Cumulative uncropped capacity of k calls with positive responses."""
    if schedule == "unlimited":
        return k * 8192
    if schedule == "one":
        return k
    periods, tail = divmod(k, 3)
    return 8196 * periods + (0, 3, 8194)[tail]


def cover(horizon, schedule):
    """The least k with capacity_after(k) >= horizon, in closed form."""
    if horizon == 0:
        return 0
    if schedule == "unlimited":
        return (horizon + 8191) // 8192
    if schedule == "one":
        return horizon
    periods, j = divmod(horizon - 1, 8196)
    return 3 * periods + (1 if j < 3 else 2 if j < 8194 else 3)


def forecast(spec):
    L, N = spec["ceiling"], spec["length"]
    schedule, failure = spec["schedule"], spec["failure"]
    original = bytes(65 + i % 23 for i in range(N))
    H = min(N, L + 1)
    k = cover(H, schedule)
    assert (k == 0 and H == 0) or capacity_after(k - 1, schedule) < H <= capacity_after(k, schedule)
    open_ok = failure != "open"
    oversize = N > L
    read_fault = failure in ("second_read", "eof_probe")
    saw_eof = open_ok and not oversize and not read_fault

    n_calls = ((0 if failure == "open" else 2) if failure in ("open", "second_read")
               else k + (not oversize))
    assert 0 <= n_calls <= READ_BOUND
    event_order = ["phase_read", "open_attempt"]
    limit_facts = io_facts = first_disallowed = digest = reader_offer = None
    count = None
    family = None
    digest_attempts = 0
    if not open_ok:
        consumed = retained = 0
        family = "Source_io"
        terminal = "open_fault"
        io_facts = {"operation": "open", "system_error": "simulated open failure"}
        event_order += ["open_fault", "driver_fault"]
    elif read_fault:
        consumed = retained = 1 if failure == "second_read" else N
        family = "Source_io"
        terminal = "read_fault"
        io_facts = {"operation": "read", "system_error": "simulated read failure"}
        event_order += ["channel_open", "read_fault", "close_attempt", "driver_fault"]
    elif oversize:
        consumed, retained = H, capacity_after(k - 1, schedule)
        terminal = "source_limit"
        family = "Source_limit"
        limit_facts = {"limit": str(L), "observed_at_least": str(L + 1)}
        first_disallowed = {"offset": L, "value": original[L], "last_response_index": L - retained}
        event_order += ["channel_open", "first_disallowed", "close_attempt", "driver_fault"]
    else:
        consumed = retained = N
        count = str(N)
        digest_attempts = 1
        event_order += ["channel_open", "eof_observed", "publish_source_bytes", "immutable_snapshot",
                        "close_attempt", "digest_attempt"]
        if failure == "digest":
            terminal = "digest_fault"
            family = "Internal_error"  # By the chosen simulation's generic exception premise.
            event_order += ["digest_fault", "driver_fault"]
        else:
            terminal = "reader_handoff"
            digest = hashlib.sha256(original).hexdigest()
            reader_offer = {"count": N, "ascii": original.decode("ascii"), "ceiling": str(L)}
            event_order += ["publish_source_sha256", "reader_handoff"]

    # This trace is a pointwise function of k, H and the closed-form schedule,
    # not an evolution of cursor, buffer, EOF or publication state.
    trace = []
    for i in range(1, n_calls + 1):
        before = min(H, capacity_after(i - 1, schedule))
        request = min(CHUNK, L - before + 1)
        amount = min(H, capacity_after(i, schedule)) - before
        token = "E" if read_fault and i == n_calls else str(amount)
        trace.append(f"{request}:{token}")

    if not trace:
        last_request = last = None
    else:
        last_request = int(trace[-1].partition(":")[0])
        if read_fault:
            last = {"kind": "error", "count": None, "ascii": None}
        elif saw_eof:
            last = {"kind": "eof", "count": 0, "ascii": ""}
        else:
            tail = original[retained:consumed]
            last = {"kind": "bytes", "count": len(tail), "ascii": tail.decode("ascii")}

    observation = {"outcome": terminal, "phase": "read", "fault_family": family,
                   "reported_source_limit": str(L), "chunk_bytes": CHUNK if open_ok else None,
                   "initial_buffer_capacity": min(L, CHUNK) if open_ok else None,
                   "request_count": n_calls, "last_request": last_request, "last_response": last,
                   "consumed": {"count": consumed, "ascii": original[:consumed].decode("ascii")},
                   "retained": {"count": retained, "ascii": original[:retained].decode("ascii")},
                   "eof_observed": saw_eof, "close_attempts": int(open_ok),
                   "source_bytes": count, "source_sha256": digest,
                   "source_sha256_available": digest is not None, "digest_attempts": digest_attempts,
                   "limit_facts": limit_facts, "io_facts": io_facts,
                   "first_disallowed": first_disallowed, "reader_offer": reader_offer,
                   "event_order": event_order}
    return {"id": spec["id"], "observation": observation, "read_trace": ",".join(trace)}


def write_json(name, data):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(data, indent=2, ensure_ascii=True) + "\n")


def main():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    ceiling = MAX_MEMORY if soft == resource.RLIM_INFINITY else min(MAX_MEMORY, soft)
    resource.setrlimit(resource.RLIMIT_AS, (ceiling, hard))
    fixtures = fixture_rows()
    assert len(fixtures) == len({f["id"] for f in fixtures}) == 49
    write_json("FIXTURES.json", {"schema": "loom-dot-0135-fixtures/1", "read_bound": READ_BOUND,
               "input_bytes": "byte[i] = 65 + (i mod 23), i zero-based",
               "schedule_caps": {"unlimited": None, "one": [1], "cycle-3-8191-2": [3, 8191, 2]},
               "rows": fixtures})
    rows = [forecast(spec) for spec in fixtures]
    write_json("PREDICTIONS.json", {"schema": "loom-dot-0135-arithmetic-forecasts/1",
               "trace_encoding": "request:response pairs separated by comma; E is no response (simulated error)",
               "rows": rows})
    print(f"arithmetic forecasts={len(rows)}; read attempts forecast={sum(x['observation']['request_count'] for x in rows)}")


if __name__ == "__main__":
    main()

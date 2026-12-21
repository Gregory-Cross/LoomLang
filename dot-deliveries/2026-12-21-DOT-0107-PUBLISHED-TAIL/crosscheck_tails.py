"""Second author method: recompute ledger cuts and byte floors without the state model."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

CAP = 1_048_576
LIMIT = 2_097_153
LEDGER_LIMIT = 1 << 20
WIDTHS = (1, 1_048_575, 1_048_576, 1_048_577, 2_097_153)
LABELS = ("failure-zero", "success-zero", "success-one-fewer")
TP_RESULTS = {
    "tp1-plant": None, "tp1-failed-event": "failed paid event",
    "tp1-earlier-byte": "transport prefix", "tp1-publication": "failed transport",
    "tp1-one-byte-tail": "transport prefix", "tp1-action": "transport observation plan",
    "tp1-exit-generic-zero": "transport exit", "tp1-live-subset": "TP1 live",
    "tp1-stderr-line-ending": "transport exit", "tp1-hook": "transport hook",
    "tp1-healthy-binding": "healthy binding",
}
EXTRA_RESULTS = {
    "live2-ok-wrong-complete-count": "complete transport",
    "live2-bool-publication": "publication count",
    "live2-prepared-count-on-stop": "accepted byte count",
    "live1-extra-keys": "live edition keys",
}


def ok(predicate, description):
    if not predicate:
        raise AssertionError(description)


def cap(n, ceiling, what):
    if n > ceiling:
        print(f"CAPPED {what}: {n} > {ceiling}", file=sys.stderr)
        raise SystemExit(2)


def digest(data):
    return {"bytes": len(data), "sha256": hashlib.new("sha256", data).hexdigest()}


def assemble(recipe):
    kind = recipe["kind"]
    if kind == "empty-LF":
        return bytes((10,))
    if kind == "x-string-LF":
        repeat = recipe["repeat"]
        ok(type(repeat) is int and repeat >= 0, "repeat is a natural")
        cap(3 + repeat, LIMIT, "recipe length")
        return bytes((34,)) + bytes((120,)) * repeat + bytes((34, 10))
    ok(kind == "literal-UTF8", "literal recipe kind")
    value = recipe["text"].encode("utf8")
    cap(len(value), LIMIT, "literal length")
    return value


def plan(n):
    q, r = divmod(n, CAP)
    return (CAP,) * q + ((r,) if r else ())


def measures(data):
    pieces = data.split(bytes((10,)))
    return len(pieces) - 1, len(pieces[-1])


def common_records(out, expected):
    same = []
    for a, b in zip(out.split(bytes((10,)))[:-1], expected.split(bytes((10,)))[:-1]):
        if a != b:
            break
        same.append(a + bytes((10,)))
    match = b"".join(same)
    return dict(lines=len(same), **digest(match))


def decision(obj, stage):
    ok(obj["first_deciding_check"] == stage and
       obj["result"] == ("MATCH" if stage is None else "REFUSE"), "reported decision")


def outcome_check(c, wire, count, stopped):
    m = c["modeled"]
    ok(m["accepted_total"] == len(wire) and m["stdout_model"] == digest(wire),
       f"{c['id']}: exact model byte string")
    ok((m["complete_lines"], m["trailing_bytes"]) == measures(wire), "model LF and tail")
    ok((m["stopped"], m["published"], m["next_transport_eligible"]) ==
       (stopped, count, not stopped), "model terminal state")
    if stopped:
        p = m["retry_probe"]
        ok((p["accepted_before"], p["accepted_delta"], p["accepted_after"],
            p["publication_before"], p["publication_after"], p["write_call"],
            p["return_value"], p["stop_after"]) ==
           (len(wire), 0, len(wire), count, count, False, False, True), "sticky retry")
    else:
        ok(m["retry_probe"] is None, "healthy case does not probe retry")


def chunk(c, raw):
    n = len(raw)
    p = plan(n)
    ok(c["planned_requests"] == list(p), "divmod requests")
    j = c["stop_chunk"]
    trace = c["modeled"]["chunks"]
    if j is None:
        wire, last_gate, delta = raw, "reached final byte", p[-1]
        ok(c["id"] == f"chunks-{n}-healthy", "healthy label")
    else:
        mode = trace[-1]["supplied_mode"]
        ok(mode in LABELS and c["id"] == f"chunks-{n}-{j}-{mode}", "stop labels")
        q = p[j - 1]
        delta = q - 1 if mode == LABELS[2] else 0
        last_gate = "!ok" if mode == LABELS[0] else ("!sent" if delta == 0 else "sent != amount")
        wire = raw[:(j - 1) * CAP + delta]
    ok([t["requested"] for t in trace] == list(p[:j]), "actual requests")
    ok(all(t["reported_sent"] == t["requested"] and t["write_ok"] and not t["stopped"]
           for t in trace[:-1]), "all reached earlier chunks full")
    last = trace[-1]
    ok((last["first_deciding_check"], last["accepted_delta"], last["live_stdout_arg"],
        last["reported_sent"], last["write_ok"]) ==
       (last_gate, delta, delta, delta, last_gate != "!ok"), "last gate and increment")
    ok(last["off_after"] == (last["off_before"] if j else n), "write offset update")
    outcome_check(c, wire, 1, j is not None)
    ok(c["matched_whole_prefix"] == common_records(wire, raw), "whole prefix")
    e = c["edition_checks"]
    decision(e["live1-accepted-count"], None)
    decision(e["live2-intended-length"], None)
    if j is not None:
        decision(e["live1-legacy-prepared-count"], "accepted byte count")
        for edition in ("live1-equality-ignored", "live2-tail-equality"):
            ok(e[edition]["declared_failed_length"] == len(wire), "exact tail declaration")
        for edition in ("live1-one-more-ignored", "live2-tail-plus-one"):
            ok(e[edition]["declared_failed_length"] == len(wire) + 1, "plus-one declaration")
        decision(e["live1-equality-ignored"], None)
        decision(e["live1-one-more-ignored"], None)
        decision(e["live2-tail-equality"], "failed transport")
        decision(e["live2-tail-plus-one"], None)


def tp(c, lines):
    cid = c["id"]
    plant = cid not in ("tp1-one-byte-tail", "tp1-exit-generic-zero")
    planned = b"".join(lines[:3])
    wire = planned + (lines[-1][:1] if cid == "tp1-one-byte-tail" else b"")
    outcome_check(c, wire, 4, True)
    m = c["modeled"]
    t = m["chunks"][-1]
    ok((m["paid_prefix"], m["plant_observation_increment"], t["write_called_in_model"]) ==
       (4, int(plant), not plant), "plant before write, generic write distinct")
    out = wire
    if cid == "tp1-earlier-byte":
        change = c["stdout_change_from_model"]
        i = change["offset_zero_based"]
        ok(len(lines[0]) <= i < len(lines[0])+len(lines[1]), "second line changed")
        ok(out[i:i+1] == bytes.fromhex(change["before_hex"]), "old byte")
        out = out[:i] + bytes.fromhex(change["after_hex"]) + out[i+1:]
    healthy = b"".join(lines)
    if cid == "tp1-failed-event":
        healthy = planned + assemble(c["healthy_change_from_recipes"]["recipe"])
    ok(c["supplied_stdout"] == digest(out) and c["supplied_healthy"] == digest(healthy),
       "supplied comparator inputs byte bindings")
    actual_floor = common_records(out, healthy)
    ok(c["matched_whole_prefix"] == actual_floor, "matched floor from split and zip")
    ok(actual_floor["lines"] == (1 if cid == "tp1-earlier-byte" else 3), "whole floor control")
    count, tail = measures(out)
    ok((count, tail) == (3, int(cid == "tp1-one-byte-tail")), "complete vs tail")
    ok(c["supplied_output_shape"] == dict(complete_lines=count, trailing_bytes=tail),
       "reported comparator shapes")
    checks = c["tp1_inputs"]["prefix_subchecks"]
    ok(checks["healthy_starts_with_supplied_stdout"] == (cid != "tp1-earlier-byte"),
       "byte-prefix predicate")
    ok(checks["empty_or_LF_closed_stdout"] == (cid != "tp1-one-byte-tail"),
       "LF predicate")
    ok(checks["three_LFs"] and checks["bound_stdout"], "bound stream and equal LF count")
    decision(c["edition_checks"]["generic-transport"],
             "failed transport" if cid == "tp1-publication" else None)
    decision(c["tp1_helper"], TP_RESULTS[cid])
    if cid == "tp1-plant":
        ok(c["tp1_helper"]["returned"] == [4, len(lines[-1])], "TP1 returned selection and size")


def main():
    with Path(__file__).with_name("TAILS.json").open("rb") as f:
        data = f.read(LEDGER_LIMIT + 1)
    cap(len(data), LEDGER_LIMIT, "ledger bytes")
    entries = json.loads(data)["cases"]
    cap(len(entries), 96, "cases")
    expected = {f"chunks-{n}-healthy" for n in WIDTHS}
    expected |= {f"chunks-{n}-{j}-{mode}" for n in WIDTHS
                 for j in range(1, len(plan(n)) + 1) for mode in LABELS}
    expected |= TP_RESULTS.keys() | EXTRA_RESULTS.keys()
    ok(Counter(x["id"] for x in entries) == Counter(expected), "exact case domain")
    count = Counter()
    tail_checks = 0
    for c in entries:
        cid = c["id"]
        rows = c["records"]
        cap(len(rows), 4, "records per case")
        materialized = [assemble(x["recipe"]) for x in rows]
        for row, raw in zip(rows, materialized):
            cap(len(raw), LIMIT, "record bytes")
            ok(measures(raw) == (1, 0) and row["binding"] == digest(raw), "record recipe")
        if cid.startswith("chunks-"):
            ok(len(rows) == 1, "one-line chunk fixture")
            chunk(c, materialized[0])
            tail_checks += 2 if c["stop_chunk"] is not None else 0
        elif cid in TP_RESULTS:
            ok(len(rows) == 4, "four-line TP1 fixture")
            tp(c, materialized)
        else:
            one = materialized[0]
            is_stop = cid == "live2-prepared-count-on-stop"
            outcome_check(c, one[:CAP-1] if is_stop else one, 1, is_stop)
            decision(c["edition_checks"]["negative"], EXTRA_RESULTS[cid])
        count[c["group"]] += 1
    ok(tail_checks == 48, "strict threshold census")
    print(f"CROSSCHECK MATCH {len(entries)} cases; {tail_checks} tail boundary decisions; "
          f"{count['tp1']} TP1 byte floors; {digest(data)}")


if __name__ == "__main__":
    try:
        main()
    except MemoryError:
        print("CAPPED memory", file=sys.stderr)
        sys.exit(2)

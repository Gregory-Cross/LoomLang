"""Synthetic byte transport model. Does not import or execute LoomLang code."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

CHUNK = 1_048_576
MAX_RECORD = 2_097_153
MAX_RECORDS = 4
MAX_CASES = 96
MAX_LEDGER = 1 << 20
U64_MAX = (1 << 64) - 1
WRITES = {
    "failure-zero": (False, lambda n: 0),
    "success-zero": (True, lambda n: 0),
    "success-one-fewer": (True, lambda n: n - 1),
    "synthetic-positive-short-one": (True, lambda n: 1),
}
REQUESTS = {
    1: (1,),
    1_048_575: (1_048_575,),
    1_048_576: (1_048_576,),
    1_048_577: (1_048_576, 1),
    2_097_153: (1_048_576, 1_048_576, 1),
}
COUNTERS = (
    "owners_acquired", "owners_released", "held_before_close", "held_by_walk",
    "pool_acquired", "pool_released", "backstop_releases", "pool_released_at_close",
    "final_acquired", "final_released", "blocks_allocated", "blocks_freed",
    "stdout_bytes",
)
BASE_KEYS = set(COUNTERS) | {
    "phase", "status", "edition", "observer", "subject", "challenge", "evidence",
}
EDITIONS = {"M2-live-1": BASE_KEYS,
            "M2-live-2": BASE_KEYS | {"records_published", "stdout_transport"}}
DIAG = b"m1 child: record transport\r\n"


class Refused(Exception):
    pass


class Capped(Exception):
    pass


def need(condition, check):
    if not condition:
        raise Refused(check)


def assert_eq(got, want, name):
    if got != want:
        raise AssertionError(f"{name}: got {got!r}, wanted {want!r}")


def pack(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def seal(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def bounded(value, maximum, label):
    if value > maximum:
        raise Capped(f"{label}: {value} > {maximum}")


def lfs(raw):
    return raw.count(b"\n"), len(raw) - (raw.rfind(b"\n") + 1)


def whole_prefix(out, reference):
    """Byte-wise scan, never credits the final partial line or later equal lines."""
    lines = end = 0
    while end < len(out):
        next_lf = out.find(b"\n", end)
        if next_lf == -1 or out[end:next_lf + 1] != reference[end:next_lf + 1]:
            break
        lines, end = lines + 1, next_lf + 1
        bounded(lines, MAX_RECORDS, "whole prefix record count")
    return {"lines": lines, "bytes": end, "sha256": seal(out[:end])["sha256"]}


def line_data(recipe):
    if recipe["kind"] == "empty-LF":
        return b"\n"
    if recipe["kind"] == "x-string-LF":
        n = recipe["repeat"]
        bounded(n + 3, MAX_RECORD, "record length")
        return b'"' + b'x' * n + b'"\n'
    if recipe["kind"] == "literal-UTF8":
        data = recipe["text"].encode("utf-8")
        bounded(len(data), MAX_RECORD, "record length")
        return data
    raise ValueError("unknown fixture recipe")


def recipe_n(n):
    if n == 1:
        return {"kind": "empty-LF"}
    return {"kind": "x-string-LF", "repeat": n - 3}


def literal(obj):
    return {"kind": "literal-UTF8", "text": pack(obj).decode("utf-8")}


def describe(recipes, buffers):
    return [dict(binding=seal(data), line=i, recipe=recipe)
            for i, (recipe, data) in enumerate(zip(recipes, buffers), 1)]


def retry_direct(stopped, accepted, published):
    # Direct a1_transport probe on a supplied ready line; not a finish_line call.
    if not stopped:
        return None
    return dict(entry="direct a1_transport with a ready line", return_value=False,
                deciding_check="initial transport_stop guard", write_call=False,
                accepted_before=accepted, accepted_delta=0, accepted_after=accepted,
                publication_before=published, publication_delta=0,
                publication_after=published, stop_after=True)


def simulate(buffers, mode="all-success", cut=1, publication="finish_line",
             plant_event=None):
    """Examine one run. OK/sent assignments do not call an external writer."""
    bounded(len(buffers), MAX_RECORDS, "planned record count")
    wire = bytearray()
    chunks = []
    records_published = committed_prefix = observation = 0
    stopped = False
    for i, data in enumerate(buffers, 1):
        bounded(len(data), MAX_RECORD, "record length")
        assert_eq(lfs(data), (1, 0), "ready LF-terminated line")
        target = i == len(buffers)
        records_published += 1
        if publication == "commit/pending":
            committed_prefix += 1
        off = j = 0
        while off < len(data):
            j += 1
            bounded(j, 3, "chunks per record")
            amount = min(len(data) - off, CHUNK)
            accepted_before = len(wire)
            decided = "reached final byte" if off + amount == len(data) else "full chunk"
            active = target and j == cut and mode != "all-success"
            witness = None
            if active and mode == "planted-before-write":
                witness = {
                    "line_is_pending": publication == "commit/pending",
                    "published_matches_selection": records_published == plant_event["commit_ordinal"],
                    "off_is_zero": off == 0,
                    "sent_is_initialized_zero": True,
                    "prefix_matches_selection": committed_prefix == plant_event["commit_ordinal"],
                    "activation_matches_frame_plus_call_bit": plant_event["activation"] == 1,
                    "site_matches_selection": plant_event["site"] == "d0.n3",
                    "visit_matches_selection": plant_event["visit"] == 1,
                }
                assert_eq(all(witness.values()), True, "synthetic plant premises")
                observation += 1
                ok, sent, live_arg = None, 0, None
                decided, stopped = "A1_SEND_RECORD before WriteFile", True
            else:
                if active:
                    ok, f = WRITES[mode]
                    sent = f(amount)
                else:
                    ok, sent = True, amount
                assert_eq(0 <= sent <= amount, True, "injected sent within request")
                live_arg = sent
                # This synthetic receiver takes exactly those bytes. The counter alone
                # cannot certify that an external receiver would do or retain that.
                wire.extend(data[off:off + sent])
                if not ok:
                    decided, stopped = "!ok", True
                elif sent == 0:
                    decided, stopped = "!sent", True
                elif sent != amount:
                    decided, stopped = "sent != amount", True
            next_off = off if stopped else off + sent
            complete, tail = lfs(wire)
            chunks.append(dict(
                line=i, chunk=j, supplied_mode=mode if active else "full",
                off_before=off, off_after=next_off, requested=amount,
                write_called_in_model=ok is not None, write_ok=ok,
                reported_sent=sent if ok is not None else None,
                initialized_sent_before_plant=0 if witness is not None else None,
                live_stdout_arg=live_arg, plant_witness=witness,
                accepted_before=accepted_before, accepted_delta=len(wire) - accepted_before,
                accepted_after=len(wire), complete_lines=complete, trailing_bytes=tail,
                stopped=stopped, first_deciding_check=decided,
                published=records_published, paid_prefix=committed_prefix,
                same_line_next_chunk_eligible=not stopped and next_off < len(data),
                transport_guard_open=not stopped))
            off = next_off
            if stopped:
                break
        if stopped:
            break
    result = bytes(wire)
    complete, tail = lfs(result)
    return result, dict(
        chunks=chunks, route=publication, stopped=stopped,
        transport_return=not stopped, next_transport_eligible=not stopped,
        accepted_total=len(result), stdout_model=seal(result), complete_lines=complete,
        trailing_bytes=tail, published=records_published, paid_prefix=committed_prefix,
        plant_observation_increment=observation,
        retry_probe=retry_direct(stopped, len(result), records_published))


def live(edition, length, pubs, stopped):
    v = {c: 0 for c in COUNTERS}
    v.update(edition=edition, stdout_bytes=length, phase="decoded",
             status="injected" if stopped else "done", observer="ordinary",
             subject="synthetic", challenge="0" * 32, evidence="ok")
    if edition == "M2-live-2":
        v.update(records_published=pubs, stdout_transport="failed" if stopped else "ok")
    return v


def valid_counter(x):
    return type(x) is int and 0 <= x <= U64_MAX


def transport(v, out, failed_length=None):
    edition = v.get("edition")
    need(isinstance(edition, str) and edition in EDITIONS and set(v) == EDITIONS[edition],
         "live edition keys")
    need(all(valid_counter(v[c]) for c in COUNTERS) and v["stdout_bytes"] == len(out),
         "accepted byte count")
    if edition == "M2-live-1":
        return
    p = v["records_published"]
    need(valid_counter(p), "publication count")
    complete, tail = lfs(out)
    if v["stdout_transport"] == "ok":
        need(p == complete and tail == 0, "complete transport")
    else:
        need(v["stdout_transport"] == "failed" and p == complete + 1
             and type(failed_length) is int and tail < failed_length, "failed transport")


def transport_failure(row, out, err, exit_code, healthy):
    need(healthy is not None and seal(healthy) == row["healthy_stream"], "healthy binding")
    observation, = row["hook"]["expected"]
    record = observation["record"]
    need(type(record) is int and record > 0 and observation == dict(
        record=record, operation="write", accepted_bytes=0, outcome="failure"),
        "transport hook")
    need(seal(out) == row["stream"] and healthy.startswith(out)
         and (not out or out.endswith(b"\n")) and out.count(b"\n") == record - 1,
         "transport prefix")
    failed, lf, _ = healthy[len(out):].partition(b"\n")
    # Only the small fixed synthetic TP1 line is decoded. No live record is parsed.
    bounded(len(failed) + 1, MAX_RECORD, "synthetic failed line")
    need(lf and pack(json.loads(failed)["terminal"]["commit"]) ==
         pack(row["hook"]["event"]) == pack(row["last_expected_commit"]), "failed paid event")
    need(seal(err) == row["stderr"] and err == DIAG and type(exit_code) is int
         and exit_code == row["child_exit"] == 4 and row["conclusion"] == "incomplete",
         "transport exit")
    return record, len(failed) + 1


def tp1_event(row, out, err, exit_code, actions, healthy):
    record, size = transport_failure(row, out, err, exit_code, healthy)
    action, = actions
    need(action == dict(kind=row["hook"]["kind"], site=row["hook"]["event"]["site"],
                        target="transport", repetition=1, point="write record four",
                        prefix=record, outcome=1), "transport observation plan")
    return record, size


def tp1(row, v, out, err, exit_code, actions, healthy):
    record, size = tp1_event(row, out, err, exit_code, actions, healthy)
    transport(v, out, size)
    need(v["edition"] == "M2-live-2" and v["stdout_transport"] == "failed"
         and v["records_published"] == record
         and all(v.get(k) == x for k, x in row["live_record"].items()), "TP1 live")
    return record, size


def check(fn, *args):
    try:
        answer = fn(*args)
    except Refused as exc:
        return dict(result="REFUSE", first_deciding_check=str(exc))
    r = dict(result="MATCH", first_deciding_check=None)
    if answer is not None:
        r["returned"] = answer
    return r


def expect(checks, wanted):
    assert_eq(checks["first_deciding_check"], wanted, "first deciding check")
    assert_eq(checks["result"], "MATCH" if wanted is None else "REFUSE", "verdict")


def cmp_trial(v, out, size, wanted):
    r = check(transport, v, out, size)
    expect(r, wanted)
    return dict(r, declared_failed_length=size, supplied_stdout_bytes=v["stdout_bytes"])


def chunk_case(n, cut, mode):
    recipes = [recipe_n(n)]
    buffers = [line_data(recipes[0])]
    assert_eq(len(buffers[0]), n, "recipe length")
    vmode = mode if cut else "all-success"
    out, model = simulate(buffers, vmode, cut or 1)
    asks = REQUESTS[n]
    if cut:
        floors = {
            "failure-zero": (0, "!ok"),
            "success-zero": (0, "!sent"),
            "success-one-fewer": (asks[cut - 1] - 1,
                                  "!sent" if asks[cut - 1] == 1 else "sent != amount"),
        }
        extra, last = floors[mode]
        expected_bytes = sum(asks[:cut - 1]) + extra
        assert_eq(model["chunks"][-1]["first_deciding_check"], last, "source gate order")
        assert_eq(model["chunks"][-1]["accepted_delta"], extra, "last count increment")
        assert_eq(model["chunks"][-1]["live_stdout_arg"], extra, "live count increment")
        assert_eq(model["retry_probe"]["accepted_after"], expected_bytes, "sticky byte count")
        assert_eq(model["retry_probe"]["write_call"], False, "sticky write guard")
        assert_eq(model["retry_probe"]["publication_after"], 1, "no republish on retry")
    else:
        expected_bytes = n
        assert_eq(model["chunks"][-1]["first_deciding_check"], "reached final byte", "final LF")
        assert_eq(model["retry_probe"], None, "no retry on a completed line")
    assert_eq(tuple(x["requested"] for x in model["chunks"]), asks[:cut] if cut else asks,
              "predicted emitted requests")
    assert_eq(model["accepted_total"], expected_bytes, "closed-form accepted count")
    assert_eq(out, buffers[0][:expected_bytes], "synthetic receiver prefix")
    assert_eq((model["complete_lines"], model["trailing_bytes"]),
              (0, expected_bytes) if cut else (1, 0), "LF and tail")
    assert_eq((model["stopped"], model["published"], model["next_transport_eligible"]),
              (bool(cut), 1, not cut), "stopping and publication")
    prefix = whole_prefix(out, buffers[0])
    assert_eq(prefix["lines"], 0 if cut else 1, "whole-prefix credit")
    assert_eq(prefix["bytes"], 0 if cut else n, "whole-prefix extent")
    v1 = live("M2-live-1", len(out), 1, bool(cut))
    v2 = live("M2-live-2", len(out), 1, bool(cut))
    checks = {
        "live1-accepted-count": cmp_trial(v1, out, n if cut else None, None),
        "live2-intended-length": cmp_trial(v2, out, n if cut else None, None),
    }
    if cut:
        checks.update({
            "live1-legacy-prepared-count": cmp_trial(dict(v1, stdout_bytes=n), out, n,
                                                     "accepted byte count"),
            "live1-equality-ignored": cmp_trial(v1, out, expected_bytes, None),
            "live1-one-more-ignored": cmp_trial(v1, out, expected_bytes + 1, None),
            "live2-tail-equality": cmp_trial(v2, out, expected_bytes, "failed transport"),
            "live2-tail-plus-one": cmp_trial(v2, out, expected_bytes + 1, None),
        })
    cid = f"chunks-{n}-{cut}-{mode}" if cut else f"chunks-{n}-healthy"
    return dict(id=cid, group="chunks", records=describe(recipes, buffers),
                planned_requests=list(asks), stop_chunk=cut, modeled=model,
                matched_whole_prefix=prefix, edition_checks=checks)


EXTRA = (
    ("live2-ok-wrong-complete-count", "complete transport"),
    ("live2-bool-publication", "publication count"),
    ("live2-prepared-count-on-stop", "accepted byte count"),
    ("live1-extra-keys", "live edition keys"),
)


def edition_case(cid, wanted):
    stopped = cid == "live2-prepared-count-on-stop"
    n = CHUNK + 1 if stopped else 1
    recipes = [recipe_n(n)]
    buffers = [line_data(recipes[0])]
    out, model = simulate(buffers, "success-one-fewer" if stopped else "all-success")
    v = live("M2-live-2", len(out), 1, stopped)
    if cid == "live2-ok-wrong-complete-count":
        v["records_published"] = 2
    elif cid == "live2-bool-publication":
        v["records_published"] = True
    elif stopped:
        v["stdout_bytes"] = n
    elif cid == "live1-extra-keys":
        v["edition"] = "M2-live-1"
    else:
        raise ValueError("unknown edition control")
    return dict(id=cid, group="edition-control", records=describe(recipes, buffers),
                planned_requests=list(REQUESTS[n]), modeled=model,
                matched_whole_prefix=whole_prefix(out, buffers[0]), supplied_live=v,
                edition_checks={"negative": cmp_trial(v, out, n if stopped else None, wanted)})


TP1 = (
    ("tp1-plant", None),
    ("tp1-failed-event", "failed paid event"),
    ("tp1-earlier-byte", "transport prefix"),
    ("tp1-publication", "failed transport"),
    ("tp1-one-byte-tail", "transport prefix"),
    ("tp1-action", "transport observation plan"),
    ("tp1-exit-generic-zero", "transport exit"),
    ("tp1-live-subset", "TP1 live"),
    ("tp1-stderr-line-ending", "transport exit"),
    ("tp1-hook", "transport hook"),
    ("tp1-healthy-binding", "healthy binding"),
)


def tp1_case(cid, wanted):
    events = [dict(activation=1, commit_ordinal=i, definition="d0", occurrence=f"n{i-1}",
                   site=f"d0.n{i-1}", visit=1) for i in range(1, 5)]
    event = events[-1]
    recipes = [literal(dict(label=label, terminal=dict(commit=e)))
               for label, e in zip("abcd", events)]
    buffers = list(map(line_data, recipes))
    prefix_bytes = b"".join(buffers[:3])
    healthy = prefix_bytes + buffers[3]
    mode = ("synthetic-positive-short-one" if cid == "tp1-one-byte-tail" else
            "failure-zero" if cid == "tp1-exit-generic-zero" else "planted-before-write")
    raw, model = simulate(buffers, mode, publication="commit/pending", plant_event=event)
    p = cid == "tp1-one-byte-tail"
    assert_eq(raw, prefix_bytes + (buffers[3][:1] if p else b""), "TP1 model wire")
    assert_eq((model["paid_prefix"], model["published"], model["complete_lines"],
               model["trailing_bytes"], model["stopped"]), (4, 4, 3, int(p), True),
              "TP1 model terminal values")
    assert_eq(model["plant_observation_increment"], int(mode == "planted-before-write"),
              "TP1 plant versus synthetic WriteFile outcome")
    assert_eq(model["chunks"][-1]["live_stdout_arg"],
              None if mode == "planted-before-write" else int(p),
              "last live_stdout call differs between plant and write")
    assert_eq(model["retry_probe"]["accepted_after"], len(raw), "TP1 retry")
    out, err, exit_code = raw, DIAG, 4
    row = dict(healthy_stream=seal(healthy), stream=seal(raw), stderr=seal(err),
               child_exit=4, conclusion="incomplete", last_expected_commit=deepcopy(event),
               hook=dict(kind="failed", event=deepcopy(event), expected=[
                   dict(record=4, operation="write", accepted_bytes=0, outcome="failure")]),
               live_record={"status": "injected"})
    action = dict(kind="failed", site=event["site"], target="transport", repetition=1,
                  point="write record four", prefix=4, outcome=1)
    v = live("M2-live-2", len(raw), 4, True)
    stdout_change = healthy_change = None
    if cid == "tp1-failed-event":
        h = dict(event, visit=2)
        changed = literal(dict(label="d", terminal=dict(commit=h)))
        healthy_change = {"line": 4, "recipe": changed, "reseal_healthy_binding": True}
        healthy = prefix_bytes + line_data(changed)
        row["healthy_stream"] = seal(healthy)
    elif cid == "tp1-earlier-byte":
        local = buffers[1].index(b'"b"') + 1
        offset = len(buffers[0]) + local
        assert_eq(out[offset:offset + 1], b"b", "changed earlier byte site")
        out = out[:offset] + b"B" + out[offset + 1:]
        stdout_change = dict(offset_zero_based=offset, before_hex="62", after_hex="42",
                             reseal_stdout_binding=True)
        row["stream"] = seal(out)
    elif cid == "tp1-publication":
        v["records_published"] = 3
    elif cid == "tp1-one-byte-tail":
        # The modeled partial send has 1 byte; all derived length/digest claims bind it.
        pass
    elif cid == "tp1-action":
        action["point"] = "a different selected point"
    elif cid == "tp1-exit-generic-zero":
        exit_code = 3  # Synthetic comparator input; not a derivation of a child exit.
    elif cid == "tp1-live-subset":
        v["status"] = "incomplete"
    elif cid == "tp1-stderr-line-ending":
        err = b"m1 child: record transport\n"
        row["stderr"] = seal(err)  # Proves the check is not just for the provided digest.
    elif cid == "tp1-hook":
        row["hook"]["expected"][0]["accepted_bytes"] = 1
    elif cid == "tp1-healthy-binding":
        row["healthy_stream"] = seal(prefix_bytes)
    elif cid != "tp1-plant":
        raise ValueError("unknown TP1 control")
    actions = [action]
    assert_eq(lfs(out), (3, int(p)), "TP1 receiver LF and tail")
    floor = whole_prefix(out, healthy)
    assert_eq(floor["lines"], 1 if cid == "tp1-earlier-byte" else 3, "TP1 floor lines")
    assert_eq(floor["bytes"], len(buffers[0]) if cid == "tp1-earlier-byte" else len(prefix_bytes),
              "TP1 floor bytes")
    # Same counters and bytes under generic helper, apart from the negative counter case.
    size = len(healthy) - len(prefix_bytes)
    generic = cmp_trial(v, out, size, "failed transport" if cid == "tp1-publication" else None)
    conclusion = check(tp1, row, v, out, err, exit_code, actions, healthy)
    expect(conclusion, wanted)
    if wanted is None:
        assert_eq(conclusion["returned"], (4, len(buffers[3])), "TP1 record and size")
    return dict(
        id=cid, group="tp1", records=describe(recipes, buffers), modeled=model,
        supplied_stdout=seal(out), stdout_change_from_model=stdout_change,
        supplied_healthy=seal(healthy), healthy_change_from_recipes=healthy_change,
        supplied_live=v, matched_whole_prefix=floor,
        supplied_output_shape=dict(complete_lines=out.count(b"\n"), trailing_bytes=lfs(out)[1]),
        edition_checks={"generic-transport": generic},
        tp1_helper=conclusion, tp1_inputs=dict(
            expected_row=row, actions=actions, stderr_hex=err.hex(), exit=exit_code,
            prefix_subchecks={
                "bound_stdout": seal(out) == row["stream"],
                "healthy_starts_with_supplied_stdout": healthy.startswith(out),
                "empty_or_LF_closed_stdout": not out or out.endswith(b"\n"),
                "three_LFs": out.count(b"\n") == 3,
            }))


def cases():
    for n, requests in REQUESTS.items():
        yield chunk_case(n, None, "all-success")
        for j in range(1, len(requests) + 1):
            for m in ("failure-zero", "success-zero", "success-one-fewer"):
                yield chunk_case(n, j, m)
    for cid, wanted in EXTRA:
        yield edition_case(cid, wanted)
    for cid, wanted in TP1:
        yield tp1_case(cid, wanted)


def ledger():
    entries = []
    summary = {"groups": {}, "write_calls_in_model": 0, "planted_cuts": 0,
               "retry_guard_probes": 0, "edition_evaluations": 0,
               "edition_matches": 0, "edition_refusals": 0, "tp1_helper_matches": 0,
               "tp1_helper_refusals": 0}
    seen = set()
    for entry in cases():
        bounded(len(entries) + 1, MAX_CASES, "case count")
        assert_eq(entry["id"] in seen, False, "unique case ID")
        seen.add(entry["id"])
        group = entry["group"]
        summary["groups"][group] = summary["groups"].get(group, 0) + 1
        summary["write_calls_in_model"] += sum(x["write_called_in_model"]
                                                 for x in entry["modeled"]["chunks"])
        summary["planted_cuts"] += entry["modeled"]["plant_observation_increment"]
        summary["retry_guard_probes"] += entry["modeled"]["retry_probe"] is not None
        for result in entry["edition_checks"].values():
            summary["edition_evaluations"] += 1
            summary["edition_matches" if result["result"] == "MATCH" else
                    "edition_refusals"] += 1
        if group == "tp1":
            summary["tp1_helper_matches" if entry["tp1_helper"]["result"] == "MATCH" else
                    "tp1_helper_refusals"] += 1
        entries.append(entry)  # Metadata and recipes only; no large fixture bytes retained.
    assert_eq(summary["groups"], {"chunks": 29, "edition-control": 4, "tp1": 11}, "coverage")
    assert_eq(summary["retry_guard_probes"], 36, "retry matrix")
    assert_eq(summary["write_calls_in_model"], 83, "write-call matrix")
    assert_eq(summary["planted_cuts"], 9, "before-WriteFile matrix")
    assert_eq(summary["tp1_helper_matches"], 1, "TP1 healthy plant")
    assert_eq(summary["tp1_helper_refusals"], 10, "TP1 negative controls")
    summary["cases"] = len(entries)
    return dict(version=1, standing="AUTHOR_SYNTHETIC_ONLY", chunk_ceiling_bytes=CHUNK,
                limits=dict(cases=MAX_CASES, records_per_case=MAX_RECORDS,
                            bytes_per_record=MAX_RECORD, max_ledger_bytes=MAX_LEDGER),
                summary=summary, cases=entries), summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=("emit", "verify"))
    args = p.parse_args()
    data, summary = ledger()
    raw = (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    bounded(len(raw), MAX_LEDGER, "generated ledger")
    if args.operation == "emit":
        sys.stdout.buffer.write(raw)
    else:
        with Path(__file__).with_name("TAILS.json").open("rb") as f:
            published = f.read(MAX_LEDGER + 1)
        bounded(len(published), MAX_LEDGER, "supplied ledger")
        if raw != published:
            raise AssertionError(f"ledger bytes differ: wanted {seal(raw)}, got {seal(published)}")
    print(f"{args.operation.upper()} MATCH {pack(summary).decode().strip()}", file=sys.stderr)
    print(f"TAILS.json: {pack(seal(raw)).decode().strip()}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (Capped, MemoryError) as exc:
        print(f"CAPPED {exc or 'memory'}", file=sys.stderr)
        sys.exit(2)

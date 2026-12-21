#!/usr/bin/env python3
"""Compare a synthetic completion interpreter and a positional event specification.

No OCaml, repository import, filesystem channel, or host fault is exercised.
"""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
from pathlib import Path

PROBES = ("natural", "reader", "checker", "eval", "meter")
MALFORMED = {
    "natural": "expected name, operation, left and right, tab-separated",
    "reader": "bad reader request", "checker": "bad checker request",
    "eval": "bad frame request", "meter": "bad meter request",
}
ANSWERS = {
    "natural": "unknown natural operation: synthetic",
    "reader": "unknown reader entry point",
    "checker": "unexpected admitted view",
    "eval": "unknown tuple preload",
    "meter": "bad meter step",
}
ROW_FAULTS = ("write", "malformed", "answer")
PROTECTED = (*ROW_FAULTS, "flush", "close")
MUTANTS = (
    "marker-before-close", "swallow-flush-failure",
    "replace-primary-with-cleanup", "zero-is-success",
    "increment-before-write", "failed-marker-is-success",
    "omit-saved-backtrace",
)
MAX_SCENARIOS = 256
MAX_EVENTS = 40


@dataclass(frozen=True)
class Case:
    probe: str
    requests: int
    fault: str
    row: int = 0
    cleanup: str = "NA"

    def label(self):
        tail = f".r{self.row}" if self.row else ""
        return f"{self.probe}.n{self.requests}.{self.fault}{tail}.{self.cleanup}"


def fixtures():
    for p in PROBES:
        for n in (0, 1, 3):
            for fault in ("none", "open-request", "open-answer", "marker"):
                yield Case(p, n, fault)
            for row in range(1, n + 1):
                for cleanup in ("returns", "suppresses"):
                    yield Case(p, n, "write", row, cleanup)
            for fault in ("flush", "close"):
                for cleanup in ("returns", "suppresses"):
                    yield Case(p, n, fault, 0, cleanup)
        for fault in ("malformed", "answer"):
            for cleanup in ("returns", "suppresses"):
                yield Case(p, 2, fault, 2, cleanup)


class Stop(Exception):
    def __init__(self, kind, message):
        super().__init__(message)
        self.record = [kind, message]


def interpret(case, mutant=None):
    events = []
    count = writes = 0
    open_ok = flush_ok = close_ok = False
    marker_attempt = marker_done = frozen_count = None
    helper_exception = top_exception = diagnostic = None
    cleanup_seen = "not-attempted"
    trace_policy = "not-captured-by-answer-helper"

    def event(label):
        events.append(label)
        if len(events) > MAX_EVENTS:
            raise RuntimeError("CAPPED events")

    def maybe_fault(name, row=0):
        nonlocal frozen_count
        if (case.fault, case.row) != (name, row):
            return
        if not (case.probe == "natural" and name == "open-request"):
            frozen_count = count
        if name == "malformed":
            raise Stop("Invalid_argument", MALFORMED[case.probe])
        if name == "answer":
            raise Stop("Invalid_argument", ANSWERS[case.probe])
        raise Stop("Sys_error", "E_" + name.upper().replace("-", "_") +
                   (f"_{row}" if row else ""))

    def marker():
        nonlocal marker_attempt, marker_done
        if marker_attempt is not None:
            return
        marker_attempt = count
        event(f"stdout.marker.{count}:attempt")
        try:
            maybe_fault("marker")
        except Stop:
            if mutant != "failed-marker-is-success":
                raise
            return
        marker_done = count
        event(f"stdout.marker.{count}:return")

    def answer_context():
        nonlocal open_ok, flush_ok, close_ok, count, writes, cleanup_seen, trace_policy
        event("answer.open:attempt")
        maybe_fault("open-answer")
        open_ok = True
        event("answer.open:return")
        try:
            for i in range(1, case.requests + 1):
                event(f"request.read.{i}:attempt")
                event(f"request.decode.{i}:attempt")
                maybe_fault("malformed", i)
                event(f"response.compute.{i}:attempt")
                maybe_fault("answer", i)
                if mutant == "increment-before-write":
                    count += 1
                    event(f"count.increment.{i}")
                event(f"answer.write.{i}:attempt")
                maybe_fault("write", i)
                writes += 1
                event(f"answer.write.{i}:return")
                if mutant != "increment-before-write":
                    count += 1
                    event(f"count.increment.{i}")
            event("request.read.EOF:attempt")
            event("answer.callback:return")
            event("answer.flush:attempt")
            try:
                maybe_fault("flush")
            except Stop:
                if mutant != "swallow-flush-failure":
                    raise
            else:
                flush_ok = True
                event("answer.flush:return")
            if mutant == "marker-before-close":
                marker()
            event("answer.close:attempt")
            maybe_fault("close")
            close_ok = True
            event("answer.close:return")
        except Stop as exc:
            if mutant != "omit-saved-backtrace":
                event("answer.backtrace:capture")
                trace_policy = "captured"
            event("answer.close_noerr:attempt")
            if case.cleanup == "suppresses":
                if mutant == "replace-primary-with-cleanup":
                    event("answer.close_noerr:throws:E_CLEANUP_CLOSE")
                    cleanup_seen = "throws-E_CLEANUP_CLOSE"
                    raise Stop("Sys_error", "E_CLEANUP_CLOSE") from None
                event("answer.close_noerr:suppresses:E_CLEANUP_CLOSE")
                cleanup_seen = "suppresses-E_CLEANUP_CLOSE"
            else:
                event("answer.close_noerr:return")
                cleanup_seen = "underlying-close-returns"
            if mutant != "omit-saved-backtrace":
                event("answer.raise_with_backtrace")
                trace_policy = "captured-and-restored-by-answer-helper"
            else:
                event("answer.raise_without_saved_backtrace")
            raise exc

    def invoke_answer():
        nonlocal helper_exception
        try:
            answer_context()
        except Stop as exc:
            helper_exception = exc.record
            raise

    event("requests.open:attempt")
    try:
        maybe_fault("open-request")
        event("requests.open:return")
        if case.probe == "natural":
            try:
                invoke_answer()
                marker()
            finally:
                event("requests.finalizer:explicit-close_in_noerr")
        else:
            try:
                invoke_answer()
            finally:
                event("requests.wrapper:assumed-cleanup")
            event("requests.wrapper:return")
            marker()
    except Stop as exc:
        top_exception = exc.record
        diagnostic = "ERROR " + exc.record[1]
        event("stderr.error:attempt")
        event("stderr.error:return-assumed")
        exit_code = 2
    else:
        exit_code = 0 if count or mutant == "zero-is-success" else 2
    event(f"exit.{exit_code}:call")
    if close_ok:
        answer_status = (
            "all-rows-returned-explicit-flush-and-normal-close" if flush_ok and writes == case.requests
            else "normal-close-returned-without-complete-explicit-evidence"
        )
    elif open_ok:
        answer_status = "normal-close-not-established"
    elif case.fault == "open-request":
        answer_status = "answer-open-not-attempted"
    else:
        answer_status = "answer-open-did-not-return-channel"
    return {
        "events": events, "rows_counted": count, "count_at_first_fault": frozen_count,
        "marker_attempt_count": marker_attempt, "marker_completed_count": marker_done,
        "answer_rows_with_write_return": writes, "answer_flush_returned": flush_ok,
        "answer_normal_close_returned": close_ok, "answer_status": answer_status,
        "answer_cleanup": cleanup_seen, "helper_escape": helper_exception,
        "backtrace_action": trace_policy, "outer_handler_receives": top_exception,
        "diagnostic": diagnostic, "explicit_exit": exit_code,
    }


def order_spec(c):
    # Calculate positional frontiers before writing any events. No callbacks,
    # counters, interpreter exceptions, or interpreter branch helpers are used.
    f = c.fault
    n = c.requests
    request_open = f != "open-request"
    answer_open = f not in ("open-request", "open-answer")
    row_stop = f in ROW_FAULTS
    prefix = (c.row - 1 if row_stop else n) if answer_open else 0
    reached_eof = answer_open and not row_stop
    flushed = reached_eof and f != "flush"
    closed = flushed and f != "close"
    reported = closed and f != "marker"
    cleanup = f in PROTECTED
    if f == "none":
        primary = None
    elif f == "malformed":
        primary = ["Invalid_argument", MALFORMED[c.probe]]
    elif f == "answer":
        primary = ["Invalid_argument", ANSWERS[c.probe]]
    elif f == "write":
        primary = ["Sys_error", f"E_WRITE_{c.row}"]
    else:
        primary = ["Sys_error", {
            "open-request": "E_OPEN_REQUEST", "open-answer": "E_OPEN_ANSWER",
            "flush": "E_FLUSH", "close": "E_CLOSE", "marker": "E_MARKER",
        }[f]]
    sequence = ["requests.open:attempt"]
    if request_open:
        sequence += ["requests.open:return", "answer.open:attempt"]
    if answer_open:
        sequence += ["answer.open:return"]
    complete_row = [
        "request.read.{i}:attempt", "request.decode.{i}:attempt",
        "response.compute.{i}:attempt", "answer.write.{i}:attempt",
        "answer.write.{i}:return", "count.increment.{i}",
    ]
    sequence += [e.format(i=i) for i in range(1, prefix + 1) for e in complete_row]
    if row_stop:
        n_attempts = {"malformed": 2, "answer": 3, "write": 4}[f]
        sequence += [e.format(i=c.row) for e in complete_row[:n_attempts]]
    if reached_eof:
        sequence += ["request.read.EOF:attempt", "answer.callback:return", "answer.flush:attempt"]
    if flushed:
        sequence += ["answer.flush:return", "answer.close:attempt"]
    if closed:
        sequence.append("answer.close:return")
    suppressed = c.cleanup == "suppresses"
    if cleanup:
        sequence += [
            "answer.backtrace:capture", "answer.close_noerr:attempt",
            "answer.close_noerr:suppresses:E_CLEANUP_CLOSE" if suppressed else "answer.close_noerr:return",
            "answer.raise_with_backtrace",
        ]
    if request_open and c.probe != "natural":
        sequence.append("requests.wrapper:assumed-cleanup")
        if closed:
            sequence.append("requests.wrapper:return")
    if closed:
        sequence.append(f"stdout.marker.{n}:attempt")
    if reported:
        sequence.append(f"stdout.marker.{n}:return")
    if request_open and c.probe == "natural":
        sequence.append("requests.finalizer:explicit-close_in_noerr")
    if primary:
        sequence += ["stderr.error:attempt", "stderr.error:return-assumed"]
    status = 0 if reported and n > 0 else 2
    sequence.append(f"exit.{status}:call")
    disposition = (
        "all-rows-returned-explicit-flush-and-normal-close" if closed else
        "normal-close-not-established" if answer_open else
        "answer-open-did-not-return-channel" if request_open else "answer-open-not-attempted"
    )
    return {
        "events": sequence, "rows_counted": prefix,
        "count_at_first_fault": prefix if primary and (request_open or c.probe != "natural") else None,
        "marker_attempt_count": n if closed else None,
        "marker_completed_count": n if reported else None,
        "answer_rows_with_write_return": prefix, "answer_flush_returned": flushed,
        "answer_normal_close_returned": closed, "answer_status": disposition,
        "answer_cleanup": (
            "suppresses-E_CLEANUP_CLOSE" if suppressed else "underlying-close-returns"
        ) if cleanup else "not-attempted",
        "helper_escape": primary if cleanup or f == "open-answer" else None,
        "backtrace_action": "captured-and-restored-by-answer-helper" if cleanup else
        "not-captured-by-answer-helper",
        "outer_handler_receives": primary,
        "diagnostic": "ERROR " + primary[1] if primary else None,
        "explicit_exit": status,
    }


def projection(record):
    return tuple(record[k] for k in ("marker_completed_count", "diagnostic", "explicit_exit"))


def first_event(before, after):
    limit = max(len(before), len(after))
    for i in range(limit):
        left = before[i] if i < len(before) else None
        right = after[i] if i < len(after) else None
        if left != right:
            return [i + 1, left, right]
    return None


def need(condition, why):
    if not condition:
        raise AssertionError(why)


def build():
    cases = list(fixtures())
    if len(cases) > MAX_SCENARIOS:
        raise RuntimeError("CAPPED scenarios")
    need(len(cases) == 180 and len({c.label() for c in cases}) == len(cases), "panel")
    results = {}
    comparisons = []
    for c in cases:
        got = interpret(c)
        expected = order_spec(c)
        need(got == expected, (c.label(), sorted(k for k in got if got[k] != expected[k]),
                               first_event(expected["events"], got["events"])))
        need(len(expected["events"]) <= MAX_EVENTS, (c.label(), "CAPPED event spec"))
        if got["marker_attempt_count"] is not None:
            j = next(i for i, x in enumerate(got["events"]) if x.startswith("stdout.marker."))
            need(got["events"].index("answer.close:return") < j, (c.label(), "marker before answer close"))
        if c.cleanup == "suppresses":
            need(got["helper_escape"] == got["outer_handler_receives"] and
                 got["outer_handler_receives"] != ["Sys_error", "E_CLEANUP_CLOSE"],
                 (c.label(), "cleanup replaced a primary"))
        results[c.label()] = expected
        comparisons.append({"id": c.label(), "case": asdict(c), **got})

    controls = {}
    for name in MUTANTS:
        differences = []
        for c in cases:
            old = results[c.label()]
            new = interpret(c, mutant=name)
            if new != old:
                differences.append({
                    "case": c.label(), "rows_selected": c.requests, "probe": c.probe,
                    "public_projection_changed": projection(old) != projection(new),
                    "first_event_difference": first_event(old["events"], new["events"]),
                    "changed_fields": sorted(k for k in old if old[k] != new[k]),
                    "before_projection": projection(old), "after_projection": projection(new),
                })
        need(bool(differences), ("mutation survived", name))
        pick = lambda rows: min(rows, key=lambda w: (w["rows_selected"], PROBES.index(w["probe"]), w["case"]))
        public = [w for w in differences if w["public_projection_changed"]]
        controls[name] = {
            "traces_changed": len(differences), "public_projections_changed": len(public),
            "minimum_full_witness": pick(differences),
            "minimum_public_witness": pick(public) if public else None,
        }
    for key in ("increment-before-write", "omit-saved-backtrace"):
        need(controls[key]["public_projections_changed"] == 0, ("unpredicted public difference", key))
    by_fault = Counter(c.fault for c in cases)
    summary = {
        "labelled_cases": len(comparisons),
        "case_counts_by_fault": dict(sorted(by_fault.items())),
        "case_counts_by_probe": dict(Counter(c.probe for c in cases)),
        "counted_exit_0_paths": sum(x["explicit_exit"] == 0 for x in comparisons),
        "explicit_exit_2_paths": sum(x["explicit_exit"] == 2 for x in comparisons),
        "attempted_markers": sum(x["marker_attempt_count"] is not None for x in comparisons),
        "returned_markers": sum(x["marker_completed_count"] is not None for x in comparisons),
        "cleanup_attempts": sum(x["answer_cleanup"] != "not-attempted" for x in comparisons),
        "cleanup_suppressed": sum(x["answer_cleanup"] == "suppresses-E_CLEANUP_CLOSE" for x in comparisons),
        "max_events": max(len(x["events"]) for x in comparisons),
        "max_mutant_events": max(len(interpret(c, mutant=m)["events"]) for c in cases for m in MUTANTS),
        "labelled_mutation_comparisons": len(cases) * len(MUTANTS),
        "caps_hit": False,
    }
    need(summary["counted_exit_0_paths"] == 10 and summary["cleanup_attempts"] == 120, "frozen totals")
    return {
        "scope": "Synthetic caller/answer-wrapper model only; no actual probe or channel executed.",
        "assumptions": [
            "Valid rows and unselected operations return normally; the labeled fault occurs at its logical call.",
            "When the input wrapper is reached, assume cleanup through its contract and preservation of the original fault; its implementation was not read.",
            "Except for the natural probe's explicit finalizer, request cleanup is a library-contract model event, not a direct source action.",
            "Successful marker or ERROR calls use the source's flush directive; ERROR reporting is assumed to return.",
            "The record of an API call return is not an assertion of physical persistence or the exact bytes after a failed operation.",
        ],
        "limits": {"scenarios": MAX_SCENARIOS, "events_per_trace": MAX_EVENTS},
        "summary": summary, "mutations": controls, "traces": comparisons,
    }


def write_result(path, data):
    # Compact, line-oriented JSON trace entries simplify independent review.
    rows = data.pop("traces")
    prefix = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
    with path.open("w", encoding="utf-8", newline="\n") as out:
        out.write(prefix[:-2] + ',\n  "traces": [\n')
        out.write(",\n".join("    " + json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in rows))
        out.write("\n  ]\n}\n")
    data["traces"] = rows


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", type=Path)
    g.add_argument("--check", type=Path)
    p.add_argument("--fixtures", type=Path, help="also verify the delivered symbolic schedule")
    a = p.parse_args()
    data = build()
    if a.fixtures:
        items = json.loads(a.fixtures.read_text(encoding="utf-8"))
        expected = [{"id": c.label(), **asdict(c)} for c in fixtures()]
        need(items["cases"] == expected, "published symbolic fixture mismatch")
    if a.write:
        write_result(a.write, data)
    else:
        claimed = json.loads(a.check.read_text(encoding="utf-8"))
        need(json.loads(json.dumps(data)) == claimed, "published trace mismatch")
    print(json.dumps(data["summary"], sort_keys=True))
    for rule, results in data["mutations"].items():
        print(rule, results["traces_changed"], results["public_projections_changed"],
              results["minimum_full_witness"]["case"],
              results["minimum_public_witness"]["case"] if results["minimum_public_witness"] else "-")


if __name__ == "__main__":
    main()

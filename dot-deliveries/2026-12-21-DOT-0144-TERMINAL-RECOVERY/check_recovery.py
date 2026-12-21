"""Pure-Python bounded author check. Read only descriptor JSONL on stdin.
No repository code, prefix, formatter, filesystem faults, or stream faults run.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import sys

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
DESCRIPTOR_DIGEST = "8d68a9c644cdabaa9ef69d9d7c858500ca4edca1a5e273c5773ccc487d3b8b8e"
ADDRESS_LIMIT = 1073741824
CALL_CAP = 24
PATH_COUNT = 116
INPUT_CAP = 65536
OUTPUT_CAP = 1048576
ROOT = Path(__file__).resolve().parent

MUTATIONS = {
    "retry-recovering-stdout": (16, "returned/encode-stack/write/terminal-ok"),
    "lose-os-message": (20, "returned/stdout-sys/recover"),
    "wrong-detail-channel": (24, "returned/stdout-sys/recover"),
    "third-encoding": (64, "returned/encode-oom/encode/terminal-ok"),
    "terminal-exit-hooks": (96, "returned/encode-oom/build/terminal-ok"),
    "exit-changes-on-terminal-failure": (48, "returned/encode-oom/build/terminal-fail"),
}


class CheckFailure(Exception):
    pass


class Capped(Exception):
    pass


def need(test, message):
    if not test:
        raise CheckFailure(message)


def bounded(stream, limit, label):
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise Capped(label)
    return data


def local_bytes(name, limit=INPUT_CAP):
    with (ROOT / name).open("rb") as file:
        return bounded(file, limit, name)


def schedule():
    # Neither this generation nor the programmed handlers read the hand table.
    for start in ("returned", "refused", "out_of_fuel", "tool_error"):
        yield {"id": start + "/normal", "start": start, "faults": {}}
        for first, site, cause in (
            ("encode-oom", "primary.encode", {"kind": "Out_of_memory"}),
            ("encode-stack", "primary.encode", {"kind": "Stack_overflow"}),
            ("stdout-sys", "primary.write", {
                "kind": "Sys_error", "message": f'0144 E5 "{start}" \\ stdout',
            }),
            ("stdout-generic", "primary.write", {
                "kind": "Generic_exception", "rendered": f'Failure("0144 {start} stdout")',
            }),
        ):
            stem = start + "/" + first
            yield {"id": stem + "/recover", "start": start, "faults": {site: cause}}
            for leaf in ("build", "encode", "write"):
                target = "detail." + leaf
                for result in ("terminal-ok", "terminal-fail"):
                    faults = {site: cause, target: {
                        "kind": "Synthetic_recovery_failure", "tag": first + "/" + leaf,
                    }}
                    if result == "terminal-fail":
                        faults["terminal.write"] = {"kind": "Synthetic_terminal_failure"}
                    yield {"id": f"{stem}/{leaf}/{result}", "start": start, "faults": faults}


def hand_answer(table, case):
    """Interpret the hand-written sequences, not try/with or model control flow."""
    start, first, *suffix = case["id"].split("/")
    origin = table["starts"][start]
    primary = {
        "status": start, "code": origin["code"], "facts": origin["facts"], "context": start,
    }
    tail = table["normal"] if first == "normal" else table["second"]["/".join(suffix)]
    detailed = None
    detail_channel = None
    handler = None
    if first == "normal":
        sequence = tail["attempts"]
        code = origin["exit"]
    else:
        entry = table["first"][first]
        first_site = next(s for s, mark in entry["attempts"] if mark == "first")
        first_exception = case["faults"][first_site]
        details = {
            key: first_exception[value[1:]] if value.startswith("$") else value
            for key, value in entry["facts"].items()
        }
        detailed = {
            "status": "tool_error", "code": entry["code"], "facts": details, "context": start,
        }
        detail_channel, handler = entry["detailed_channel"], entry["handler"]
        sequence = entry["attempts"] + tail["attempts"]
        code = table["recovery_exit"]

    attempts = []
    static_text = table["static_text"]
    for name, mark in sequence:
        record = {"site": name, "phase": "report", "result": "ok"}
        if mark != "ok":
            need(name in case["faults"], f"table requests an unscheduled fault: {case['id']} {name}")
            record["result"] = "raised"
            record["fault"] = case["faults"][name]
        if name.startswith("primary."):
            record["report"] = primary
        if name.startswith("detail."):
            record["handler"] = handler
            if name != "detail.build" or mark == "ok":
                record["report"] = detailed
        if name in ("primary.write", "detail.write"):
            record["channel"] = "stdout" if name == "primary.write" else detail_channel
            record["write_effect"] = "report-completed" if mark == "ok" else "bytes-unknown"
        if name == "terminal.write":
            record["phase"] = "terminal"
            record["channel"] = "stderr"
            record["literal"] = static_text
            record["write_effect"] = "literal-completed" if mark == "ok" else "bytes-unknown"
        attempts.append(record)

    hooks = table["process_exit_hooks"]
    attempts.append({"site": "process.exit", "phase": "process",
                     "result": "nonreturning", "exit": code, "hooks": hooks})
    if len(attempts) > CALL_CAP:
        raise Capped(case["id"] + ": hand-table calls")

    complete = tail["completion"]
    if complete == "primary":
        completion = {"kind": complete, "channel": "stdout", "report": primary}
    elif complete == "detail":
        completion = {"kind": complete, "channel": detail_channel, "report": detailed}
    elif complete == "static":
        completion = {"kind": complete, "channel": "stderr", "literal": static_text}
    else:
        need(complete == "none", "unknown completion cell")
        completion = None
    return {"origin_phase": origin["origin_phase"], "attempts": attempts,
            "completion": completion, "exit": code, "hooks": hooks}


class Fault(Exception):
    def __init__(self, spec):
        super().__init__(spec["kind"])
        self.spec = spec


class NonreturningExit(BaseException):
    def __init__(self, code, hooks):
        self.code = code
        self.hooks = hooks


# Model premises independently typed from the source/descriptor representatives.
# These are not derived by the hand-table interpreter.
MODEL_START = {
    "returned": ("report", "value.returned", {}),
    "refused": ("read", "read.character", {"code_point": "35"}),
    "out_of_fuel": ("evaluate", "fuel.insufficient",
                    {"event": "entry", "failed_operation_debit": "0"}),
    "tool_error": ("read", "tool.host_memory", {"phase": "read"}),
}


class DriverModel:
    def __init__(self, case, mutation):
        self.case = case
        self.injection = dict(case["faults"])
        self.origin = case["start"]
        self.mutation = mutation
        self.attempts = []
        self.completion = None

    def attempt(self, site, *, phase="report", **description):
        if len(self.attempts) >= CALL_CAP:
            raise Capped(self.case["id"] + ": model calls")
        event = {"site": site, "phase": phase, "result": "ok", **description}
        self.attempts.append(event)
        spec = self.injection.pop(site, None)
        if spec is not None:
            event.update(result="raised", fault=spec)
            if "write_effect" in event:
                event["write_effect"] = "bytes-unknown"
            raise Fault(spec)
        return event

    def raw_exit(self, code, *, from_terminal=False):
        hooks = from_terminal and self.mutation == "terminal-exit-hooks"
        if hooks:
            self.attempt("process.run_exit_hooks", phase="process")
        result = self.attempt("process.exit", phase="process", exit=code, hooks=hooks)
        result["result"] = "nonreturning"
        raise NonreturningExit(code, hooks)

    def encode(self, site, report, **detail):
        self.attempt(site, report=report, **detail)
        return report  # opaque encoded payload; not serialization

    def detailed(self, fault, handler):
        event = self.attempt("detail.build", handler=handler)
        cause = fault.spec
        if handler == "stdout" and cause["kind"] == "Sys_error":
            code = "tool.report_io"
            facts = {"operation": "write"}
            if self.mutation != "lose-os-message":
                facts["system_error"] = cause["message"]
        elif cause["kind"] == "Out_of_memory":
            code, facts = "tool.host_memory", {"phase": "report"}
        elif cause["kind"] == "Stack_overflow":
            code, facts = "tool.host_stack", {"phase": "report"}
        else:
            code = "tool.internal_error"
            facts = {"phase": "report", "reason": cause.get("rendered", str(fault))}
        result = {"status": "tool_error", "code": code, "facts": facts, "context": self.origin}
        event["report"] = result
        return result

    def write_report(self, stage, channel, report, **detail):
        self.attempt(stage + ".write", channel=channel, report=report,
                     write_effect="report-completed", **detail)
        self.completion = {"kind": stage, "channel": channel, "report": report}

    @staticmethod
    def exit_code(status):
        if status == "returned":
            return 0
        if status == "out_of_fuel":
            return 2
        if status == "refused":
            return 3
        if status == "tool_error":
            return 4
        raise CheckFailure("unknown exit status: " + status)

    def main(self, result):
        status = result["status"]
        recovering = False
        try:
            report = self.encode("primary.encode", result)
        except Fault as fault:
            failure = self.detailed(fault, "encode")
            report = self.encode("detail.encode", failure, handler="encode")
            status = failure["status"]
            recovering = True

        try:
            if recovering:
                self.write_report("detail", "stdout", report, handler="encode")
            else:
                self.write_report("primary", "stdout", report)
            return self.exit_code(status)
        except Fault as fault:
            if recovering and self.mutation != "retry-recovering-stdout":
                raise
            failure = self.detailed(fault, "stdout")
            report = self.encode("detail.encode", failure, handler="stdout")
            channel = "stdout" if self.mutation == "wrong-detail-channel" else "stderr"
            self.write_report("detail", channel, report, handler="stdout")
            return self.exit_code("tool_error")

    def run(self):
        phase, code, facts = MODEL_START[self.origin]
        result = {"status": self.origin, "code": code, "facts": facts, "context": self.origin}
        try:
            try:
                self.raw_exit(self.main(result))
            except Fault:
                if self.mutation == "third-encoding":
                    already = sum(event["site"] in ("primary.encode", "detail.encode")
                                  for event in self.attempts)
                    if already == 2:
                        self.attempt("terminal.encode", phase="terminal")
                terminal = 4
                try:
                    # write_report's terminating LF, not a second write operation.
                    text = "loom-b: report unavailable" + "\n"
                    self.attempt("terminal.write", phase="terminal", channel="stderr",
                                 literal=text, write_effect="literal-completed")
                    self.completion = {"kind": "static", "channel": "stderr", "literal": text}
                except Fault:
                    if self.mutation == "exit-changes-on-terminal-failure":
                        terminal = 5
                self.raw_exit(terminal, from_terminal=True)
        except NonreturningExit as final:
            return {"origin_phase": phase, "attempts": self.attempts,
                    "completion": self.completion, "exit": final.code, "hooks": final.hooks}
        raise CheckFailure("raw exit returned")


def difference(expected, got):
    for index, (left, right) in enumerate(zip(expected["attempts"], got["attempts"]), 1):
        if left != right:
            fields = sorted(k for k in left.keys() | right.keys() if left.get(k) != right.get(k))
            return {"call": index, "expected_site": left["site"], "actual_site": right["site"],
                    "different_fields": fields}
    if expected["attempts"] != got["attempts"]:
        return {"different_fields": ["attempt_count"]}
    for key in ("origin_phase", "completion", "exit", "hooks"):
        if expected[key] != got[key]:
            return {"different_fields": [key]}
    return None


def describe_overlay(descriptor_data, exact_paths):
    raw = descriptor_data.splitlines()
    manual = local_bytes("FIXTURE-MAP.jsonl").splitlines()
    if max(len(raw), len(manual)) > 16:
        raise Capped("fixture rows")
    need(len(raw) == len(manual) == 16, "need all 16 fixture rows")
    rows = []
    covered = set()
    classification = Counter()
    for line, (original, source_checked) in enumerate(zip(raw, manual), 1):
        descriptor, mapped = json.loads(original), json.loads(source_checked)
        for key, value in (
            ("line", line), ("id", descriptor["id"]), ("mode", descriptor["fault_mode"]),
            ("trace", descriptor["trace"]), ("exit", descriptor["expected"]["exit"]),
            ("stdout_unwritable", descriptor.get("stdout_unwritable")),
            ("both_unwritable", descriptor.get("both_unwritable")),
            ("stderr_capture", descriptor.get("fallback_stderr")),
        ):
            need(mapped.get(key) == value, f"descriptor mismatch line {line} field {key}")
        path = exact_paths[mapped["shape"]]
        done = path["completion"]
        completion = [done["kind"], done["channel"]] if done is not None else ["none", None]
        need(mapped["completion"] == completion and mapped["exit"] == path["exit"],
             f"shape mismatch on line {line}")
        if completion[0] == "static":
            need(mapped.get("stderr_capture") == done["literal"], f"fallback mismatch line {line}")
        covered.add(mapped["shape"])
        classification[mapped["classification"]] += 1
        rows.append({**mapped, "descriptor_expected": descriptor["expected"]})
    need(len({row["id"] for row in rows}) == 16, "duplicate descriptor ID")
    absent = [label for label in exact_paths if label not in covered]
    need(len(covered) == 10 and len(absent) == 106, "fixture overlay counts")
    need(classification == {"healthy": 1, "reporting": 10, "setup": 5}, "fixture classification")
    return {
        "scope": "Structural path overlap only; no executed fixtures. External stream and "
                 "handshake premises are not staged here. Different concrete facts and "
                 "synthetic exception tags are not claimed identical.",
        "descriptor_lines": len(rows),
        "counts": {"classification": dict(classification),
                   "structurally_covered": len(covered), "absent": len(absent)},
        "absent_path_ids": absent,
        "rows": rows,
    }


def json_line(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def deliver(name, data, verify):
    encoded = data.encode("utf-8")
    if len(encoded) > OUTPUT_CAP:
        raise Capped(name + " bytes")
    if verify:
        need(local_bytes(name, OUTPUT_CAP) == encoded, name + " byte replay mismatch")
    else:
        (ROOT / name).write_bytes(encoded)
    print(f"{name} bytes={len(encoded)} sha256={sha256(encoded).hexdigest()}")


def check(verify):
    need(resource.getrlimit(resource.RLIMIT_AS) == (ADDRESS_LIMIT, ADDRESS_LIMIT),
         "run under exactly 1 GiB address-space limit")
    need(resource.getrlimit(resource.RLIMIT_CPU) == (8, 8),
         "run under the stated eight-second CPU limit")
    descriptor_data = bounded(sys.stdin.buffer, INPUT_CAP, "descriptor input")
    need(sha256(descriptor_data).hexdigest() == DESCRIPTOR_DIGEST, "descriptor raw SHA-256")
    table = json.loads(local_bytes("DECISION-TABLE.json"))
    cases = list(schedule())
    need(len(cases) == PATH_COUNT and len({case["id"] for case in cases}) == PATH_COUNT,
         "matrix uniqueness/count")
    need(Counter(case["start"] for case in cases) ==
         {"returned": 29, "refused": 29, "out_of_fuel": 29, "tool_error": 29},
         "matrix coverage by start")

    actual_paths = {}
    counts = Counter()
    exit_counts = Counter()
    completion_counts = Counter()
    max_calls = 0
    max_encodes = 0
    max_writes = 0
    phase_facts = Counter()
    for case in cases:
        label = case["id"]
        expected = hand_answer(table, case)
        machine = DriverModel(case, None)
        actual = machine.run()
        need(not machine.injection, "planned fault was not reached: " + label)
        diff = difference(expected, actual)
        need(diff is None, f"{label}: {diff}")
        attempts = actual["attempts"]
        need(attempts[-1]["site"] == "process.exit" and attempts[-1]["result"] == "nonreturning",
             "bad process exit boundary: " + label)
        max_calls = max(max_calls, len(attempts))
        max_encodes = max(max_encodes, sum(a["site"].endswith(".encode") for a in attempts))
        max_writes = max(max_writes, sum(a["site"].endswith(".write") for a in attempts))
        counts.update(a["site"] for a in attempts)
        exit_counts[actual["exit"]] += 1
        completed = actual["completion"]
        completed_type = completed["kind"] if completed else "none"
        completion_counts[completed_type] += 1
        for event in attempts:
            if event["site"] == "detail.build" and event["result"] == "ok":
                phase_facts[event["report"]["code"]] += 1
        actual_paths[label] = actual

    expected_counts = {"primary.encode": 116, "primary.write": 60, "detail.build": 112,
                       "detail.encode": 80, "detail.write": 48, "terminal.write": 96,
                       "process.exit": 116}
    need(counts == expected_counts, "operation totals")
    need(exit_counts == {0: 1, 2: 1, 3: 1, 4: 113}, "exit totals")
    need(completion_counts == {"primary": 4, "detail": 16, "static": 48, "none": 48},
         "completion totals")
    need((max_calls, max_encodes, max_writes) == (7, 2, 3), "path maxima")
    need(set(phase_facts.values()) == {20} and len(phase_facts) == 4, "detailed facts totals")

    mutations = {}
    for mutant, (predicted, control) in MUTATIONS.items():
        differences = {}
        for case in cases:
            label = case["id"]
            altered = DriverModel(case, mutant).run()
            diff = difference(actual_paths[label], altered)
            if diff is not None:
                differences[label] = diff
        need(len(differences) == predicted and control in differences,
             f"negative control disagreed in {len(differences)}, predicted {predicted}: {mutant}")
        mutations[mutant] = {"changed_paths": len(differences), "control": control,
                             "control_difference": differences[control]}
        print(f"REJECTED {mutant}: {len(differences)}/116 differ; {control}; "
              f"{json_line(differences[control])}")

    overlay = describe_overlay(descriptor_data, actual_paths)
    summary = {
        "paths": len(cases), "attempts": sum(counts.values()), "calls_by_site": dict(counts),
        "exits": dict(exit_counts), "completions": dict(completion_counts),
        "max_calls": max_calls, "max_encodes": max_encodes, "max_writes": max_writes,
        "built_detail_codes": dict(phase_facts), "mutants": mutations,
    }
    print("AGREEMENT", json_line(summary))
    print("OVERLAY", json_line(overlay["counts"]))
    deliver("SYNTHETIC-FIXTURES.jsonl", "".join(json_line(case) + "\n" for case in cases), verify)
    metadata = {
        "format": "dot-0144-recovery/1", "pin": PIN, "limit_calls_per_path": CALL_CAP,
        "scope": "Only reporting of an obtained starting outcome, not a Loom/native execution.",
        "write_effect": {
            "report-completed": "Abstract operation returned for this logical report; report bytes are not modeled.",
            "literal-completed": "Abstract static operation returned; exact literal including LF is shown.",
            "bytes-unknown": "The operation raised; no inference about how many bytes were observed.",
        },
        "phase": "Attempt phase is an abstract operation stage. An error phase fact is only report.facts.phase.",
        "completion": "At most one completed abstract write per path. Null is not a statement that no bytes appeared.",
        "context": "Symbolic starting context carried unchanged. Report objects project facts, not value, site or invoice.",
        "summary": summary,
    }
    body = ",\n".join("  " + json_line({"id": label, **path}) for label, path in actual_paths.items())
    deliver("RECOVERY.json", '{"metadata":' + json_line(metadata) + ',\n"paths":[\n' + body + '\n]}\n', verify)
    deliver("FIXTURE-OVERLAY.json", json.dumps(overlay, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            verify)
    print("BYTE REPLAY PASS" if verify else "AUTHOR CHECK PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-output", action="store_true")
    args = parser.parse_args()
    try:
        check(args.verify_output)
    except Capped as error:
        print("CAPPED:", error, file=sys.stderr)
        return 2
    except CheckFailure as error:
        print("FAILED:", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

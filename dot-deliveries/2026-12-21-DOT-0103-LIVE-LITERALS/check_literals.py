"""Standalone, bounded author model of regular G2 checks 1–6.

No repository modules, images, mapping, launcher, runtime or captures are used.
Run from the delivery folder: python3 -I -B check_literals.py FIXTURES.json
"""
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path


MAX_FIXTURE_FILE = 131072
MAX_CASES = 160
MAX_FIXTURE_BYTES = 8192
LIVE_LIMIT = 4096
MAX_NAT = (1 << 64) - 1
COUNTERS = (
    "owners_acquired", "owners_released", "held_before_close", "held_by_walk",
    "pool_acquired", "pool_released", "backstop_releases", "pool_released_at_close",
    "final_acquired", "final_released", "blocks_allocated", "blocks_freed", "stdout_bytes",
)
REQUIRED_META = ("edition", "challenge", "phase", "subject", "observer", "status", "evidence")
PEAKS = ("peak_frames", "peak_release_depth")
COLUMNS = (
    "first", "predicate", "live_object", "counts_published", "scalar_record_published",
    "status_scalar_present", "published_stdout_bytes_decimal", "later",
)
SOURCE_RANGES = {
    "state:launched": "compare.py:64–66; 220–222",
    "state:drainer_ran": "compare.py:67–68; 220–222",
    "state:early_close": "compare.py:69–70; 220–222",
    "state:digests_ok": "compare.py:71–72; 220–222",
    "state:exited_before_deadline": "compare.py:73–74; 220–222",
    "state:killed": "compare.py:75–76; 220–222",
    "state:exit": "compare.py:77–78; 220–222",
    "frame:EOF": "compare.py:223",
    "frame:deadline": "compare.py:223",
    "frame:overflow": "compare.py:223",
    "frame:binding": "compare.py:224",
    "frame:limit": "compare.py:9; 224",
    "frame:LF": "compare.py:225",
    "frame:LF-count": "compare.py:225",
    "frame:CR": "compare.py:225",
    "json:utf8": "compare.py:52–56; 227–230",
    "json:duplicate": "compare.py:41–45; 227–230",
    "json:key-order": "compare.py:41–49; 227–230",
    "json:syntax": "compare.py:52–56; 227–230",
    "json:root": "compare.py:57–58; 227–230",
    "json:compact": "compare.py:19; 59–60; 227–230",
    "json:constant": "compare.py:37–38; 52–56; 227–230",
    "json:float": "compare.py:30–34; 227–230",
    "json:recursion": "compare.py:229–230",
    "field:missing": "compare.py:11–17; 231–233",
    "field:reserved": "compare.py:234–235",
    "field:natural": "compare.py:22–27; 30–34; 236–238",
    "check3:edition": "compare.py:249–252",
    "check3:challenge": "compare.py:18; 249–252",
    "check4:terminal": "compare.py:151–162; 253–254",
    "check4:identity": "compare.py:255–259",
    "check5:received-length": "compare.py:260–261",
    "check6:evidence": "compare.py:262–263",
    "scope:end6": "compare.py:262–264 (conditions after 6 NOT RUN)",
}


class ModelRefusal(Exception):
    """Reason label for a condition in the syntax or object layer."""


class SignedZero(int):
    """JSON -0 parses as a token distinguished from exact int zero."""


def exact_integer(token):
    if token == "-0":
        return SignedZero(0)
    return int(token)


def finite_float(token):
    number = float(token)
    if not math.isfinite(number):
        raise ModelRefusal("json:float")
    return number


def reject_constant(_token):
    raise ModelRefusal("json:constant")


def ordered_dict(entries):
    fields = {}
    for key, value in entries:
        if key in fields:
            raise ModelRefusal("json:duplicate")
        fields[key] = value
    if tuple(fields) != tuple(sorted(fields)):
        raise ModelRefusal("json:key-order")
    return fields


def whitespace_outside_strings(raw):
    # Decoder success is a premise. This byte state machine is independent of
    # the source's regex and treats an escaped quote as part of the string.
    quoted = escaped = False
    for byte in raw:
        if quoted:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                quoted = False
        elif byte == 34:
            quoted = True
        elif byte in (32, 9):
            return True
    return False


def parse_object(raw):
    try:
        decoded = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ModelRefusal("json:utf8") from exc
    try:
        value = json.loads(
            decoded, object_pairs_hook=ordered_dict, parse_int=exact_integer,
            parse_float=finite_float, parse_constant=reject_constant,
        )
    except RecursionError as exc:
        raise ModelRefusal("json:recursion") from exc
    except ValueError as exc:
        raise ModelRefusal("json:syntax") from exc
    if not isinstance(value, dict):
        raise ModelRefusal("json:root")
    if whitespace_outside_strings(raw):
        raise ModelRefusal("json:compact")
    return value


def synthetic_terminal(stdout, stderr, state):
    # The only admitted fixture context is exit-zero, decoded. Derive "return"
    # from the projection envelope; do not call the source terminal classifier.
    if state["exit"] != 0 or stderr or not stdout:
        return "unrecognized terminal"
    body = stdout.removesuffix(b"\n").rsplit(b"\n", 1)[-1]
    terminal = json.loads(body)
    projection = terminal.get("projection")
    if terminal.get("kind") == "public-projection" and isinstance(projection, dict):
        if "result" in projection and "stop" not in projection:
            return "return"
    return "unrecognized terminal"


def gate(live, stdout, stderr, context, state):
    terminal = synthetic_terminal(stdout, stderr, state)
    record = None
    counts = None
    decoded = "not attempted"

    def result(first, predicate):
        reported = None
        if counts is not None:
            reported = dict(
                (k, record[k]) for k in (*COUNTERS, *REQUIRED_META, *PEAKS)
                if k in record and (record[k] is None or type(record[k]) in (str, int))
            )
        return first, predicate, decoded, counts, reported

    checks = (
        (not state["launched"], "launched", "launcher spawn failure"),
        (not state["drainer_ran"], "drainer_ran", "launcher drainer off"),
        (state["early_close"], "early_close", "launcher premature read close"),
        (not state["digests_ok"], "digests_ok", "launcher receipt digest failure"),
        (not state["exited_before_deadline"], "exited_before_deadline", "launcher deadline"),
        (state["killed"], "killed", "launcher kill"),
        (state["exit"] not in (0, 2, 3, 4), "exit", "launcher unexpected exit"),
    )
    for condition, field, reason in checks:
        if condition:
            return result(reason, "state:" + field)

    for condition, expression in (
        (not state["eof"], "EOF"), (not state["eof_before_deadline"], "deadline"),
        (state["overflow"], "overflow"), (len(live) != state["live_bytes"], "binding"),
        (len(live) > LIVE_LIMIT, "limit"), (not live.endswith(b"\n"), "LF"),
        (live.count(b"\n") != 1, "LF-count"), (b"\r" in live, "CR"),
    ):
        if condition:
            return result("1", "frame:" + expression)
    try:
        record = parse_object(live[:-1])
    except ModelRefusal as exc:
        decoded = "object refused"
        return result("2", str(exc))
    decoded = "object accepted"
    if any(key not in record for key in (*COUNTERS, *REQUIRED_META)):
        return result("2", "field:missing")
    if "counter_offset" in record:
        return result("2", "field:reserved")
    for key in (*COUNTERS, *PEAKS):
        if key in record and (type(record[key]) is not int or not 0 <= record[key] <= MAX_NAT):
            return result("2", "field:natural")
    counts = {key: record[key] for key in COUNTERS}
    if record["edition"] != context["edition"]:
        return result("3", "check3:edition")
    c = state["challenge"]
    if not isinstance(c, str) or len(c) != 32 or any(z not in "0123456789abcdef" for z in c) or record["challenge"] != c:
        return result("3", "check3:challenge")
    if terminal == "unrecognized terminal":
        return result("4", "check4:terminal")
    if (record["phase"], record["subject"], record["observer"]) != ("decoded", context["subject"], context["observer"]):
        return result("4", "check4:identity")
    if counts["stdout_bytes"] != len(stdout):
        return result("5", "check5:received-length")
    if record["evidence"] != "ok":
        return result("6", "check6:evidence")
    return result("none through 6", "scope:end6")


def reconstruct(base, case):
    live = base
    if len(case["edits"]) > 4:
        raise ValueError("CAPPED: more than four byte edits")
    for edit in case["edits"]:
        if len(edit) == 2:
            old, replacement = (bytes.fromhex(s) for s in edit)
        elif len(edit) == 4:
            old, prefix, spaces, suffix = edit
            if type(spaces) is not int or not 0 <= spaces <= MAX_FIXTURE_BYTES:
                raise ValueError("CAPPED: invalid pad")
            old = bytes.fromhex(old)
            replacement = bytes.fromhex(prefix) + b" " * spaces + bytes.fromhex(suffix)
        else:
            raise ValueError("bad fixture recipe")
        if not old or live.count(old) != 1:
            raise ValueError(f"nonunique needle for {case['id']}")
        if len(live) - len(old) + len(replacement) > MAX_FIXTURE_BYTES:
            raise ValueError("CAPPED: fixture byte length")
        live = live.replace(old, replacement, 1)
    return live


def main(path):
    with path.open("rb") as handle:
        raw = handle.read(MAX_FIXTURE_FILE + 1)
    if len(raw) > MAX_FIXTURE_FILE:
        raise ValueError("CAPPED: fixture file byte bound")
    pack = json.loads(raw, object_pairs_hook=ordered_fixture_dict)
    cases, context = pack["cases"], pack["context"]
    if len(cases) > MAX_CASES:
        raise ValueError("CAPPED: fixture case count")
    if not cases or list(COLUMNS) != pack["columns"] or context["control"] is not None:
        raise ValueError("fixture schema or regular-mode premise")
    base, stdout, stderr = (bytes.fromhex(pack[k]) for k in ("base_hex", "stdout_hex", "stderr_hex"))
    if not 0 < len(base) <= MAX_FIXTURE_BYTES or len(stdout) > MAX_FIXTURE_BYTES or len(stderr) > MAX_FIXTURE_BYTES:
        raise ValueError("CAPPED: baseline byte bound")
    if synthetic_terminal(stdout, stderr, context["state"]) != "return":
        raise ValueError("not the agreed synthetic regular return context")
    groups, stops, reasons = Counter(), Counter(), Counter()
    keys = set()
    result_rows = []
    maximum = maximum_claimed = 0
    for case in cases:
        name = case["id"]
        if name in keys:
            raise ValueError(f"duplicate case {name}")
        keys.add(name)
        live = reconstruct(base, case)
        maximum = max(maximum, len(live))
        gen = case.get("state_patch", {})
        if set(gen) - {"digests_ok", "eof", "eof_before_deadline", "overflow"} or any(type(v) is not bool for v in gen.values()):
            raise ValueError("unexpected context patch")
        delta = case.get("live_length_delta", 0)
        if type(delta) is not int or not 0 <= delta <= 1:
            raise ValueError("fixture length-delta bound")
        st = dict(context["state"], **gen, live_bytes=len(live) + delta)
        first, predicate, parsed, counts, record = gate(live, stdout, stderr, context, st)
        if record is not None and (counts is None or any(record.get(k) != v for k, v in counts.items())):
            raise ValueError("inconsistent model publication")
        if counts is not None and set(counts) != set(COUNTERS):
            raise ValueError("optional or unset counters in publication")
        claimed = str(counts["stdout_bytes"]) if counts is not None else None
        observed = [
            first, predicate, parsed, counts is not None, record is not None,
            record is not None and "status" in record, claimed,
            "NOT RUN: after 6" if first == "none through 6" else "not reached",
        ]
        if observed != case["expected"]:
            raise ValueError(f"{name}: expected {case['expected']!r}; actual {observed!r}")
        if case.get("field") in PEAKS and record is not None:
            if name.endswith("/" + str(MAX_NAT)) and record.get(case["field"]) != MAX_NAT:
                raise ValueError("missing accepted peak scalar")
        if counts is not None:
            maximum_claimed = max(maximum_claimed, counts["stdout_bytes"])
        groups[case["group"]] += 1
        stops[first] += 1
        reasons[predicate] += 1
        result_rows.append([
            name, case["group"], case.get("field"), case.get("raw_token"), len(live),
            hashlib.sha256(live).hexdigest(), case["expected"], observed, len(stdout),
        ])
    header = {
        "schema": "g2-defense-results/v1",
        "source_pin": "928720a550f0a51cc93b88a417163b16562f5a94",
        "scope": "synthetic regular author model through condition 6 only",
        "counters": COUNTERS, "required_identity_and_other_fields": REQUIRED_META,
        "opaque_optional_peak_names": PEAKS,
        "fixture_file_sha256": hashlib.sha256(raw).hexdigest(),
        "base_live_bytes": len(base), "received_stdout_bytes": len(stdout),
        "max_fixture_bytes_including_lf": maximum,
        "max_published_child_stdout_decimal": str(maximum_claimed),
        "groups": dict(groups), "first_counts": dict(stops), "predicate_counts": dict(reasons),
        "result_columns": COLUMNS,
        "row_columns": [
            "id", "group", "field", "raw_token", "live_bytes_including_lf", "live_sha256",
            "expected", "observed", "received_stdout_bytes",
        ],
        "source_ranges_for_predicate": SOURCE_RANGES,
        "rows": result_rows,
    }
    print(json.dumps(header, separators=(",", ":"), ensure_ascii=False))


def ordered_fixture_dict(pairs):
    # The fixture schema itself need not sort keys, but duplicates are an error.
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("repeated key in the fixture pack")
        result[key] = value
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I -B check_literals.py FIXTURES.json")
    try:
        main(Path(sys.argv[1]))
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc

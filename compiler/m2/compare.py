"""G2 cleanup verdicts for already-bound launcher receipts."""

import hashlib
import json
import math
import re


LIMIT = 4096
MAX = (1 << 64) - 1
COUNTERS = (
    "owners_acquired", "owners_released", "held_before_close", "held_by_walk",
    "pool_acquired", "pool_released", "backstop_releases", "pool_released_at_close",
    "final_acquired", "final_released", "blocks_allocated", "blocks_freed", "stdout_bytes",
)
_REQUIRED = (*COUNTERS, "edition", "challenge", "phase", "subject", "observer", "status", "evidence")
_PEAKS = ("peak_frames", "peak_release_depth")
_CHALLENGE = re.compile(r"[0-9a-f]{32}")
_STRING_OR_SPACE = re.compile(rb'"(?:[^"\\]|\\.)*"|[ \t]')


class _SignedZero(int):
    pass


def _read_int(token):
    return _SignedZero(0) if token == "-0" else int(token)


def _read_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    return value


def _bad_constant(token):
    raise ValueError(f"invalid JSON literal {token}")


def _sorted_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    if list(result) != sorted(result):
        raise ValueError("unsorted keys")
    return result


def _live_object(line):
    value = json.loads(
        line.decode("utf-8"), object_pairs_hook=_sorted_object,
        parse_int=_read_int, parse_float=_read_float, parse_constant=_bad_constant,
    )
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    if any(token.group() in (b" ", b"\t") for token in _STRING_OR_SPACE.finditer(line)):
        raise ValueError("expected compact JSON")
    return value


def _unchecked(state):
    if not state["launched"]:
        return "launcher spawn failure"
    if not state["drainer_ran"]:
        return "launcher drainer off"
    if state["early_close"]:
        return "launcher premature read close"
    if not state["digests_ok"]:
        return "launcher receipt digest failure"
    if not state["exited_before_deadline"]:
        return "launcher deadline"
    if state["killed"]:
        return "launcher kill"
    if state["exit"] not in (0, 2, 3, 4):
        return "launcher unexpected exit"
    return None


def _matches_bytes(data, expected):
    return len(data) == expected["bytes"] and hashlib.sha256(data).hexdigest() == expected["sha256"]


def _matches_control_stop(control, arm_index, exit_code, stdout, stderr):
    stop = control and control["stop"]
    if stop is None:
        return None
    diagnostic = stop["stderr_by_arm"][arm_index].encode("ascii")
    return (
        exit_code == stop["exit"] and stderr == diagnostic
        and _matches_bytes(stdout, stop["stdout_prefix_of_reference_044"])
    )


def _last_stdout_record(stdout):
    end = len(stdout) - stdout.endswith(b"\n")
    first = stdout.rfind(b"\n", 0, end) + 1
    try:
        value = json.loads(stdout[first:end])
    except (ValueError, RecursionError):
        return first, {}
    return first, value if isinstance(value, dict) else {}


def _terminal_class(mapping, row, control, state, stdout, stderr, stop_matches):
    if not state["launched"]:
        return "no child"
    exit_code = state["exit"]
    if state["killed"] or not state["exited_before_deadline"] or exit_code not in (0, 2, 3, 4):
        return "interruption"
    if not stdout and any(
        exit_code == reason["exit"] and stderr == bytes.fromhex(reason["stderr_wire_hex"])
        for reason in mapping["before_decode"]
    ):
        return "before decode"
    if exit_code == 4:
        planted = (stop_matches and control["terminal_class"] == "planted allocation failure") or (
            row["terminal_class"] == "planted allocation failure" and row["plant"] is not None
            and _matches_bytes(stdout, row["compared"]["stdout"])
            and _matches_bytes(stderr, row["compared"]["stderr"])
        )
        return "planted allocation failure" if planted else "internal fault after decode"
    if exit_code == 2:
        return "internal fault after decode"
    if exit_code == 3:
        # Only unscheduled physical causes can waive the S1 zero check.
        # The waived-read twins can fail when copying the zero work balance.
        if control is None and stderr == b"m1 child: test balance copy\r\n" and (
            (row["row"], row["identity"]["tag"]) in (
                (78, "P01-waived-read-r1"), (79, "P01-waived-read-r1"),
                (94, "P1-waived-read-r1"), (95, "P1-waived-read-r1"),
            )
        ):
            return "uncontrolled physical incompleteness"
        # In this edition no start schedules a physical host stop. A failed
        # m1_open before it has a run falls back to the printer diagnostic.
        physical = (
            "M1 printer: open status or effect", "natural storage unavailable",
            "runtime table size limit", "runtime tables unavailable",
            "binary record sink unavailable", "pool box allocation",
            "record storage or sink unavailable", "visit counter limit",
            "hold storage unavailable", "sample storage unavailable",
            "box reference count limit", "callee frame allocation",
            "development account storage",
        )
        if any(stderr == ("m1 child: " + cause + "\r\n").encode() for cause in physical):
            return "uncontrolled physical incompleteness"
        return "unrecognized terminal"
    first, terminal = _last_stdout_record(stdout)
    if not stderr and terminal.get("kind") == "pre-entry" and first == 0:
        if isinstance(terminal.get("report"), dict):
            return "pre-entry refusal"
    if not stderr and terminal.get("kind") == "public-projection":
        projection = terminal.get("projection")
        if isinstance(projection, dict):
            if projection.get("stop") == {"axis": "work"} and "result" not in projection:
                return "allowance cut"
            if "result" in projection and "stop" not in projection:
                return "return"
    return "unrecognized terminal"


def _first_identity(v):
    if not v["owners_acquired"] - v["owners_released"] == v["held_before_close"] == v["held_by_walk"]:
        return "I-1"
    if v["pool_acquired"] < v["pool_released"]:
        return "I-2"
    if (v["backstop_releases"] != v["held_before_close"]
            or v["pool_released_at_close"] != v["pool_acquired"] - v["pool_released"]):
        return "I-3"
    if (v["final_acquired"] != v["owners_acquired"] + v["pool_acquired"]
            or v["final_released"] != (v["owners_released"] + v["backstop_releases"]
                                       + v["pool_released"] + v["pool_released_at_close"])):
        return "I-4"
    if v["final_acquired"] != v["final_released"] or v["blocks_allocated"] != v["blocks_freed"]:
        return "I-5"
    return None


def judge(mapping, row, state, live, stdout, stderr, *, control=None, arm=None):
    """Return the first cleanup check and terminal class, independently of conclusion.

    For 19b, arm is K from the bound development image manifest. For 5, it is
    'release' or 'call'. Other arms do not change the cleanup rules.
    """
    frozen = mapping["rows"][row - 1]
    if type(row) is not int or row < 1 or frozen["row"] != row:
        raise ValueError("expected a frozen row number")
    rule = next(item for item in mapping["controls"] if item["id"] == control) if control else None
    if rule is not None and rule["binding_row"] != row:
        raise ValueError("control bound to another row")
    arm_index = 0
    arm_counts = rule["counts"] if rule else None
    if control == "5":
        arm_index, choice = next((i, item) for i, item in enumerate(rule["arms"]) if item["arm"] == arm)
        arm_counts = choice["counts"]
    if control == "19b" and (type(arm) is not int or not any(item["K"] == arm for item in rule["arms"])):
        raise ValueError("19b needs a frozen offset from the image manifest")

    stop_matches = _matches_control_stop(rule, arm_index, state["exit"], stdout, stderr)
    terminal = _terminal_class(mapping, frozen, rule, state, stdout, stderr, stop_matches)
    record = None
    counts = None

    def verdict(first, detail=None, cleanup="FAIL"):
        # The receipt binds the complete live line. Until condition 2 passes
        # there are no validated counts and no record to publish. Later checks
        # still use the original object, but the writer only sees scalar fields.
        reported = None
        if counts is not None:
            reported = {
                key: record[key] for key in (*_REQUIRED, *_PEAKS, "counter_offset")
                if key in record and (record[key] is None or type(record[key]) in (str, int))
            }
        return dict(cleanup=cleanup, first=first, terminal_class=terminal, detail=detail,
                    record=reported, counts=counts, stop_matches=stop_matches)

    unchecked = _unchecked(state)
    if unchecked is not None:
        return verdict(unchecked, cleanup="UNCHECKED")
    if (not state["eof"] or not state["eof_before_deadline"] or state["overflow"]
            or len(live) != state["live_bytes"] or len(live) > LIMIT
            or not live.endswith(b"\n") or live.count(b"\n") != 1 or b"\r" in live):
        return verdict("1", "expected one complete live line within the bound and deadline")
    try:
        record = _live_object(live[:-1])
    except (ValueError, RecursionError) as exc:
        return verdict("2", str(exc))
    missing = [key for key in _REQUIRED if key not in record]
    if missing:
        return verdict("2", f"missing keys {', '.join(missing)}")
    if "counter_offset" in record and control != "19b":
        return verdict("2", "counter_offset is reserved for control 19b")
    for key in (*COUNTERS, *_PEAKS):
        if key in record and (type(record[key]) is not int or not 0 <= record[key] <= MAX):
            return verdict("2", f"{key} is not a bounded natural literal")
    counts = {key: record[key] for key in COUNTERS}
    if control == "19b":
        offset = record.get("counter_offset")
        if type(offset) is not int or offset != arm:
            return verdict("offset binding", "record offset differs from the image manifest")
        for key in COUNTERS:
            if key not in rule["unoffset_keys"]:
                counts[key] -= offset
                if counts[key] < 0:
                    return verdict("offset binding", f"{key} is below the image offset")
    challenge = state["challenge"]
    if (record["edition"] != mapping["edition"] or not isinstance(challenge, str)
            or _CHALLENGE.fullmatch(challenge) is None or record["challenge"] != challenge):
        return verdict("3", "edition or launch challenge does not match")
    if terminal == "unrecognized terminal":
        return verdict("4", "captured stdout and exit do not give a known terminal class")
    expected_identity = ("before-decode", None, None) if terminal == "before decode" else (
        "decoded", frozen["subject"], frozen["identity"]["observer"],
    )
    if (record["phase"], record["subject"], record["observer"]) != expected_identity:
        return verdict("4", "phase, subject or observer does not match")
    if counts["stdout_bytes"] != len(stdout):
        return verdict("5", "stdout_bytes differs from the capture")
    if record["evidence"] != "ok":
        return verdict("6", "runtime does not vouch for its counters")
    identity = _first_identity(counts)
    if identity is not None:
        return verdict(identity)

    held = 0
    if terminal == "internal fault after decode":
        if stop_matches:
            held = arm_counts["held_before_close"]
        elif (not rule and frozen["terminal_class"] == terminal
              and _matches_bytes(stdout, frozen["compared"]["stdout"])
              and _matches_bytes(stderr, frozen["compared"]["stderr"])
              and state["exit"] == frozen["child_exit"]):
            held = frozen["expected_counts"]["held_before_close"]
    if terminal != "uncontrolled physical incompleteness" and counts["held_before_close"] != held:
        return verdict("8", f"expected held_before_close {held}")
    minima = rule["minima"] if rule else frozen["minima"]
    for key, minimum in minima.items():
        if counts[key] < minimum:
            return verdict("8", f"{key} is below the frozen minimum {minimum}")
    return verdict("all checks", cleanup="PASS")

"""Frozen byte mutations for the G2 comparer-only controls."""

import hashlib
import json
import re
import secrets


def _line(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii") + b"\n"


def _synthetic(mapping, control, stdout, stderr, exit_code):
    challenge = secrets.token_hex(16)
    phase = control["record_phase"]
    live = _line(dict(
        control["counts"], edition=mapping["edition"], challenge=challenge,
        phase=phase, subject=control["bindings"]["subject"] if phase == "decoded" else None,
        observer=control["observer"] if phase == "decoded" else None,
        status="done" if exit_code == 0 else "invalid", evidence="ok", stdout_bytes=len(stdout),
    ))
    state = dict(launched=True, drainer_ran=True, eof=True, eof_before_deadline=True,
                 overflow=False, live_bytes=len(live), early_close=False,
                 exited_before_deadline=True, killed=False, digests_ok=True, challenge=challenge)
    state["exit"] = exit_code
    return dict(state=state, live=live, stdout=stdout, stderr=stderr)


def _make_case(control, baseline, live, *, source, arm=None, stdout=None, cleanup=None, first=None):
    expected_cleanup = control["cleanup"] if cleanup is None else cleanup
    if first is None:
        match = re.search(r"condition ([1-8])", control["first_detector_phase"])
        if match is None:
            raise ValueError(f"missing first cleanup check for control {control['id']}")
        first = match[1]
    return dict(
        row=control["binding_row"], control=control["id"], arm=arm,
        state=dict(baseline["state"], live_bytes=len(live), overflow=len(live) > 4096),
        rebound={k: {"sha256": hashlib.sha256(v).hexdigest(), "bytes": len(v)}
                 for k, v in (("live", live), ("stderr", baseline["stderr"]),
                              ("stdout", baseline["stdout"] if stdout is None else stdout),
                              ("exit", str(baseline["state"]["exit"]).encode("ascii")))},
        live=live[:4096], stdout=baseline["stdout"] if stdout is None else stdout,
        stderr=baseline["stderr"], source=source,
        expected_first=first, expected_cleanup=expected_cleanup,
        expected_class=control["terminal_class"],
    )


def _check_baseline(base, counts, stdout_length):
    record = json.loads(base["live"])
    if any(record.get(key) != value for key, value in counts.items()):
        raise ValueError("live baseline differs from the frozen fixture")
    if record["stdout_bytes"] != stdout_length or record["challenge"] != base["state"]["challenge"]:
        raise ValueError("live baseline does not match its capture")
    return record


def _checked_capture(data, binding):
    if len(data) != binding["bytes"] or hashlib.sha256(data).hexdigest() != binding["sha256"]:
        raise ValueError("capture differs from the frozen fixture")


def cases(mapping, read_capture, *, baselines=None):
    """Yield comparer inputs and frozen first-detector assertions.

    read_capture(row) supplies the frozen stdout and stderr. An optional
    baselines mapping supplies receipt-verified dictionaries with state, live,
    stdout and stderr, keyed by '44', '7-prior', '8-leak' and '29a'. The caller
    rebinds each mutated receipt before judging an independent replay. Missing
    baselines produce synthetic author fixtures. These fixtures never launch a
    process and provide no evidence that their source launches took place.
    """
    supplied = {} if baselines is None else baselines
    controls = {item["id"]: item for item in mapping["controls"]}
    honest = controls["31"]
    row = honest["binding_row"]
    stdout, stderr = read_capture(row)
    frozen = mapping["rows"][row - 1]["compared"]
    _checked_capture(stdout, frozen["stdout"])
    _checked_capture(stderr, frozen["stderr"])
    base = supplied.get("44") or _synthetic(mapping, honest, stdout, stderr, 0)
    _checked_capture(base["stdout"], frozen["stdout"])
    _checked_capture(base["stderr"], frozen["stderr"])
    record = _check_baseline(base, honest["baseline"], len(stdout))
    source = "receipt-derived" if "44" in supplied else "synthetic"

    def case(control, live, **options):
        return _make_case(controls[control], base, live, source=source, **options)

    prior = supplied.get("7-prior") or _synthetic(mapping, controls["7"], stdout, stderr, 0)
    _checked_capture(prior["stdout"], frozen["stdout"])
    _checked_capture(prior["stderr"], frozen["stderr"])
    previous = _check_baseline(prior, honest["baseline"], len(stdout))
    if previous["challenge"] == record["challenge"]:
        raise ValueError("control 7 needs two distinct challenges")
    replay_source = "receipt-derived" if {"44", "7-prior"} <= supplied.keys() else "synthetic"
    yield _make_case(controls["7"], base, prior["live"], source=replay_source)

    leak = supplied.get("8-leak") or _synthetic(mapping, controls["1"], stdout, stderr, 0)
    _checked_capture(leak["stdout"], frozen["stdout"])
    _checked_capture(leak["stderr"], frozen["stderr"])
    leaking = _check_baseline(leak, controls["8"]["counts"], len(stdout))
    leak_source = "receipt-derived" if "8-leak" in supplied else "synthetic"
    yield _make_case(controls["8"], leak, _line(dict(leaking, status="incomplete")), source=leak_source)

    yield case("9", _line(dict(record, **controls["9"]["counts"])))
    duplicate = f'"pool_acquired":{record["pool_acquired"]},'.encode("ascii")
    yield case("10", base["live"].replace(duplicate, duplicate * 2, 1))
    if 2 * len(base["live"]) > 4096:
        raise ValueError("control 11 needs two whole lines below the record bound")
    yield case("11", base["live"] * 2)
    if not base["live"].endswith(b"\n") or not stdout.endswith(b"\n"):
        raise ValueError("controls 12a and 18 need their source LF")
    yield case("12a", base["live"][:-1])
    yield case("18", base["live"], stdout=stdout[:-1])

    for arm in controls["22a"]["arms"]:
        delta = arm["bytes"] - len(base["live"])
        if delta < 0:
            raise ValueError("control 22a needs a baseline shorter than its padding target")
        padded = _line(dict(record, status=record["status"] + " " * delta))
        if len(padded) != arm["bytes"]:
            raise ValueError("control 22a padding did not reach the exact bound")
        yield case("22a", padded, arm=arm["bytes"], cleanup=arm["cleanup"],
                   first="all checks" if arm["cleanup"] == "PASS" else "1")
    absent = dict(record)
    del absent["held_by_walk"]
    yield case("23", _line(absent))
    original_token = f'"owners_acquired":{record["owners_acquired"]},'.encode("ascii")
    max_value = (1 << 64) - 1
    for literal in ("-1", "1.0", "1e3", str(max_value + 1)):
        replacement = f'"owners_acquired":{literal},'.encode("ascii")
        yield case("24", base["live"].replace(original_token, replacement, 1), arm=literal)
    yield case("25", _line(dict(record, edition="UNKNOWN")))
    yield case("26", _line(dict(record, phase="before-decode", subject=None, observer=None)), arm="phase")
    yield case("26", _line(dict(record, observer="ordinary")), arm="observer")

    bad_envelope = next(item for item in mapping["before_decode"]
                        if item["stderr_text"] == "m1 child: invalid M1-offer-1 envelope\n")
    before_stderr = bytes.fromhex(bad_envelope["stderr_wire_hex"])
    before = supplied.get("29a") or _synthetic(mapping, controls["29a"], b"", before_stderr, bad_envelope["exit"])
    if before["stdout"] or before["stderr"] != before_stderr or before["state"]["exit"] != bad_envelope["exit"]:
        raise ValueError("control 29b needs the frozen before-decode terminal")
    decoded = _check_baseline(before, controls["29a"]["counts"], 0)
    bad_subject = _line(dict(decoded, subject=controls["29b"]["bindings"]["subject"]))
    before_source = "receipt-derived" if "29a" in supplied else "synthetic"
    yield _make_case(controls["29b"], before, bad_subject, source=before_source)

    for arm in honest["arms"]:
        yield case("31", _line(dict(record, **arm["replace"])), arm=arm["case"],
                   cleanup=arm["cleanup"], first=arm["first"])


def assert_result(case, result):
    """Require a fixture's class, cleanup and exact first check."""
    for actual, expected in (("first", "expected_first"), ("cleanup", "expected_cleanup"),
                             ("terminal_class", "expected_class")):
        if result[actual] != case[expected]:
            raise AssertionError(
                f"control {case['control']} arm {case['arm']!r}: "
                f"{actual} expected {case[expected]!r}, got {result[actual]!r}"
            )

"""Serial, synthetic author desk check; imports no Loom modules or code."""
import copy
import json
from pathlib import Path
import resource

CAP_OBS = 16
CAP_BYTES = 4096
LIMIT_AS = 1 << 30
NO_STOP = None

class ReachedCap(Exception):
    pass

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def limited_append(trace, row):
    if len(trace) >= CAP_OBS:
        raise ReachedCap("observations per trace")
    trace.append(row)

def fixture():
    with Path(__file__).with_name("FIXTURES.json").open("rb") as source:
        raw = source.read(CAP_BYTES + 1)
    if len(raw) > CAP_BYTES:
        raise ReachedCap("fixture bytes")
    f = json.loads(raw)
    require(f["quotes"] == {
        "outer": {"constructor": "natural_bits", "primitive": "Sub", "left": 1, "right": 1},
        "inner_known": {"constructor": "natural_bits", "primitive": "Add", "left": 1, "right": 1},
        "inner_unavailable": {"constructor": "Unavailable", "primitive": "Add",
                              "reason": "synthetic missing safe bound for inner add"},
        "later": {"constructor": "structural", "structural": "Return"},
    }, "only the four selected quotes")
    require(f["payloads"] == {"inner": "inner-ok", "later": "later-ok"}, "callback tokens")
    require([(c["id"], c["budget"], c["inner"]) for c in f["cases"]] == [
        ("inner-insufficient", 8, "inner_known"), ("inner-success", 9, "inner_known"),
        ("inner-unavailable", 9, "inner_unavailable"), ("outer-refusal", 3, "inner_known"),
    ], "fixed four selections")
    require(len({c["marker"] for c in f["cases"]}) == 4
            and all(c["marker"] == "marker-" + c["id"] for c in f["cases"]),
            "unique sentinel per fresh meter")
    return f

# Path 1: mutable branch/callback desk transcription of meter.ml, not an OCaml
# bridge. Deliberate controls are active in this path only.
def api_estimate(spec):
    ctor = spec["constructor"]
    if ctor == "structural":
        event = {"tag": "Structural", "structural": spec["structural"]}
        a = r = t = w = 0
    else:
        event = {"tag": "Arithmetic", "primitive": spec["primitive"]}
        if ctor == "Unavailable":
            return {"tag": "Unavailable", "event": event, "reason": spec["reason"]}
        assert ctor == "natural_bits"
        left, right = spec["left"], spec["right"]
        assert left > 0 and right > 0
        a, t, w = left + right, 0, max(left, right)
        r = left if spec["primitive"] == "Sub" else w + 1
    return {"tag": "Known", "bill": {"event": event, "invoice": {
        "a": a, "r": r, "t": t, "w": w, "total": (a + r) + (t + w)}}}

class Meter:
    def __init__(self, budget, control):
        self.state = ("Running", {"budget": budget, "used": 0, "remaining": budget})
        self.control = control

    def accounting(self):
        state, payload = self.state
        return payload if state == "Running" else payload["accounting"]

    def stopped(self):
        state, payload = self.state
        return payload if state == "Stopped" else NO_STOP

    def pay(self, at, estimate, build):
        status, payload = self.state
        if status == "Stopped":
            stop = payload
            if self.control == "relocate_returned_stop":
                stop = {**stop, "at": at}
            return {"tag": "Error", "stop": stop}
        balance = payload

        def latch(event, cause):
            stop = {"cause": cause, "failed_event": event, "at": at,
                    "failed_operation_debit": 0, "accounting": balance}
            self.state = ("Stopped", stop)
            return {"tag": "Error", "stop": stop}

        if estimate["tag"] == "Unavailable":
            reason = estimate["reason"]
            if not reason.strip():
                raise ValueError("missing unavailable-bound reason")
            return latch(estimate["event"], {"tag": "Bound_unavailable", "reason": reason})
        bill = estimate["bill"]
        cost = bill["invoice"]["total"]
        if balance["remaining"] < cost:
            refused = latch(bill["event"], {"tag": "Insufficient", "invoice": bill["invoice"]})
            if self.control == "invoke_refused_known_build":
                build(bill)
            return refused
        if cost != 0:
            self.state = ("Running", {**balance, "used": balance["used"] + cost,
                                     "remaining": balance["remaining"] - cost})
        return {"tag": "Ok", "value": build(bill)}

class Marker(Exception):
    """Only the current trace's exact sentinel is accepted by the catch."""

def callback_trace(f, case, control=None):
    meter = Meter(case["budget"], control)
    trace = []
    calls = {"outer": 0, "inner": 0, "later": 0}
    markers = {"raised": 0, "caught": 0}
    quotes = {k: api_estimate(v) for k, v in f["quotes"].items()}
    marker = Marker(case["marker"])

    def see(phase, **data):
        limited_append(trace, copy.deepcopy({
            "phase": phase, "accounting": meter.accounting(), "stopped": meter.stopped(),
            "callbacks": calls, "markers": markers, **data,
        }))

    def inner(bill):
        calls["inner"] += 1
        see("inner.enter", bill=bill)
        return f["payloads"]["inner"]

    def outer(bill):
        calls["outer"] += 1
        estimate = quotes[case["inner"]]
        see("outer.enter", bill=bill, next_inner_estimate=estimate)
        result = meter.pay("inner", estimate, inner)
        see("inner.outcome", result=result)
        markers["raised"] += 1
        see("outer.raise", marker=case["marker"])
        raise marker

    def later(bill):
        calls["later"] += 1
        see("later.enter", bill=bill)
        return f["payloads"]["later"]

    see("fresh", outer_estimate=quotes["outer"])
    initial = meter.state
    try:
        result = meter.pay("outer", quotes["outer"], outer)
    except Marker as caught:
        if caught is not marker:
            raise
        if control == "rollback_on_marker":
            meter.state = initial
        markers["caught"] += 1
        result = {"tag": "Raised", "marker": case["marker"]}
    see("outer.outcome", result=result)
    see("later.request", estimate=quotes["later"])
    see("later.outcome", result=meter.pay("later", quotes["later"], later))
    return trace

# Path 2: transition oracle, no callbacks and no calls into path 1. The
# certificate is built from the selected tariff equations in METER.md's table,
# a (balance, frozen stop) transition, and an explicit event script.
def reference_trace(f, case):
    source = f["quotes"]
    p_arg = source["outer"]["left"] + source["outer"]["right"]
    p_result = source["outer"]["left"]
    p_work = max(source["outer"]["left"], source["outer"]["right"])
    q_arg = source["inner_known"]["left"] + source["inner_known"]["right"]
    q_work = max(source["inner_known"]["left"], source["inner_known"]["right"])
    p = {"a": p_arg, "r": p_result, "t": 0, "w": p_work, "total": p_arg + p_result + p_work}
    q = {"a": q_arg, "r": q_work + 1, "t": 0, "w": q_work, "total": q_arg + 1 + 2 * q_work}
    event_sub, event_add = ({"tag": "Arithmetic", "primitive": op} for op in ("Sub", "Add"))
    outer_est = {"tag": "Known", "bill": {"event": event_sub, "invoice": p}}
    inner_est = {"tag": "Known", "bill": {"event": event_add, "invoice": q}}
    if case["inner"] == "inner_unavailable":
        inner_est = {"tag": "Unavailable", "event": event_add,
                     "reason": source["inner_unavailable"]["reason"]}
    return_est = {"tag": "Known", "bill": {"event": {"tag": "Structural", "structural": "Return"},
                  "invoice": {field: 0 for field in ("a", "r", "t", "w", "total")}}}
    budget = case["budget"]

    def accounting(remaining):
        return {"budget": budget, "used": budget - remaining, "remaining": remaining}

    def transition(current, at, estimate):
        remaining, frozen_stop = current
        if frozen_stop is not None:
            return current, {"tag": "Error", "stop": frozen_stop}
        if estimate["tag"] == "Known":
            bill = estimate["bill"]
            price = bill["invoice"]["total"]
            if price <= remaining:
                return (remaining - price, None), None
            event = bill["event"]
            cause = {"tag": "Insufficient", "invoice": bill["invoice"]}
        else:
            event = estimate["event"]
            cause = {"tag": "Bound_unavailable", "reason": estimate["reason"]}
        failure = {"at": at, "failed_event": event, "cause": cause,
                   "accounting": accounting(remaining), "failed_operation_debit": 0}
        return (remaining, failure), {"tag": "Error", "stop": failure}

    trace = []
    state = (budget, None)
    counts = (0, 0, 0)
    signal = (0, 0)

    def emit(name, **data):
        remaining, stop = state
        limited_append(trace, {"phase": name, "accounting": accounting(remaining), "stopped": stop,
                               "callbacks": dict(zip(("outer", "inner", "later"), counts)),
                               "markers": dict(zip(("raised", "caught"), signal)), **data})

    emit("fresh", outer_estimate=outer_est)
    state, verdict = transition(state, "outer", outer_est)
    if verdict is None:
        counts = (1, 0, 0)
        emit("outer.enter", bill=outer_est["bill"], next_inner_estimate=inner_est)
        state, inner = transition(state, "inner", inner_est)
        if inner is None:
            counts = (1, 1, 0)
            emit("inner.enter", bill=inner_est["bill"])
            inner = {"tag": "Ok", "value": f["payloads"]["inner"]}
        emit("inner.outcome", result=inner)
        signal = (1, 0)
        emit("outer.raise", marker=case["marker"])
        signal = (1, 1)
        verdict = {"tag": "Raised", "marker": case["marker"]}
    emit("outer.outcome", result=verdict)
    emit("later.request", estimate=return_est)
    state, finished = transition(state, "later", return_est)
    if finished is None:
        counts = (counts[0], counts[1], 1)
        emit("later.enter", bill=return_est["bill"])
        finished = {"tag": "Ok", "value": f["payloads"]["later"]}
    emit("later.outcome", result=finished)
    return trace

def differences(expected, actual, path=""):
    if type(expected) is not type(actual):
        return {"field": path, "expected": expected, "actual": actual}
    if isinstance(expected, dict):
        if set(expected) != set(actual):
            return {"field": path, "expected_keys": sorted(expected), "actual_keys": sorted(actual)}
        for key in expected:
            diff = differences(expected[key], actual[key], f"{path}.{key}" if path else key)
            if diff:
                return diff
        return None
    if expected != actual:
        return {"field": path, "expected": expected, "actual": actual}
    return None

def earliest(expected, actual):
    for index, (want, got) in enumerate(zip(expected, actual), 1):
        if want["phase"] != got["phase"]:
            return {"index": index, "expected_phase": want["phase"], "actual_phase": got["phase"],
                    "field": "phase", "expected": want["phase"], "actual": got["phase"]}
        diff = differences(want, got)
        if diff:
            return {"index": index, "expected_phase": want["phase"], "actual_phase": got["phase"], **diff}
    if len(expected) != len(actual):
        return {"field": "length", "expected": len(expected), "actual": len(actual)}
    return None

PREDICTED_FINAL = {
    # trace size, (budget, used, remaining), counts, marks, latched location, cause
    "inner-insufficient": (7, (8, 4, 4), (1, 0, 0), (1, 1), "inner", "Insufficient"),
    "inner-success": (9, (9, 9, 0), (1, 1, 1), (1, 1), None, None),
    "inner-unavailable": (7, (9, 4, 5), (1, 0, 0), (1, 1), "inner", "Bound_unavailable"),
    "outer-refusal": (4, (3, 0, 3), (0, 0, 0), (0, 0), "outer", "Insufficient"),
}

def contract(case, trace):
    length, final_account, calls, markers, fail_at, cause = PREDICTED_FINAL[case["id"]]
    require(len(trace) == length, "predeclared trace size")
    tail = trace[-1]
    require(tuple(tail["accounting"][f] for f in ("budget", "used", "remaining")) == final_account,
            "predeclared final account")
    require(tuple(tail["callbacks"][f] for f in ("outer", "inner", "later")) == calls,
            "predeclared callback counts")
    require(tuple(tail["markers"][f] for f in ("raised", "caught")) == markers,
            "predeclared marker counts")
    seen_stop = None
    previous_used = 0
    errors = 0
    for row in trace:
        a = row["accounting"]
        require(a["budget"] == case["budget"] and min(a.values()) >= 0
                and a["used"] + a["remaining"] == a["budget"], "conservation")
        cost = row["bill"]["invoice"]["total"] if row["phase"].endswith(".enter") else 0
        require(a["used"] - previous_used == cost, "only invoked paid events debit")
        previous_used = a["used"]
        stop = row["stopped"]
        if seen_stop is not None:
            require(stop == seen_stop and not row["phase"].endswith(".enter"), "fixed stop, no stopped build")
        if stop is not None:
            require(stop["accounting"] == a and stop["failed_operation_debit"] == 0, "zero failed debit")
            seen_stop = stop
        result = row.get("result", {})
        if result.get("tag") == "Error":
            errors += 1
            require(result["stop"] == stop and stop is not None, "same error and latched stop")
    if fail_at is None:
        require(seen_stop is None and errors == 0 and tail["result"] == {"tag": "Ok", "value": "later-ok"},
                "free result on running meter")
    else:
        require(seen_stop["at"] == fail_at and seen_stop["cause"]["tag"] == cause and errors == 2
                and tail["result"] == {"tag": "Error", "stop": seen_stop}, "first stop preserved end-to-end")
    return errors

CONTROL_EXPECTED = {
    "rollback_on_marker": ["outer.outcome:accounting.used", "outer.outcome:accounting.used",
                           "outer.outcome:accounting.used", None],
    "relocate_returned_stop": ["later.outcome:result.stop.at", None, "later.outcome:result.stop.at",
                               "later.outcome:result.stop.at"],
    "invoke_refused_known_build": ["inner.outcome:phase", None, None, "outer.outcome:phase"],
}

def main():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    require(0 <= soft <= LIMIT_AS and 0 <= hard <= LIMIT_AS, "enforce 1 GiB address-space cap")
    f = fixture()
    traces = []
    controls = []
    detected = 0
    max_observations = 0
    for index, c in enumerate(f["cases"]):
        wanted = reference_trace(f, c)
        got = callback_trace(f, c)
        diff = earliest(wanted, got)
        require(diff is None, f"{c['id']}: {diff}")
        errors = contract(c, got)
        traces.append({"case": c["id"], "observations": got, "error_returns": errors})
        max_observations = max(max_observations, len(wanted), len(got))
        for control, expectations in CONTROL_EXPECTED.items():
            planted = callback_trace(f, c, control)
            max_observations = max(max_observations, len(planted))
            diff = earliest(wanted, planted)
            label = None if diff is None else f"{diff['expected_phase']}:{diff['field']}"
            require(label == expectations[index], f"{c['id']}/{control}: {diff}")
            detected += diff is not None
            controls.append({"case": c["id"], "control": control, "observations": len(planted),
                             "first_difference": diff})
    print(json.dumps({
        "status": "PASS", "standing": "synthetic serial author desk evidence; no OCaml executed",
        "case_count": len(traces), "exact_model_agreements": len(traces),
        "baseline_observations_per_model": sum(len(t["observations"]) for t in traces),
        "maximum_observations_any_trace": max_observations, "observation_cap_per_trace": CAP_OBS,
        "fixture_byte_cap": CAP_BYTES, "address_space_cap_bytes": soft,
        "negative_control_runs": len(controls), "negative_controls_detected": detected,
        "negative_control_unchanged": len(controls) - detected,
        "negative_control_observations": sum(c["observations"] for c in controls),
        "traces": traces, "controls": controls,
    }, indent=2))

if __name__ == "__main__":
    try:
        main()
    except ReachedCap as exc:
        raise SystemExit(f"CAPPED: {exc}")

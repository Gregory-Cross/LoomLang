"""Standalone finite model. No Loom code, external packages, processes or network."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, replace
from itertools import product
import json
from pathlib import Path
import resource
import sys


LIMIT_STEPS = 10
LIMIT_HISTORIES = 4096
LIMIT_BYTES = 1024**3
BUDGETS = (0, 1, 2)
KINDS = ("entry", "literal", "return", "empty_tuple", "unavailable")
PAIR = ("A", "B")
ORDERS = ("AB", "BA")
# Predictions committed separately. P denotes each of the three paid kinds.
PREDICTED_CLASS = {
    0: dict(PP=6, PR=6, PU=6, RR=6, RU=6, UU=6),
    1: dict(PP=22, PR=10, PU=14, RR=6, RU=6, UU=6),
    2: dict(PP=28, PR=10, PU=14, RR=6, RU=6, UU=6),
}
PREDICTED_PER_BUDGET = {
    0: (150, 64, 6, 144, 0, 16, 2),
    1: (366, 208, 66, 300, 72, 4, 20),
    2: (420, 244, 318, 102, 18, 4, 74),
}
RULES = {
    "stale_balance": "After a failed CAS, a new read sees the current identity but prepares a Running replacement from the prior accounting.",
    "lost_cas_is_success": "A failed debit CAS authorizes a callback, and a failed stop CAS returns its proposed stop, though neither wrote the meter.",
    "callback_before_commit": "Before the first paid attempt, call back once early; retain that return across retries instead of calling back again.",
    "retain_losing_reason": "A losing unavailable stop attempt substitutes its own reason text into a later returned unavailable stop, leaving the stored latch alone.",
    "reopen_stopped": "Read the accounting in Stopped as if Running, permitting ordinary decisions including paid reopening or a new stop.",
    "cancel_callback": "On callback entry, if the global meter is now Stopped, return that error instead of running an earlier authorized callback.",
    "zero_before_affordability": "Within Running and Known, test for zero before affordability.",
    "copy_saved_stop": "At later reads of Stopped, return a value-identical copy of the saved stop.",
    "compare_running_contents": "Compare Running accounting contents rather than replacement identity; no other rule changes.",
}
EQUIVALENT_RULES = {"zero_before_affordability", "copy_saved_stop", "compare_running_contents"}


def require(test, reason):
    if not test:
        raise RuntimeError(reason)


@dataclass(frozen=True)
class Quote:
    label: str
    kind: str
    location: str
    event: str
    invoice: tuple[int, int, int, int, int] | None
    reason: str | None


@dataclass(frozen=True)
class Failure:
    code: str
    event: str
    location: str
    invoice: tuple[int, int, int, int, int] | None
    reason: str | None
    account: tuple[int, int, int]


@dataclass(frozen=True)
class Meter:
    account: tuple[int, int, int]
    version: int = 0
    stop: Failure | None = None


@dataclass(frozen=True)
class Result:
    count: int | None = None
    stop: Failure | None = None


@dataclass(frozen=True)
class Local:
    pc: str = "read"
    count: int = 0
    result: Result | None = None
    expected: Meter | None = None
    basis: Meter | None = None
    proposal: Meter | None = None
    stale: Meter | None = None
    losing_reason: str | None = None


@dataclass(frozen=True)
class Step:
    label: str
    action: str
    before: Meter
    after: Meter
    old: Local
    new: Local


@dataclass(frozen=True)
class Run:
    state: Meter
    pair: tuple[Local, Local]
    history: tuple[Step, ...]


def quote_from_fixture(fixture, label, kind):
    row = fixture["kinds"][kind]
    return Quote(
        label, kind, fixture["locations"][label], row["event"],
        tuple(row["invoice"]) if row["invoice"] is not None else None,
        fixture["unavailable_reasons"].get(label) if kind == "unavailable" else None,
    )


def compare(expected, current, rule):
    if rule == "compare_running_contents":
        return expected.stop is None and current.stop is None and expected.account == current.account
    return expected.version == current.version


def take_step(state, local, q, rule):
    """One labelled transition derived from meter.ml 121-148."""
    after = state
    if local.pc == "read":
        if state.stop is not None and rule != "reopen_stopped":
            failure = state.stop
            if rule == "copy_saved_stop":
                failure = replace(failure)
            if rule == "retain_losing_reason" and local.losing_reason is not None and failure.reason is not None:
                failure = replace(failure, reason=local.losing_reason)
            action = "read-stopped"
            new = replace(local, pc="done", result=Result(stop=failure), expected=state, basis=state, proposal=None)
        else:
            basis = local.stale if rule == "stale_balance" and local.stale is not None else state
            budget, used, remaining = basis.account
            if q.invoice is None:
                require(isinstance(q.reason, str) and q.reason.strip(), "fixture reason missing")
                failure = Failure("fuel.bound_unavailable", q.event, q.location, None, q.reason, basis.account)
            else:
                total = q.invoice[4]
                failure = None
                if not (rule == "zero_before_affordability" and total == 0) and remaining < total:
                    failure = Failure("fuel.insufficient", q.event, q.location, q.invoice, None, basis.account)
            if failure is not None:
                action = "read-stop"
                new = replace(local, pc="try", expected=state, basis=basis, proposal=Meter(basis.account, -1, failure))
            elif total == 0:
                action = "read-free"
                new = replace(local, pc="callback", expected=state, basis=basis, proposal=None)
            else:
                action = "read-debit"
                pc = "early" if rule == "callback_before_commit" and local.count == 0 else "try"
                proposal = Meter((budget, used + total, remaining - total), -1)
                new = replace(local, pc=pc, expected=state, basis=basis, proposal=proposal)
    elif local.pc == "early":
        action = "early-callback"
        new = replace(local, pc="try", count=local.count + 1)
    elif local.pc == "try":
        proposal = local.proposal
        require(proposal is not None and local.expected is not None, "missing proposal")
        is_stop = proposal.stop is not None
        edge = "stop" if is_stop else "debit"
        if compare(local.expected, state, rule):
            action = "commit-" + edge
            after = replace(proposal, version=state.version + 1)
            if is_stop:
                new = replace(local, pc="done", result=Result(stop=after.stop))
            elif rule == "callback_before_commit" and local.count:
                new = replace(local, pc="done", result=Result(count=local.count))
            else:
                new = replace(local, pc="callback")
        elif rule == "lost_cas_is_success":
            action = "lost-" + edge + "-as-success"
            new = (replace(local, pc="done", result=Result(stop=proposal.stop)) if is_stop
                   else replace(local, pc="callback"))
        else:
            action = "lost-" + edge
            new = replace(
                local, pc="read",
                stale=local.basis if rule == "stale_balance" else None,
                losing_reason=proposal.stop.reason if rule == "retain_losing_reason" and is_stop else local.losing_reason,
            )
    elif local.pc == "callback":
        if rule == "cancel_callback" and state.stop is not None:
            action = "cancel-callback"
            new = replace(local, pc="done", result=Result(stop=state.stop))
        else:
            action = "callback"
            new = replace(local, pc="done", count=local.count + 1, result=Result(count=local.count + 1))
    else:
        raise RuntimeError("attempt to step a completed request")
    return Step(q.label, action, state, after, local, new)


def enumerate_pair(budget, quotes, rule):
    """Every runnable label is branched; no symmetry pruning, quotient or deduplication."""
    stack = [Run(Meter((budget, 0, budget)), (Local(), Local()), ())]
    completed = []
    cut = Counter()
    while stack:
        run = stack.pop()
        if all(local.pc == "done" for local in run.pair):
            completed.append(run)
            if len(completed) >= LIMIT_HISTORIES:
                cut["history_cap_reached"] += 1
                cut["pending_dfs_nodes"] += len(stack)
                break
            continue
        if len(run.history) >= LIMIT_STEPS:
            cut["step_cap_reached"] += 1
            continue
        for i in (1, 0):  # pop A before B
            if run.pair[i].pc != "done":
                step = take_step(run.state, run.pair[i], quotes[i], rule)
                pair = (step.new, run.pair[1]) if i == 0 else (run.pair[0], step.new)
                stack.append(Run(step.after, pair, run.history + (step,)))
    return completed, dict(cut)


def follow_pair(budget, quotes, rule, code):
    result = Run(Meter((budget, 0, budget)), (Local(), Local()), ())
    for label in code:
        require(label in PAIR, "invalid control label")
        i = PAIR.index(label)
        step = take_step(result.state, result.pair[i], quotes[i], rule)
        pair = (step.new, result.pair[1]) if i == 0 else (result.pair[0], step.new)
        result = Run(step.after, pair, result.history + (step,))
    require(all(local.pc == "done" for local in result.pair), "partial control")
    return result


def tail(state, q, rule):
    steps = []
    local = Local()
    while local.pc != "done":
        require(len(steps) < 2, "tail should not need replacement")
        step = take_step(state, local, q, rule)
        steps.append(step)
        state, local = step.after, step.new
    return steps


def account_json(account):
    return dict(zip(("budget", "used", "remaining"), account, strict=True))


def failure_json(failure):
    if failure is None:
        return None
    return {
        "cause": failure.code, "failed_event": failure.event, "location": failure.location,
        "invoice": None if failure.invoice is None else dict(zip(("A", "R", "T", "W", "total"), failure.invoice, strict=True)),
        "reason": failure.reason, "failed_operation_debit": 0, "accounting": account_json(failure.account),
    }


def meter_json(state, versions=False):
    value = {
        "state": "running" if state.stop is None else "stopped",
        "accounting": account_json(state.account), "first_stop": failure_json(state.stop),
    }
    if versions:
        value["model_version"] = state.version
    return value


def result_json(result):
    require(result is not None, "result not ready")
    if result.stop is not None:
        return {"error": failure_json(result.stop)}
    require(result.count is not None, "callback token missing")
    return {"ok_count_token": result.count}


def signature(run, t):
    return {
        "results": {label: result_json(run.pair[i].result) for i, label in enumerate(PAIR)},
        "callbacks": {label: run.pair[i].count for i, label in enumerate(PAIR)},
        "meter_after_pair": meter_json(run.state),
        "tail": {"label": "C", "result": result_json(t[-1].new.result), "callback_count": t[-1].new.count,
                 "meter_after": meter_json(t[-1].after)},
    }


def independent_event_invoice(kind):
    """Independent declaration/charge reading; intentionally not from FIXTURES.json."""
    if kind == "entry":
        return "Structural Entry", {"A": 0, "R": 0, "T": 0, "W": 1, "total": 1}
    if kind == "literal":
        return "Structural Literal", {"A": 0, "R": 0, "T": 0, "W": 1, "total": 1}
    if kind == "empty_tuple":
        return "Tuple", {"A": 0, "R": 1, "T": 0, "W": 0, "total": 1}
    if kind == "return":
        return "Structural Return", {"A": 0, "R": 0, "T": 0, "W": 0, "total": 0}
    require(kind == "unavailable", "unknown specification kind")
    return "Arithmetic Add", None


def serial_spec(budget, kind_pair, order):
    """Direct immutable-stop/balance specification; no microsteps, tokens, fixture tables or engine transitions."""
    left = budget
    latch = None
    results, calls = {}, {}

    def view():
        return {
            "state": "running" if latch is None else "stopped",
            "accounting": {"budget": budget, "remaining": left, "used": budget - left},
            "first_stop": latch,
        }

    def do(label, kind):
        nonlocal left, latch
        event, bill = independent_event_invoice(kind)
        if latch is None and (bill is None or left < bill["total"]):
            locus = "loc-C-tail" if label == "C" else f"loc-{label}"
            latch = {
                "cause": "fuel.bound_unavailable" if bill is None else "fuel.insufficient",
                "failed_event": event, "location": locus, "invoice": bill,
                "reason": f"synthetic-bound-{label}" if bill is None else None,
                "failed_operation_debit": 0,
                "accounting": {"budget": budget, "remaining": left, "used": budget - left},
            }
        if latch is not None:
            return {"error": latch}, 0
        left -= bill["total"]
        return {"ok_count_token": 1}, 1

    for label in order:
        results[label], calls[label] = do(label, kind_pair[PAIR.index(label)])
    pair_state = view()
    tail_result, tail_calls = do("C", "return")
    return {
        "results": results, "callbacks": calls, "meter_after_pair": pair_state,
        "tail": {"label": "C", "result": tail_result, "callback_count": tail_calls, "meter_after": view()},
    }


def audit(run, t, quotes):
    """Check each trace from its recorded boundaries and direct quote facts."""
    q_by = {q.label: q for q in quotes}
    actual = run.history + tuple(t)
    budget = actual[0].before.account[0]
    previous = Meter((budget, 0, budget))
    issues = {}
    read_snapshots, first_stop = {}, None
    losses = Counter()
    first_reads, responses = {}, {}
    auth, lin, cb = {}, {}, {}
    paid = 0

    def check(valid, issue, number):
        if not valid:
            issues.setdefault(issue, number)

    for i, e in enumerate(actual, 1):
        label, a, before, after = e.label, e.action, e.before, e.after
        q = q_by[label]
        budget0, used, left = before.account
        bill_event, invoice = independent_event_invoice(q.kind)
        amount = None if invoice is None else invoice["total"]
        check(before == previous, "disconnected-state", i)
        check(before.account[0] == budget0 == after.account[0] == budget and
              all(n >= 0 for n in after.account) and after.account[1] + after.account[2] == budget,
              "balance-conservation", i)

        if losses[label]:
            prior_for_label = next((prev for prev in reversed(actual[:i-1]) if prev.label == label), None)
            if prior_for_label is not None and prior_for_label.action.startswith("lost-"):
                check(a.startswith("read-"), "retry-did-not-read", i)
        if a.startswith("read-"):
            check(e.old.pc == "read", "read-phase", i)
            first_reads.setdefault(label, i)
            read_snapshots[label] = before
            check(e.new.expected == before, "read-did-not-use-current-identity", i)
            check(e.new.basis == before, "read-did-not-use-current-accounting", i)
            want = ("read-stopped" if before.stop is not None else
                    "read-stop" if amount is None or left < amount else
                    "read-free" if amount == 0 else "read-debit")
            check(a == want, "wrong-read-decision", i)
            if a == "read-free":
                auth[label] = lin[label] = i
            if a == "read-stopped":
                lin[label] = i
                check(e.new.result is not None and e.new.result.stop == first_stop,
                      "later-read-did-not-return-exact-first-stop", i)
            if a == "read-debit" and e.new.proposal is not None:
                check(e.new.proposal.account == (budget, used + amount, left - amount),
                      "candidate-debit-not-current", i)
            if a == "read-stop" and e.new.proposal is not None:
                # Build the expected stop independently, from the actual state at this read.
                expected_stop = {
                    "cause": "fuel.bound_unavailable" if invoice is None else "fuel.insufficient",
                    "failed_event": bill_event, "location": f"loc-{label}", "invoice": invoice,
                    "reason": f"synthetic-bound-{label}" if invoice is None else None,
                    "failed_operation_debit": 0,
                    "accounting": {"budget": budget, "used": used, "remaining": left},
                }
                check(failure_json(e.new.proposal.stop) == expected_stop, "candidate-stop-not-exact", i)

        if a.startswith(("commit-", "lost-")):
            matched = read_snapshots[label].version == before.version
            check(e.old.expected == read_snapshots[label], "replacement-basis-not-read-state", i)
            check(a.startswith("commit-") == matched, "unexpected-compare-outcome", i)
            if a.startswith("lost-"):
                losses[label] += 1
                check(e.new.pc == "read" and e.new.result is None, "failed-compare-must-retry", i)
                check(after == before, "failed-compare-wrote-state", i)
            else:
                check(after.version == before.version + 1 and before.stop is None, "replacement-not-fresh-running-transition", i)
                lin[label] = i
                if a == "commit-debit":
                    auth[label] = i
                    paid += amount
                    check(after.stop is None and after.account == (budget, used + amount, left - amount),
                          "committed-debit-not-current", i)
                else:
                    check(after.stop is not None and after.account == before.account and
                          after.stop.account == before.account, "stop-snapshot-not-current", i)
                    if first_stop is None:
                        first_stop = after.stop
        else:
            check(after == before, "nonreplacement-wrote-state", i)

        if e.new.count != e.old.count:
            check(e.new.count - e.old.count == 1 and a in ("callback", "early-callback"),
                  "incorrect-counter-step", i)
            check(label in auth and auth[label] < i, "callback-without-prior-authorization", i)
            check(label not in cb, "callback-was-repeated", i)
            cb[label] = i
        if a == "cancel-callback":
            check(False, "reserved-callback-was-cancelled", i)
        if e.new.result is not None:
            responses[label] = i
            if e.new.result.stop is not None:
                check(e.new.count == 0, "callback-on-error", i)
                check(first_stop is not None and e.new.result.stop == first_stop, "error-not-exact-first-stop", i)
                check(label not in auth, "authorized-callback-not-returned", i)
            else:
                check(e.new.count == 1 and e.new.result.count == 1, "missing-or-repeated-success-callback", i)
        if first_stop is not None:
            check(after.stop == first_stop, "stored-stop-was-changed", i)
        check(after.account[1] == paid, "committed-debits-not-conserved", i)
        check(losses[label] <= 1 and sum(losses.values()) <= 1, "too-many-lost-replacements", i)
        previous = after

    check(t[-1].after == run.state, "tail-wrote-state", len(actual))
    real_time = [a+b for a,b in (PAIR, PAIR[::-1]) if responses.get(a, len(actual)+1) < first_reads[b]]
    restricted = real_time if real_time else list(ORDERS)
    linearization = "".join(label for label in sorted(lin, key=lin.get) if label in PAIR)
    authorizations = "".join(label for label in sorted(auth, key=auth.get) if label in PAIR)
    callbacks = "".join(label for label in sorted(cb, key=cb.get) if label in PAIR)
    stop_step = next((i for i,e in enumerate(run.history, 1) if e.action == "commit-stop"), None)
    deferred = [
        {"label": label, "authorization_step": ia, "stop_step": stop_step, "callback_step": cb[label],
         "authorization": actual[ia-1].action}
        for label, ia in auth.items()
        if label in PAIR and label in cb and stop_step is not None and ia < stop_step < cb[label]
    ]
    return {
        "issues": issues, "real_time_allowed": restricted, "nonoverlap": bool(real_time),
        "linearization": linearization, "authorization_order": authorizations,
        "debit_commit_order": "".join(e.label for e in run.history if e.action == "commit-debit"),
        "callback_order": callbacks, "delayed_callbacks": deferred,
        "lost_replacements": {label: losses[label] for label in PAIR},
    }


def evaluate(run, q, rule, serial):
    t = tail(run.state, q[2], rule)
    info = audit(run, t, q)
    sig = signature(run, t)
    matches = [o for o in ORDERS if sig == serial[o]]
    pair_matches = [o for o in ORDERS if all(sig[k] == serial[o][k] for k in ("results", "callbacks", "meter_after_pair"))]
    feasible_serial = [o for o in info["real_time_allowed"] if o in matches]
    if not feasible_serial:
        info["issues"]["no-serial-signature-respecting-nonoverlap"] = len(run.history) + len(t)
    if info["linearization"] not in feasible_serial:
        info["issues"]["authorization-order-not-compatible"] = len(run.history) + len(t)
    info.update({"serial_matches": matches, "pair_matches": pair_matches, "compatible_serial_matches": feasible_serial})
    return t, sig, info


def trace_step(e):
    trace = {
        "who": e.label, "action": e.action,
        "before": meter_json(e.before, versions=True), "after": meter_json(e.after, versions=True),
        "next": e.new.pc, "own_callback_counter": e.new.count,
    }
    if e.action.startswith("read-"):
        trace["balance_used_for_decision"] = account_json(e.new.basis.account)
        if e.new.proposal is not None:
            trace["proposal_without_identity"] = meter_json(e.new.proposal)
    elif e.action.startswith(("commit-", "lost-")):
        trace["compared_read_version"] = e.old.expected.version
    if e.new.result is not None:
        trace["result"] = result_json(e.new.result)
    return trace


def schedule(run):
    return "".join(e.label for e in run.history)


def evidence(run, t, sig, info):
    return {
        "schedule": schedule(run), "steps": [trace_step(e) for e in run.history],
        "then_C": [trace_step(e) for e in t], "signature": sig, "audit": info,
    }


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def collect_counts(counts, run, t, sig, info):
    counts["histories"] += 1
    counts["steps_in_pair_histories"] += len(run.history)
    counts["tail_steps"] += len(t)
    counts["max_pair_steps"] = max(counts["max_pair_steps"], len(run.history))
    counts["max_steps_including_C"] = max(counts["max_steps_including_C"], len(run.history) + len(t))
    nloss = sum(info["lost_replacements"].values())
    counts["lost_replacements"] += nloss
    counts["histories_with_loss"] += nloss > 0
    counts["nonoverlap"] += info["nonoverlap"]
    counts["overlap"] += not info["nonoverlap"]
    counts["tail_success"] += "ok_count_token" in sig["tail"]["result"]
    counts["tail_returned_stop"] += "error" in sig["tail"]["result"]
    counts["delayed_paid_callback"] += sum(d["authorization"] == "commit-debit" for d in info["delayed_callbacks"])
    counts["delayed_free_callback"] += sum(d["authorization"] == "read-free" for d in info["delayed_callbacks"])
    counts["callback_order_inversions"] += (
        len(info["authorization_order"]) == len(info["callback_order"]) == 2
        and info["authorization_order"] != info["callback_order"]
    )
    counts["audit_failures"] += bool(info["issues"])
    counts["pair_signature_without_allowed_serial_match"] += not any(
        order in info["real_time_allowed"] for order in info["pair_matches"]
    )
    counts["full_signature_without_allowed_serial_match"] += not info["compatible_serial_matches"]


def combine(target, counts):
    for key, value in counts.items():
        if key.startswith("max_"):
            target[key] = max(target[key], value)
        else:
            target[key] += value


def load_fixture(path):
    fixture = json.loads(path.read_text(encoding="utf-8"))
    require(tuple(fixture["budgets"]) == BUDGETS and tuple(fixture["kind_order"]) == KINDS, "fixture domain mismatch")
    require(fixture["invoice_order"] == ["A", "R", "T", "W", "total"], "invoice order")
    expected_loc = {"A": "loc-A", "B": "loc-B", "C": "loc-C-tail"}
    require(fixture["locations"] == expected_loc, "fixture locations")
    require(fixture["unavailable_reasons"] == {"A": "synthetic-bound-A", "B": "synthetic-bound-B"}, "fixture reasons")
    for kind in KINDS:
        event, invoice = independent_event_invoice(kind)
        row = fixture["kinds"][kind]
        want = None if invoice is None else [invoice[key] for key in fixture["invoice_order"]]
        require((row["event"], row["invoice"]) == (event, want), "fixture quote differs from source-derived quote")
    return fixture


def make_scenarios(fixture):
    for budget, ka, kb in product(BUDGETS, KINDS, KINDS):
        q = (quote_from_fixture(fixture, "A", ka), quote_from_fixture(fixture, "B", kb),
             quote_from_fixture(fixture, "C", "return"))
        serial = {order: serial_spec(budget, (ka, kb), order) for order in ORDERS}
        yield budget, ka, kb, q, serial


def scenario_id(budget, ka, kb):
    return f"b{budget}-{ka}-{kb}"


def expected_count(budget, ka, kb):
    cls = lambda k: {"return": "R", "unavailable": "U"}.get(k, "P")
    return PREDICTED_CLASS[budget]["".join(sorted((cls(ka), cls(kb))))]


def census(scenarios):
    groups = []
    per_budget = {b: Counter() for b in BUDGETS}
    observed = {}
    totals = Counter()
    capped_scenarios = []
    for budget, ka, kb, q, serial in scenarios:
        key = scenario_id(budget, ka, kb)
        runs, cap = enumerate_pair(budget, q, "baseline")
        if cap:
            capped_scenarios.append(key)
        counts = Counter()
        outcomes = {}
        fingerprints = {}
        for run in runs:
            t, sig, info = evaluate(run, q, "baseline", serial)
            collect_counts(counts, run, t, sig, info)
            code = schedule(run)
            require(code not in fingerprints, "enumerator produced a duplicate labelled schedule")
            fingerprints[code] = (run, t, sig, info)
            signature_key = canonical(sig)
            if signature_key not in outcomes:
                outcomes[signature_key] = {
                    "count": 0, "label_schedules": [], "representative": evidence(run, t, sig, info),
                    "compatible_serial_orders_counts": Counter(),
                }
            outcome = outcomes[signature_key]
            outcome["count"] += 1
            outcome["label_schedules"].append(code)
            outcome["compatible_serial_orders_counts"]["|".join(info["compatible_serial_matches"])] += 1
        if not cap:
            require(counts["histories"] == expected_count(budget, ka, kb), f"{key}: pencil count differs")
            require(not counts["audit_failures"], f"{key}: baseline audit failed")
            require(counts["nonoverlap"] == 2, f"{key}: nonoverlap incomplete")
        observed[key] = fingerprints
        counts["discarded_equivalent_histories"] = 0
        counts["outcomes"] = len(outcomes)
        combine(per_budget[budget], counts)
        combine(totals, counts)
        groups.append({
            "scenario": key, "budget": budget, "A": ka, "B": kb,
            "status": "CAPPED" if cap else "CHECKED", "cap": cap, "counts": dict(counts),
            "pre_run_history_prediction": expected_count(budget, ka, kb),
            "serial_spec": serial, "outcomes": list(outcomes.values()),
        })
    predict_keys = (
        "histories", "histories_with_loss", "tail_success", "tail_returned_stop",
        "delayed_paid_callback", "delayed_free_callback", "callback_order_inversions",
    )
    if not capped_scenarios:
        for budget, predicted in PREDICTED_PER_BUDGET.items():
            require(tuple(per_budget[budget][k] for k in predict_keys) == predicted,
                    f"budget {budget}: pre-run aggregate differs")
        require((totals["max_pair_steps"], totals["max_steps_including_C"]) == (8, 10), "trace length prediction")
    return groups, observed, per_budget, totals, capped_scenarios


def controls(fixture, observed):
    results = []
    for ctl in fixture["controls"]:
        key = scenario_id(ctl["budget"], ctl["A"], ctl["B"])
        trace = observed[key].get(ctl["schedule"])
        if trace is None:
            results.append({"name": ctl["name"], "scenario": key, "status": "NOT RUN"})
            continue
        run, t, sig, info = trace
        require([e.action for e in run.history] == ctl["actions"], f"{ctl['name']}: action mismatch")
        want = ctl["used"], ctl["remaining"]
        require(run.state.account[1:] == want, f"{ctl['name']}: accounting mismatch")
        saved = run.state.stop
        require((None if saved is None else saved.location) == ctl["stop_location"], "wrong stop location")
        require((None if saved is None else saved.code) == ctl["stop_cause"], "wrong stop cause")
        require([sig["callbacks"]["A"], sig["callbacks"]["B"], sig["tail"]["callback_count"]] == ctl["callbacks"],
                "wrong callback counts")
        require(info["callback_order"] == ctl["callback_order"] and info["authorization_order"] == ctl["authorization_order"],
                "wrong callback/authorization order")
        results.append({"name": ctl["name"], "scenario": key, "status": "CHECKED", **evidence(*trace)})
    return results


def mutant_checks(scenarios, observed):
    rows = []
    for rule, description in RULES.items():
        census_counts = Counter()
        censuses_capped = []
        first = {}
        by_scenario = {}
        for ordinal, (budget, ka, kb, q, serial) in enumerate(scenarios):
            key = scenario_id(budget, ka, kb)
            runs, cap = enumerate_pair(budget, q, rule)
            if cap:
                censuses_capped.append({"scenario": key, "counts": cap})
            counts = Counter()
            seen = set()
            baseline = observed[key]
            for run in runs:
                t, sig, info = evaluate(run, q, rule, serial)
                collect_counts(counts, run, t, sig, info)
                code = schedule(run)
                require(code not in seen, "duplicate altered-model schedule")
                seen.add(code)
                exact_trace = baseline.get(code) == (run, t, sig, info)
                if not exact_trace:
                    counts["not_identical_to_baseline_trace"] += 1
                categories = {
                    "first_counterexample": bool(info["issues"]),
                    "first_ab_signature_counterexample": not any(o in info["real_time_allowed"] for o in info["pair_matches"]),
                    "first_full_signature_counterexample": not info["compatible_serial_matches"],
                }
                for category, valid in categories.items():
                    rank = (len(code), ordinal, code)
                    if valid and (category not in first or rank < first[category][0]):
                        first[category] = (rank, {"scenario": key, **evidence(run, t, sig, info), "serial_spec": serial})
            counts["baseline_schedules_missing_from_mutant"] = len(baseline.keys() - seen)
            counts["not_identical_to_baseline_trace"] += 0
            by_scenario[key] = dict(counts)
            combine(census_counts, counts)
        if censuses_capped:
            standing = "CAPPED"
        elif rule in EQUIVALENT_RULES:
            require(census_counts["not_identical_to_baseline_trace"] == 0 and
                    census_counts["baseline_schedules_missing_from_mutant"] == 0 and not first,
                    f"predicted equivalent control differs: {rule}")
            standing = "OBSERVATIONALLY EQUIVALENT IN SCOPE"
        else:
            require("first_counterexample" in first and "first_full_signature_counterexample" in first,
                    f"predicted altered rule not detected: {rule}")
            standing = "DISTINGUISHED"
        rows.append({
            "rule": rule, "description": description, "standing": standing,
            "counts": dict(census_counts), "capped_scenarios": censuses_capped, "per_scenario_counts": by_scenario,
            **{category: first[category][1] for category in first},
        })
    return rows


def altered_controls(fixture):
    records = []
    for ctl in fixture["altered_rule_controls"]:
        q = (quote_from_fixture(fixture, "A", ctl["A"]), quote_from_fixture(fixture, "B", ctl["B"]),
             quote_from_fixture(fixture, "C", "return"))
        run = follow_pair(ctl["budget"], q, ctl["rule"], ctl["schedule"])
        serial = {o: serial_spec(ctl["budget"], (ctl["A"], ctl["B"]), o) for o in ORDERS}
        t, sig, info = evaluate(run, q, ctl["rule"], serial)
        require(ctl["must_flag"] in info["issues"], f"missing altered-rule control {ctl['rule']}")
        records.append({"rule": ctl["rule"], "scenario": scenario_id(ctl["budget"], ctl["A"], ctl["B"]),
                        "status": "CHECKED", "required_flag": ctl["must_flag"], **evidence(run, t, sig, info)})
    return records


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fixtures", default="FIXTURES.json")
    ap.add_argument("--output", default="RETRIES.json")
    args = ap.parse_args()
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    require(0 < soft <= hard <= LIMIT_BYTES, f"run with an address-space ceiling <=1 GiB: {(soft, hard)}")
    fixture = load_fixture(Path(args.fixtures))
    scenarios = list(make_scenarios(fixture))
    rows, observed, per_budget, totals, caps = census(scenarios)
    hand_controls = controls(fixture, observed)
    mutants = mutant_checks(scenarios, observed) if not caps else []
    planted_controls = altered_controls(fixture) if not caps else []
    incomplete = bool(caps or any(row["standing"] == "CAPPED" for row in mutants)
                      or any(ctl["status"] == "NOT RUN" for ctl in hand_controls))
    out = {
        "schema": "loom-dot-0152-retries-v1",
        "status": "INCOMPLETE" if incomplete else "CHECKED",
        "input_commit": "928720a550f0a51cc93b88a417163b16562f5a94",
        "scope": "Finite abstract labelled functional model; no native/host execution.",
        "limits": {"steps_per_pair_history": LIMIT_STEPS, "complete_histories_per_scenario": LIMIT_HISTORIES,
                   "python_address_space_soft_bytes": soft, "python_address_space_hard_bytes": hard},
        "evidence_semantics": {
            "schedule": "One letter is one enabled local read, conditional replacement or callback. C starts after both finish.",
            "first_counterexample_order": "Shortest complete A/B schedule, then fixture order (budget, A kind, B kind), then A before B lexicographically.",
            "outcomes": "Two labelled results and callback totals, exact final meter and subsequent free C outcome/state; model version is only trace evidence.",
            "deduplication": "None. Outcome grouping occurs after enumeration and keeps every labelled schedule.",
            "issues": "Map from audit issue to first 1-based trace step; C steps follow A/B.",
        },
        "totals": {"scenarios": len(rows), **totals},
        "by_budget": {str(b): dict(per_budget[b]) for b in BUDGETS},
        "baseline_capped_scenarios": caps, "scenarios": rows,
        "hand_controls": hand_controls, "altered_rules": mutants, "altered_rule_controls": planted_controls,
    }
    with Path(args.output).open("w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    print("Python", sys.version.split()[0], "address-space", soft, hard)
    print("BASELINE", json.dumps(out["totals"], sort_keys=True))
    for b in BUDGETS:
        print("BUDGET", b, json.dumps(dict(per_budget[b]), sort_keys=True))
    for mutant in mutants:
        witness = mutant.get("first_counterexample", {})
        print("ALTERED", mutant["rule"], mutant["standing"], mutant["counts"]["histories"],
              mutant["counts"]["audit_failures"], mutant["counts"]["full_signature_without_allowed_serial_match"],
              witness.get("scenario", "-"), witness.get("schedule", "-"))
    print("CONTROLS", "hand", len(hand_controls), "altered", len(planted_controls), "status", out["status"])
    return 1 if incomplete else 0


if __name__ == "__main__":
    raise SystemExit(main())

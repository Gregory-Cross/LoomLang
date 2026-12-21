#!/usr/bin/env python3
"""One bounded synthetic state machine, compared with a separate fixed table.

No OCaml execution, Loom imports, actual fault raising, or report decoder.
The OOM inputs select branches of a finite model, not host behavior.
"""
import json
import resource
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

MAX_STEPS = 16
MAX_BYTES = 16 * 1024
MEMORY_LIMIT = 1 << 30
CUTS = (None, "during_input_interning", "after_notification_before_payment", "after_entry_debit_before_local")
MUTATIONS = {"drop_forwarding", "early_notification", "late_notification", "duplicate_notification", "host_as_exhaustion"}
TARIFFS = {"entry": (0, 0, 0, 1), "variable": (0, 0, 0, 1), "return": (0, 0, 0, 0)}
PUBLIC = {"started", "budget", "used", "remaining", "status", "code", "host_phase", "returned_value", "first_failure"}


class CheckError(Exception):
    pass


class Capped(CheckError):
    pass


def require(condition, message):
    if not condition:
        raise CheckError(message)


def encode(value):
    # Give Python's booleans and integers distinct comparison representations.
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def same(left, right):
    return encode(left) == encode(right)


def unique_object(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate fixture key")
    return obj


@dataclass
class State:
    budget: int
    cut: str | None
    source: str
    index: int
    incoming: int
    phase: str = "evaluate"
    pc: str = "publish"
    meter_published: bool = False
    callback_count: int = 0
    started: bool = False
    reached: bool = False
    used: int = 0
    remaining: int = field(init=False)
    argument: int | None = None
    local_value: int | None = None
    returned_value: int | None = None
    result: dict = field(default_factory=dict)
    ledger: list = field(default_factory=list)
    trace: list = field(default_factory=list)

    def __post_init__(self):
        self.remaining = self.budget

    def callback(self):
        self.callback_count += 1
        self.started = True

    def finish(self, status, code, first_failure=None, host_phase=None):
        self.result = dict(status=status, code=code, first_failure=first_failure, host_phase=host_phase)
        self.pc = "terminal"

    def fuel_stop(self, event):
        site = [self.index, None, None]
        if event == "variable":
            body_offset = self.source.encode("ascii").index(b"=") + 1
            site = [self.index, [], body_offset]
        self.finish("out_of_fuel", "fuel.insufficient", dict(
            kind="fuel_stop", event=event, site=site,
            invoice_artw=list(TARIFFS[event]), failed_operation_debit=0))

    def pay(self, event):
        require(self.meter_published, "charge before meter publication")
        total = sum(TARIFFS[event])
        if total > self.remaining:
            self.trace.append(event + "-refused")
            self.fuel_stop(event)
            return False
        if total:
            self.remaining -= total
            self.used += total
            self.ledger.append(dict(event=event, debit=total))
        self.trace.append(event + ("-paid" if total else "-zero"))
        return True

    def stop_if(self, cut, tag, mutation):
        if self.cut != cut:
            return False
        self.reached = True
        self.trace.append("host-fault:" + tag)
        if mutation == "host_as_exhaustion":
            # Deliberately wrong outcome classification, not a fabricated debit.
            self.fuel_stop("variable" if tag == "after-entry-debit" else "entry")
        else:
            self.finish("tool_error", "tool.host_memory", dict(
                kind="host_memory", event=None, site=None, invoice_artw=None,
                failed_operation_debit=None), host_phase=self.phase)
        return True

    def invariant(self):
        require(0 <= self.used <= self.budget and 0 <= self.remaining <= self.budget,
                "balance out of bounds")
        require(self.used + self.remaining == self.budget, "fuel not conserved")
        require(self.used == sum(item["debit"] for item in self.ledger), "invented or missing debit")
        events = [item["event"] for item in self.ledger]
        require(events in ([], ["entry"], ["entry", "variable"]), "illegal order or repeat debit")
        require(all(item["debit"] == sum(TARIFFS[item["event"]]) > 0 for item in self.ledger),
                "ledger entry differs from a positive price")
        require(self.started == (self.callback_count > 0), "incorrect Boolean latch")

    def observation(self):
        return dict(self.result, interruption_reached=None if self.cut is None else self.reached,
                    published_meter=self.meter_published, callback_count=self.callback_count,
                    started=self.started, budget=self.budget, used=self.used, remaining=self.remaining,
                    debit_ledger=self.ledger, returned_value=self.returned_value)


def transition_model(budget, cut, source, index, incoming, mutation=None):
    s = State(budget, cut, source, index, incoming)
    steps = 0
    while s.pc != "terminal":
        if steps == MAX_STEPS:
            raise Capped(f"budget={budget} cut={cut} mutation={mutation}")
        steps += 1
        match s.pc:
            case "publish":
                # The decimal input conversion and meter creation are an unordered
                # preparation group, both complete before publication.
                s.meter_published = True
                s.trace.append("meter-published")
                s.pc = "intern"
            case "intern":
                if mutation == "early_notification":
                    s.callback()
                s.trace.append("input-interning")
                if not s.stop_if("during_input_interning", "interning", mutation):
                    # The entry-index lookup may have run before or after interning.
                    # This macro-step does not pretend to observe that order.
                    s.argument = s.incoming
                    s.trace.append("entry-prepared")
                    s.pc = "notify"
            case "notify":
                if mutation not in ("drop_forwarding", "early_notification", "late_notification"):
                    s.callback()
                    if mutation == "duplicate_notification":
                        s.callback()
                s.trace.append("notification")
                # The cut names a reference slot even if a mutant moves the callback.
                if not s.stop_if("after_notification_before_payment", "after-notification", mutation):
                    s.pc = "pay_entry"
            case "pay_entry":
                if s.pay("entry"):
                    s.pc = "after_entry"
            case "after_entry":
                if mutation == "late_notification":
                    s.callback()
                if not s.stop_if("after_entry_debit_before_local", "after-entry-debit", mutation):
                    s.pc = "visit_local"
            case "visit_local":
                require(s.argument is not None, "missing local binding")
                s.trace.append("local-visit")
                s.pc = "read_local"
            case "read_local":
                if s.pay("variable"):
                    s.local_value = s.argument
                    s.pc = "return"
            case "return":
                if s.pay("return"):
                    require(s.local_value is not None, "missing return value")
                    s.phase = "report"
                    s.returned_value = s.local_value
                    s.trace.append("returned")
                    s.finish("returned", "value.returned")
            case _:
                raise CheckError(f"undefined model transition {s.pc}")
        s.invariant()
    if s.result["status"] == "out_of_fuel" and mutation != "host_as_exhaustion":
        failure = s.result["first_failure"]
        require(s.remaining < sum(failure["invoice_artw"]) and failure["failed_operation_debit"] == 0,
                "fuel stop without shortfall or with failed-operation debit")
    return s.observation(), s.trace, steps


def check(path):
    limits = resource.getrlimit(resource.RLIMIT_AS)
    require(all(0 < limit <= MEMORY_LIMIT for limit in limits), f"address-space cap missing: {limits}")
    print(f"limits: address_space={limits} fixture_bytes<={MAX_BYTES} steps_each<={MAX_STEPS}")
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise Capped("fixture byte limit")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    require(data["format"] == "dot-0139-entry-attempt-model/1", "fixture format")
    p = data["preconditions"]
    require(same(p, {"source": "def f[x]=x", "entry_name": "f", "entry_index": 0,
                     "input": 7, "admitted_body": "Local_slot 0", "reporting_succeeds": True}),
            "start outside the specified model")
    rows = data["cases"]
    witnesses = data["mutation_witnesses"]
    require(len(rows) == 12 and all(type(row["budget"]) is int for row in rows), "wrong case count/budget kind")
    require({(row["budget"], row["requested_interruption"]) for row in rows} ==
            {(b, cut) for b in range(3) for cut in CUTS}, "fixture matrix incomplete or duplicated")
    require(len({row["id"] for row in rows}) == len(rows), "non-unique case IDs")
    require(len(witnesses) == 5 and {w["mutation"] for w in witnesses} == MUTATIONS, "missing mutation witness")

    base = {}
    step_counts = []
    for row in rows:
        case_id = row["id"]
        actual, trace, steps = transition_model(row["budget"], row["requested_interruption"],
                                                 p["source"], p["entry_index"], p["input"])
        exp = row["expected"]
        require(same(actual, exp), f"{case_id} observation: expected {encode(exp)}, actual {encode(actual)}")
        require(same(trace, row["boundaries"]), f"{case_id} prefix: expected {row['boundaries']}, actual {trace}")
        base[case_id] = (row, actual)
        step_counts.append(steps)
        print(f"PASS {case_id} steps={steps} callback_count={actual['callback_count']} started={actual['started']} "
              f"balance={actual['budget']}/{actual['used']}/{actual['remaining']} "
              f"outcome={actual['code']} cut_reached={actual['interruption_reached']}")

    for witness in witnesses:
        kind, case_id = witness["mutation"], witness["case"]
        require(case_id in base, f"unknown witness case {case_id}")
        row, healthy = base[case_id]
        wrong, _, steps = transition_model(row["budget"], row["requested_interruption"],
                                           p["source"], p["entry_index"], p["input"], kind)
        step_counts.append(steps)
        changed = {key: value for key, value in wrong.items() if not same(value, healthy[key])}
        public_changed = not same({k: wrong[k] for k in PUBLIC}, {k: healthy[k] for k in PUBLIC})
        require(changed and same(changed, witness["changed_fields"]), f"witness {kind} delta {encode(changed)}")
        require(same(public_changed, witness["public_projection_changed"]), f"unexpected visibility for {kind}")
        print(f"DETECTED {kind} case={case_id} steps={steps} delta={encode(changed)} public_changed={public_changed}")

    observations = [actual for _, actual in base.values()]
    statuses = Counter(o["status"] for o in observations)
    callbacks = Counter(o["callback_count"] for o in observations)
    reached = sum(o["interruption_reached"] is True for o in observations)
    unreached = sum(o["interruption_reached"] is False for o in observations)
    debits = Counter(item["event"] for o in observations for item in o["debit_ledger"])
    print(f"PASS {len(rows)}/{len(rows)} cases, {len(witnesses)}/{len(witnesses)} mutation witnesses; "
          f"executions={len(step_counts)} transition_steps={sum(step_counts)} max_steps={max(step_counts)} CAPPED=0")
    print(f"baseline: outcomes={encode(statuses)} callback_counts={encode(callbacks)} "
          f"cuts_reached={reached} cuts_unreached={unreached} positive_debits={encode(debits)} "
          f"zero_returns={sum('return-zero' in row['boundaries'] for row in rows)}")


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "usage: check_entry.py ENTRY.json")
        check(sys.argv[1])
    except Capped as exc:
        print(f"CAPPED: {exc}", file=sys.stderr)
        sys.exit(2)
    except (CheckError, KeyError, TypeError, ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)

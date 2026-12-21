#!/usr/bin/env python3
"""Replay the *synthetic* card cases, not Loom. Python standard library only."""
import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
MAX_BUDGETS = 256
MAX_EVENTS = 64
MAX_MACHINE_STEPS = 256
MAX_FILE_BYTES = 8 * 1024 * 1024
MUTATIONS = {
    "restore-callee-argument": "On return into a main tuple-field frame, keep its owner but use the callee's argument, including on subsequent siblings.",
    "retain-callee-owner": "On return into a main tuple-field frame, keep its argument but use the callee's owner for new child sites; keep previously saved sites.",
    "reverse-store-fields": "Visit in written order but pass the reverse accumulator to Store.tuple without reversing it.",
    "collapse-sibling-call-path": "Change only the third main field's call-payment path to the first sibling's path, retaining its own source byte.",
    "skip-repeated-construction": "Return an equal previously constructed tuple before quoting or paying it, omitting the repeated callback.",
    "skip-repeat-callback-only": "Pay the full tuple invoice but return cached equal contents without invoking the repeated callback.",
    "build-before-payment": "Invoke tuple construction before testing or committing payment, even when it fails.",
    "zero-is-failure": "At zero remaining, report insufficient for every reached event, including an otherwise free return.",
    "entry-as-body-root": "Attach the main body's empty path and source start to external Entry.",
    "drop-free-returns": "Omit Return meter events, continuing to propagate their already obtained values.",
    "deduplicate-tuple-parts": "Count only one contribution to the argument part sum per distinct obtained field value; keep full width.",
    "flatten-tuple-part": "Measure a nonempty tuple operand by summing its fields' parts recursively; preserve part(()) = 1.",
    "lose-obtained-values": "Do not retain the delivered callee result in a main tuple's accumulator when its field frame resumes.",
}


class Capped(Exception):
    pass


class Halt(Exception):
    def __init__(self, stop):
        self.stop = stop


def require(flag, message):
    if not flag:
        raise AssertionError(message)


def read_bytes(path):
    with path.open("rb") as handle:
        raw = handle.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise Capped("file read bound: " + path.name)
    return raw


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=True) + "\n").encode("ascii")


def normalize(obj):
    return json.loads(json.dumps(obj))


def location(definition, path, byte):
    return {"definition": definition, "path": path, "byte": byte}


def make_event(kind, at, quote, meaning, balance, paid, sequence):
    return {
        "sequence": sequence,
        "event": kind,
        "at": at,
        "invoice": quote,
        "meaning": meaning,
        "before": balance,
        "after": balance + quote[-1] if paid else balance,
        "paid": paid,
    }


def stop_for(event):
    return {
        "code": "fuel.insufficient",
        "sequence": event["sequence"],
        "event": event["event"],
        "at": event["at"],
        "invoice": event["invoice"],
        "failed_operation_debit": 0,
    }


def callback(at, value, seen, used, budget, phase):
    reused = value in seen
    seen.add(value)
    return {
        "at": at,
        "value": value,
        "used": used,
        "remaining": budget - used,
        "logical_repeat_in_this_run": reused,
        "phase": phase,
    }


def verify_fixture(case):
    """Generate spelling from manual index data; never parse Loom source."""
    raw = read_bytes(HERE / case["file"])
    require(raw == case["ascii"].encode("ascii"), "fixture bytes")
    require(len(raw) == case["length"], "fixture length")
    require(case["entry_index"] == 0, "the explicit entry assumption")
    check_nodes = []
    output = bytearray()

    def field(node, definition, path):
        require(len(output) == node[1], f"annotated position {node}")
        check_nodes.append((definition["index"], path, node[1], node[0]))
        form = node[0]
        if form == "variable":
            require(node[2] == 0, "only the checked unary slot")
            output.extend(definition["parameter"].encode("ascii"))
        elif form == "literal":
            require(type(node[2]) is int and node[2] >= 0, "assumed natural literal")
            output.extend(str(node[2]).encode("ascii"))
        elif form in ("tuple", "call"):
            if form == "tuple":
                name, children = "tuple", node[2]
            else:
                name, children = case["definitions"][node[2]]["name"], [node[3]]
            output.extend(name.encode("ascii") + b"[")
            for position, child in enumerate(children):
                if position:
                    output.extend(b",")
                field(child, definition, (*path, position))
            output.extend(b"]")
        else:
            raise ValueError(form)

    for definition_index, definition in enumerate(case["definitions"]):
        require(definition["index"] == definition_index, "admitted table order assumption")
        output.extend(("def " + definition["name"] + "[" + definition["parameter"] + "]=").encode("ascii"))
        field(definition["body"], definition, ())
        output.extend(b"\n")
    require(raw == output, "indexed graph does not regenerate fixture bytes")
    return {
        "byte_count": len(raw),
        "hex": raw.hex(" "),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "indexed_nodes": check_nodes,
    }


# Model 1: recursive substitution with syntactic, forward paths.
# It preserves read occurrences as charges even though their value is replaced.
def substitution_trace(case):
    ledger = []
    defs = case["definitions"]
    main = case["entry_index"]
    input_value = case["input"]

    def record(name, site, payload=None, fields=None):
        if len(ledger) >= MAX_EVENTS:
            raise Capped("substitution trace event bound")
        if fields is None:
            amounts = [0, 0, 0, int(name != "return")]
        else:
            pieces = [len(format(v, "b")) if isinstance(v, int) else 1 for v in fields]
            amounts = [sum(pieces), len(fields) + 1, 0, 0]
        ledger.append((name, site, (*amounts, sum(amounts)), payload))

    def substitute(d, value, depth):
        if depth > MAX_EVENTS:
            raise Capped("substitution recursion bound")
        body = defs[d]["body"]
        result = reduce(body, d, (), value, depth)
        record("return", location(d, (), body[1]))
        return result

    def reduce(node, d, path, substitution, depth):
        if depth > MAX_EVENTS:
            raise Capped("expression recursion bound")
        kind, start, *slots = node
        site = location(d, path, start)
        if kind == "variable":
            record(kind, site, substitution)
            return substitution
        if kind == "literal":
            record(kind, site, slots[0])
            return slots[0]
        if kind == "call":
            target, argument = slots
            obtained = reduce(argument, d, path + (0,), substitution, depth + 1)
            record(kind, site, (target, obtained))
            return substitute(target, obtained, depth + 1)
        if kind == "tuple":
            values = tuple(reduce(field, d, path + (i,), substitution, depth + 1)
                           for i, field in enumerate(slots[0]))
            record(kind, site, values, fields=values)
            return values
        raise ValueError(kind)

    record("entry", location(main, None, None))
    return ledger, substitute(main, input_value, 0)


def substitution_cut(ledger, value, budget):
    # Keep exactly the maximal affordable ordered prefix, including its
    # trailing zero-cost returns. No model-2 frames, meter, or cache are used.
    costs = [q[-1] for _, _, q, _ in ledger]
    thresholds = [sum(costs[:i + 1]) for i in range(len(costs))]
    first_blocked = next((i for i, through in enumerate(thresholds) if through > budget), None)
    reached = len(ledger) if first_blocked is None else first_blocked + 1
    events, callbacks = [], []
    prior_tuples = set()
    for i, (kind, at, quote, meaning) in enumerate(ledger[:reached]):
        paid = i != first_blocked
        events.append(make_event(kind, at, quote, meaning,
                                 thresholds[i - 1] if i else 0, paid, i + 1))
        if paid and kind == "tuple":
            callbacks.append(callback(at, meaning, prior_tuples, thresholds[i], budget, "after-payment"))
    stop = None if first_blocked is None else stop_for(events[-1])
    used = events[-1]["after"]
    return {
        "budget": budget, "used": used, "remaining": budget - used,
        "events": events, "callbacks": callbacks, "stop": stop,
        "value": value if stop is None else None,
    }


# Model 2: explicit visit/deliver state machine, with active owner and slot,
# reversed paths, a saved stack, and live meter/constructor boundaries.
class Site(NamedTuple):
    definition: int
    reverse_path: tuple | None
    byte: int | None

    def public(self):
        return location(self.definition,
                        None if self.reverse_path is None else tuple(reversed(self.reverse_path)), self.byte)


class Activation(NamedTuple):
    owner: int
    argument: object


class ReturnBody(NamedTuple):
    site: Site


class CallArgument(NamedTuple):
    site: Site
    target: int


class TupleField(NamedTuple):
    activation: Activation
    site: Site
    index: int
    fields: tuple
    reverse_values: tuple


def frame_state(frame):
    if isinstance(frame, ReturnBody):
        return {"frame": "Return_body", "site": frame.site.public()}
    if isinstance(frame, CallArgument):
        return {"frame": "Call_argument", "site": frame.site.public(), "target": frame.target}
    if isinstance(frame, TupleField):
        return {
            "frame": "Tuple_field", "saved_owner": frame.activation.owner,
            "saved_argument": frame.activation.argument,
            "site": frame.site.public(), "next_index": frame.index,
            "remaining_field_starts": [f[1] for f in frame.fields],
            "obtained_reversed": frame.reverse_values,
        }
    raise ValueError(frame)


@dataclass
class State:
    case: dict
    budget: int
    mutation: str | None

    def __post_init__(self):
        self.used = 0
        self.events = []
        self.callbacks = []
        self.annotations = []
        self.tuples = set()
        self.stack = []
        # Explanatory only in the BASE machine. Not stored in Return_body.
        # Also supplies the deliberately wrong state for two planted variants.
        self.annotated_activations = []
        self.steps = 0
        self.input_preparation = {"store_natural_argument": self.case["input"],
                                  "before_entry_attempt_and_payment": True, "debit": 0}
        self.just_returned = None

    def pay(self, tag, site, meaning=None, amounts=None):
        if len(self.events) >= MAX_EVENTS:
            raise Capped("continuation trace event bound")
        at = site.public()
        if amounts is None:
            amounts = (0, 0, 0, 0 if tag == "return" else 1)
        total = sum(amounts)
        remaining = self.budget - self.used
        enough = total <= remaining and not (self.mutation == "zero-is-failure" and remaining == 0)
        event = make_event(tag, at, (*amounts, total), meaning,
                           self.used, enough, len(self.events) + 1)
        self.events.append(event)
        if not enough:
            raise Halt(stop_for(event))
        self.used += total

    def child(self, active, parent, i, node):
        self.mode = "visit"
        self.active = active
        self.node = node
        self.site = Site(active.owner, (i, *parent.reverse_path), node[1])
        self.just_returned = None

    def enter(self, index, value):
        node = self.case["definitions"][index]["body"]
        self.active = Activation(index, value)
        self.annotated_activations.append(self.active)
        self.node = node
        self.site = Site(index, (), node[1])
        self.annotations.append({
            "transition": "enter", "body": self.site.public(), "owner": index,
            "argument": value, "paid_through": len(self.events),
            "pending_before_return_frame": [frame_state(f) for f in reversed(self.stack)],
        })
        self.stack.append(ReturnBody(self.site))
        self.mode = "visit"
        self.just_returned = None

    def deliver(self, value):
        self.mode = "deliver"
        self.value = value
        self.just_returned = None

    def construct(self, at, values, phase):
        self.callbacks.append(callback(at.public(), values, self.tuples, self.used, self.budget, phase))
        return values

    def next_field(self, active, at, i, reverse_values, fields):
        if fields:
            first, *rest = fields
            self.stack.append(TupleField(active, at, i + 1, tuple(rest), reverse_values))
            self.child(active, at, i, first)
            return

        def part(v):
            if type(v) is int:
                return max(1, v.bit_length())
            if self.mutation == "flatten-tuple-part" and len(v):
                return sum(part(item) for item in v)
            return 1

        written = tuple(reversed(reverse_values))
        constructed = reverse_values if self.mutation == "reverse-store-fields" else written
        if self.mutation == "skip-repeated-construction" and constructed in self.tuples:
            self.deliver(constructed)
            return
        if self.mutation == "build-before-payment":
            self.construct(at, constructed, "before-payment")
        part_fields = set(reverse_values) if self.mutation == "deduplicate-tuple-parts" else reverse_values
        invoice = (sum(part(v) for v in part_fields), len(reverse_values) + 1, 0, 0)
        self.pay("tuple", at, written, invoice)
        if self.mutation != "build-before-payment" and not (
            self.mutation == "skip-repeat-callback-only" and constructed in self.tuples
        ):
            self.construct(at, constructed, "after-payment")
        self.deliver(constructed)

    def start(self):
        index = self.case["entry_index"]
        start = self.case["definitions"][index]["body"][1]
        entry = Site(index, (), start) if self.mutation == "entry-as-body-root" else Site(index, None, None)
        self.pay("entry", entry)
        self.enter(index, self.case["input"])
        while True:
            self.steps += 1
            if self.steps > MAX_MACHINE_STEPS:
                raise Capped("continuation transition bound")
            if self.mode == "visit":
                tag, start, *data = self.node
                if tag == "literal":
                    self.pay(tag, self.site, data[0])
                    self.deliver(data[0])
                elif tag == "variable":
                    require(data[0] == 0, "machine slot")
                    self.pay(tag, self.site, self.active.argument)
                    self.deliver(self.active.argument)
                elif tag == "call":
                    self.stack.append(CallArgument(self.site, data[0]))
                    self.child(self.active, self.site, 0, data[1])
                elif tag == "tuple":
                    self.next_field(self.active, self.site, 0, (), tuple(data[0]))
                else:
                    raise ValueError(tag)
            elif self.mode == "deliver":
                if not self.stack:
                    return self.value
                frame = self.stack.pop()
                if isinstance(frame, ReturnBody):
                    if self.mutation != "drop-free-returns":
                        self.pay("return", frame.site)
                    self.just_returned = self.annotated_activations.pop()
                    self.annotations.append({
                        "transition": "return", "body": frame.site.public(),
                        "value": self.value, "paid_through": len(self.events),
                        "next_pending": frame_state(self.stack[-1]) if self.stack else None,
                    })
                elif isinstance(frame, CallArgument):
                    at = frame.site
                    if self.mutation == "collapse-sibling-call-path" and at.definition == 0 and at.reverse_path == (2,):
                        at = Site(0, (0,), at.byte)
                    self.pay("call", at, (frame.target, self.value))
                    self.enter(frame.target, self.value)
                elif isinstance(frame, TupleField):
                    active = frame.activation
                    kept = (self.value, *frame.reverse_values)
                    if self.just_returned is not None and active.owner == self.case["entry_index"]:
                        if self.mutation == "restore-callee-argument":
                            active = Activation(active.owner, self.just_returned.argument)
                        elif self.mutation == "retain-callee-owner":
                            active = Activation(self.just_returned.owner, active.argument)
                        elif self.mutation == "lose-obtained-values":
                            kept = frame.reverse_values
                        self.annotations.append({
                            "transition": "resume-caller-tuple", "tuple": frame.site.public(),
                            "restored_owner": active.owner, "restored_argument": active.argument,
                            "next_index": frame.index, "remaining_field_starts": [f[1] for f in frame.fields],
                            "obtained_reversed_after_prepend": kept, "paid_through": len(self.events),
                        })
                    self.next_field(active, frame.site, frame.index, kept, frame.fields)
                else:
                    raise ValueError(frame)
            else:
                raise ValueError(self.mode)

    def run(self):
        try:
            value, stop = self.start(), None
        except Halt as error:
            value, stop = None, error.stop
        return {
            "budget": self.budget, "used": self.used, "remaining": self.budget - self.used,
            "events": self.events, "callbacks": self.callbacks, "stop": stop, "value": value,
        }


def probe_projection(run):
    """Normal structural probe, normalized onto the supported information.
    No guessed Value.local_header bytes, Raw allocation counts, or native rows.
    """
    stop = None if run["stop"] is None else {
        k: v for k, v in run["stop"].items() if k != "sequence"
    }
    return {
        "status": "returned" if stop is None else "fuel.insufficient",
        "stop": stop,
        "used": run["used"], "remaining": run["remaining"], "result": run["value"],
        "tuple_log": [
            {k: item[k] for k in ("used", "remaining", "value")} for item in run["callbacks"]
        ],
    }


def first_delta(good, bad, names):
    for name in names:
        if good[name] == bad[name]:
            continue
        if name in ("events", "callbacks", "tuple_log"):
            left, right = good[name], bad[name]
            for i in range(max(len(left), len(right))):
                a = left[i] if i < len(left) else None
                b = right[i] if i < len(right) else None
                if a != b:
                    return {"field": name, "position": i + 1, "expected": a, "variant": b}
        return {"field": name, "expected": good[name], "variant": bad[name]}
    return None


def make_budget_row(run):
    return {
        "budget": run["budget"], "used": run["used"], "remaining": run["remaining"],
        "paid_prefix": [i["sequence"] for i in run["events"] if i["paid"]],
        "first_insufficient": run["stop"], "tuple_callbacks": run["callbacks"],
        "result_if_returned": run["value"], "probe_projection": probe_projection(run),
    }


def check_resume_annotations(name, annotations):
    entries = [ann for ann in annotations if ann["transition"] == "enter"]
    returns = [ann for ann in annotations if ann["transition"] == "return"]
    resumes = [ann for ann in annotations if ann["transition"] == "resume-caller-tuple"]
    require(len(entries) == len(returns) == 3 and len(resumes) == (2 if name == "A" else 1),
            "entry/return/resume annotation counts")
    if name == "A":
        require([e["argument"] for e in entries] == [7, 2, 7], "A callee arguments")
        require(resumes[0]["restored_owner"] == resumes[1]["restored_owner"] == 0 and
                resumes[0]["restored_argument"] == resumes[1]["restored_argument"] == 7 and
                resumes[0]["next_index"] == 1 and resumes[0]["remaining_field_starts"] == [23,25] and
                resumes[0]["obtained_reversed_after_prepend"] == ((2, (), 2),) and
                resumes[1]["next_index"] == 3 and resumes[1]["remaining_field_starts"] == [] and
                resumes[1]["obtained_reversed_after_prepend"] == ((7, (), 7), 7, (2, (), 2)),
                "A caller frame restores argument and field cursor/prefix")
    else:
        require([e["argument"] for e in entries] == [2, 2, (2, 0)], "B callee arguments")
        require(returns[0]["next_pending"] == {
            "frame": "Call_argument", "site": location(0, (0,), 18), "target": 1
        }, "inner return feeds pending outer call")
        require(resumes[0]["restored_owner"] == 0 and resumes[0]["restored_argument"] == 2 and
                resumes[0]["next_index"] == 1 and resumes[0]["remaining_field_starts"] == [26] and
                resumes[0]["obtained_reversed_after_prepend"] == (((2, 0), 0),), "B resumes x")


def assemble():
    selected = json.loads(read_bytes(HERE / "FIXTURES.json"))["cases"]
    expected = json.loads(read_bytes(HERE / "PREDICTIONS.json"))
    require(list(selected) == ["A", "B"], "fixed case population")
    require(set(MUTATIONS) == set(expected["mutation_minima"]), "mutation population")
    counts = {
        "baseline_budget_pairs": 0, "baseline_returns": 0, "baseline_stops": 0,
        "baseline_attempt_rows": 0, "baseline_paid_event_rows": 0,
        "baseline_callback_rows_across_budgets": 0, "baseline_complete_trace_events": 0,
        "baseline_complete_callbacks": 0, "explicit_boundary_controls": 0,
        "mutant_budget_runs": 0, "mutant_case_pairs_with_derived_difference": 0,
        "mutant_case_pairs_with_probe_difference": 0,
        "max_attempts_in_any_simulated_run": 0, "max_continuation_steps": 0,
    }
    assembled = {
        "schema": "dot.0122.synthetic-unary-resume.v1",
        "standing": "SOURCE at pinned public files; INFERENCE and author-only synthetic evidence here; native reader/checker/probe/evaluator/store NOT RUN",
        "commit": PIN, "basis": "provisional single-balance Milestone B, not M2",
        "event_indices": "one-based per run; path positions and byte offsets zero-based; entry path and byte null, distinct from []",
        "invoice_fields": ["A","R","T","W","total"],
        "value_encoding": "natural as JSON number; ordered tuple as JSON list; null means no result",
        "projection_limit": "normalized structural eval_probe schema; exact native value_text and Raw interned-count delta NOT RUN; private locations and payment phases on paid callbacks are inferred",
        "bounds": {"budgets_per_case": MAX_BUDGETS, "events_per_trace": MAX_EVENTS,
                   "explicit_machine_steps_per_run": MAX_MACHINE_STEPS, "input_bytes_per_file": MAX_FILE_BYTES},
        "cases": {},
        "mutations": {},
        "counts": counts,
    }
    states = {}
    for name, case in selected.items():
        fixture = verify_fixture(case)
        expected_case = expected["cases"][name]
        tape, value = substitution_trace(case)
        total = sum(bill[-1] for _, _, bill, _ in tape)
        if total + 2 > MAX_BUDGETS:
            raise Capped("budget interval bound")
        require(total == expected_case["total"] and total + 2 == expected_case["budgets"] and
                normalize(value) == expected_case["value"], "predeclared totals and values")
        clean, rows, exact_state = {}, [], None
        for n in range(total + 2):
            state = State(case, n, None)
            actual = state.run()
            anticipated = substitution_cut(tape, value, n)
            require(actual == anticipated, f"{name} first independent-model mismatch at budget {n}")
            require(actual["used"] + actual["remaining"] == n, "conservation")
            if n == total:
                exact_state = state
            clean[n] = actual
            rows.append(make_budget_row(actual))
            counts["max_attempts_in_any_simulated_run"] = max(
                counts["max_attempts_in_any_simulated_run"], len(actual["events"]))
            counts["max_continuation_steps"] = max(counts["max_continuation_steps"], state.steps)
            counts["baseline_budget_pairs"] += 1
            counts["baseline_attempt_rows"] += len(actual["events"])
            counts["baseline_paid_event_rows"] += sum(e["paid"] for e in actual["events"])
            counts["baseline_callback_rows_across_budgets"] += len(actual["callbacks"])
            counts["baseline_returns" if actual["stop"] is None else "baseline_stops"] += 1

        exact = clean[total]
        mini = [[e["event"],e["at"]["definition"],e["at"]["path"],e["at"]["byte"],
                 *e["invoice"][:4],e["after"]] for e in exact["events"]]
        require(normalize(mini) == expected_case["events"], f"{name} handwritten event ledger")
        require([p["used"] for p in exact["callbacks"]] == expected_case["callbacks_used"], "callback milestones")
        require(sum(p["logical_repeat_in_this_run"] for p in exact["callbacks"]) == (1 if name == "A" else 0),
                "logical repeat count")
        check_resume_annotations(name, exact_state.annotations)
        controls = []
        for event in exact["events"]:
            e = event["sequence"]
            if event["event"] in ("call", "tuple"):
                budget = event["after"] - 1
                at = clean[budget]
                require(at["stop"]["sequence"] == e and at["stop"]["failed_operation_debit"] == 0,
                        f"{name} short at {e}")
                if event["event"] == "tuple":
                    require(not any(c["used"] == event["after"] for c in at["callbacks"]),
                            "no failed tuple callback")
                controls.append({"type": "one-short-" + event["event"], "budget": budget, "event": e})
            if event["event"] == "return":
                at = clean[event["after"]]
                require(at["remaining"] == 0 and at["events"][e-1]["paid"] and
                        at["events"][e-1]["invoice"][-1] == 0, "free return at exact reach")
                controls.append({"type": "free-return-at-zero", "budget": event["after"], "event": e})
        require(clean[0]["stop"]["at"] == location(0, None, None) and
                exact_state.input_preparation["before_entry_attempt_and_payment"],
                "failed entry distinct from root; input prepared at zero")
        controls.append({"type": "input-prepared-before-failed-entry", "budget": 0, "event": 1})
        counts["explicit_boundary_controls"] += len(controls)
        counts["baseline_complete_trace_events"] += len(exact["events"])
        counts["baseline_complete_callbacks"] += len(exact["callbacks"])
        assembled["cases"][name] = {
            "fixture": fixture, "input_preparation_applies_to_every_budget": exact_state.input_preparation,
            "total": total, "complete_trace": exact["events"],
            "continuation_annotations_at_exact_budget": exact_state.annotations,
            "boundary_controls": controls, "budgets": rows,
        }
        states[name] = clean

    for mutation, description in MUTATIONS.items():
        got = []
        outcomes = {}
        for name, case in selected.items():
            private_first = public_first = None
            private_differences = public_differences = 0
            for n, good in states[name].items():
                machine = State(case, n, mutation)
                mutated = machine.run()
                require(mutated["used"] + mutated["remaining"] == n, "variant accounting")
                counts["mutant_budget_runs"] += 1
                counts["max_attempts_in_any_simulated_run"] = max(
                    counts["max_attempts_in_any_simulated_run"], len(mutated["events"]))
                counts["max_continuation_steps"] = max(counts["max_continuation_steps"], machine.steps)
                if good != mutated:
                    private_differences += 1
                    if private_first is None:
                        private_first = {"budget": n, "difference": first_delta(
                            good, mutated, ("events", "callbacks", "stop", "used", "remaining", "value"))}
                gp, mp = probe_projection(good), probe_projection(mutated)
                if gp != mp:
                    public_differences += 1
                    if public_first is None:
                        public_first = {"budget": n, "difference": first_delta(
                            gp, mp, ("stop", "tuple_log", "used", "remaining", "result", "status")),
                                        "expected_probe": gp, "variant_probe": mp}
            got.extend([private_first["budget"] if private_first else None,
                        public_first["budget"] if public_first else None])
            counts["mutant_case_pairs_with_derived_difference"] += int(private_first is not None)
            counts["mutant_case_pairs_with_probe_difference"] += int(public_first is not None)
            outcomes[name] = {
                "tested_budget_count": len(states[name]), "first_derived_difference": private_first,
                "first_probe_difference": public_first,
                "budgets_showing_derived_difference": private_differences,
                "budgets_showing_probe_difference": public_differences,
            }
        require(got == expected["mutation_minima"][mutation],
                f"{mutation} observed minima {got} != frozen {expected['mutation_minima'][mutation]}")
        assembled["mutations"][mutation] = {"variant": description, "cases": outcomes}
    return assembled


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="create a new RESUME.json, never replace it")
    args = cli.parse_args()
    result = encode(assemble())
    output = HERE / "RESUME.json"
    if args.write:
        with output.open("xb") as handle:
            handle.write(result)
    else:
        require(result == read_bytes(output), "replay changed RESUME.json bytes")
    answer = json.loads(result)
    print(json.dumps(answer["counts"], sort_keys=True))
    print(f"PASS synthetic only; {len(result)} bytes, sha256 {hashlib.sha256(result).hexdigest()}")


if __name__ == "__main__":
    try:
        main()
    except Capped as error:
        print("CAPPED:", error, file=sys.stderr)
        sys.exit(3)

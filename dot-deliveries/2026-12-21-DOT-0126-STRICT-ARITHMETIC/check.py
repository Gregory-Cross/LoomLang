"""Formulation 2: recursively evaluate synthetic checked trees, then compare.

Run with Python 3 under a 1 GiB virtual memory ceiling. This script reads only
FIXTURES.json and the frozen PREDICTIONS.jsonl; it has no repository dependencies.
"""
import itertools
import json
import resource
import sys
from enum import Enum
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEMORY_BYTES = 1 << 30
EVENT_LIMIT = 32
BALANCE_LIMIT = 68
CALIBRATION_FUEL = 4096
OPERATIONS = ("add", "sub", "mul")
MUTANTS = ("skip-right", "wrong-kind-wide-as-one", "none-before-payment")


class Builtin(Enum):
    NONE = 1


class Unpaid(Exception):
    pass


class Capped(Exception):
    pass


class NotRun(Exception):
    pass


def render(value):
    if type(value) is int:
        return f"N{value}"
    if type(value) is tuple:
        return "T[" + ",".join(render(v) for v in value) + "]"
    if value is Builtin.NONE:
        return "NONE"
    raise ValueError("unexpected toy value")


def part(value):
    return max(1, value.bit_length()) if type(value) is int else 1


def natural_operation(op, left, right):
    if op == "add":
        return left + right
    if op == "sub":
        return left - right if left >= right else 0
    if op == "mul":
        return left * right
    raise ValueError("unexpected primitive tag")


def evaluate(body, definition, budget, mutant=None):
    """This starts at the checked head, with no entry or return event."""
    events = []
    balance = budget
    visited_forms = 0

    def charge(path, offset, event, operands, components, produce, effect):
        nonlocal balance
        if len(events) == EVENT_LIMIT:
            raise Capped("tried to quote a thirty-third event")
        remaining_before = balance
        required = sum(components)
        invoice = dict(zip(("A", "R", "T", "W"), components, strict=True))
        invoice["total"] = required
        payable = required <= remaining_before
        debit = required if payable else 0
        site = {"definition_index": definition, "path": list(path), "offset": offset}
        balance -= debit
        # Price calculation never uses produce(). On failure there is no result.
        value = produce() if payable else None
        events.append({
            "site": site, "event": event, "operands": [render(v) for v in operands],
            "invoice": invoice, "paid_value": render(value) if payable else None,
            "effect": effect if payable else None, "paid": payable, "debit": debit,
            "used_before": budget - remaining_before, "remaining_before": remaining_before,
            "used_after": budget - balance, "remaining_after": balance,
        })
        if not payable:
            raise Unpaid({
                "cause": "fuel.insufficient", "site": site, "event": event,
                "invoice": invoice, "debit": debit,
            })
        return value

    def visit(node, path):
        nonlocal visited_forms
        visited_forms += 1
        if visited_forms > EVENT_LIMIT:
            raise Capped("tried to visit a thirty-third checked form")
        if not isinstance(node, list) or len(node) < 3:
            raise ValueError("malformed checked form")
        form, offset, *parts = node
        if type(offset) is not int or offset < 0:
            raise ValueError("malformed synthetic position")
        if form == "literal":
            literal, = parts
            if type(literal) is not int or not 0 <= literal <= 8:
                raise ValueError("literal outside this fixture domain")
            return charge(path, offset, "literal", (), (0, 0, 0, 1),
                          lambda: literal, "deliver-existing-literal")
        if form == "tuple":
            fields, = parts
            if fields != []:
                raise ValueError("only the empty tuple is selected")
            return charge(path, offset, "tuple", (), (0, 1, 0, 0),
                          lambda: (), "store-tuple")
        if form != "arithmetic":
            raise ValueError("unexpected checked form")
        op, left_node, right_node = parts
        if op not in OPERATIONS:
            raise ValueError("unexpected primitive tag")
        left = visit(left_node, (*path, 0))
        if mutant == "skip-right" and type(left) is not int:
            # Isolate loss of strictness: use a dummy non-natural instead of
            # evaluating the right child, but still quote and pay the head.
            right = Builtin.NONE
        else:
            right = visit(right_node, (*path, 1))
        if type(left) is not int or type(right) is not int:
            if mutant == "none-before-payment":
                return Builtin.NONE
            a, b = part(left), part(right)
            if mutant == "wrong-kind-wide-as-one":
                a, b = 1 if type(left) is int else a, 1 if type(right) is int else b
            return charge(path, offset, "wrong-kind/" + op, (left, right),
                          (a + b, 0, 0, 1), lambda: Builtin.NONE, "deliver-existing-none")

        a, b = part(left), part(right)
        m = max(a, b)
        if op == "add":
            quotation = (a + b, m + 1, 0, m)
        elif op == "sub":
            quotation = (a + b, a, 0, m)
        else:
            quotation = (a + b, a + b, 0, a * b)
        return charge(path, offset, op, (left, right), quotation,
                      lambda: natural_operation(op, left, right), "store-natural")

    try:
        value = visit(body["tree"], ())
    except Unpaid as stop:
        terminal, first_unpaid, returned = "insufficient", stop.args[0], None
    else:
        terminal, first_unpaid, returned = "returned", None, render(value)
    return {
        "fixture": body["id"], "budget": budget,
        "used": budget - balance, "remaining": balance,
        "terminal": terminal, "first_unpaid": first_unpaid,
        "returned": returned, "events": events,
    }


def choose_balances(calibration):
    if calibration["first_unpaid"] or not calibration["events"]:
        raise NotRun("calibration did not reach a completed head")
    bill_sizes = [event["invoice"]["total"] for event in calibration["events"]]
    if min(bill_sizes) < 1:
        raise ValueError("unexpected zero-cost head-window event")
    points = tuple(itertools.accumulate(bill_sizes))
    balances = sorted({0, points[-1] + 1, *points, *(point - 1 for point in points)})
    if len(balances) > BALANCE_LIMIT:
        raise Capped("more than sixty-eight selected balances for one body")
    return balances


def keys(rows):
    return [(row["fixture"], row["budget"]) for row in rows]


def summary(row):
    return {key: row[key] for key in ("terminal", "returned", "used", "remaining", "first_unpaid")}


def contrast(good, bad):
    aligned = itertools.zip_longest(good["events"], bad["events"])
    difference = next(
        ({"ordinal": i, "normal": x, "mutant": y}
         for i, (x, y) in enumerate(aligned, start=1) if x != y), None
    )
    return {
        "fixture": good["fixture"], "balance": good["budget"],
        "normal": summary(good), "mutant": summary(bad),
        "first_changed_event": difference,
    }


def run_mutant(which, bodies, definition, actual, fixture_order):
    alternate = [evaluate(bodies[name], definition, budget, which) for name, budget in keys(actual)]
    change = [(x, y) for x, y in zip(actual, alternate, strict=True) if x != y]
    if not change:
        raise AssertionError(f"mutant survived: {which}")
    change.sort(key=lambda pair: (pair[0]["budget"], fixture_order[pair[0]["fixture"]]))
    disposition_change = next(
        ((x, y) for x, y in change if (x["terminal"], x["returned"]) != (y["terminal"], y["returned"])),
        None,
    )
    return {
        "evaluations": len(alternate), "differing_rows": len(change),
        "smallest_difference": contrast(*change[0]),
        "smallest_terminal_or_return_difference": contrast(*disposition_change) if disposition_change else None,
        "changed_keys": keys([x for x, _ in change]),
        "max_reached_events": max(len(r["events"]) for r in alternate),
    }


def main():
    virtual, _ = resource.getrlimit(resource.RLIMIT_AS)
    if virtual == resource.RLIM_INFINITY or virtual > MEMORY_BYTES:
        raise NotRun("apply an address-space ceiling of at most one GiB")
    with (HERE / "FIXTURES.json").open(encoding="utf-8") as source:
        fixture = json.load(source)
    if fixture["bounds"] != {"events_per_run": EVENT_LIMIT, "selected_balances_per_body": BALANCE_LIMIT}:
        raise NotRun("fixture and interpreter bounds differ")
    eligible_ids = [f"{op}-{suffix}" for op in OPERATIONS for suffix in ("TL", "TR", "NL", "NN")]
    bodies = {body["id"]: body for body in fixture["bodies"]}
    if list(bodies) != eligible_ids or len(fixture["bodies"]) != len(eligible_ids):
        raise NotRun("unexpected, duplicate or missing fixture selection")
    definition = fixture["definition_index"]
    if definition != 0:
        raise ValueError("wrong synthetic definition index")

    # Get prices, then selections, from recursively obtained values, before
    # reading the paper rows. The calibration runs do not count as comparisons.
    actual, calibrations, selections = [], [], {}
    for name, body in bodies.items():
        calibration = evaluate(body, definition, CALIBRATION_FUEL)
        calibrations.append(calibration)
        chosen = choose_balances(calibration)
        selections[name] = len(chosen)
        for budget in chosen:
            actual.append(evaluate(body, definition, budget))

    with (HERE / "PREDICTIONS.jsonl").open(encoding="utf-8") as source:
        expected = [json.loads(line) for line in source]
    if keys(expected) != keys(actual):
        raise NotRun("missing, unexpected or out-of-order prediction keys")
    for got, want in zip(actual, expected, strict=True):
        if got != want:
            mismatch = sorted(key for key in set(got) | set(want) if got.get(key) != want.get(key))
            raise AssertionError(f"{got['fixture']} at {got['budget']}: disagreement on {mismatch}")

    order = {name: i for i, name in enumerate(eligible_ids)}
    controls = {name: run_mutant(name, bodies, definition, actual, order) for name in MUTANTS}
    for filename, rows in (("ACTUAL.jsonl", actual),):
        with (HERE / filename).open("x", encoding="utf-8", newline="\n") as out:
            for row in rows:
                out.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with (HERE / "MUTATIONS.json").open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(controls, sort_keys=True, indent=2) + "\n")

    returned = sum(row["terminal"] == "returned" for row in actual)
    events = [event for row in actual for event in row["events"]]
    remained = sum(event["paid"] for event in events)
    reached = max(len(row["events"]) for row in actual + calibrations)
    print(f"PASS: fixtures={len(bodies)} calibrations={len(calibrations)} "
          f"compared={len(actual)} equal={len(actual)} returned={returned} insufficient={len(actual) - returned}")
    print(f"attempts={len(events)} paid={remained} unpaid={len(events) - remained} "
          f"max_reached_events={reached}/{EVENT_LIMIT} max_balances_per_body={max(selections.values())}/{BALANCE_LIMIT}")
    print(f"calibration_budget={CALIBRATION_FUEL} peak_RSS_KiB={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}")
    for name, r in controls.items():
        small, completed = r["smallest_difference"], r["smallest_terminal_or_return_difference"]
        print(f"REJECT {name}: changed={r['differing_rows']}/{r['evaluations']} "
              f"first={small['fixture']}@{small['balance']} "
              f"first_terminal_or_return_change={completed['fixture']}@{completed['balance']} "
              f"max_reached_events={r['max_reached_events']}/{EVENT_LIMIT}")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as exc:
        print(f"NOT RUN: {exc.filename}", file=sys.stderr)
        sys.exit(4)
    except NotRun as exc:
        print(f"NOT RUN: {exc}", file=sys.stderr)
        sys.exit(4)
    except Capped as exc:
        print(f"CAPPED: {exc}", file=sys.stderr)
        sys.exit(5)

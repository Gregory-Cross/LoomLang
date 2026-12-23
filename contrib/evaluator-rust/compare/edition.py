"""Test 1: the examples, predictions and byte cases of compiler/m2/editions/E3.

Every document runs on both evaluators with both observers. Each answer is checked against the
edition's own expectation, and the two answers against each other.

    LOOM_REFERENCE=PATH python3 -B edition.py
"""

import hashlib
import json
import sys
from collections import Counter

from evaluators import EDITION, canonical, reference, rust, step

tally = Counter()
faults = []
answers = {}
last_steps = {}


def expect(name, what, found, wanted):
    tally[what, found == wanted] += 1
    if found != wanted:
        faults.append(f"{name}: {what}\n  found  {found}\n  wanted {wanted}")


def both(document, name, linked):
    """The common answer. A difference is a fault."""
    answer, records = reference(document, linked)
    ours = rust(document, linked)
    expect(name, "both evaluators agree", ours, answer)
    return ours, records


def text(value):
    """The full text of a predicted result. A few predictions list the parts of a compound."""
    if not isinstance(value, list):
        return str(value)
    if len(value) == 3 and isinstance(value[0], str):
        return f"{value[0]}.{value[1]}({text(value[2])})"
    return "⟨" + ",".join(map(text, value)) + "⟩"


ENDS = {"return": "returned", "failure": "failed", "work": "cut", "W": "cut", "construction": "cut"}


def predicted(name, file, wanted):
    document = (EDITION / file).read_bytes()
    if "sha256" in wanted:
        found = [len(document), hashlib.sha256(document).hexdigest()]
        expect(name, "size and SHA-256 of the file", found, [wanted["bytes"], wanted["sha256"]])
    outcome = wanted.get("outcome") or wanted["status"]
    for linked in (False, True):
        answer, records = both(document, name, linked)
        if outcome == "tool-error":
            expect(name, "refused for an operand", answer, {"end": "refused", "why": "operand"})
            continue
        if outcome == "pre-entry":
            expect(name, "a report before entry", answer["end"], "pre-entry")
            continue
        expect(name, "how the run ends", answer["end"], ENDS[outcome])
        expect(name, "work and construction paid", answer["paid"], wanted["paid"])
        if linked:
            sample = [answer["selected_debit"], answer["available"]]
            expect(name, "selected debit and available", sample, wanted["linked"])
        if outcome == "return":
            result = answer["result"]
            expect(name, "the result", str(result), text(wanted["result"]))
        elif outcome == "failure" and wanted["result"]:
            payload = {**answer["failure"]["payload"], "held": answer["failure"]["held"]}
            expect(name, "the failure", payload, wanted["result"])
        elif outcome in ("work", "W", "construction"):
            axis = "construction" if outcome == "construction" else "work"
            expect(name, "the axis of the cut", answer["stop"], {"axis": axis})
        if "count" in wanted:
            events = sum(record["kind"] == "private-event" for record in records)
            expect(name, "reached events (reference only)", events, wanted["count"])
        answers[name] = answer
        last_steps[name] = step(records[-1])


checks = json.loads((EDITION / "checks.json").read_bytes())
for name, wanted in checks["examples"].items():
    predicted(name, wanted["file"], wanted)
for name, wanted in checks["derived_predictions"].items():
    predicted(name, f"derived/{name}.json", wanted)
# A witness gives the exact price of the last event of its starts. F can just pay it. The others
# have one unit less of work, construction or both, so they pay only what came before.
for witness in checks["witnesses"].values():
    exact = [before + price for before, price in zip(witness["prefix"], witness["full_request"])]
    for grant, name in witness["starts"].items():
        paid = exact if grant == "F" else witness["prefix"]
        expect(name, "the price that a witness gives", answers[name]["paid"], paid)
        if grant == "F":
            expect(name, "the row that a witness names (reference only)", last_steps[name], witness["row"])

cases = json.loads((EDITION / "byte-cases.json").read_bytes())
for case in cases["reports"]:
    offer = case["offer"]
    name = offer["start"]
    answer, _ = both(canonical(offer), name, case["observer"] == "linked-exact")
    line = {"batch": offer["batch"], "kind": "pre-entry", "observer": case["observer"]}
    line |= {"report": answer.get("report"), "start": offer["start"]}
    expect(name, "the bytes of the report", canonical(line) + b"\n", case["expected_line"].encode())
for case in cases["interruptions"]:
    offer = case["offer"]
    name = offer["start"]
    answer, _ = both(canonical(offer), name, case["observer"] == "linked-exact")
    wanted = json.loads(case["expected_projection_line"])["projection"]
    wanted = {k: v for k, v in wanted.items() if k not in ("public_actions", "later_readable_state")}
    paid = case["terminal_stop"]["committed_pair"]
    expect(name, "the interruption", answer, {"end": "interrupted", "paid": paid, **wanted})

sizes = [len(checks["examples"]), len(checks["derived_predictions"])]
sizes += [len(checks["witnesses"]), len(cases["reports"]), len(cases["interruptions"])]
print("examples, derived predictions, witnesses, reports, interruptions:", *sizes)
for (what, passed), count in sorted(tally.items()):
    print(f"{count:5} {'pass' if passed else 'FAIL'}  {what}")
print("\n".join(faults))
sys.exit(1 if faults or 0 in sizes else 0)

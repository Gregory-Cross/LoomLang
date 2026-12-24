"""Test 1: the examples, predictions and byte cases of compiler/m2/editions/E3.

Every document runs on both evaluators with both observers. Each answer is checked against the
edition's own expectation, and the two answers against each other. The event records are compared
too, and give the parts of a prediction that no answer has.

The same is done with the other start documents of edition 3 that the repository keeps. The checks
of the Lean model record the reference's answer to theirs. The rest are only compared.

    LOOM_REFERENCE=PATH python3 -B edition.py
"""

import hashlib
import json
import sys
from collections import Counter
from multiprocessing import Pool

from evaluators import EDITION, canonical, reference, rust, rust_records, step
from starts import LEAN, elsewhere

tally = Counter()
faults = []
answers = {}
last_steps = {}


def expect(name, what, found, wanted):
    tally[what, found == wanted] += 1
    if found != wanted:
        faults.append(f"{name}: {what}\n  found  {found}\n  wanted {wanted}")


def both(document, name, linked):
    """The common answer and the common records. A difference is a fault."""
    answer, records = reference(document, linked)
    ours = rust(document, linked), rust_records(document, linked)
    expect(name, "both evaluators agree", ours[0], answer)
    expect(name, "both evaluators give the same event record", ours[1], records)
    return ours


def text(value):
    """The full text of a predicted result. A few predictions list the parts of a compound."""
    if not isinstance(value, list):
        return str(value)
    if len(value) == 3 and isinstance(value[0], str):
        return f"{value[0]}.{value[1]}({text(value[2])})"
    return "⟨" + ",".join(map(text, value)) + "⟩"


def last_event(record):
    """What a derived prediction says of the last event. Its row is that of a paid event."""
    axis = record["terminal"].get("stop", {}).get("axis")
    said = {
        "axis": {"work": "W", "construction": "C"}.get(axis),
        "prefix": [paid - own for paid, own in zip(record["committed_pair"], record["event_debit"])],
        "request": record["requested"],
        "site": [record["definition"], record["occurrence"], record["visit"]],
    }
    return said if axis else said | {"row": step(record)}


def possible_widths(record):
    """The least and the greatest width that a sum or a difference without a size pass can have."""
    widths = record["fragments"][-1]["width_evidence"]["possible_widths"]
    ends = widths["members"] if widths["kind"] == "set" else [widths["lower"], widths["upper"]]
    return [ends[0], ends[-1]]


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
            events = [record for record in records if record["kind"] == "private-event"]
            expect(name, "the number of reached events", len(events), wanted["count"])
            last = {k: v for k, v in wanted["last"].items() if k != "row" or not wanted["last"]["axis"]}
            expect(name, "the last event", last_event(events[-1]), last)
        if "S_interval" in wanted:
            expect(name, "the interval of a width", possible_widths(records[-1]), wanted["S_interval"])
        answers[name] = answer
        last_steps[name] = step(records[-1])


def recorded(answer, record, grant):
    """Whether an answer is the one in a record of the Lean checks."""
    if "refused" in record:
        return answer["end"] == "refused" and answer["why"] != "grounds"
    if "grounds" in record:
        return answer == {"end": "refused", "why": "grounds", "count": record["grounds"]}
    if "report" in record:
        return answer["end"] == "pre-entry" and answer["report"]["cause"] == record["report"]
    if "sample" in record:
        return [answer.get("selected_debit"), answer.get("available")] == record["sample"]
    end, balances = record["run"]["end"], record["run"]["balances"]
    if answer.get("paid") != [grant["W"] - balances[0], grant["C"] - balances[1]]:
        return False
    if end["kind"] == "return":
        return answer["end"] == "returned" and answer["result"] == end["result"]
    if end["kind"] == "failure":
        payload = {"definition": end["definition"], "arguments": end["arguments"]}
        return answer["end"] == "failed" and answer["failure"]["payload"] == payload
    if end["kind"] == "cut":
        return answer["end"] == "cut" and answer["stop"] == {"axis": end["axis"]}
    return answer["end"] == "interrupted" and answer["stop"] == {"cause": end["cause"]}


def two_answers(job):
    document, linked = job
    return rust(document, linked), reference(document, linked)[0]


records = [json.loads(line) for line in (LEAN / "expected.jsonl").read_bytes().splitlines()]
others = [*elsewhere()]
kept = Counter(file for file, _ in others)
# These run while the main process goes on with the examples.
pool = Pool()
jobs = [(document, linked) for _, document in others for linked in (False, True)]
answered = pool.imap(two_answers, jobs)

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
            expect(name, "the row that a witness names", last_steps[name], witness["row"])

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

for i, (ours, theirs) in enumerate(answered):
    file, document = others[i // 2]
    start, observer = json.loads(document), ("ordinary", "linked-exact")[i % 2]
    name = f"{file}: {start['start']}, {observer}"
    expect(name, "both evaluators agree on a start kept elsewhere", ours, theirs)
    if file == "Lean checks":
        good = recorded(ours, records[i // 2][observer], start["grant"])
        expect(name, "the answer that the Lean checks record", good, True)
pool.close()

sizes = [len(checks["examples"]), len(checks["derived_predictions"])]
sizes += [len(checks["witnesses"]), len(cases["reports"]), len(cases["interruptions"])]
print("examples, derived predictions, witnesses, reports, interruptions:", *sizes)
sizes += [len(records) == kept["Lean checks"], kept["a3b-program-starts.json"], kept["EDITION.md"]]
print("starts kept elsewhere:", len(others), dict(kept))
for (what, passed), count in sorted(tally.items()):
    print(f"{count:5} {'pass' if passed else 'FAIL'}  {what}")
print("\n".join(faults))
sys.exit(1 if faults or 0 in sizes else 0)

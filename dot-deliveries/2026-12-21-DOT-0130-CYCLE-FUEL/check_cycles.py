"""Finite, standalone desk check for two admitted unary call-cycle shapes.

No Loom/compiler execution. The formula uses a hand-bound table. The iterative
model independently binds the two synthetic ASCII byte strings to little frames
and runs them one event at a time. It is not a general reader or interpreter.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re
import resource


HERE = Path(__file__).resolve().parent
STARTS = (
    ("self-f", "self.loom", "f"),
    ("mutual-f", "mutual.loom", "f"),
    ("mutual-g", "mutual.loom", "g"),
)
MUTANTS = (
    "charge_entry_again",
    "switch_definition_before_payment",
    "skip_repeated_written_read",
    "suppress_self_call_charge",
)
MAX_BUDGET = 64
ATTEMPT_CAP = 132
STEP_CAP = 400
MEMORY_CEILING = 1 << 30


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def formula(case, b):
    # Hand-bound by counting ASCII bytes, including LF. Independent of the
    # scoped fixture reader and of all transition, debt, and location helpers.
    entry_index, mutual = {
        "self-f": (0, False),
        "mutual-f": (0, True),
        "mutual-g": (1, True),
    }[case]
    if b == 0:
        q = r = 0
        definition = entry_index
        event, path, offset = "Entry", None, None
    else:
        q, r = divmod(b - 1, 2)
        definition = (entry_index ^ (q % 2)) if mutual else 0
        if r == 0:
            event, path, offset = "Variable", [0], (11, 25)[definition]
        else:
            event, path, offset = "Call", [], (9, 23)[definition]
    return {
        "status": "STOPPED",
        "code": "fuel.insufficient",
        "first_unpaid": {
            "event": event, "definition_index": definition,
            "expression_path": path, "source_offset": offset,
            "invoice": {"A": 0, "R": 0, "T": 0, "W": 1, "total": 1},
        },
        "attempts": b + 1,
        "used": b,
        "remaining": 0,
        "failed_operation_debit": 0,
        "entry_attempts": 1,
        "paid_entries": int(b > 0),
        "paid_reads": q + r,
        "paid_calls": q,
        "successful_calls": q,
        "return_events": 0,
    }


@dataclass(frozen=True)
class Site:
    owner: int
    path: tuple | None
    offset: int | None


@dataclass(frozen=True)
class Def:
    name: str
    target: int
    read: Site
    call: Site


@dataclass(frozen=True)
class ReturnBody:
    site: Site


@dataclass(frozen=True)
class CallArgument:
    site: Site
    target: int


class FuelStop(Exception):
    pass


class Cap(Exception):
    pass


class InvalidFixture(Exception):
    pass


# This recognises exactly the shape needed for the model, not Loom syntax in
# general. ByteMatch.start() binds the modeled checked expression starts.
LINE = re.compile(rb"def (?P<name>[a-z])\[(?P<formal>[a-z])\]="
                  rb"(?P<target>[a-z])\[(?P<actual>[a-z])\]\n")


def read_fixture(raw):
    matches, cursor = [], 0
    while cursor < len(raw):
        match = LINE.match(raw, cursor)
        if match is None:
            raise InvalidFixture("expected fixed ASCII unary call shape with final LF")
        if match["formal"] != match["actual"]:
            raise InvalidFixture("argument is not the current unary local slot")
        matches.append(match)
        cursor = match.end()
        if len(matches) > 2:
            raise InvalidFixture("fixture exceeds two definitions")
    if not matches:
        raise InvalidFixture("empty fixture")
    names = {m["name"]: index for index, m in enumerate(matches)}
    if len(names) != len(matches):
        raise InvalidFixture("definition names are not unique")
    definitions = []
    for index, m in enumerate(matches):
        if m["target"] not in names:
            raise InvalidFixture("call has no index")
        definitions.append(Def(
            name=m["name"].decode("ascii"), target=names[m["target"]],
            read=Site(index, (0,), m.start("actual")),
            call=Site(index, (), m.start("target")),
        ))
    return definitions


def simulate(definitions, selected, b, mutation=None):
    # Explicitly represent where a delivered value goes. No division/parity,
    # handwritten location table, or closed-form accounting enters this code.
    remaining, used, attempts = b, 0, 0
    paid = Counter()
    entry_attempts, successful_calls = 0, 0
    seen_reads = set()
    frames = []
    active, argument, obtained = None, None, None
    entry_target, entry_input = selected, 7
    phase = "ENTRY"

    def charge(event, site):
        nonlocal attempts, remaining, used
        if attempts >= ATTEMPT_CAP:
            raise Cap("event attempts")
        attempts += 1
        work = {"Entry": 1, "Variable": 1, "Call": 1, "Return": 0}[event]
        invoice = {"A": 0, "R": 0, "T": 0, "W": work, "total": work}
        prior_used, prior_remaining = used, remaining
        require(used + remaining == b and remaining >= 0, "pre-payment accounting")
        if remaining < invoice["total"]:
            require((used, remaining) == (prior_used, prior_remaining), "failed payment changed balance")
            raise FuelStop({
                "event": event, "definition_index": site.owner,
                "expression_path": None if site.path is None else list(site.path),
                "source_offset": site.offset, "invoice": invoice,
            }, used - prior_used)
        remaining -= invoice["total"]
        used += invoice["total"]
        paid[event] += 1
        require(used + remaining == b and remaining >= 0, "post-payment accounting")

    try:
        for _ in range(STEP_CAP):
            if phase == "ENTRY":
                entry_attempts += 1
                charge("Entry", Site(entry_target, None, None))
                active, argument = entry_target, entry_input
                phase = "BODY"
            elif phase == "BODY":
                body = definitions[active]
                frames.append(ReturnBody(body.call))
                frames.append(CallArgument(body.call, body.target))
                phase = "READ"
            elif phase == "READ":
                site = definitions[active].read
                repeated = site in seen_reads
                if not (mutation == "skip_repeated_written_read" and repeated):
                    charge("Variable", site)
                seen_reads.add(site)
                obtained = argument
                phase = "DELIVER"
            elif phase == "DELIVER":
                if not frames:
                    return {"status": "RETURNED", "value": obtained, "attempts": attempts}
                frame = frames[-1]
                if isinstance(frame, ReturnBody):
                    charge("Return", frame.site)
                    frames.pop()
                    continue
                caller, target = frame.site.owner, frame.target
                site = frame.site
                if mutation == "switch_definition_before_payment":
                    active = target
                    site = Site(active, frame.site.path, frame.site.offset)
                if not (mutation == "suppress_self_call_charge" and caller == target):
                    charge("Call", site)
                frames.pop()
                successful_calls += 1
                if mutation == "charge_entry_again":
                    entry_target, entry_input = target, obtained
                    phase = "ENTRY"
                else:
                    active, argument = target, obtained
                    phase = "BODY"
            else:
                raise AssertionError(phase)
        raise Cap("transition steps")
    except FuelStop as stop:
        where, failed_debit = stop.args
        require(attempts == sum(paid.values()) + 1, "attempt count on stop")
        require(used == paid["Entry"] + paid["Variable"] + paid["Call"], "sum of paid invoices")
        require(used + remaining == b, "conservation on stop")
        require(failed_debit == 0, "failed debit on stop")
        return {
            "status": "STOPPED", "code": "fuel.insufficient", "first_unpaid": where,
            "attempts": attempts, "used": used, "remaining": remaining,
            "failed_operation_debit": failed_debit, "entry_attempts": entry_attempts,
            "paid_entries": paid["Entry"], "paid_reads": paid["Variable"],
            "paid_calls": paid["Call"], "successful_calls": successful_calls,
            "return_events": paid["Return"],
        }
    except Cap as cap:
        return {"status": "CAPPED", "limit": cap.args[0], "attempts": attempts}


def campaign():
    data = {
        "schema": "loom-cycle-fuel-desk-v1",
        "scope": "conditional on checked fixture shapes and provisional structural meter",
        "bounds": {"budget_min": 0, "budget_max_inclusive": MAX_BUDGET,
                   "attempts_per_run_max": ATTEMPT_CAP, "steps_per_run_max": STEP_CAP,
                   "memory_bytes_max": MEMORY_CEILING},
        "natural_input": 7, "fixtures": {}, "starts": [],
        "comparisons": [], "controls": {},
    }
    fixtures = {}
    for filename in ("self.loom", "mutual.loom"):
        try:
            raw = (HERE / "fixtures" / filename).read_bytes()
            if len(raw) > 28:
                raise InvalidFixture("fixture exceeds 28 bytes")
            defs = read_fixture(raw)
            fixtures[filename] = defs
            data["fixtures"][filename] = {
                "bytes": len(raw),
                "definitions": [
                    {"index": d.call.owner, "name": d.name, "target_index": d.target,
                     "call_path": list(d.call.path), "call_offset": d.call.offset,
                     "read_path": list(d.read.path), "read_offset": d.read.offset}
                    for d in defs
                ],
            }
        except (OSError, InvalidFixture) as error:
            data["fixtures"][filename] = {"status": "NOT RUN", "reason": str(error)}

    counts = Counter()
    events = Counter()
    mutation_statuses = Counter()
    known_first = {
        "charge_entry_again": (3, 3, 3),
        "switch_definition_before_payment": (None, 2, 2),
        "skip_repeated_written_read": (3, 5, 5),
        "suppress_self_call_charge": (2, None, None),
    }
    for mutation in MUTANTS:
        data["controls"][mutation] = {}

    for index_in_schedule, (case, filename, name) in enumerate(STARTS):
        defs = fixtures.get(filename, [])
        selected = next((i for i, d in enumerate(defs) if d.name == name), None)
        data["starts"].append({"id": case, "fixture": filename, "entry": name,
                               "entry_index": selected})
        if selected is None:
            counts["NOT RUN"] += MAX_BUDGET + 1
            for control in data["controls"].values():
                control[case] = {"status": "NOT RUN", "reason": "selection unavailable"}
                mutation_statuses["NOT RUN"] += MAX_BUDGET + 1
            continue

        observed = {}
        for b in range(MAX_BUDGET + 1):
            expected = formula(case, b)
            actual = simulate(defs, selected, b)
            match = expected == actual
            observed[b] = actual
            data["comparisons"].append({"start": case, "budget": b, "match": match,
                                        "formula": expected, "model": actual})
            counts["comparisons"] += 1
            counts["matches" if match else "mismatches"] += 1
            counts[actual["status"]] += 1
            if actual["status"] == "STOPPED":
                counts["total_attempts"] += actual["attempts"]
                counts["max_attempts"] = max(counts["max_attempts"], actual["attempts"])
                counts["successful_calls"] += actual["successful_calls"]
                counts["paid_attempts"] += actual["attempts"] - 1
                counts["total_used"] += actual["used"]
                counts["total_failed_operation_debit"] += actual["failed_operation_debit"]
                counts["return_events"] += actual["return_events"]
                events[actual["first_unpaid"]["event"]] += 1

        for mutation in MUTANTS:
            detail = {"compared": 0, "equal": 0, "different": 0, "first_difference": None}
            status = Counter()
            for b in range(MAX_BUDGET + 1):
                actual = simulate(defs, selected, b, mutation)
                status[actual["status"]] += 1
                mutation_statuses[actual["status"]] += 1
                mutation_statuses["max_attempts"] = max(
                    mutation_statuses["max_attempts"], actual["attempts"])
                before = observed[b]
                if actual["status"] != "STOPPED" or before["status"] != "STOPPED":
                    continue
                detail["compared"] += 1
                if before == actual:
                    detail["equal"] += 1
                else:
                    detail["different"] += 1
                    if detail["first_difference"] is None:
                        detail["first_difference"] = {"budget": b, "baseline": before, "variant": actual}
            detail["status_counts"] = dict(status)
            first = detail["first_difference"]
            detail["earliest_budget_match"] = (
                detail["compared"] == MAX_BUDGET + 1
                and (None if first is None else first["budget"]) == known_first[mutation][index_in_schedule]
            )
            data["controls"][mutation][case] = detail

    data["counts"] = {
        **{k: counts[k] for k in (
            "comparisons", "matches", "mismatches", "STOPPED", "RETURNED", "CAPPED",
            "NOT RUN", "max_attempts", "total_attempts", "successful_calls", "paid_attempts",
            "total_used", "total_failed_operation_debit", "return_events")},
        "failed_event_counts": dict(events),
        "mutation_runs": mutation_statuses["STOPPED"] + mutation_statuses["RETURNED"]
                         + mutation_statuses["CAPPED"],
        "mutation_STOPPED": mutation_statuses["STOPPED"],
        "mutation_RETURNED": mutation_statuses["RETURNED"],
        "mutation_CAPPED": mutation_statuses["CAPPED"],
        "mutation_NOT_RUN": mutation_statuses["NOT RUN"],
        "mutation_max_attempts": mutation_statuses["max_attempts"],
    }
    return data


def serialize(result):
    # One complete comparison per physical line, separate from the relatively
    # small control/metadata block. Use the same spelling in check-only mode.
    envelope = dict(result)
    rows = envelope.pop("comparisons")
    body = json.dumps(envelope, indent=2, ensure_ascii=True)
    lines = [json.dumps(row, ensure_ascii=True, separators=(",", ":")) for row in rows]
    return (body[:-2] + ',\n  "comparisons": [\n    '
            + ',\n    '.join(lines) + '\n  ]\n}\n').encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write-new", action="store_true", help="create CYCLES.json exclusively")
    mode.add_argument("--verify-existing", action="store_true", help="recompute and compare bytes")
    args = parser.parse_args()
    previous, hard = resource.getrlimit(resource.RLIMIT_AS)
    ceiling = min(x for x in (MEMORY_CEILING, previous, hard) if x != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS, (ceiling, hard))
    result = campaign()
    raw = serialize(result)
    path = HERE / "CYCLES.json"
    if args.write_new:
        with path.open("xb") as handle:
            handle.write(raw)
    if args.verify_existing:
        require(raw == path.read_bytes(), "retained bytes did not reproduce")
    print(f"RLIMIT_AS_soft_bytes={ceiling}; event_attempt_cap={ATTEMPT_CAP}; transition_cap={STEP_CAP}")
    print(json.dumps(result["counts"], sort_keys=True))
    for control, groups in result["controls"].items():
        compact = {}
        for case, row in groups.items():
            first = row.get("first_difference")
            compact[case] = {"earliest_budget": first and first["budget"],
                             "different": row.get("different"), "status": row.get("status_counts")}
        print(control, json.dumps(compact, sort_keys=True))
    count = result["counts"]
    require(count["comparisons"] == count["matches"] == count["STOPPED"] == 195, "baseline count")
    require(count["mismatches"] == count["CAPPED"] == count["RETURNED"] == count["NOT RUN"] == 0,
            "baseline completeness")
    require(count["total_attempts"] == 6435 and count["max_attempts"] == 65, "attempt totals")
    require(count["successful_calls"] == 2976 and count["paid_attempts"] == count["total_used"] == 6240,
            "aggregate successful counts")
    require(count["failed_event_counts"] == {"Entry": 3, "Variable": 96, "Call": 96},
            "failure counts")
    require(count["total_failed_operation_debit"] == count["return_events"] == 0, "terminal invariants")
    require(count["mutation_runs"] == count["mutation_STOPPED"] == 780, "control count")
    require(count["mutation_RETURNED"] == count["mutation_CAPPED"] == count["mutation_NOT_RUN"] == 0,
            "control completeness")
    require(all(row.get("earliest_budget_match", False)
                for group in result["controls"].values() for row in group.values()), "mutation onset")
    print("PASS: exact equality, conservation, failed debit, and all predicted mutation boundaries")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Finite desk model of the pinned A1 tree route. Does not import or run Loom code."""

import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import re
import resource
import sys


HOME = Path(__file__).resolve().parent
MEMORY = 1024**3
FIXTURE_LIMIT = 32
SITES_LIMIT = 7
PERM_LIMIT = 120
JSON_BYTES_LIMIT = 1024 * 1024
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
INPUTS = {
    "compiler/m2/OPEN-ITEM.md": (21694, "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a"),
    "compiler/m2/machine/a1_emit.py": (23493, "1ccec24e65d4abb0526a8de397d1f929039580eca2f97acc455660460418b4c1"),
    "compiler/m2/frozen/A1/batch-A/starts/AG01.json": (688, "8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393"),
}
PROFILES_WITH_LEAVES = {"b2-pair", "b3-pair", "b4-pair", "b8-pair", "b13-pair", "a1-add-pair"}
PRIMITIVES = {"add", "sub"}
OPERATIONS = PRIMITIVES | {"local", "literal"}


class Refusal(Exception):
    def __init__(self, stage, label, location, line, action=None):
        super().__init__(stage, label, location, line)
        self.fields = [stage, label, location, line]
        self.action = action


def checked(condition, stage, label, location, line, action=None):
    if not condition:
        raise Refusal(stage, label, location, line, action)


def ensure(condition, context):
    if not condition:
        raise AssertionError(context)


def same(actual, expected, context):
    if actual != expected:
        raise AssertionError(f"{context}: got {actual!r}; wanted {expected!r}")


def finite(condition, detail):
    if not condition:
        raise RuntimeError("CAPPED " + detail)


def bound_memory():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    level = min(x for x in (MEMORY, soft, hard) if x >= 0)
    resource.setrlimit(resource.RLIMIT_AS, (level, hard))
    return level


def bounded_read(path, ceiling):
    with path.open("rb") as src:
        data = src.read(ceiling + 1)
    finite(len(data) <= ceiling, "file bytes: " + path.name)
    return data


def decode_bytes(data):
    def unique(pairs):
        answer = dict(pairs)
        ensure(len(pairs) == len(answer), "duplicate evidence object member")
        return answer
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def packet_file(name):
    return decode_bytes(bounded_read(HOME / name, JSON_BYTES_LIMIT))


def rebind_public(input_dir, base):
    for name, (size, expected) in INPUTS.items():
        try:
            raw = bounded_read(input_dir / name, JSON_BYTES_LIMIT)
        except FileNotFoundError:
            raise RuntimeError("NOT RUN public bytes unavailable: " + name) from None
        same(len(raw), size, name + " bytes")
        same(sha256(raw).hexdigest(), expected, name + " digest")
        if name.endswith("/AG01.json"):
            document = decode_bytes(raw)
            same(document["start"], "AG01", "anchor label")
            same(document["program"], base["program"], "anchor program relative to bound bytes")
            fn = document["program"]["definitions"][document["program"]["entry"]]
            bfn = base["program"]["definitions"][base["program"]["entry"]]
            same(list(fn["sites"]), list(bfn["sites"]), "anchor declaration order")
            same(document["context"]["descriptors"]["profile"], base["profile"], "anchor profile")
            same(document["pool"], base["pool"], "anchor literal illustration")
            h, = document["offered"]
            same(document["pool"][document["admissions"][h]], base["input_natural"], "anchor input illustration")


@dataclass(frozen=True)
class Row:
    site: str
    operation: str
    literal: str | None
    operands: tuple

    def as_json(self):
        return {"site": self.site, "operation": self.operation,
                "literal": self.literal, "operands": list(self.operands)}


def identifier(value, stage, at):
    valid = isinstance(value, str) and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9-]*", value) is not None
    checked(valid, stage, "Read identifier", at, 100)


def known_primitive(item):
    return (len(item) == 3 and item[1] in ("add", "sub") and isinstance(item[2], list)
            and len(item[2]) == 2)


def read_model(program, trace, left_first=False):
    """Bounded typed fragment only, with an optional analysis-only order reversal."""
    entry = program["entry"]
    identifier(entry, "Read", entry)
    checked(list(program["definitions"]) == [entry], "Read", "Read definition", entry, 112)
    definition = program["definitions"][entry]
    formals, sites, root = (definition[key] for key in ("parameters", "sites", "root"))
    checked(len(formals) == 1, "Read", "Read parameter", entry, 114)
    checked("entry" not in sites, "Read", "Read reserved site", "entry", 104)
    for name in formals:
        checked(name != "entry", "Read", "Read reserved formal", name, 106)
        checked(name not in sites, "Read", "Read formal equals site", name, 107)
    checked(0 < len(sites) <= 8000000, "Read", "CAPPED site count", root, 117)
    for site, item in sites.items():
        trace["read_catalogue"].append(site)
        identifier(site, "Read", site)
        shaped = isinstance(item, list) and len(item) >= 2 and item[0] in ("local", "literal", "prim")
        checked(shaped, "Read", "Read form", site, 120)
    read_stack = [root]
    seen = set()
    while read_stack:
        finite(len(trace["read_stack"]) < 2 * SITES_LIMIT + 1, "read transitions")
        before = read_stack[:]
        site = read_stack.pop()
        step = {"before": before, "popped": site, "pushed": [], "after": read_stack[:]}
        trace["read_stack"].append(step)
        checked(isinstance(site, str) and site in sites and site not in seen,
                "Read", "Read child", site, 126)
        seen.add(site)
        tag, word, *other = sites[site]
        if tag == "prim":
            checked(known_primitive(sites[site]), "Read", "Read arity", site, 130)
            ordered = other[0]
            push = list(reversed(ordered)) if left_first else ordered[:]
            read_stack += push
            step.update(pushed=push, after=read_stack[:])
        else:
            checked(not other and isinstance(word, str), "Read", "Read leaf", site, 134)
    checked(len(seen) == len(sites), "Read", "Read disconnected", root, 135)
    formal, = formals
    identifier(formal, "Read", formal)
    return entry, entry + "." + formal, root, sites


def name_model(parsed, trace, right_first=False):
    entry, binder, root, sites = parsed
    queued = [[root, "enter"]]
    visited, numbers, rows = set(), {}, []
    while queued:
        finite(len(trace["name_stack"]) < 2 * SITES_LIMIT, "name transitions")
        before = queued[:]
        site, visit_kind = queued.pop()
        step = {"before": before, "popped": [site, visit_kind], "pushed": [], "after": queued[:]}
        trace["name_stack"].append(step)
        checked(site in sites, "Name", "Name child", site, 144)
        item = sites[site]
        tag, word, *_ = item
        if visit_kind == "enter":
            checked(site not in visited, "Name", "Name repeated or cyclic occurrence", site, 147)
            visited.add(site)
            pushed = [[site, "return"]]
            queued.extend(pushed)
            step.update(pushed=pushed[:], after=queued[:])
            if tag == "prim":
                checked(known_primitive(item), "Name", "Name arity", site, 151)
                reverse_push = item[2] if right_first else item[2][::-1]
                child_frames = [[child, "enter"] for child in reverse_push]
                queued.extend(child_frames)
                step.update(pushed=pushed + child_frames, after=queued[:])
            else:
                checked(len(item) == 2, "Name", "Name leaf", site, 154)
                if tag == "local":
                    checked(word == binder, "Name", "Name leaf", site, 154)
                else:
                    identifier(word, "Name", site)
            continue
        number = 1 + len(rows)
        numbers[site] = number
        if tag == "prim":
            row = Row(site, word, None, tuple(numbers[child] for child in item[2]))
        else:
            row = Row(site, tag, word if tag == "literal" else None, ())
        rows.append(row)
        step.update(assigned=number, operands=list(row.operands))
    checked(len(rows) == len(sites), "Name", "Name disconnected", root, 159)
    return entry, binder, rows


def supplied_rows(profile):
    if profile not in PROFILES_WITH_LEAVES:
        return set()
    available = {"local", "literal"}
    if profile in {"b13-pair", "a1-add-pair"}:
        available.add("sub")
    if profile == "a1-add-pair":
        available.add("add")
    return available


def required_operands(op):
    return 2 if op in PRIMITIVES else 0


def price_model(rows, available, trace):
    previously_consumed = set()
    gap = []
    for number, row in enumerate(rows, 1):
        checked(len(row.operands) == required_operands(row.operation), "Price", "Price arity", row.site, 167)
        for child in row.operands:
            checked(child in range(1, number) and child not in previously_consumed,
                    "Price", "Price child", row.site, 169)
            previously_consumed.add(child)
        present = row.operation in available
        if not present:
            gap.append(number)
        trace.append({"row": number, "operands": list(row.operands), "row_present": present,
                      "consumed_so_far": sorted(previously_consumed)})
    checked(len(previously_consumed) == len(rows) - 1, "Price", "Price tree", None, 173)
    return gap


def canonical_code(rows):
    plan = []
    for number, row in enumerate(rows, 1):
        plan += [("acquire", number)]
        plan += [("release", child) for child in row.operands[::-1]]
    return plan


def verify_model(rows, plan, trace):
    for number, row in enumerate(rows, 1):
        roles_ok = (len(row.operands) == required_operands(row.operation)
                    and len(set(row.operands)) == len(row.operands)
                    and all(0 < child < number for child in row.operands))
        checked(roles_ok, "Lower", "Lower roles", row.site, 186)
    live = set()
    for step, (op, number) in enumerate(plan, 1):
        snapshot = {"step": step, "action": [op, number], "live_before": sorted(live), "live_after": None}
        trace.append(snapshot)
        if op == "release":
            checked(number in live, "Lower", "Lower misplaced release", rows[number - 1].site, 190, step)
            live.remove(number)
        else:
            needing = set(rows[number - 1].operands)
            snapshot["missing_operands"] = sorted(needing - live)
            checked(op == "acquire" and needing <= live, "Lower", "Lower last use", rows[number - 1].site, 193, step)
            live.add(number)
        snapshot["live_after"] = sorted(live)
    checked(live == {len(rows)}, "Lower", "Lower result", rows[-1].site, 195)
    return sorted(live)


def form_model(rows, plan, count, trace):
    checked(count == 1 + len(rows) and 0 < count < (1 << 63) // 64,
            "Form", "Form cells", None, 198)
    checked(plan == canonical_code(rows), "Form", "Form instructions", None, 199)
    positions = []
    for number, row in enumerate(rows, 1):
        step = {"before": positions[:], "site": row.site, "row": number,
                "operands": list(row.operands), "after": None}
        trace.append(step)
        if row.operation in PRIMITIVES:
            checked(len(positions) >= 2 and tuple(positions[-2:]) == row.operands,
                    "Form", "Form operands", row.site, 203)
            positions = positions[:-2]
        else:
            ok = not row.operands and row.operation in OPERATIONS and bool(row.literal) == (row.operation == "literal")
            checked(ok, "Form", "Form leaf", row.site, 206)
        positions.append(number)
        step["after"] = positions[:]
    checked(positions == [len(rows)], "Form", "Form stack", rows[-1].site, 208)
    return positions


def build_fixture(doc, case):
    value = deepcopy(doc["bases"][case["base"]])
    graph = value["program"]
    for part in case["edit"]:
        name = graph["entry"]
        body = graph["definitions"][name]
        sites = body["sites"]
        edit = part["action"]
        if edit == "reorder-sites":
            same(set(part["names"]), set(sites), "declaration reorder preserves domain")
            body["sites"] = {key: sites[key] for key in part["names"]}
        elif edit == "rename-site":
            src, dst = part["old"], part["new"]
            ensure(src in sites and dst not in sites, "rename must be bijective")
            for item in sites.values():
                if item[0] == "prim":
                    item[2] = [dst if child == src else child for child in item[2]]
            body["sites"] = {dst if key == src else key: item for key, item in sites.items()}
            if body["root"] == src:
                body["root"] = dst
        elif edit in {"rename-formal", "rename-definition"}:
            old_formal, = body["parameters"]
            new_name = part["new"] if edit == "rename-definition" else name
            new_formal = part["new"] if edit == "rename-formal" else old_formal
            for item in sites.values():
                if item == ["local", name + "." + old_formal]:
                    item[1] = new_name + "." + new_formal
            body["parameters"] = [new_formal]
            graph.update(entry=new_name, definitions={new_name: body})
        elif edit == "edge-vector":
            sites[part["site"]][2] = deepcopy(part["value"])
        elif edit == "site-item":
            sites[part["site"]] = deepcopy(part["value"])
        elif edit == "parameters":
            body["parameters"] = deepcopy(part["value"])
        else:
            raise AssertionError("unknown fixture edit: " + edit)
    definition_sites = graph_size(value)
    finite(definition_sites <= SITES_LIMIT, "fixture sites")
    return value


def graph_size(fixture):
    return sum(len(body["sites"]) for body in fixture["program"]["definitions"].values())


def new_trace():
    return {"read_catalogue": [], "read_stack": [], "name_stack": []}


def plain(row_trace, field):
    return [step[field] for step in row_trace]


def ordered_tree_oracle(fixture):
    """Second positive model: expand ordered tree recursively from explicit edge positions."""
    graph = fixture["program"]
    entry = graph["entry"]
    definition = graph["definitions"][entry]
    sites = definition["sites"]
    post = []
    carrier_rows = []
    name_visits = []
    read_visits = []

    def visit_right(site):
        read_visits.append(site)
        tag = sites[site][0]
        if tag == "prim":
            left, right = sites[site][2]
            visit_right(right)
            visit_right(left)

    def ordered(site):
        name_visits.append(site)
        item = sites[site]
        if item[0] == "prim":
            left, right = item[2]
            left_id, left_value = ordered(left)
            right_id, right_value = ordered(right)
            value = left_value + right_value if item[1] == "add" else max(0, left_value - right_value)
            row = Row(site, item[1], None, (left_id, right_id))
        elif item[0] == "local":
            value = fixture["input_natural"]
            row = Row(site, "local", None, ())
        else:
            value = fixture["pool"][item[1]]
            row = Row(site, "literal", item[1], ())
        post.append(row)
        carrier_rows.append({"number": len(post), "site": site, "natural": value})
        return len(post), value

    visit_right(definition["root"])
    _, result = ordered(definition["root"])
    return read_visits, name_visits, post, carrier_rows, result


def route_case(case, fixture, flipped=None):
    trace = new_trace()
    result = {"id": case["id"], "label": case["label"], "site_count": graph_size(fixture),
              "trace": trace, "first_refusal": None}
    try:
        parsed = read_model(fixture["program"], trace, left_first=flipped == "Read")
        entry, binder, rows = name_model(parsed, trace, right_first=flipped == "Name")
        profile = fixture["profile"]
        trace["price"] = []
        missing = price_model(rows, supplied_rows(profile), trace["price"])
        plan = canonical_code(rows)
        trace["verify_order"] = []
        live = verify_model(rows, plan, trace["verify_order"])
        trace["form_stack"] = []
        count = len(rows) + 1
        form_stack = form_model(rows, plan, count, trace["form_stack"])
        result.update(entry=entry, binder=binder, profile=profile,
                      rows=[row.as_json() for row in rows], site_to_number={r.site: i for i, r in enumerate(rows, 1)},
                      absent_rows=missing, code=[list(pair) for pair in plan], count=count,
                      final_liveness=live, final_form_stack=form_stack)
    except Refusal as exc:
        result["first_refusal"] = exc.fields
    return result


def direct_case(case, doc, anchor, source_cases):
    result = {"id": case["id"], "label": case["label"], "direct_helper": case["helper"],
              "earlier_read_used": False, "site_count": len(anchor), "first_refusal": None}
    v = case["variant"]
    try:
        if v in {"bypass-R04", "bypass-R05"}:
            rid = v.removeprefix("bypass-")
            altered = build_fixture(doc, source_cases[rid])
            sites = altered["program"]["definitions"]["d0"]["sites"]
            result["site_count"] = len(sites)
            result["trace"] = new_trace()
            name_model(("d0", "d0.p0", "n0", sites), result["trace"])
        elif v == "absent-row":
            result["price_steps"] = []
            result["returned_absent_rows"] = price_model(anchor, {"local", "literal"}, result["price_steps"])
        elif v in {"repeated-number", "swapped-numbered-operands", "wrong-count"}:
            replace = {"repeated-number": (1, 1), "swapped-numbered-operands": (2, 1)}
            row = anchor[-1]
            grams = anchor[:-1] + [Row(row.site, row.operation, row.literal, replace.get(v, row.operands))]
            result["numbered_rows"] = [r.as_json() for r in grams]
            result["price_steps"] = []
            result["returned_absent_rows"] = price_model(grams, OPERATIONS, result["price_steps"])
            plan = canonical_code(grams)
            result["verify_order"] = []
            result["verify_final_liveness"] = verify_model(grams, plan, result["verify_order"])
            result["form_stack"] = []
            result["count"] = 3 if v == "wrong-count" else 4
            form_model(grams, plan, result["count"], result["form_stack"])
        else:
            raise AssertionError("unknown helper input")
    except Refusal as exc:
        result["first_refusal"] = exc.fields
    return result


TOKENS = ("A1", "A2", "A3", "R1", "R2")
EXACT = ("A1", "A2", "A3", "R2", "R1")


def token_actions(words):
    return [("acquire" if token[0] == "A" else "release", int(token[1])) for token in words]


def position_oracle(words):
    """No simulation: find each failing inequality by its event position."""
    at = {token: i for i, token in enumerate(words, 1)}
    parent = at["A3"]
    missing = [j for j in (1, 2)
               if at[f"A{j}"] > parent or at[f"A{j}"] < at[f"R{j}"] < parent]
    failures = [(at[f"R{j}"], "Lower misplaced release") for j in (1, 2) if at[f"R{j}"] < at[f"A{j}"]]
    if missing:
        failures.append((parent, "Lower last use"))
    first = list(min(failures)) if failures else None
    live_by_step = []
    for i in range(1, 6):
        live_by_step.append([
            j for j in (1, 2, 3) if at[f"A{j}"] <= i and not at[f"A{j}"] < at.get(f"R{j}", 6) <= i
        ])
    exact_diff = next((i for i, (actual, expected) in enumerate(zip(words, EXACT), 1) if actual != expected), None)
    return missing, first, live_by_step, exact_diff


def weak_trace(plan):
    live = set()
    rows = []
    operand_check = None
    for step, (action, i) in enumerate(plan, 1):
        before = sorted(live)
        status = None
        if action == "acquire":
            if i == 3:
                status = {1, 2} <= live
                operand_check = status
            live.add(i)
        else:
            live.discard(i)
        rows.append({"step": step, "live_before": before, "live_after": sorted(live), "operand_check": status})
    return operand_check, rows


def order_census(anchor, expected):
    totals = Counter(permutations=0, operand_only_live=0, full_lifetime=0, verify_order=0,
                     form_instructions=0, full_form=0)
    verify_outcomes, form_outcomes, missing_parent = Counter(), Counter(), Counter()
    stratified = {str(i): Counter(permutations=0, operand_only_live=0, verify_order=0,
                                 first_A3_last_use=0, first_R1_misplaced=0, first_R2_misplaced=0)
                  for i in range(1, 6)}
    schedules, by_tokens = [], {}
    same(token_actions(EXACT), canonical_code(anchor), "independent expected lower order")
    for words in permutations(TOKENS):
        finite(len(schedules) < PERM_LIMIT, "permutation limit")
        plan = token_actions(words)
        missing, first, expected_live, exact_diff = position_oracle(words)
        weak, trace_weak = weak_trace(plan)
        same(weak, not missing, ("weak predicate versus positions", words))
        same(plain(trace_weak, "live_after"), expected_live, ("weak prefix trace versus positions", words))
        lifetime_ok = first is None  # Strict release feasibility and final root on these fixed tokens.
        strict_steps, form_steps = [], []
        strict_first = form_refusal = None
        try:
            verify_model(anchor, plan, strict_steps)
        except Refusal as exc:
            strict_first = [exc.action, exc.fields[1]]
        try:
            form_model(anchor, plan, 4, form_steps)
        except Refusal as exc:
            form_refusal = exc.fields
        same(strict_first, first, ("strict predicate versus positions", words))
        same(plain(strict_steps, "live_before"), ([[]] + expected_live)[:len(strict_steps)],
             ("verify visited prefix versus positions", words))
        strict_success_steps = strict_steps if strict_first is None else strict_steps[:-1]
        same(plain(strict_success_steps, "live_after"), expected_live[:len(strict_success_steps)],
             ("verify accepted prefix versus positions", words))
        if exact_diff is None:
            same(form_refusal, None, "Form canonical verdict")
            same(plain(form_steps, "after"), [[1], [1, 2], [3]], "Form canonical operand stack")
        else:
            same(form_refusal, ["Form", "Form instructions", None, 199], ("Form noncanonical verdict", words))
            same(form_steps, [], ("Form refuses before stack", words))
        totals.update(permutations=1, operand_only_live=int(weak), full_lifetime=int(lifetime_ok),
                      verify_order=int(strict_first is None), form_instructions=int(exact_diff is None),
                      full_form=int(form_refusal is None))
        verify_outcomes["PASS" if strict_first is None else strict_first[1]] += 1
        form_outcomes["PASS" if form_refusal is None else form_refusal[1]] += 1
        sub = stratified[str(words.index("A3") + 1)]
        sub.update(permutations=1, operand_only_live=int(weak), verify_order=int(strict_first is None))
        if strict_first:
            first_event = words[strict_first[0] - 1]
            sub["first_A3_last_use" if first_event == "A3" else f"first_{first_event}_misplaced"] += 1
            if first_event == "A3":
                missing_parent[",".join(str(j) for j in missing)] += 1
        divergence = None if exact_diff is None else {
            "step": exact_diff, "expected": EXACT[exact_diff - 1], "actual": words[exact_diff - 1]
        }
        record = {"event_tokens": list(words), "operand_only_live": weak, "full_lifetime": lifetime_ok,
                  "verify_first": strict_first, "instruction_first": divergence, "form_first": form_refusal,
                  "expected_position_live_after_each": expected_live, "expected_missing_at_A3": missing,
                  "expected_verify_first": first, "weak_trace": trace_weak, "verify_trace": strict_steps,
                  "form_stack_trace": form_steps}
        schedules.append(record)
        by_tokens[words] = record
    same(len(by_tokens), PERM_LIMIT, "120 unique schedules")
    same(dict(totals), expected["permutation_totals"], "pre-run census")
    same(dict(verify_outcomes), expected["verify_first_outcomes"], "pre-run verify outcomes")
    same(dict(form_outcomes), expected["form_first_outcomes"], "pre-run Form outcomes")
    witnesses = {}
    for name, want in expected["witnesses"].items():
        row = by_tokens[tuple(want["event_tokens"])]
        for field in ("verify_first", "operand_only_live"):
            same(row[field], want[field], f"witness {name} {field}")
        step = row["instruction_first"]["step"] if row["instruction_first"] else None
        same(step, want["instruction_first_step"], f"witness {name} exact first difference")
        witnesses[name] = row
    return {"tokens": list(TOKENS), "ordinary_count": 4, "canonical": list(EXACT), "counts": dict(totals),
            "verify_first_outcomes": dict(verify_outcomes), "form_first_outcomes": dict(form_outcomes),
            "by_A3_position": {pos: dict(row) for pos, row in stratified.items()},
            "first_A3_failure_missing_operands": dict(missing_parent), "witnesses": witnesses,
            "schedules": schedules}


def check_all(doc, expected):
    groups = ("positive", "isolated_source_paths", "simultaneous_faults", "direct_helpers")
    count = sum(len(doc[k]) for k in groups)
    finite(count <= FIXTURE_LIMIT, "fixture count")
    same(len({c["id"] for k in groups for c in doc[k]}), count, "unique fixture ids")
    positive, isolated, both, helpers = {}, {}, {}, {}
    source_cases = {c["id"]: c for c in doc["isolated_source_paths"]}
    anchor = None
    max_sites = 0
    for case in doc["positive"]:
        cid = case["id"]
        fixture = build_fixture(doc, case)
        result = route_case(case, fixture)
        same(result["first_refusal"], None, cid + " positive")
        read_expected, name_expected, order_expected, natural_rows, natural_result = ordered_tree_oracle(fixture)
        if cid == "P00":
            anchor = order_expected
        trace = result["trace"]
        read_visits = plain(trace["read_stack"], "popped")
        name_visits = [s["popped"][0] for s in trace["name_stack"] if s["popped"][1] == "enter"]
        same(read_visits, read_expected, cid + " Read stack versus recursive walk")
        same(name_visits, name_expected, cid + " Name stack versus recursive walk")
        same(result["rows"], [row.as_json() for row in order_expected], cid + " Name rows versus ordered tree")
        same(result["absent_rows"], [], cid + " Price only returns absence list")
        actual_desk = {"read": read_visits, "name_enter": name_visits, "postorder": plain(result["rows"], "site"),
                       "args": plain(result["rows"], "operands"), "count": result["count"],
                       "natural_model_result": natural_result}
        same(actual_desk, expected["positive"][cid], cid + " pre-run prediction")
        result.update(ordered_natural_model_rows=natural_rows, natural_model_result=natural_result,
                      declaration_order=list(fixture["program"]["definitions"][result["entry"]]["sites"]))
        positive[cid] = result
        max_sites = max(max_sites, len(order_expected))
    ensure(anchor is not None, "missing positive anchor")
    same(positive["P00"]["rows"], positive["P01"]["rows"], "declaration reorder resolves identically")
    same(positive["P00"]["code"], positive["P01"]["code"], "declaration reorder lowers identically")
    rename = {"n1": "x-left"}
    mapped = [dict(r, site=rename.get(r["site"], r["site"])) for r in positive["P00"]["rows"]]
    same(mapped, positive["P02"]["rows"], "rename preserves rows only after stated transport")
    same(positive["P00"]["code"], positive["P02"]["code"], "rename preserves numbered code")
    same(positive["P03"]["code"], positive["P04"]["code"], "inner-swap equal numbered program shape")
    p03, p04 = positive["P03"], positive["P04"]
    same(plain(p03["trace"]["verify_order"], "live_after"), plain(p04["trace"]["verify_order"], "live_after"),
         "inner-swap equal numbered live sets")
    ensure(p03["rows"] != p04["rows"] and p03["natural_model_result"] != p04["natural_model_result"],
           "inner-swap must change rows and natural-model result despite live-set equality")
    same(positive["P05"]["binder"], "entry.p0", "reserved spelling scope")
    for case in doc["isolated_source_paths"]:
        cid = case["id"]
        result = route_case(case, build_fixture(doc, case))
        max_sites = max(max_sites, result["site_count"])
        same(result["first_refusal"], expected["isolated_source_paths"][cid], cid + " pre-run first refusal")
        isolated[cid] = result
    for case in doc["simultaneous_faults"]:
        cid = case["id"]
        fixture = build_fixture(doc, case)
        base = route_case(case, fixture)
        flipped = route_case(case, fixture, flipped=case["flip"])
        max_sites = max(max_sites, base["site_count"], flipped["site_count"])
        same(base["first_refusal"], expected["simultaneous_faults"][cid]["actual_direction"], cid + " actual direction")
        same(flipped["first_refusal"], expected["simultaneous_faults"][cid]["opposite_direction"], cid + " direction control")
        both[cid] = {"actual": base, "direction_control": flipped, "flipped_stage": case["flip"]}
    for case in doc["direct_helpers"]:
        cid = case["id"]
        result = direct_case(case, doc, anchor, source_cases)
        max_sites = max(max_sites, result["site_count"])
        if cid == "H01":
            same({"returned_absent_rows": result["returned_absent_rows"]}, expected["direct_helpers"][cid], cid)
            same(result["first_refusal"], None, cid + " returned list is not refusal")
        else:
            same(result["first_refusal"], expected["direct_helpers"][cid], cid + " pre-run helper refuser")
        helpers[cid] = result
    return {
        "schema": "loom-0105-order-evidence-v1", "pin": PIN,
        "counts": {"fixtures": count, "max_sites_observed": max_sites, "positive": len(positive),
                   "isolated_source_paths": len(isolated), "simultaneous_faults": len(both), "direct_helpers": len(helpers)},
        "trace_conventions": {"graph_stacks": "bottom to top; pop from the right",
                              "name_return": "assign a number only when popping a return frame",
                              "liveness": "sorted set of numbered body sites; no entry/projection/unwind steps",
                              "form_stack": "one stack over resolved rows, separate from acquisition/release liveness",
                              "first_refusal": "[phase, exact predicate message, modeled site, source line]; site is author annotation"},
        "positive": positive, "isolated_source_paths": isolated, "simultaneous_faults": both, "direct_helpers": helpers,
        "permutations": order_census(anchor, expected),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="write deterministic ORDER.json here")
    mode.add_argument("--verify", action="store_true", help="recreate in memory and verify ORDER.json byte for byte")
    cli.add_argument("--inputs", type=Path, help="public byte extraction directory, optionally rebind all three inputs")
    args = cli.parse_args()
    memory = bound_memory()
    fixtures = packet_file("FIXTURES.json")
    if args.inputs is not None:
        rebind_public(args.inputs, fixtures["bases"]["anchor"])
    expected = packet_file("PREDICTIONS.json")
    result = check_all(fixtures, expected)
    encoded = (json.dumps(result, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
    finite(len(encoded) <= JSON_BYTES_LIMIT, "result bytes")
    if args.write:
        (HOME / "ORDER.json").write_bytes(encoded)
    else:
        same(sha256(encoded).hexdigest(), sha256(bounded_read(HOME / "ORDER.json", JSON_BYTES_LIMIT)).hexdigest(), "ORDER.json digest")
        ensure(encoded == bounded_read(HOME / "ORDER.json", JSON_BYTES_LIMIT), "ORDER.json bytes")
    print(f"memory AS hard-command/soft-model limit <= {memory} bytes; max {FIXTURE_LIMIT} fixtures and {SITES_LIMIT} sites; {PERM_LIMIT} schedules")
    print("public input digest and anchor rebind: PASS (3/3)" if args.inputs is not None else "public input rebind: NOT RUN (packet-only replay)")
    print(json.dumps(result["counts"], sort_keys=True))
    print(json.dumps(result["permutations"]["counts"], sort_keys=True))
    print(json.dumps(result["permutations"]["verify_first_outcomes"], sort_keys=True))
    print(json.dumps(result["permutations"]["form_first_outcomes"], sort_keys=True))
    print(f"ORDER.json {len(encoded)} bytes sha256 {sha256(encoded).hexdigest()}")
    print("PASS: all stated predictions and per-schedule position oracles")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, RuntimeError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)

#!/usr/bin/env python3
"""Compare two finite models on sealed direct records. No repository code is loaded."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import resource

MEMORY_CAP = 1 << 30
INPUT_CAP = 1 << 19  # bytes
CASE_CAP = 48
NODE_CAP = 12       # counts program + definition + expression records
SOURCE_CAP = 256   # bytes per synthetic record
MODELS = ("interleaved_counts_binders", "entry_before_bodies", "entry_after_globals")


def insist(condition, message):
    if not condition:
        raise SystemExit(f"CHECK FAILED: {message}")


def capped(condition, detail):
    if condition:
        raise SystemExit(f"CAPPED: {detail}")


def load_input(filename):
    with Path(filename).open("rb") as stream:
        raw = stream.read(INPUT_CAP + 1)
    capped(len(raw) > INPUT_CAP, f"{Path(filename).name} exceeded {INPUT_CAP} bytes")
    return json.loads(raw)


def positions_and_bounds(row):
    """Verify the explicit spans against bytes; do not infer Reader syntax."""
    normalized = row["normalized_input"]
    program = normalized["program"]
    source = program["source"].encode("ascii")
    capped(len(source) > SOURCE_CAP, f"{row['id']} source")
    insist(source.endswith(b"\n") and b"\r" not in source, f"{row['id']} LF contract")
    if row["edit_mask"] is not None:
        mask = row["edit_mask"]
        second = "main" if mask & 1 else "spare"
        second_parameter = "" if mask & 2 else "y"
        first_parameter = "tuple" if mask & 4 else "x"
        first_body = "absent[x]" if mask & 8 else "tuple[]"
        expected = f"def main[{first_parameter}]={first_body}\ndef {second}[{second_parameter}]=y\n"
        insist(expected.encode("ascii") == source, f"{row['id']} exact two-line source")
        insist(normalized["validated_entry"] == ("missing" if mask & 16 else "main"), f"{row['id']} entry bit")
        insist(list(row["edits"].values()) == [bool(mask & (1 << k)) for k in range(5)], f"{row['id']} edit facts")
    def verify_position(p):
        offset = p["source_offset"]
        insist(type(offset) is int and 0 <= offset <= len(source), f"{row['id']} offset")
        prefix = source[:offset]
        calculated = {"source_offset": offset, "line": 1 + prefix.count(b"\n"),
                      "column": offset - prefix.rfind(b"\n")}
        insist(calculated == p, f"{row['id']} position at byte {offset}")
        return offset
    def verify_span(span):
        start = verify_position(span["start_pos"])
        end = verify_position(span["end_pos"])
        insist(start <= end, f"{row['id']} backwards span")
        return start, end
    def verify_word(word):
        start, end = verify_span(word["word_span"])
        insist(source[start:end].decode("ascii") == word["spelling"], f"{row['id']} word slice")
        return start, end
    capped(len(program["definitions"]) + 1 > NODE_CAP, f"{row['id']} definition count")
    used = 1 + len(program["definitions"])
    expression_count, word_count = 0, 0
    end_line = 0
    for decl in program["definitions"]:
        begin, finish = verify_span(decl["definition_span"])
        insist(begin == end_line and source[begin:begin+4] == b"def " and source[finish:finish+1] == b"\n",
               f"{row['id']} declaration boundary")
        end_line = finish + 1
        words = [decl["name"], *decl["parameters"]]
        capped(len(words) > NODE_CAP, f"{row['id']} declaration words")
        for word in words:
            at, until = verify_word(word)
            insist(begin <= at < until <= finish, f"{row['id']} word inside declaration")
            word_count += 1
        queue = [(decl["body"], begin, finish)]
        while queue:
            expression, outer_start, outer_end = queue.pop()
            used += 1
            expression_count += 1
            capped(used > NODE_CAP, f"{row['id']} program/definition/expression count")
            start, end = verify_span(expression["expr_span"])
            insist(outer_start <= start < end <= outer_end, f"{row['id']} nested expression span")
            form = expression["form"]
            if form["tag"] == "Reference":
                insist(verify_word(form["word"]) == (start, end), f"{row['id']} reference span")
                word_count += 1
            elif form["tag"] == "Apply":
                head_start, head_end = verify_word(form["head"])
                word_count += 1
                insist(head_start == start and source[head_end:head_end+1] == b"[" and source[end-1:end] == b"]",
                       f"{row['id']} call anchor/span")
                capped(len(form["arguments"]) > NODE_CAP, f"{row['id']} child count")
                queue.extend((child, head_end + 1, end - 1) for child in form["arguments"])
            else:
                insist(form["tag"] == "Literal", f"{row['id']} normalized expression form")
    insist(expression_count == row["expression_nodes"], f"{row['id']} recorded node count")
    insist(verify_position(program["eof"]) == end_line == len(source), f"{row['id']} EOF")
    return used, expression_count, word_count


# Formulation 1. Look for violations satisfying local conditions, and order their keys.
# For applications this visits descendants structurally even if an ancestor has a defect.
# Such a lower-ranked candidate is not an OCaml visit or a claim of an emitted refusal.
def ranked(normalized):
    declarations = normalized["program"]["definitions"]
    names = [definition["name"]["spelling"] for definition in declarations]
    entry = normalized["validated_entry"]
    reserved_roles = {"def": "keyword", "tuple": "constructor", "add": "primitive", "sub": "primitive",
                      "mul": "primitive"}
    ordinary = {name: names.index(name) for name in names if name not in reserved_roles}
    candidates, checked = [], []

    def propose(pass_rank, owner, order, check_rank, subject, code, facts):
        if subject is None:
            at = {"kind": "entry_argument"}
        else:
            at = {"kind": "in_definition", "definition_index": owner,
                  "expr_path": list(order) if pass_rank == 3 else None,
                  "position": dict(subject["word_span"]["start_pos"])}
        candidates.append(((pass_rank, owner, order, check_rank), {"first_code": code, "facts": facts, "location": at}))

    for index, definition in enumerate(declarations):
        name, pars = names[index], definition["parameters"]
        word = definition["name"]
        if name in reserved_roles:
            propose(0, index, (), 0, word, "check.reserved_global", {"name": name, "declaration_index": str(index)})
        elif ordinary[name] != index:
            propose(0, index, (), 1, word, "check.duplicate_global",
                    {"name": name, "first_index": str(ordinary[name]), "second_index": str(index)})
        if len(pars) != 1:
            propose(1, index, (), 0, word, "check.unsupported_definition_arity",
                    {"name": name, "actual": str(len(pars))})
            continue
        binder = pars[0]
        spelling = binder["spelling"]
        if spelling in reserved_roles:
            propose(2, index, (), 0, binder, "check.reserved_binder", {"name": spelling, "definition_index": str(index)})
        elif spelling in ordinary:
            propose(2, index, (), 1, binder, "check.binder_global_collision",
                    {"name": spelling, "definition_index": str(index), "global_index": str(ordinary[spelling])})

        def collect(node, path):
            f = node["form"]
            tag = f["tag"]
            payload = None
            if tag == "Literal":
                payload = {"form": "literal", "literal": f["value"]}
            else:
                word = f["word"] if tag == "Reference" else f["head"]
                name = word["spelling"]
                role = ("local" if name == spelling else
                        reserved_roles.get(name) or ("definition" if name in ordinary else "unknown"))
                if tag == "Reference":
                    if role == "local":
                        payload = {"form": "local_slot", "slot": 0}
                    elif role == "unknown":
                        propose(3, index, path, 0, word, "resolve.unbound_variable", {"name": name})
                    else:
                        propose(3, index, path, 0, word, "resolve.wrong_role",
                                {"name": name, "actual_role": role, "required_role": "local"})
                else:
                    children = f["arguments"]
                    if role == "unknown":
                        propose(3, index, path, 0, word, "resolve.unknown_call", {"name": name})
                    elif role in {"local", "keyword"}:
                        propose(3, index, path, 0, word, "resolve.wrong_role",
                                {"name": name, "actual_role": role, "required_role": "callable"})
                    else:
                        arity = {"definition": 1, "primitive": 2}.get(role)
                        if arity is not None and len(children) != arity:
                            code = "resolve.named_arity" if role == "definition" else "resolve.primitive_arity"
                            propose(3, index, path, 1, word, code,
                                    {"name": name, "expected": str(arity), "actual": str(len(children))})
                        elif role == "definition":
                            payload = {"form": "call", "target_index": ordinary[name]}
                        elif role == "primitive":
                            payload = {"form": "arithmetic", "primitive": name}
                        else:
                            payload = {"form": "tuple", "arity": len(children)}
                    # Deliberately collect children in reverse: priority is derived from the path, not visit order.
                    for slot in range(len(children) - 1, -1, -1):
                        collect(children[slot], path + (slot,))
            if payload is not None:
                checked.append({"definition_index": index, "expr_path": list(path), **payload})

        collect(definition["body"], ())
    if entry in reserved_roles:
        propose(4, -1, (), 0, None, "invoke.entry_wrong_role", {"name": entry, "actual_role": reserved_roles[entry]})
    elif entry not in ordinary:
        propose(4, -1, (), 1, None, "invoke.entry_missing", {"name": entry})
    if candidates:
        return min(candidates, key=lambda item: item[0])[1]
    return {"first_code": "ok", "admitted_bindings": {"entry_index": ordinary[entry],
            "nodes": sorted(checked, key=lambda item: (item["definition_index"], item["expr_path"]))}}


# Formulation 2. Stage globals, count vector, binders, bodies and entry, with immediate refusal.
# The stack of (node,path) positions walks preorder without ranking or collecting masked faults.
class StopCheck(Exception):
    def __init__(self, report):
        self.report = report


def operational(normalized, variation=None):
    definitions = normalized["program"]["definitions"]
    entry = normalized["validated_entry"]
    globals_table = {}
    resolved = []

    def reserved_role(name):
        if name == "tuple":
            return "constructor"
        if name == "def":
            return "keyword"
        if name == "add" or name == "sub" or name == "mul":
            return "primitive"
        return None

    def reject(code, facts, word=None, definition=None, path=None):
        location = ({"kind": "entry_argument"} if word is None else
                    {"kind": "in_definition", "definition_index": definition, "expr_path": path,
                     "position": word["word_span"]["start_pos"]})
        raise StopCheck({"first_code": code, "facts": facts, "location": location})

    def resolve_entry():
        role = reserved_role(entry)
        if role:
            reject("invoke.entry_wrong_role", {"name": entry, "actual_role": role})
        if entry not in globals_table:
            reject("invoke.entry_missing", {"name": entry})
        return globals_table[entry]

    def parameter(definition, index):
        items = definition["parameters"]
        if len(items) != 1:
            name = definition["name"]
            reject("check.unsupported_definition_arity", {"name": name["spelling"], "actual": str(len(items))},
                   name, index)
        return items[0]

    def check_binder(word, index):
        name = word["spelling"]
        if reserved_role(name):
            reject("check.reserved_binder", {"name": name, "definition_index": str(index)}, word, index)
        if name in globals_table:
            reject("check.binder_global_collision",
                   {"name": name, "definition_index": str(index), "global_index": str(globals_table[name])}, word, index)

    try:
        for index, definition in enumerate(definitions):
            word = definition["name"]
            name = word["spelling"]
            if reserved_role(name):
                reject("check.reserved_global", {"name": name, "declaration_index": str(index)}, word, index)
            if name in globals_table:
                reject("check.duplicate_global",
                       {"name": name, "first_index": str(globals_table[name]), "second_index": str(index)}, word, index)
            globals_table[name] = index

        selected = resolve_entry() if variation == "entry_after_globals" else None
        if variation == "interleaved_counts_binders":
            parameters = []
            for index, definition in enumerate(definitions):
                word = parameter(definition, index)
                check_binder(word, index)
                parameters.append(word)
        else:
            parameters = [parameter(definition, index) for index, definition in enumerate(definitions)]
            for index, word in enumerate(parameters):
                check_binder(word, index)

        if variation == "entry_before_bodies":
            selected = resolve_entry()
        for index, (definition, binder) in enumerate(zip(definitions, parameters, strict=True)):
            pending = [(definition["body"], [])]
            local = binder["spelling"]
            while pending:
                node, path = pending.pop()
                form = node["form"]
                kind = form["tag"]
                if kind == "Literal":
                    checked_form = {"form": "literal", "literal": form["value"]}
                elif kind == "Reference":
                    word = form["word"]
                    name = word["spelling"]
                    if name != local:
                        role = reserved_role(name)
                        if role is None and name in globals_table:
                            role = "definition"
                        if role is None:
                            reject("resolve.unbound_variable", {"name": name}, word, index, path)
                        reject("resolve.wrong_role", {"name": name, "actual_role": role, "required_role": "local"},
                               word, index, path)
                    checked_form = {"form": "local_slot", "slot": 0}
                else:
                    head, children = form["head"], form["arguments"]
                    name = head["spelling"]
                    if name == local or name == "def":
                        reject("resolve.wrong_role", {"name": name, "actual_role": "local" if name == local else "keyword",
                                                     "required_role": "callable"}, head, index, path)
                    if name == "tuple":
                        checked_form = {"form": "tuple", "arity": len(children)}
                    elif reserved_role(name) == "primitive":
                        if len(children) != 2:
                            reject("resolve.primitive_arity", {"name": name, "expected": "2", "actual": str(len(children))},
                                   head, index, path)
                        checked_form = {"form": "arithmetic", "primitive": name}
                    elif name in globals_table:
                        if len(children) != 1:
                            reject("resolve.named_arity", {"name": name, "expected": "1", "actual": str(len(children))},
                                   head, index, path)
                        checked_form = {"form": "call", "target_index": globals_table[name]}
                    else:
                        reject("resolve.unknown_call", {"name": name}, head, index, path)
                    pending.extend((child, path + [i]) for i, child in reversed(list(enumerate(children))))
                resolved.append({"definition_index": index, "expr_path": path, **checked_form})
        if selected is None:
            selected = resolve_entry()
        return {"first_code": "ok", "admitted_bindings": {"entry_index": selected, "nodes": resolved}}
    except StopCheck as exc:
        return exc.report


def consume_indices(admitted, definition_count):
    """Name-free lookup probe: touch each written call target once, never execute a call."""
    nodes = admitted["nodes"]
    table = tuple(tuple(node for node in nodes if node["definition_index"] == i) for i in range(definition_count))
    entry_index = admitted["entry_index"]
    insist(type(entry_index) is int and 0 <= entry_index < len(table), "entry index bounded by table")
    insist(table[entry_index][0]["definition_index"] == entry_index, "entry indexing")
    calls = []
    for node in nodes:
        if node["form"] == "call":
            target = node["target_index"]
            insist(type(target) is int and 0 <= target < len(table), "call index bounded by table")
            target_root = table[target][0]
            insist(target_root["expr_path"] == [] and target_root["definition_index"] == target, "call indexing")
            calls.append({"owner": node["definition_index"], "path": node["expr_path"],
                          "target": target, "fetched_owner": target_root["definition_index"]})
        elif node["form"] == "local_slot":
            insist(node["slot"] == 0, "unary local slot")
    return {"entry_index": entry_index, "calls": calls}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("predictions")
    cli.add_argument("results")
    args = cli.parse_args()
    soft, _ = resource.getrlimit(resource.RLIMIT_AS)
    insist(0 < soft <= MEMORY_CAP, "NOT RUN without a <=1 GiB address-space limit")
    document = load_input(args.predictions)
    cases = document["cases"]
    capped(len(cases) > CASE_CAP, "synthetic case count exceeded")
    if len(cases) < CASE_CAP:
        raise SystemExit("NOT RUN: one or more prespecified cases missing")
    expected_ids = [f"cube-{i:02}" for i in range(32)] + [f"C{i:02}" for i in range(1, 17)]
    insist([r["id"] for r in cases] == expected_ids, "complete prespecified case identities")
    insist([r["edit_mask"] for r in cases] == [*range(32), *([None] * 16)], "case masks")
    delta, summaries = {key: [] for key in MODELS}, {"cube": Counter(), "contrasts": Counter()}
    records = []
    sizes = []
    for row in cases:
        ident = row["id"]
        normalized = row["normalized_input"]
        sizes.append(positions_and_bounds(row))
        a = ranked(normalized)
        b = operational(normalized)
        insist(a == row["expected"], f"{ident}: ranked disagrees with sealed prediction; actual={a!r}")
        insist(b == a, f"{ident}: operational disagrees with ranked; actual={b!r}")
        record = {"id": ident, "ranked": a, "operational": b}
        if b["first_code"] == "ok":
            record["index_only_probe"] = consume_indices(b["admitted_bindings"], len(normalized["program"]["definitions"]))
        key = "contrasts" if row["edit_mask"] is None else "cube"
        summaries[key][b["first_code"]] += 1
        records.append(record)
        for variation in MODELS:
            altered = operational(normalized, variation)
            if altered != b:
                delta[variation].append({"id": ident, "before": b, "after": altered})
    for variation, changes in delta.items():
        ids = [change["id"] for change in changes]
        insist(ids == document["predicted_mutant_changes"][variation], f"{variation}: delta IDs {ids!r}")
        for change in changes:
            after = change["after"]
            if variation == "interleaved_counts_binders":
                expected_after = {"first_code": "check.reserved_binder", "facts": {"name": "tuple", "definition_index": "0"},
                                  "location": {"kind": "in_definition", "definition_index": 0, "expr_path": None,
                                               "position": {"source_offset": 9, "line": 1, "column": 10}}}
            elif change["id"] == "C16":
                expected_after = {"first_code": "invoke.entry_wrong_role",
                                  "facts": {"name": "tuple", "actual_role": "constructor"},
                                  "location": {"kind": "entry_argument"}}
            else:
                expected_after = {"first_code": "invoke.entry_missing", "facts": {"name": "missing"},
                                  "location": {"kind": "entry_argument"}}
            insist(after == expected_after, f"{variation}: changed outcome {change['id']}")
    results = {
        "status": "PASS (finite author model evidence only)",
        "bounds": {"memory_bytes": soft, "input_file_bytes": INPUT_CAP, "source_bytes_per_case": SOURCE_CAP,
                   "cases": CASE_CAP, "nodes_per_case_including_program_and_definitions": NODE_CAP},
        "counts": {"ranked": len(cases), "operational": len(cases), "per_variation": len(cases),
                   "positions_validated_for_word_count": sum(x[2] for x in sizes),
                   "total_expression_nodes": sum(x[1] for x in sizes),
                   "max_expression_nodes": max(x[1] for x in sizes), "max_program_nodes": max(x[0] for x in sizes)},
        "outcomes": summaries,
        "variant_deltas": delta,
        "rows": records,
    }
    Path(args.results).write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"PASS: 48 ranked and 48 operational = sealed predictions; {len(MODELS)*len(cases)} model-variant checks")
    print(f"Cube: {dict(summaries['cube'])}")
    print(f"Contrasts: {dict(summaries['contrasts'])}")
    print(f"Bounds observed: {results['counts']}")
    print(f"Variant changes: { {name: len(changes) for name, changes in delta.items()} }")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render a small, explicitly constructed Reader.program carrier. No text parser or checker."""
from __future__ import annotations

import json
import resource
from pathlib import Path

LIMIT = 1024 ** 3
if resource.getrlimit(resource.RLIMIT_AS)[0] not in range(1, LIMIT + 1):
    raise SystemExit("NOT RUN: start under a <=1 GiB address-space limit (see RUNBOOK.md)")


def ref(word):
    return ("Reference", word, ())


def app(head, *children):
    return ("Apply", head, children)


class Render:
    def __init__(self):
        self.pieces = []
        self.position = {"source_offset": 0, "line": 1, "column": 1}
        self.nodes = 0

    def append(self, text):
        if not text.isascii():
            raise ValueError("synthetic positions are ASCII/LF only")
        start = self.position
        self.pieces.append(text)
        count = text.count("\n")
        self.position = {
            "source_offset": start["source_offset"] + len(text),
            "line": start["line"] + count,
            "column": (len(text.rsplit("\n", 1)[1]) + 1 if count else start["column"] + len(text)),
        }
        return {"start_pos": start, "end_pos": self.position}

    def word(self, spelling):
        return {"spelling": spelling, "word_span": self.append(spelling)}

    def expression(self, tree):
        tag, spelling, children = tree
        self.nodes += 1
        if self.nodes > 12:
            raise SystemExit("CAPPED: expression-node budget reached before finite fixture completed")
        start = self.position
        word = self.word(spelling)
        if tag == "Reference":
            payload = {"tag": tag, "word": word}
        elif tag == "Apply":
            self.append("[")
            args = []
            for index, child in enumerate(children):
                if index:
                    self.append(",")
                args.append(self.expression(child))
            self.append("]")
            payload = {"tag": tag, "head": word, "arguments": args}
        else:
            raise ValueError(tag)
        return {"expr_span": {"start_pos": start, "end_pos": self.position}, "form": payload}

    def declaration(self, name, parameters, body):
        start = self.position
        self.append("def ")
        named = self.word(name)
        self.append("[")
        listed = []
        for index, parameter in enumerate(parameters):
            if index:
                self.append(",")
            listed.append(self.word(parameter))
        self.append("]=")
        expression = self.expression(body)
        span = {"start_pos": start, "end_pos": self.position}
        self.append("\n")
        return {"name": named, "parameters": listed, "body": expression, "definition_span": span}


def refusal(code, definition_site=None, path=None, offset=None, line=None, column=None, **facts):
    if definition_site is None:
        location = {"kind": "entry_argument"}
    else:
        location = {
            "kind": "in_definition",
            "definition_index": definition_site,
            "expr_path": path,
            "position": {"source_offset": offset, "line": line, "column": column},
        }
    return {"first_code": code, "facts": facts, "location": location}


def admission(entry_index, nodes):
    return {
        "first_code": "ok",
        "admitted_bindings": {
            "entry_index": entry_index,
            "nodes": [
                {"definition_index": index, "expr_path": path, "form": form, **data}
                for index, path, form, data in nodes
            ],
        },
    }


def case(ident, declarations, entry, prediction, purpose, mask=None, edits=None):
    r = Render()
    defs = [r.declaration(*declaration) for declaration in declarations]
    if r.nodes + len(defs) + 1 > 12:
        raise SystemExit("CAPPED: combined program/definition/expression node budget exceeded")
    return {
        "id": ident,
        "edit_mask": mask,
        "edits": edits,
        "premise": purpose,
        "expression_nodes": r.nodes,
        "normalized_input": {
            "validated_entry": entry,
            "program": {"source": "".join(r.pieces), "definitions": defs, "eof": r.position},
        },
        "expected": prediction,
    }


# Manually partitioned before implementing either checker. No source record
# positions feed the expected location: the byte formulas below are separate.
DUPLICATE = frozenset(range(1, 32, 2))
BAD_COUNT = frozenset({2, 6, 10, 14, 18, 22, 26, 30})
RESERVED = frozenset({4, 12, 20, 28})
HEAD = frozenset({8, 24})
MISSING = frozenset({16})


def cube(mask):
    d, c, b, h, e = (bool(mask & (1 << bit)) for bit in range(5))
    second = "main" if d else "spare"
    line_shift = 4 * b + 2 * h
    if mask in DUPLICATE:
        predicted = refusal("check.duplicate_global", 1, None, 24 + line_shift, 2, 5,
                            name="main", first_index="0", second_index="1")
    elif mask in BAD_COUNT:
        predicted = refusal("check.unsupported_definition_arity", 1, None, 24 + line_shift, 2, 5,
                            name="spare", actual="0")
    elif mask in RESERVED:
        predicted = refusal("check.reserved_binder", 0, None, 9, 1, 10, name="tuple", definition_index="0")
    elif mask in HEAD:
        predicted = refusal("resolve.unknown_call", 0, [], 12, 1, 13, name="absent")
    elif mask in MISSING:
        predicted = refusal("invoke.entry_missing", name="missing")
    elif mask == 0:
        predicted = admission(0, [(0, [], "tuple", {"arity": 0}), (1, [], "local_slot", {"slot": 0})])
    else:
        raise ValueError(f"prediction missing for mask {mask}")
    return case(f"cube-{mask:02}", [
        ("main", ["tuple" if b else "x"], app("absent", ref("x")) if h else app("tuple")),
        (second, [] if c else ["y"], ref("y")),
    ], "missing" if e else "main", predicted, "Five independent edits to the two-declaration baseline.", mask,
        dict(zip(("D_duplicate", "C_zero_second_count", "B_reserved_first_binder", "H_unknown_first_head",
                  "E_missing_entry"), (d, c, b, h, e), strict=True)))


def contrasts():
    forward = ("later", ["z"], ref("z"))
    bad_spare = [("main", ["x"], ref("x")), ("spare", ["y"], app("absent", ref("y")))]
    return [
        case("C01", [("main", ["later"], ref("later")), forward], "main",
             refusal("check.binder_global_collision", 0, None, 9, 1, 10,
                     name="later", definition_index="0", global_index="1"),
             "Binder collides with a later global even though the body would be a local reference."),
        case("C02", [("main", ["x"], app("later", ref("x"))), forward], "main",
             admission(0, [(0, [], "call", {"target_index": 1}), (0, [0], "local_slot", {"slot": 0}),
                           (1, [], "local_slot", {"slot": 0})]),
             "Forward call resolves to table slot 1; compare C08, the bare role."),
        case("C03", [("main", ["x"], app("main", ref("x")))], "main",
             admission(0, [(0, [], "call", {"target_index": 0}), (0, [0], "local_slot", {"slot": 0})]),
             "Self-call resolves to table slot 0 without executing it."),
        case("C04", [("main", ["x"], app("absent", ref("bad")))], "main",
             refusal("resolve.unknown_call", 0, [], 12, 1, 13, name="absent"),
             "Unknown root head masks an unbound child; paired with C05."),
        case("C05", [("main", ["x"], app("tuple", ref("bad")))], "main",
             refusal("resolve.unbound_variable", 0, [0], 18, 1, 19, name="bad"),
             "Replace only C04 head with tuple: child reason and path become visible."),
        case("C06", [("main", ["x"], app("later", ref("bad"), ref("x"))), forward], "main",
             refusal("resolve.named_arity", 0, [], 12, 1, 13, name="later", expected="1", actual="2"),
             "Wrong named arity masks the first child, even when that child is already unbound."),
        case("C07", [("main", ["x"], app("later", ref("bad"))), forward], "main",
             refusal("resolve.unbound_variable", 0, [0], 18, 1, 19, name="bad"),
             "Remove only the second child of C06, exposing the unchanged first child's cause."),
        case("C08", [("main", ["x"], ref("later")), forward], "main",
             refusal("resolve.wrong_role", 0, [], 12, 1, 13,
                     name="later", actual_role="definition", required_role="local"),
             "Bare global has wrong role, not unknown/unbound; compare C02."),
        case("C09", [("main", ["x"], app("tuple", ref("x"), app("tuple", ref("bad"), app("absent", ref("x")))))],
             "main", refusal("resolve.unbound_variable", 0, [1, 0], 26, 1, 27, name="bad"),
             "Two bad siblings of an inner tuple: the unbound reference wins on the left."),
        case("C10", [("main", ["x"], app("tuple", ref("x"), app("tuple", app("absent", ref("x")), ref("bad"))))],
             "main", refusal("resolve.unknown_call", 0, [1, 0], 26, 1, 27, name="absent"),
             "Swap the two bad siblings from C09; winning cause changes, winning path does not."),
        case("C11", [("main", ["x"], app("tuple", ref("x"), app("tuple", ref("x"), app("absent", ref("x")))))],
             "main", refusal("resolve.unknown_call", 0, [1, 1], 28, 1, 29, name="absent"),
             "Repair only C09's left inner child; now the right sibling wins at its recomputed offset."),
        case("C12", [("spare", ["z"], ref("z")), ("main", ["x"], ref("x")), ("main", ["q"], ref("q"))],
             "spare", refusal("check.duplicate_global", 2, None, 33, 3, 5, name="main", first_index="1",
                              second_index="2"),
             "The first and second written occurrence indices are distinct and both nonzero."),
        case("C13", [("main", ["x"], ref("x")), ("main", ["y"], ref("y")), ("tuple", ["z"], ref("z"))],
             "main", refusal("check.duplicate_global", 1, None, 18, 2, 5, name="main", first_index="0",
                             second_index="1"),
             "A duplicate in the earlier declaration wins over a later reserved global in the same pass."),
        case("C14", [("main", ["x"], ref("x"))], "tuple",
             refusal("invoke.entry_wrong_role", name="tuple", actual_role="constructor"),
             "Valid bodies expose the wrong-role entry; compare C16 for the body-first control."),
        case("C15", bad_spare, "missing", refusal("resolve.unknown_call", 1, [], 27, 2, 14, name="absent"),
             "Bad body in another declaration masks a genuinely missing entry."),
        case("C16", bad_spare, "tuple", refusal("resolve.unknown_call", 1, [], 27, 2, 14, name="absent"),
             "Change only C15's entry to a reserved word; the same later body still wins."),
    ]


def main():
    rows = [cube(mask) for mask in range(32)] + contrasts()
    document = {
        "scope": "Direct normalized Reader.program-shaped records; entry supplied separately and already validated.",
        "mask_encoding": {"D": 1, "C": 2, "B": 4, "H": 8, "E": 16},
        "expression_cap_including_program_and_definitions": 12,
        "predicted_mutant_changes": {
            "interleaved_counts_binders": ["cube-06", "cube-14", "cube-22", "cube-30"],
            "entry_before_bodies": ["cube-24", "C15", "C16"],
            "entry_after_globals": ["cube-18", "cube-20", "cube-22", "cube-24", "cube-26",
                                    "cube-28", "cube-30", "C15", "C16"],
        },
        "cases": rows,
    }
    Path("PRIORITY.json").write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8", newline="\n")
    print(f"PRE-CHECK prediction rows: {len(rows)} ({32} cube, {len(rows) - 32} contrasts); "
          f"max expression nodes={max(r['expression_nodes'] for r in rows)}; "
          f"max total nodes={max(r['expression_nodes'] + len(r['normalized_input']['program']['definitions']) + 1 for r in rows)}")


if __name__ == "__main__":
    main()

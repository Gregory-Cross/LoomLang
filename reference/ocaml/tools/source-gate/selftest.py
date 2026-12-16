"""Finite controls over synthetic, manifest-bound stages."""

from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import mkdtemp, gettempdir
import argparse
import re

import source_gate as gate
import source_guard as guard


DISCARD = "discarded-guard-answer"
UNPROVEN = "unproven-guard-consumer"
GUARD_KINDS = {DISCARD, UNPROVEN}


PROBE_SWITCH = """module Guard = struct
  type _ sort = Int : int sort | Optional_bool : bool option sort
  type relation = Eq
  let test (_ : string) (_ : 'a sort) (_ : relation) (_ : 'a) (_ : 'a) = true
end
"""


def json_bytes(value):
    return (json.dumps(value, indent=2) + "\n").encode("utf-8")


def stage(root, label, **files):
    directory = root / label
    directory.mkdir()
    records = []
    files.setdefault("probe_switch_ml", PROBE_SWITCH)
    for name in sorted(gate.SOURCE_NAMES):
        data = files.get(name.replace(".", "_"), "").encode("utf-8")
        (directory / name).write_bytes(data)
        records.append({"path": name, "bytes": len(data), "sha256": guard.sha(data)})
    (directory / "build.json").write_bytes(json_bytes({"profile": "probe", "source_inputs": records}))
    return directory


def invoke(subject, *options):
    output = StringIO()
    with redirect_stdout(output):
        status = gate.main(["--sources", str(subject), *map(str, options)])
    result = json.loads(output.getvalue())
    assert status == result["exit"], result
    return status, result


def expect(got, status, kinds=None):
    actual, report = got
    assert actual == status, (actual, status, report)
    assert report["state_limit"] == guard.MAX_STATES, report
    assert report["state_count"] == max(
        (value for counts in report["state_counts"].values() for value in counts.values()), default=0), report
    if status != 2:
        expected_editions = {"subject", "base"} if report["mode"] == "changed" else {"subject"}
        assert set(report["state_counts"]) == expected_editions, report
        assert all(counts["typed_traversal"] < guard.MAX_STATES
                   for counts in report["state_counts"].values()), report
        guard_count = sum(row["disposition"] == "guard-flow" for row in report["findings"])
        assert report["open_item_count"] == len(report["findings"]) - guard_count
        expected = guard_count if report["mode"] == "changed" else len(report["findings"])
        assert expected == report["in_scope_count"] == sum(report["in_scope_by_kind"].values())
        assert status == int(expected != 0)
    if status == 2:
        assert "findings" not in report and report["error"], report
    if kinds is not None:
        assert report["findings_by_kind"] == kinds, report
    return report


def expect_guard_rows(got, code, expected, unit="driver.ml", other=None):
    """Compare exact guard sites. True denotes unproven, a string adds a legacy discard."""
    status, report = got
    assert status in (0, 1) and status == int(bool(report["in_scope_count"])), report
    points = [match.start() for match in re.finditer(re.escape(guard.GUARD), code)]
    assert len(points) == len(expected), (code, expected)
    rows = {}
    for offset, disposition in zip(points, expected, strict=True):
        if not disposition:
            continue
        prefix = code[:offset]
        line = prefix.count("\n") + 1
        column = len(prefix.rsplit("\n", 1)[-1]) + 1
        point = (unit, line, column, guard.GUARD)
        rows[UNPROVEN, *point] = None
        if isinstance(disposition, str):
            rows[DISCARD, *point] = disposition
    actual = {}
    for row in report["findings"]:
        if row["kind"] not in GUARD_KINDS:
            continue
        key = (row["kind"], row["file"], row["line"], row["column"], row["token"])
        assert key not in actual and key in rows, (key, rows, report)
        assert row["source"] == code.splitlines()[row["line"] - 1].strip() and row["use"], row
        if row["kind"] == DISCARD:
            assert row["scope_reason"] == "retained-discarded-guard-answer", row
        actual[key] = row["use"] if row["kind"] == DISCARD else None
    assert actual == rows, (actual, rows, report)
    if other is not None:
        assert {kind: count for kind, count in report["findings_by_kind"].items()
                if kind not in GUARD_KINDS} == other, report
    return report


def scoped_rule(directory):
    name = "nat.ml"
    data = (directory / name).read_bytes()
    return {
        "rule": "design-e-nat",
        "file": name,
        "baseline_witness_lines": [1, 1],
        "baseline_selected_lines": [1, 1],
        "first_line": data.decode("utf-8").rstrip("\n"),
        "witness_sha256": guard.sha(data),
        "whole_file_dependencies": {
            dependency: guard.sha((directory / dependency).read_bytes()) for dependency in (name, "nat.mli")
        },
        "reason": "Synthetic test scope for the fixture's decoder decision.",
        "source_anchors": [{"file": name, "line": 1, "source": data.decode("utf-8").rstrip("\n")}],
    }


def policy(directory, rule):
    payload = json_bytes({"manifest": guard.sha((directory / "build.json").read_bytes()), "rules": [rule]})
    path = directory / "scope.json"
    path.write_bytes(payload)
    return path, guard.sha(payload)


def discard_controls(root):
    call = 'Probe_switch.Guard.test "use" Int Eq (x) (0)'
    live = f"if {call} then true else false"
    baseline = stage(root, "live-answer", driver_ml=f"let f x = {live}\n")
    expect(invoke(baseline), 0, {})
    expect(invoke(baseline, "--base", baseline), 0, {})
    discarded = [
        ("ignore", f"ignore ({call});", "ignore-argument"),
        ("qualified-ignore", f"Stdlib.ignore (begin ({call}) end);", "ignore-argument"),
        ("ignore-apply", f"ignore @@ {call};", "ignore-argument"),
        ("pipe-ignore", f"({call}) |> Stdlib.ignore;", "ignore-argument"),
        ("wildcard", f"let _ = ({call}) in", "wildcard-binding"),
        ("ascribed-ignore", f"ignore (({call}) : bool);", "ignore-argument"),
        ("ascribed-binding", f"let outcome : bool = ({call} : bool) in", "unread-binding"),
        ("statement", f"{call};", "sequence-statement"),
        ("wrapped-statement", f"begin ({call}) end;", "sequence-statement"),
        ("unread-local", f"let outcome = {call} in", "unread-binding"),
        ("shadowed-local", f"let outcome = {call} in let outcome = true in ignore outcome;", "unread-binding"),
        ("lambda-shadows-answer", f"let outcome = {call} in let id = (fun outcome -> outcome) in ignore (id true);", "unread-binding"),
        ("lambda-rhs-shadows-answer", f"let outcome = {call} in let id = fun outcome -> outcome in ignore (id true);", "unread-binding"),
        ("only-ignored-read", f"let outcome = {call} in ignore outcome;", "only-discarded-reads"),
        ("multiple-ignored-reads", f"let outcome = {call} in ignore outcome; ignore outcome;", "only-discarded-reads"),
        ("ignored-followed-by-return", f"ignore ({call});", "ignore-argument"),
    ]
    positive = []
    for label, statement, reason in discarded:
        continuation = call if label == "ignored-followed-by-return" else live
        code = f"let f x =\n  {statement}\n  {continuation}\n"
        positive.append((label, code, "driver.ml", reason))
    positive.append(("private-value", f"let answer = {call.replace('(x)', '(0)')}\n",
                     "core.ml", "unread-binding"))
    positive.append(("main-value", f"let answer = {call.replace('(x)', '(0)')}\n",
                     "driver.ml", "unread-binding"))
    constant = call.replace("(x)", "(0)")
    positive.append(("indented-private", f"module Inner = struct\n  let answer = {constant}\n"
                     "  let other = true\nend\n", "core.ml", "unread-binding"))
    for label, code, unit, reason in positive:
        directory = stage(root, label, **{unit.replace(".", "_"): code})
        for options in [(), ("--base", baseline)]:
            dispositions = (reason,) if code.count(guard.GUARD) == 1 else (
                reason, label == "ignored-followed-by-return")
            expect_guard_rows(invoke(directory, *options), code, dispositions, unit, {})
        expect(invoke(directory, "--base", directory), 0, {})

    # A change after the initializer can remove the last reader while every
    # token of the original call still aligns perfectly across both editions.
    held = f"let f x = let answer = {call} in "
    consumed = stage(root, "held-return", driver_ml=held + "answer\n")
    lost = stage(root, "held-lost", driver_ml=held + "true\n")
    expect_guard_rows(invoke(consumed), held + "answer\n", (True,), other={})
    expect_guard_rows(invoke(lost, "--base", consumed), held + "true\n", ("unread-binding",), other={})

    legacy_non_discards = {
        "wrapped-live": f"let f x = if (begin {call} end) then true else false",
        "ignore-unrelated": f"let f x = ignore true; {live}",
        "list-separator": f"let f x = [{call}; false]",
        "array-separator": f"let f x = [|{call}; false|]",
        "record-separator": f"let f x = {{ left = {call}; right = false }}",
        "call-argument": f"let f x = consume ({call}); true",
        "bare-ignore-as-value": f"let f x = use ignore ({call}); true",
        "alternative-ignore": f"let ignore b = consume b\nlet f x = ignore ({call}); true",
        "returned-closure": f"let f x = let fetch () = {call} in fetch",
        "live-labelled-read": held + "consume ~answer",
        "read-in-default": held + "let choose ?(flag = answer) () = flag in choose ()",
        "return-after-display": held + "ignore answer; answer",
        "signature-consumer": f"let answer = {constant}",
        "qualified-peer": f"let answer = {constant}",
        "lambda-then-real-read": held + "ignore (fun answer -> answer); answer",
        "binding-inside-lambda": f"let f x = (fun answer -> let answer = {call} in answer) true",
        "indented-read": f"module Inner = struct\n  let answer = {constant}\n  let get () = answer\nend",
    }
    for label, code in legacy_non_discards.items():
        if label == "record-separator":
            code = "type pair = { left : bool; right : bool }\n" + code
        if label in {"call-argument", "alternative-ignore"}:
            code = "let consume b = print_endline (string_of_bool b)\n" + code
        if label == "bare-ignore-as-value":
            code = "let use _ b = print_endline (string_of_bool b)\n" + code
        if label == "live-labelled-read":
            code = "let consume ~answer = answer\n" + code
        fields = ({"core_ml": code, "core_mli": "val answer : bool\n"}
                  if label == "signature-consumer" else {"driver_ml": code})
        if label == "qualified-peer":
            fields["program_ml"] = "let get () = Driver.answer\n"
        directory = stage(root, label, **fields)
        for options in [(), ("--base", baseline)]:
            # The inherited primitive inventory also sees '=' in a parameter
            # default. Preserve that independent candidate in both editions.
            kinds = {"uncovered-primitive": 1} if label == "read-in-default" else {}
            clean = label in {"wrapped-live", "ignore-unrelated"}
            key = "core.ml" if label == "signature-consumer" else "driver.ml"
            report = expect_guard_rows(invoke(directory, *options), code, (not clean,), key, kinds)
            assert report["subject"]["recognized_guard_calls"] >= 1

    code = f"let f x = ignore ({call}); true\n"
    scoped = stage(root, "discard-scope", nat_ml=code)
    rule_path, rule_sha = policy(scoped, scoped_rule(scoped))
    for mode in [(), ("--base", baseline)]:
        expect_guard_rows(invoke(scoped, "--rules", rule_path, "--rules-sha256", rule_sha, *mode),
                          code, ("ignore-argument",), "nat.ml", {})

    return {"discarded": [case[0] for case in positive], "witnessed_scope_retains_discard": True,
            "legacy_non_discards": list(legacy_non_discards), "last_reader_removal": True,
            "modes": ["full", "changed"]}


def compiler_controls(root):
    cases = (
        ("grouped", "(ignore) ({g}); true", "ignore-argument"),
        ("grouped-qualified", "(Stdlib.ignore) ({g}); true", "ignore-argument"),
        ("before-else", "if true then Stdlib.ignore @@ {g} else ()", "ignore-argument"),
        ("after-try", "try Stdlib.ignore ({g}) with _ -> ()", "ignore-argument"),
        ("local-open", "Stdlib.((ignore) ({g})); true", "ignore-argument"),
        ("opened-callee", "(let open Stdlib in ignore) ({g}); true", "ignore-argument"),
        ("pipe-prefix", "(* é🍀 *) (|>) ({g}) Stdlib.ignore; true", "ignore-argument"),
        ("library-open", "let open List in ignore ({g}); true", "ignore-argument"),
        ("value-alias", "let sink = Stdlib.ignore in sink ({g}); true", "ignore-argument"),
        ("qualified-alias", "let module S = Stdlib in S.ignore ({g}); true", "ignore-argument"),
        ("alias-pattern", "let (_ as answer) = {g} in true", "unread-binding"),
        ("sequence-read", "let answer = {g} in answer  ; true", "only-discarded-reads"),
        ("utf8-and-group", 'let _ = "λ" in (Stdlib.ignore) (({g}) : bool); true', "ignore-argument"),
        ("guard-callee-group", "ignore ({g}); true", "ignore-argument"),
        ("lambda-ignore", "(fun ignore -> ignore ({g})) (fun b -> if b then 0 else 1)", True),
        ("module-shadow", "let module Stdlib = struct let ignore b = if b then 0 else 1 end in Stdlib.ignore ({g})", True),
        ("branch", "if {g} then 1 else 0", None),
        ("two-binders", "let (x as y) = {g} in ignore x; y", True),
        ("sequence-value", "[{g}; true]", True),
    )
    lines, expected = [], []
    for i, (label, expression, use) in enumerate(cases):
        name = guard.GUARD
        fn = f"({name})" if label == "guard-callee-group" else name
        call = f'{fn} "{label}" Int Eq (x) (0)'
        line = f"let check_{i} x = " + expression.replace("{g}", call)
        lines.append(line)
        expected.append(use)
    base = stage(root, "tree-empty")
    code = "\n".join(lines) + "\n"
    chosen = stage(root, "tree-forms", driver_ml=code)
    for options in [(), ("--base", base)]:
        expect_guard_rows(invoke(chosen, *options), code, expected)
    expect(invoke(base, "--base", chosen), 0, {})
    constant = 'Probe_switch.Guard.test "public" Int Eq (0) (0)'
    code = f"module Inner = struct let answer = {constant} end\ninclude Inner\n"
    exported = stage(root, "tree-export", core_ml=code, core_mli="val answer : bool\n")
    for options in [(), ("--base", base)]:
        expect_guard_rows(invoke(exported, *options), code, (True,), "core.ml", {})
    unresolved = stage(root, "tree-opaque", driver_ml=(
        f"let f () = let open External in ignore ({constant})\n"))
    missing_type = stage(root, "tree-type-error", driver_ml='let review_type_boundary : int = "text"\n')
    malformed = stage(root, "tree-malformed", driver_ml="let f x = if x then\n")
    malformed_interface = stage(root, "tree-malformed-interface", core_mli="val review_parse_fault :\n")
    for invalid in (unresolved, missing_type, malformed, malformed_interface):
        for subject, options in ((invalid, ()), (invalid, ("--base", base)),
                                 (base, ("--base", invalid))):
            refusal = expect(invoke(subject, *options), 2)
            assert refusal["status"] == "refused", refusal
            if invalid == missing_type:
                assert all(word in refusal["error"] for word in ("int", "string")), refusal
    assert expect(invoke(chosen, "--ocaml-root", root / "missing-compiler"), 2)["status"] == "refused"
    return [label for label, _, _ in cases]


def visibility_controls(root):
    call = 'Probe_switch.Guard.test "review-argv-zero" Int Eq (0) (0)'
    header = "let f () =\n"
    local_open = (
        "  let module Review_names : sig val marker : unit end = struct\n"
        "    let marker = ()\n"
        "    let ignore (answer : bool) = answer\n"
        "  end in\n"
        "  let open Review_names in\n"
    )
    unit_fields = {
        "core_ml": "let marker = ()\nlet ignore (answer : bool) = answer\n",
        "core_mli": "val marker : unit\n",
    }
    for label, opening, fields in (
        ("local", local_open, {}),
        ("unit", "  let open Core in\n", unit_fields),
    ):
        pattern = header + opening + "  let () = {} in\n  true\n"
        clean = stage(root, f"{label}-hidden-live", driver_ml=pattern.format("()"), **fields)
        expect(invoke(clean), 0, {})
        for spelling in ("ignore", "Stdlib.ignore"):
            code = pattern.format(f"{spelling} ({call})")
            hidden = stage(root, f"{label}-hidden-{spelling}", driver_ml=code, **fields)
            for options in ((), ("--base", clean)):
                expect_guard_rows(invoke(hidden, *options), code, ("ignore-argument",), other={})
    refused = stage(root, "unit-private-lookup", driver_ml="let hidden = Core.ignore\n", **unit_fields)
    assert expect(invoke(refused), 2)["status"] == "refused"

    outer = (
        header + '  let ignore answer = if answer then () else invalid_arg "consumer" in\n'
        "  let module Review_alias : sig end = struct\n{}\n  end in\n"
        f"  let open Review_alias in\n  ignore ({call});\n  true\n"
    )
    visible = stage(root, "visible-outer", driver_ml=outer.format(""))
    alias = stage(root, "hidden-alias", driver_ml=outer.format("    let ignore = Stdlib.ignore"))
    for subject, base in ((visible, alias), (alias, visible)):
        code = (subject / "driver.ml").read_text(encoding="utf-8")
        for options in ((), ("--base", base)):
            report = expect_guard_rows(invoke(subject, *options), code, (True,))
            assert report["subject"]["recognized_guard_calls"] == 1, report
    return ["local-private-consumer", "unit-private-consumer", "local-private-standard-alias"]


def allow_list_controls(root):
    # Expected decisions are assigned to each source occurrence before invocation.
    # Recursive forwarding is opaque. The aliases with a reused display name
    # below are distinct bindings and reach only the branch.
    cases = (
        ("if", "if # then 1 else 2", (False,)),
        ("while", "while # do () done", (False,)),
        ("when", "match () with () when # -> true | _ -> false", (False,)),
        ("bool-match", "match # with true -> 1 | false -> 2", (False,)),
        ("irrefutable-match", "match # with _ -> 0", (True,)),
        ("and-operands", "if (#) && (#) then 1 else 2", (False, False)),
        ("or-operands", "if (#) || (#) then 1 else 2", (False, False)),
        ("composition", "if not (((#) || false) && true) then 1 else 2", (False,)),
        ("and-returned", "(#) && true", (True,)),
        ("or-returned", "(#) || false", (True,)),
        ("not-returned", "not (#)", (True,)),
        ("all-reads", "let answer = # in if answer then (if answer then 1 else 2) else 3", (False,)),
        ("mixed-return", "let answer = # in if answer then answer else false", (True,)),
        ("mixed-discard", "let answer = # in ignore answer; if answer then 1 else 2", (True,)),
        ("unread", "let answer = # in 0", ("unread-binding",)),
        ("alias-rebound", "let a = # in let b = a in let a = b in if a then 1 else 2", (False,)),
        ("alias-escape", "let a = # in let b = a in if a then b else false", (True,)),
        ("recursive-forwarding",
         "let a = # in let rec f x = g x and g x = f x in f a", (True,)),
        ("shadow-and", "let ( && ) a b = ignore a; b in if (#) && true then 1 else 2", (True,)),
        ("shadow-or", "let ( || ) a b = ignore a; b in if (#) || true then 1 else 2", (True,)),
        ("shadow-not", "let not a = ignore a; true in if not (#) then 1 else 2", (True,)),
        ("real-choose", "let choose b x y = if b then x else y in choose (#) 1 2", (True,)),
    )
    lines, expected = [], []
    for index, (label, expression, decisions) in enumerate(cases):
        for ordinal, decision in enumerate(decisions):
            call = f'{guard.GUARD} "{label}-{ordinal}" Int Eq (x) (0)'
            expression = expression.replace("#", call, 1)
            expected.append(decision)
        assert "#" not in expression
        lines.append(f"let control_{index} x = {expression}")
    code = "\n".join(lines) + "\n"
    empty = stage(root, "allow-empty")
    selected = stage(root, "allow-matrix", driver_ml=code)
    for options in ((), ("--base", empty)):
        expect_guard_rows(invoke(selected, *options), code, expected)
    expect(invoke(selected, "--base", selected), 0, {})

    held = f'let f x = let answer = {guard.GUARD} "changed-reader" Int Eq (x) (0) in '
    clean = stage(root, "allow-clean-reader", driver_ml=held + "if answer then true else false\n")
    escaped = held + "if answer then answer else false\n"
    lost = stage(root, "allow-escaped-reader", driver_ml=escaped)
    expect_guard_rows(invoke(lost, "--base", clean), escaped, (True,),
                      other={"unclassified-condition": 1})
    expect(invoke(clean, "--base", lost), 0, {"unclassified-condition": 1})
    return [label for label, _, _ in cases]


def reference_controls(root):
    """Keep the producer reference and the answer's branch proof independently observable."""
    guard_name = "Probe_switch.Guard.test"
    call = guard_name + ' "r17" Int Eq x 0'
    fixtures = {
        "direct": (f"let f x = if {call} then () else ()", [], False),
        "module-alias": ("module G = Probe_switch.Guard\n"
                         'let f x = if G.test "r17" G.Int G.Eq x 0 then () else ()',
                         ["Probe_switch.Guard", "G.test"], False),
        "functor-argument": ("module F (X : sig end) = struct end\n"
                             "module Applied = F(Probe_switch.Guard)", ["Probe_switch.Guard"], False),
        "whole-unit-alias": ("module Original = Probe_switch", [], False),
        "whole-unit-include": ("include Probe_switch", [], False),
        "whole-unit-open": ("let keep () = let open Probe_switch in ()", [], False),
        "whole-unit-lexical": ("let id Probe_switch.(value) = value\n"
                               "let answer : Probe_switch.(int) = 42\n"
                               "module type Local = sig module Names := Probe_switch end\n"
                               "module type Facade = sig module Names : module type of Probe_switch end\n"
                               "module type Same = Facade with module Names = Probe_switch", [], False),
        "whole-unit-package": ("module type Probe = module type of Probe_switch\n"
                               "let stored = (module Probe_switch : Probe)", ["Probe_switch"], False),
        "module-type-of": ("module type S = module type of Probe_switch.Guard", ["Probe_switch.Guard"], False),
        "shadowed-module": ("module Probe_switch = struct module Guard = struct let marker = 1 end end\n"
                            "module G = Probe_switch.Guard", [], False),
        "partial": (f'let f () = {guard_name} "r17"', [guard_name], True),
        "passed": (f"let f () = Fun.id {guard_name}", [guard_name], True),
        "standalone-constructor": ("let sort = Probe_switch.Guard.Int", ["Probe_switch.Guard.Int"], False),
        "carried-discard": (f"let f x = match {call} with\n"
                            "| true when x > 1 -> () | carried -> ignore carried", [], True),
        "carried-alias": (f"let f x = match {call} with\n"
                          "| (true as carried) -> ignore carried | false -> ()", [], True),
        "carried-branch": (f"let f x = match {call} with\n"
                           "| true when x > 1 -> () | carried -> if carried then () else ()", [], False),
        "single-pattern": (f"let f x = match {call} with answer -> if answer then () else ()", [], False),
    }
    base = stage(root, "reference-empty")
    for name, (code, required, unproven) in fixtures.items():
        current = stage(root, "reference-" + name, driver_ml=code + "\n")
        for options in ((), ("--base", base)):
            status, report = invoke(current, *options)
            assert status in (0, 1), report
            rows = report["findings"]
            refs = [r for r in rows if r["kind"] == "indirect-guard-reference"]
            expected = set(required)
            if name == "module-alias":
                expected.update(["G.Int", "G.Eq"])
            assert sorted(r["token"] for r in refs) == sorted(expected), (name, refs)
            for r in refs:
                assert r["file"] == "driver.ml" and r["scope_reason"] == "retained-indirect-guard-reference"
                assert code.splitlines()[r["line"]-1][r["column"]-1:].startswith(r["token"]), r
            uses = [r for r in rows if r["kind"] == UNPROVEN]
            assert len(uses) == int(unproven), (name, uses)
            if uses:
                assert uses[0]["token"] == guard_name and uses[0]["file"] == "driver.ml", uses
        expect(invoke(current, "--base", current), 0, {})
    return list(fixtures)


def generic_controls(root):
    """Missing public identity, inherited package providers and non-expression paths."""
    name = "Probe_switch.Guard.test"
    call = name + ' "identity" Probe_switch.Guard.Int Probe_switch.Guard.Eq 1 2'
    packed = PROBE_SWITCH.replace("module Guard =", "module Implementation =") + (
        "module type S = module type of Implementation\n"
        "let chosen = (module Implementation : S)\n"
        "module Guard = (val chosen : S)\n")
    before = stage(root, "identity-before", probe_switch_ml=packed, driver_ml="let f () = ignore true\n")
    after = stage(root, "identity-after", probe_switch_ml=packed, driver_ml="let f () = ignore (" + call + ")\n")
    matched = expect(invoke(after, "--base", before), 1)
    assert any(r["kind"] == "unresolved-guard-identity" and r["token"] == name
               for r in matched["findings"])
    expect(invoke(after, "--base", after), 0, {})
    branch = stage(root, "identity-branch", probe_switch_ml=packed,
                   driver_ml="let f () = if " + call + " then () else ()\n")
    guarded = expect(invoke(branch, "--base", before), 1)
    assert any(r["kind"] == "unresolved-guard-identity" and r["token"] == name
               for r in guarded["findings"])

    provider = ("module type S = module type of Probe_switch.Guard\n"
                "let p = (module Probe_switch.Guard : S)\n"
                "let get () = p\n")
    use = ('let f () = let module U = (val get () : S) in '
           'ignore (U.test "accessor" U.Int U.Eq 1 2)\n')
    first = stage(root, "provider-before", driver_ml=provider + use)
    edited = stage(root, "provider-after", driver_ml=provider.replace("() = p", "() = (p)") + use)
    report = expect(invoke(edited, "--base", first), 1)
    assert any(r["token"] == "U.test" for r in report["findings"])
    expect(invoke(edited, "--base", edited), 0, {})

    expanded = PROBE_SWITCH.replace("  let test", "  let clear () = ()\n  let test")
    narrow = ("module type S = sig val clear : unit -> unit end\n"
              "let f (p : (module S)) = let module U = (val Sys.opaque_identity p : S) in U.clear ()\n"
              "let local () = let module U = struct let clear () = () end in U.clear ()\n")
    candidate = stage(root, "narrow-package", probe_switch_ml=expanded, driver_ml=narrow)
    report = expect(invoke(candidate), 1)
    matches = [(r["line"], r["kind"]) for r in report["findings"] if r["token"] == "U.clear"]
    assert matches == [(2, "unresolved-guard-identity")], matches

    interface = ("module type S = sig module M : sig end end\n"
                 "module type T = S with module M = Probe_switch.Guard\n"
                 "module Alias := Probe_switch.Guard\n"
                 "val f : Probe_switch.Guard.relation -> bool\n")
    interface_case = stage(root, "typed-interface", program_mli=interface,
                           program_ml=("module type S = sig module M : sig end end\n"
                                       "module type T = S with module M = Probe_switch.Guard\n"
                                       "let f = function Probe_switch.Guard.Eq -> true\n"))
    report = expect(invoke(interface_case), 1)
    sites = {(r["file"], r["line"], r["token"]) for r in report["findings"]}
    assert {("program.mli", 2, "Probe_switch.Guard"),
            ("program.mli", 3, "Probe_switch.Guard"),
            ("program.mli", 4, "Probe_switch.Guard.relation"),
            ("program.ml", 3, "Probe_switch.Guard.Eq")} <= sites
    return ["missing-uid", "accessor-provider-edit", "opaque-narrow-member", "pattern-and-interface", "same-edition"]


def consumer_origin_controls(root):
    name = "Probe_switch.Guard.test"
    call = name + ' "r19" Probe_switch.Guard.Int Probe_switch.Guard.Eq (0) (1)'
    nested = ("module type G = module type of Probe_switch.Guard\n"
              "module type B = sig module First : sig module Second : G end end\n"
              "module Bundle : B = struct module First = struct module Second = Probe_switch.Guard end end\n"
              "let packed () = (module Bundle : B)\n"
              "let sample () = let module X = (val packed () : B) in ")
    before = stage(root, "two-level-before", driver_ml=nested + "ignore true\n")
    after = stage(root, "two-level-after", driver_ml=nested + "ignore (" + call.replace("Probe_switch.Guard", "X.First.Second") + ")\n")
    report = expect(invoke(after, "--base", before), 1)
    assert any(r["token"] == "X.First.Second.test" and r["kind"] == "unresolved-guard-identity"
               for r in report["findings"]), report

    interface = "val use : bool -> unit\n"
    lib = ("let terminal b = if b then () else ()\n"
           "let via b = terminal b\nlet use b = via b\n")
    caller = "let sample () = Core.use (" + call + ")\n"
    original = stage(root, "consumer-chain-before", core_ml=lib, core_mli=interface, driver_ml=caller)
    change = stage(root, "consumer-chain-after", core_ml=lib.replace("if b then () else ()", "ignore b"),
                   core_mli=interface, driver_ml=caller)
    result = expect(invoke(change, "--base", original), 1)
    assert any(r.get("change_reason") == "guard-closure-not-proven-unchanged" and r["token"] == name
               for r in result["findings"]), result
    expect(invoke(change, "--base", change), 0, {})

    alias = "let invert = not\nlet sample () = if invert (" + call + ") then () else ()\n"
    base = stage(root, "clean-consumer-before", driver_ml=alias)
    edited = stage(root, "clean-consumer-after", driver_ml=alias.replace("= not", "= (not)"))
    status, full = invoke(edited)
    assert status in (0, 1) and not any(row["disposition"] == "guard-flow" for row in full["findings"]), full
    report = expect(invoke(edited, "--base", base), 0)
    assert not any(row["disposition"] == "guard-flow" for row in report["findings"]), report

    src = "module Alias = Probe_switch.Guard\nlet sample () = () [@@meta "
    base = stage(root, "metadata-before", driver_ml=src + "true]\n")
    changed = stage(root, "metadata-alias", driver_ml=src + "Alias.test]\n")
    report = expect(invoke(changed, "--base", base), 1)
    assert any(r["kind"] == "guard-payload-reference" and r["token"] == "Alias.test"
               for r in report["findings"]), report
    chain = ["let step0 b = if b then () else ()"] + [
        f"let step{i} b = step{i-1} b" for i in range(1, 260)]
    last = "let sample () = step259 (" + call + ")\n"
    stages = [stage(root, f"consumer-bound-{k}", driver_ml="\n".join(chain) +
                    f"\nlet marker = {k}\n" + last) for k in (0, 1)]
    report = expect(invoke(stages[1], "--base", stages[0]), 1)
    assert any(r.get("change_reason") == "guard-closure-not-proven-unchanged" and r["token"] == name
               for r in report["findings"]), report
    expect(invoke(stages[1], "--base", stages[1]), 0, {})
    return ["two-level-package", "cross-unit-transitive", "clean-consumer-edit", "parsed-payload-alias", "256-depth-bound"]


def helper_application_controls(root):
    """Keep direct calls distinct from storing or passing the same helper."""
    probe = PROBE_SWITCH.replace(
        "  let test",
        "  let clear () = ()\n"
        "  let register ~callback tag = callback tag\n"
        "  let test",
    )
    baseline = stage(root, "helper-base", probe_switch_ml=probe)
    direct = stage(root, "helper-direct", probe_switch_ml=probe, driver_ml=(
        "module Probe = Probe_switch\n"
        "let cleanup () = Probe_switch.Guard.clear ()\n"
        "let start () = Probe.Guard.register ~callback:ignore ()\n"
        "let with_open () = let open Probe_switch in Guard.clear ()\n"
        "let grouped () = (Probe_switch.Guard.register ~callback:ignore) ()\n"
    ))
    partial = stage(root, "helper-partial", probe_switch_ml=probe, driver_ml=(
        "let start () = Probe_switch.Guard.register ~callback:ignore\n"
        "let action = Probe_switch.Guard.clear\n"
        "let pass f = f ()\n"
        "let send () = pass Probe_switch.Guard.clear\n"
    ))
    expect(invoke(direct, "--base", baseline), 0)
    full_status, report = invoke(direct)
    assert full_status in (0, 1) and not any(r["disposition"] == "guard-flow" for r in report["findings"]), report
    for options in ((), ("--base", baseline)):
        report = expect(invoke(partial, *options), 1)
        sites = {(r["line"], r["token"]) for r in report["findings"] if r["kind"] == "indirect-guard-reference"}
        assert {(1, "Probe_switch.Guard.register"), (2, "Probe_switch.Guard.clear"),
                (4, "Probe_switch.Guard.clear")} <= sites, report
    return ["direct-helper", "partial-helper", "helper-alias", "helper-argument"]


def reopening_controls(root):
    """Exercise transport of an unchanged guard result to an edited consumer."""
    guard_call = 'Probe_switch.Guard.test "transport" Int Eq (x) (0)'
    definitions = {
        "option": ("let send = function Some x -> leaf x | None -> ()", "send (Some (#))"),
        "pair": ("let send (x, ()) = leaf x", "send ((#), ())"),
        "cell": ("let cell = ref leaf\nlet send x = (!cell) x", "send (#)"),
    }
    for label, (definitions_ml, caller) in definitions.items():
        tail = definitions_ml + "\nlet run x = " + caller.replace("#", guard_call) + "\n"
        before = stage(root, label + "-branch", driver_ml="let leaf b = if b then () else ()\n" + tail)
        after = stage(root, label + "-discard", driver_ml="let leaf b = ignore b\n" + tail)
        result = expect(invoke(after, "--base", before), 1)
        matches = [row for row in result["findings"]
                   if row["file"] == "driver.ml" and row["token"] == guard.GUARD]
        assert any(row["kind"] == UNPROVEN and row["disposition"] == "guard-flow" and
                   row["change_reason"] == "guard-closure-not-proven-unchanged" for row in matches)
    probe = PROBE_SWITCH.replace("  let test", "  let clear () = ()\n  let test")
    code = ("type callbacks = { callback : unit -> unit }\n"
            "let hooks = { callback = Probe_switch.Guard.clear }\n"
            "let implement v = v.callback ()\n"
            "open Probe_switch.Guard\n"
            "let documented = () [@@note Unknown.clear]\n"
            "module Notes = struct let clear = 17 end\n"
            "let also_documented = () [@@note Notes.clear]\n")
    current = stage(root, "record-capability", probe_switch_ml=probe, driver_ml=code)
    report = expect(invoke(current), 1)
    rows = report["findings"]
    assert any(row["line"] == 2 and row["token"] == "Probe_switch.Guard.clear" and
               row["kind"] == "indirect-guard-reference" for row in rows)
    assert any(row["line"] == 3 and row.get("use") == "guard-record-field-reference" for row in rows)
    assert any(row["line"] == 5 and row["kind"] == "guard-payload-reference" for row in rows)
    assert any(row["line"] == 7 and row["kind"] == "guard-payload-reference" and row["conservative"] for row in rows)
    expect(invoke(current, "--base", current), 0, {})
    supplier = ("module type Export = sig val perform : unit -> unit end\n"
                "module Box : Export = struct let perform = Probe_switch.Guard.clear end\n"
                "let package () = (module Box : Export)\n")
    before = stage(root, "renamed-idle", probe_switch_ml=probe,
                   driver_ml=supplier + "let run () = ()\n")
    after = stage(root, "renamed-use", probe_switch_ml=probe,
                  driver_ml=supplier + "let run () = let module V = (val package () : Export) in V.perform ()\n")
    for options in ((), ("--base", before)):
        report = expect(invoke(after, *options), 1)
        assert any(row["line"] == 4 and row["token"] == "V.perform" and
                   row["disposition"] == "guard-flow" for row in report["findings"])
    return ["option", "pair", "mutable-cell", "record-supply", "record-read",
            "opened-qualified-metadata", "renamed-package-member"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, default=Path(gettempdir()))
    parser.add_argument("--ocaml-root", type=Path)
    args = parser.parse_args()
    if args.ocaml_root:
        os.environ["LOOM_OCAML_TOOLCHAIN"] = str(args.ocaml_root.resolve())
    scratch = args.scratch
    scratch.mkdir(parents=True, exist_ok=True)
    root = Path(mkdtemp(prefix="controls-", dir=scratch))
    os.environ.setdefault("LOOM_GATE_SCRATCH", str(root.resolve()))
    consumer_cases = consumer_origin_controls(root) + reopening_controls(root)
    generic_cases = generic_controls(root)
    ref_cases = reference_controls(root) + helper_application_controls(root)
    tree_cases = compiler_controls(root)
    visibility_cases = visibility_controls(root)
    answer_controls = discard_controls(root)
    allow_cases = allow_list_controls(root)
    inherited = guard.lexical_self_test()
    assert len(inherited) == 18 and all(test["pass"] for test in inherited), inherited

    base = stage(root, "base", program_ml="let stable b = b = 1\n")
    addition = stage(root, "addition", program_ml="let stable b = b = 1\nlet added a = a = 2\n")
    expect(invoke(base), 1, {"uncovered-primitive": 1})
    expect(invoke(addition), 1, {"uncovered-primitive": 2})
    report = expect(invoke(addition, "--base", base), 0, {"uncovered-primitive": 1})
    assert report["findings"][0]["line"] == 2, report
    expect(invoke(base, "--base", base), 0, {})
    expect(invoke(base, "--base", addition), 0, {})

    shifted = stage(root, "shifted", program_ml="(* ordinary comment *)\n\n  let stable b = b = 1\n")
    expect(invoke(shifted, "--base", base), 0, {})
    edited = stage(root, "edited", program_ml="let stable b = b = 0\n")
    expect(invoke(edited, "--base", base), 0, {"uncovered-primitive": 1})
    tail_setup = "let f _ = false\n"
    before_tail = stage(root, "before-tail", program_ml=tail_setup + "let stable b = (b = 1) || f b\n")
    after_tail = stage(root, "after-tail", program_ml=tail_setup + "let stable b = (b = 1)\n")
    expect(invoke(after_tail, "--base", before_tail), 0, {"uncovered-primitive": 1})

    diagnostic = "let diag _ = ()\n"
    caller = diagnostic + "let show input = (* probe only *)diag [Core.slice input];(* end probe only *) input\n"
    interface = "val slice : string -> string\n"
    outside = stage(root, "outside", core_ml="let slice xs = String.sub xs 0 1\n", core_mli=interface,
                    program_ml=caller)
    rerouted = stage(root, "rerouted", core_ml="let slice xs = String.sub xs 1 1\n", core_mli=interface,
                     program_ml=caller)
    report = expect(invoke(rerouted, "--base", outside), 0, {"reporter-callee-access": 1})
    assert report["findings"][0]["path"][-1]["file"] == "core.ml", report
    removed = stage(root, "removed", core_ml='let slice _ = ""\n', core_mli=interface, program_ml=caller)
    expect(invoke(removed, "--base", outside), 0, {})

    earlier_use = diagnostic + ("let read input =\n  let observed = String.sub input 0 1 in\n"
                                "  (* probe only *)diag [observed];(* end probe only *)\n")
    useful = stage(root, "useful", core_ml=earlier_use + "  observed\n")
    diagnostic_only = stage(root, "diagnostic-only", core_ml=earlier_use + "  input\n")
    expect(invoke(useful), 0, {})
    expect(invoke(diagnostic_only, "--base", useful), 0, {"reporter-only-binding-access": 1})

    moved = "let moved xx yy = (xx + yy) = (yy * 113 + xx)\n"
    peer = "let peer other = String.make 2 other\n"
    relocate_base = stage(root, "relocate-base", program_ml=moved + peer)
    relocate_subject = stage(root, "relocate-subject", program_ml=peer + moved)
    expect(invoke(relocate_subject, "--base", relocate_base), 0, {"uncovered-primitive": 1})
    across = stage(root, "across", program_ml=peer, core_ml=moved)
    report = expect(invoke(across, "--base", relocate_base), 0, {"uncovered-primitive": 1})
    assert report["findings"][0]["file"] == "core.ml", report

    code = 'let f x y = Probe_switch.Guard.test "verdict" Optional_bool Eq (x) (y)\n'
    guarded = stage(root, "guarded", program_ml=code)
    report = expect_guard_rows(invoke(guarded), code, (True,), "program.ml", {})
    assert report["subject"]["recognized_guard_calls"] == 1, report
    foreign_guard = 'let f x y = Probe_switch.Guard.test "verdict" Foreign.Optional_bool Eq (x) (y)\n'
    bad_guard = stage(root, "bad-guard", program_ml=foreign_guard)
    expect(invoke(bad_guard), 2)
    expect(invoke(guarded, "--base", bad_guard), 2)
    code = "module Foreign = Probe_switch.Guard\n" + foreign_guard
    foreign_alias = stage(root, "foreign-guard-alias", program_ml=code)
    expect_guard_rows(invoke(foreign_alias), code, (True,), "program.ml",
                      {"unrecognized-guard-call": 1, "indirect-guard-reference": 1})

    scoped = stage(root, "scoped", nat_ml="let decode z = z = 1\n")
    rule_file, rule_sha = policy(scoped, scoped_rule(scoped))
    expect(invoke(scoped, "--rules", rule_file, "--rules-sha256", rule_sha), 0, {})
    expect(invoke(scoped, "--rules", rule_file, "--rules-sha256", "0" * 64), 2)
    expect(invoke(scoped, "--rules", rule_file), 2)
    drifted = stage(root, "drifted", nat_ml="let decode z = z = 1\n", nat_mli="val decode : int -> bool\n")
    expect(invoke(drifted, "--rules", rule_file, "--rules-sha256", rule_sha), 2)
    expect(invoke(drifted, "--base", scoped, "--base-rules", rule_file, "--base-rules-sha256", rule_sha),
           0, {"uncovered-primitive": 1})
    stale_file, stale_sha = policy(drifted, scoped_rule(scoped))
    expect(invoke(drifted, "--rules", stale_file, "--rules-sha256", stale_sha), 2)
    narrowed = scoped_rule(scoped)
    del narrowed["whole_file_dependencies"]["nat.mli"]
    narrow_file, narrow_sha = policy(scoped, narrowed)
    expect(invoke(scoped, "--rules", narrow_file, "--rules-sha256", narrow_sha), 2)

    manifest = base / "build.json"
    snapshot = manifest.read_bytes()
    malformed = json.loads(snapshot)
    malformed["source_inputs"][0] = malformed["source_inputs"][1]
    expect(invoke(base, "--manifest", write(root / "duplicate-source.json", json_bytes(malformed))), 2)
    expect(invoke(base, "--manifest", write(root / "duplicate-key.json", b'{"profile": "probe", "profile": "probe"}')),
           2)
    malformed["source_inputs"][0] = {"path": "../program.ml", "bytes": 0, "sha256": guard.sha(b"")}
    expect(invoke(base, "--manifest", write(root / "traversal.json", json_bytes(malformed))), 2)
    expect(invoke(base, "--base-manifest", manifest), 2)
    bad_source = stage(root, "bad-source", program_ml="let bad = (\n")
    expect(invoke(bad_source), 2)
    (base / "program.ml").write_bytes(b"stale")
    expect(invoke(base), 2)

    limit = guard.MAX_STATES
    assert len(guard.lex("program.ml", b"x " * (limit - 1)).tokens) == limit - 1
    for tokens in (limit, limit + 1):
        capped = stage(root, f"capped-{tokens}", program_ml="x " * tokens, probe_switch_ml="")
        report = expect(invoke(capped), 2)
        assert report["status"] == "capped" and report["state_count"] == limit, report
        assert report["limited_counter"] == {"edition": "subject", "counter": "source_tokens",
                                             "count": limit}, report
    lexical_refusal_cases = (
        ("first-unit-unclosed", "admission.ml", 6, {"admission_ml": "x x x x x ("}),
        ("later-unit-unclosed", "program.ml", 10,
         {"admission_ml": "let earlier = 0\n", "program_ml": "x x x x x ("}),
    )
    for label, unit, tokens, files in lexical_refusal_cases:
        subject = stage(root, label, probe_switch_ml="", **files)
        report = expect(invoke(subject), 2)
        assert report["status"] == "refused" and report["state_count"] == tokens, report
        assert report["state_counts"]["subject"]["source_tokens"] == tokens, report
        assert report["error"] == f"{unit} unclosed delimiter or probe-only marker", report
    print(json.dumps({"state_bound_cases": [limit - 1, limit, limit + 1],
                      "lexical_refusal_token_counts": [case[2] for case in lexical_refusal_cases],
                      **answer_controls, "compiler_tree_cases": tree_cases,
                      "consumer_origin_cases": consumer_cases, "generic_cases": generic_cases, "reference_cases": ref_cases, "visibility_cases": visibility_cases, "allow_list_cases": allow_cases}, sort_keys=True))
    print("PASS inherited lexical controls (18), typed full and changed controls, scope binding, refusals and cap")


def write(path, contents):
    path.write_bytes(contents)
    return path


if __name__ == "__main__":
    main()

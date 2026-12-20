"""Run the finite milestone B rule comparisons through the native file driver.

Build the ordinary subject with driver_build.py. Run this command with check
and --directory DIR. Select a negative case family with --control NAME.
For a staged native mutation, build it in a fresh directory first with
conformance.py build --control NAME --directory NEW-DIR, then check that DIR.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time
import uuid

import conformance_compare as comparison
import conformance_data as data
import conformance_order as order_cut
import conformance_subject as subjects
import driver_build
import driver_cases
import naturals_build as shared


PROJECT = data.PROJECT
HARNESS = ("CONFORMANCE.md", "conformance.py", "conformance_compare.py", "conformance_data.py",
           "conformance_order.py", "conformance_subject.py",
           "fixtures/conformance/claims.json", "fixtures/conformance/cases.jsonl",
           "natural_oracle.py", "eval_build.py", "driver_cases.py", "driver_build.py")
STAGES = ("generated", "passed_program_check", "reached", "compared", "matched", "mismatched",
          "incomplete_value_agreement", "excluded")


def harness_inputs():
    return {name: shared.sha(PROJECT / name) for name in HARNESS}


def save_lines(path, records):
    path.write_bytes(b"".join(driver_cases.compact(r) for r in records))


def reference(path):
    return {"path": str(path), "sha256": shared.sha(path)}


def count_rows(rows):
    return {stage: sum(row[stage] for row in rows) for stage in STAGES}


def recognized_outcome(value):
    return isinstance(value, str) and value in ("returned", "refused", "out_of_fuel", "tool_error")


def population(headers, captures, submitted):
    by_name = {r["name"]: r for r in captures}
    counts = Counter(submitted)
    rows = []
    observed = Counter()
    invalid, missing = [], []
    for h in headers:
        name = h["id"]
        result = by_name.get(name, {})
        compared = bool(result) and counts[name] == 1
        outcome = result.get("observed_outcome")
        if result:
            if recognized_outcome(outcome):
                observed[outcome] += 1
            elif "observed_outcome" not in result or result.get("missing_status"):
                missing.append(name)
            else:
                invalid.append(name)
        matched = compared and recognized_outcome(outcome) and result["passed"]
        rows.append({"id": name, "claim": h["claim"], "expected_outcome": h["expected_outcome"],
                     "observed_outcome": outcome, "generated": True,
                     "passed_program_check": result.get("passed_program_check", False),
                     "reached": result.get("reached", False), "compared": compared,
                     "matched": matched, "mismatched": compared and not matched,
                     "incomplete_value_agreement": result.get("incomplete_value_agreement", False),
                     "excluded": bool(h["exclusion"]), "reason": h["exclusion"] or result.get("observed_code")})
    claim_counts = {}
    for claim in sorted({r["claim"] for r in rows}):
        cohort = [r for r in rows if r["claim"] == claim]
        claim_counts[claim] = {"total": count_rows(cohort), "by_expected_outcome": {
            status: count_rows([r for r in cohort if r["expected_outcome"] == status])
            for status in sorted({r["expected_outcome"] for r in cohort})}}
    totals = count_rows(rows)
    transitions = [("generated", "passed_program_check"), ("passed_program_check", "reached"), ("reached", "compared")]
    drops = []
    for start, end in transitions:
        lost = [{"id": r["id"], "reason": r["reason"]} for r in rows if r[start] and not r[end]]
        gained = [{"id": r["id"], "reason": r["reason"]} for r in rows if r[end] and not r[start]]
        drops.append({"from": start, "to": end, "net_drop": totals[start] - totals[end],
                      "ids_lost": len(lost), "ids_gained": len(gained), "lost": lost, "gained": gained})
    largest_net = max(drops, key=lambda d: d["net_drop"])
    return {"total": totals, "by_claim": claim_counts, "by_expected_outcome": {
                s: count_rows([r for r in rows if r["expected_outcome"] == s])
                for s in sorted({r["expected_outcome"] for r in rows})},
            "observed_outcomes": dict(observed), "transitions": drops,
            "largest_drop": {key: largest_net[key] for key in ("from", "to", "net_drop", "lost")},
            "largest_net_drop": largest_net, "largest_id_loss": max(drops, key=lambda d: d["ids_lost"]),
            **({"invalid_status_ids": invalid} if invalid else {}),
            **({"missing_status_ids": missing} if missing else {}),
            "stages": rows}


def header(name, claim, case, paper, catalog, common):
    authored = paper.get(name, {})
    group = catalog["claims"][claim]
    clauses = catalog["case_clauses"][name]
    rules = {rule: {**catalog["rules"][rule], "observable_clause": clause} for rule, clause in clauses["rules"].items()}
    h = {"id": name, "claim": claim, "rules": rules, "forms": clauses["forms"],
         "nearest_wrong": group["nearest_wrong"],
         "paper": {k: v for k, v in authored.items() if k != "authored"}, "exclusion": authored.get("exclusion"),
         "expected_outcome": authored["expected_outcome"] if authored else case["expected"]["status"],
         "bindings": common}
    if case is not None:
        raw = driver_cases.source_bytes(case)
        h.update(adapted_fixture_sha256=driver_cases.checksum(driver_cases.compact(case)),
                 invocation=case["argv"], supplied_source_sha256=None if raw is None else driver_cases.checksum(raw),
                 supplied_source_bytes=None if raw is None else len(raw), expected=case["expected"],
                 source_prerequisite="missing file" if raw is None else "exact finite source bytes",
                 stdout_unwritable=bool(case.get("stdout_unwritable")),
                 decimal_request=catalog["decimal_requests"].get(name), finite_trace=catalog["finite_traces"].get(name),
                 diagnostic_token=catalog["diagnostic_tokens"].get(name))
        if "historical_source" in case:
            historic = case["historical_source"].encode("utf-8")
            h.update(historical_source_sha256=driver_cases.checksum(historic), historical_source_bytes=len(historic))
    return h


def rule_coverage(catalog, headers, captures, received):
    """Index the matched normal observations by the exact rule references in their case headers."""
    counts = Counter(received)
    results = {case["name"]: case for case in captures}
    rules = {rid: {**meta, "scope_only": rid in catalog["documentary"],
                   "documentary_reason": catalog["documentary"].get(rid), "case_ids": [],
                   "witnesses": [], "associated_controls": [], "tested_outcomes": {},
                   "reached": 0, "compared_named_cases": 0, "passed_program_check": 0}
             for rid, meta in catalog["rules"].items()}
    for header_row in headers:
        name = header_row["id"]
        result = results.get(name)
        if (counts[name] != 1 or not result or not result["passed"] or not result["reached"]
                or not recognized_outcome(result.get("observed_outcome"))):
            continue
        for rid, edge in header_row["rules"].items():
            rule = rules[rid]
            rule["case_ids"].append(name)
            rule["witnesses"].append({"case": name, "primary_claim": header_row["claim"],
                                      "observable_clause": edge["observable_clause"],
                                      "native_report_sha256": result["native_report_sha256"]})
            rule["reached"] += 1
            rule["compared_named_cases"] += 1
            rule["passed_program_check"] += int(result["passed_program_check"])
            outcome = result["observed_outcome"]
            rule["tested_outcomes"][outcome] = rule["tested_outcomes"].get(outcome, 0) + 1
    for control, target in catalog["control_targets"].items():
        rid = target.get("clause")
        if rid in rules and target["case"] in rules[rid]["case_ids"]:
            rules[rid]["associated_controls"].append(control)
    return {"rule_file_sha256": catalog["rules_file_sha256"], "catalog_sha256": data.CATALOG_SHA256,
            "contract_sha256": data.CONTRACT_SHA256, "base_head": catalog["base_head"],
            "note": "Positive witnesses are matched normal observations. Control targets have separate run receipts.",
            "control_targets": catalog["control_targets"], "rules": rules}


def observed_offset_plant(case, capture, directory, catalog, snapshot):
    # The driver plant adds exactly one to the reader's source offset.
    # Credit that displacement only in the otherwise exact refusal.
    if (not capture["reached"] or capture["native_exit"] != case["expected"]["exit"]
            or any(error["field"] not in {"at", "report_bytes", "diagnostic.byte_offset"}
                   for error in capture["errors"])):
        return False
    source = driver_cases.source_bytes(case)
    token = catalog["diagnostic_tokens"][case["id"]].encode("utf-8")
    expected = driver_cases.expected(case, source, catalog["contract_manifest_sha256"], snapshot, None)
    if source.count(token) != 1 or expected["at"]["source_offset"] != str(source.index(token)):
        return False
    expected["at"]["source_offset"] = str(source.index(token) + 1)
    raw = (directory / "stdout.bin").read_bytes()
    return (driver_cases.checksum(raw) == capture["native_report_sha256"]
            and raw == driver_cases.compact(expected))


# These three plants alter the complete result, not merely a field name.
# The expected returns use the paid prefix at each independently fixed cut.
RESULT_PLANTS = {
    "wrong-read-debit": ("paper.F-variable", "trace.event", 0),
    "wrong-debit": ("paper.F-none-one-less", "trace.invoice", 0),
    "wrong-cause": ("paper.P-unknown-flag", "code", 3),
}


def observed_result_plant(control, case, capture, directory, catalog, snapshot):
    name, field, exit_code = RESULT_PLANTS[control]
    if (case["id"] != name or catalog["control_targets"][control]["field"] != field
            or capture["native_exit"] != exit_code or not capture["reached"]
            or any(error["field"] in {"report", "streams"} for error in capture["errors"])):
        return False
    expected = driver_cases.expected(case, driver_cases.source_bytes(case),
                                     catalog["contract_manifest_sha256"], snapshot, None)
    if control == "wrong-cause":
        expected["code"] = "invoke.arguments.duplicate_flag"
    else:
        value = ({"id": "0", "kind": "natural", "decimal": "4"} if control == "wrong-read-debit"
                 else {"id": "0", "kind": "none"})
        expected.update(status="returned", code="value.returned", invoice=None, facts={},
                        at={"definition_index": None, "expr_path": None, "source_offset": None},
                        value={"root": "0", "nodes": [value]})
    raw = (directory / "stdout.bin").read_bytes()
    return (driver_cases.checksum(raw) == capture["native_report_sha256"]
            and raw == driver_cases.compact(expected))


# Each entry fixes the target and the full native roster for one plant.
REMAINING_NATIVE_PLANTS = {
    "wrong-call-debit": ("trace.event", ("paper.F-call",)),
    "argument-order": ("trace.path", ("trace.argument-order",)),
    "tuple-order": ("value", ("paper.R-order-a",)),
    "wrong-sum": ("decimal.value", ("paper.R-wide-add-carry", "trace.carry-one-short")),
    "wrong-product": ("decimal.value", ("paper.R-wide-product",)),
}


def observed_native_plant(control, selected, captures, folder, catalog, snapshot):
    field, names = REMAINING_NATIVE_PLANTS[control]
    target = catalog["control_targets"][control]
    if (target["field"] != field or target["case"] != names[0]
            or tuple(case["id"] for case in selected) != names
            or tuple(capture["name"] for capture in captures) != names):
        return False
    for pos, (case, capture) in enumerate(zip(selected, captures)):
        if (capture["native_exit"] != case["expected"]["exit"] or not capture["reached"]
                or any(error["field"] in {"report", "streams"} for error in capture["errors"])):
            return False
        expected = driver_cases.expected(case, driver_cases.source_bytes(case),
                                         catalog["contract_manifest_sha256"], snapshot, None)
        if control in ("wrong-call-debit", "argument-order"):
            # Free call enters id and stops at its root read. Right-first
            # ordering spends three ticks, then stops at the left read.
            site = (("1", [], "28") if control == "wrong-call-debit" else ("0", ["0", "0"], "20"))
            expected.update(at=dict(zip(("definition_index", "expr_path", "source_offset"), site)),
                            invoice={"A": "0", "R": "0", "T": "0", "W": "1", "total": "1"},
                            facts={"event": "variable", "failed_operation_debit": "0"})
        elif control == "tuple-order":
            # Serialized children receive IDs in their new encounter order.
            expected["value"] = {"root": "0", "nodes": [
                {"id": "0", "kind": "tuple", "fields": ["1", "2"]},
                {"id": "1", "kind": "natural", "decimal": "2"},
                {"id": "2", "kind": "natural", "decimal": "1"}]}
        elif pos == 0:
            # The arithmetic tariff is quoted before the changed constructor.
            value = "18446744073709551614" if control == "wrong-sum" else "36893488147419103232"
            expected["value"] = {"root": "0", "nodes": [{"id": "0", "kind": "natural", "decimal": value}]}
        # For wrong-sum's companion the unchanged quote still stops before construction.
        raw = (folder / str(pos) / "stdout.bin").read_bytes()
        if (driver_cases.checksum(raw) != capture["native_report_sha256"]
                or raw != driver_cases.compact(expected)):
            return False
    return True


def observed_evidence_plant(control, selected, captures, folder, catalog, snapshot, other_source):
    target = catalog["control_targets"][control]
    if len(selected) != 1 or len(captures) != 1 or selected[0]["id"] != target["case"]:
        return False
    case, capture = selected[0], captures[0]
    if (capture["native_exit"] != case["expected"]["exit"] or not capture["reached"]
            or any(error["field"] in {"report", "streams"} for error in capture["errors"])):
        return False
    expected = driver_cases.compact(driver_cases.expected(
        case, driver_cases.source_bytes(case), catalog["contract_manifest_sha256"], snapshot, None))
    raw = (folder / "0" / "stdout.bin").read_bytes()
    candidate = (folder / "0" / "candidate.bin").read_bytes()
    # Apply the harness's named transform only to a complete, exact native control.
    return (raw == expected and driver_cases.checksum(raw) == capture["native_report_sha256"]
            and driver_cases.checksum(candidate) == capture["candidate_sha256"]
            and candidate == comparison.altered(expected, control, other_source))


def control_observation(target, captures, roster, offset_observed=False, result_observed=None):
    if target.get("boundary") == "roster":
        field = target["field"]
        evidence = roster["errors"] if field == "zero compared count" else roster[field]
        detected = field in evidence if field == "zero compared count" else bool(evidence)
        valid = not roster["passed"]
    else:
        observed = [c for c in captures if c["name"] == target["case"]]
        evidence = [e for e in observed[0]["errors"] if e["field"] == target["field"]] if len(observed) == 1 else []
        valid = (roster["passed"] and len(observed) == 1
                 and all(error["field"] != "report" for error in observed[0]["errors"]))
        verified = offset_observed if target["field"] == "diagnostic.byte_offset" else result_observed
        detected = bool(evidence) and verified is True
    verdict = "named_detector_met" if valid and detected else "named_detector_not_met"
    return {"schema": "loom-b-control-observation/2", "target": target, "detected": detected,
            "evidence": evidence, "verdict": verdict}


def check(core, args, directory, env, journal, result, module, suite):
    catalog, cases, paper, claims, original = suite
    control = args.control
    variant = control if control in ("wrong-cause", "wrong-offset") else "normal"
    if control in order_cut.CONTROLS:
        return order_cut.check(core, args, directory, env, journal, result, module,
                               cases[order_cut.PREFIX], catalog["contract_manifest_sha256"], data.BASE_SNAPSHOT)
    exe, rec = module.verify(directory, variant, result)
    if control not in subjects.MUTATIONS and variant == "normal":
        data.require(rec["snapshot_sha256"] == data.BASE_SNAPSHOT, "normal subject differs from the committed snapshot")
    selected_names = list(cases) if control == "normal" else catalog["controls"][control]
    generated = list(claims) if control == "normal" else selected_names
    folder = directory / ("conformance-" + control + "-" + uuid.uuid4().hex)
    folder.mkdir()
    (folder / "paper-original.jsonl").write_bytes(original)
    save_lines(folder / "selected.jsonl", [cases[n] for n in selected_names])
    common = {"rule_file_sha256": catalog["rules_file_sha256"], "design_sha256": catalog["design_file_sha256"],
              "claims_sha256": data.CATALOG_SHA256, "conformance_contract_sha256": data.CONTRACT_SHA256,
              "paper_fixture_sha256": catalog["paper_sha256"], "new_fixtures_sha256": catalog["new_fixtures_sha256"],
              "committed_driver_fixtures_sha256": catalog["driver_fixtures_sha256"],
              "oracle_sha256": catalog["oracle_sha256"], "base_head": catalog["base_head"],
              "contract_manifest_sha256": driver_build.PAPER_SHA256, "snapshot_sha256": rec["snapshot_sha256"],
              "executable_sha256": rec["executable_sha256"], "profile": catalog["profile"], "meter": catalog["meter"],
              "schema": "loom-b-report/1-candidate"}
    headers = [header(n, claims[n], cases.get(n), paper, catalog, common) for n in generated]
    save_lines(folder / "case-headers.jsonl", headers)
    selected = [cases[n] for n in selected_names]
    answers, oracle = comparison.decimal_answers(core, folder, selected, catalog, env, journal)
    other_source = driver_cases.source_bytes(cases["source.refusal-b"])
    captures = []
    for pos, case in enumerate(selected):
        captures.append(comparison.compare_case(core, exe, folder / str(pos), case, control, env, journal,
                                               rec["snapshot_sha256"], catalog, paper, answers, other_source))
        # compare_case projects both absent and explicit null to None. Consult only
        # the bound native bytes in that ambiguous case, never an altered candidate.
        capture = captures[-1]
        if capture["observed_outcome"] is None:
            stream = "stderr.bin" if case.get("stdout_unwritable") else "stdout.bin"
            raw = (folder / str(pos) / stream).read_bytes()
            data.require(driver_cases.checksum(raw) == capture["native_report_sha256"], "native report changed")
            if "status" not in comparison.observe(raw):
                capture["missing_status"] = True
    submitted = [r["name"] for r in captures]
    if control == "missing-id":
        submitted = submitted[:-1]
    elif control == "duplicate-id":
        submitted = [*submitted, submitted[0]]
    by_id = {r["name"]: r for r in captures}
    save_lines(folder / "submitted.jsonl", [{"id": n, "native_pid": by_id[n]["native_pid"],
                                             "candidate_sha256": by_id[n]["candidate_sha256"]} for n in submitted])
    transport = data.json_lines((folder / "submitted.jsonl").read_bytes())
    for row in transport:
        original = by_id.get(row["id"])
        data.require(original is not None and row["native_pid"] == original["native_pid"]
                     and row["candidate_sha256"] == original["candidate_sha256"], "unbound submitted observation")
    received = [r["id"] for r in transport]
    counts = Counter(received)
    roster_errors = []
    if not selected_names:
        roster_errors.append("zero compared count")
    missing = [n for n in selected_names if n not in counts]
    duplicate = [n for n, count in counts.items() if count > 1]
    unexpected = sorted(counts.keys() - set(selected_names))
    if missing or duplicate or unexpected or received != selected_names:
        roster_errors.append("missing, duplicate, unexpected or out-of-order compared IDs")
    populations = population(headers, captures, received)
    empty_claims = [n for n, c in populations["by_claim"].items()
                    if not c["total"]["reached"] or not c["total"]["compared"]]
    if control == "normal" and empty_claims:
        roster_errors.append("claim with zero reached or compared cases")
    roster = {"expected": selected_names, "received": received, "missing": missing, "duplicate": duplicate,
              "unexpected": unexpected, "checks": 1, "passed": not roster_errors, "errors": roster_errors}
    core.save(folder / "ROSTER.json", roster)
    core.save(folder / "POPULATIONS.json", populations)
    if control == "normal":
        core.save(folder / "RULE-COVERAGE.json", rule_coverage(catalog, headers, captures, received))
    else:
        offset_observed = (control == "wrong-offset" and len(captures) == 1
                           and observed_offset_plant(selected[0], captures[0], folder / "0",
                                                     catalog, rec["snapshot_sha256"]))
        result_observed = None
        if control in RESULT_PLANTS:
            result_observed = (len(captures) == 1
                               and observed_result_plant(control, selected[0], captures[0], folder / "0",
                                                         catalog, rec["snapshot_sha256"]))
        elif control in REMAINING_NATIVE_PLANTS:
            result_observed = observed_native_plant(control, selected, captures, folder,
                                                    catalog, rec["snapshot_sha256"])
        elif control in comparison.EVIDENCE_CONTROLS:
            result_observed = observed_evidence_plant(control, selected, captures, folder, catalog,
                                                      rec["snapshot_sha256"], other_source)
        observation = control_observation(catalog["control_targets"][control], captures, roster,
                                          offset_observed, result_observed)
        core.save(folder / "CONTROL-OBSERVATION.json", observation)
        result["control_verdict"] = observation["verdict"]
    totals = populations["total"]
    summary = {"selected": len(selected_names), "compared": totals["compared"], "passed": totals["matched"],
               "failed": totals["mismatched"], "captured": len(captures), "roster_passed": roster["passed"],
               "roster_errors": roster_errors, "zero_population_claims": empty_claims, "cases": captures}
    core.save(folder / "COMPARISON.json", summary)
    result.update(variant=variant, control=control, executable_sha256=rec["executable_sha256"],
                  build_snapshot_sha256=rec["snapshot_sha256"], contract_manifest_sha256=driver_build.PAPER_SHA256,
                  oracle=oracle, comparison=summary, populations=populations["total"],
                  data_files={p.name: reference(p) for p in sorted(folder.iterdir()) if p.is_file()})
    module.verify(directory, variant, result)
    if args.require_control_detector:
        return 0 if observation["verdict"] == "named_detector_met" else 1
    # Keep every genuine mismatch even when a later case stops on fuel or a transport control drops a row.
    if not selected_names:
        return 2
    return int(bool(roster_errors) or totals["mismatched"] > 0 or any(not case["passed"] for case in captures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    parser.add_argument("--control", default="normal")
    parser.add_argument("--require-control-detector", action="store_true",
                        help="for a negative check, exit 0 only when the named detector was observed")
    parser.add_argument("--directory", required=True)
    parser.add_argument("--contract-manifest", type=Path, default=driver_build.PAPER)
    parser.add_argument("--wait-seconds", type=int, default=600)
    args = parser.parse_args()
    if args.require_control_detector and (args.action != "check" or args.control in ("normal", order_cut.BASELINE)):
        parser.error("--require-control-detector requires a negative check")
    if args.wait_seconds < 0:
        parser.error("wait seconds must be nonnegative")
    core = shared.load_helper()
    directory = core.checked_directory(args.directory)
    journal = []
    result = {"action": args.action, "start_utc": core.utc(), "directory": str(directory), "jobs": 1,
              "jobs_reason": "ordered native module dependencies and serial CLI observations under the shared slot"}
    start = time.perf_counter()
    exit_code = 2
    try:
        building = args.action == "build"
        if building:
            data.require(args.control in subjects.MUTATIONS, "use driver_build.py for the committed build")
            directory.mkdir(parents=True, exist_ok=False)
        else:
            data.require((directory / "DRIVER-BUILD.json").is_file(), "an existing driver build is required")
        env = core.private_environment(directory)
        with shared.held_slots(core, ("build", "run") if building else ("run",), journal, args.wait_seconds):
            suite = data.load_suite(args.contract_manifest)
            data.require(args.control == "normal" or args.control in suite[0]["controls"]
                         or args.control in order_cut.CONTROLS, "unknown control")
            module = subjects.subject(directory, args.control, create=building)
            result.update(control=args.control, harness_bindings=harness_inputs(), source_bindings=module.inputs(),
                          paper_members=driver_build.verified_paper(args.contract_manifest), environment=env,
                          ocamlopt_sha256=shared.sha(core.OCAMLOPT), python_version=sys.version)
            if building:
                result["kind"] = "clean"
                exit_code = module.build(core, directory, env, result, journal)
            else:
                exit_code = check(core, args, directory, env, journal, result, module, suite)
            data.require(result["harness_bindings"] == harness_inputs() and result["source_bindings"] == module.inputs(),
                         "inputs changed during conformance command")
            data.load_suite(args.contract_manifest)
    except Exception as error:
        exit_code = 2
        result["error"] = type(error).__name__ + ": " + str(error)
    finally:
        result.update(exit_code=exit_code, end_utc=core.utc(), wall_seconds=time.perf_counter() - start, journal=journal)
        if directory.is_dir():
            logs = directory / "logs"
            logs.mkdir(exist_ok=True)
            log = logs / ("conformance-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f") + ".json")
            core.save(log, result)
            result["log"] = str(log)
        public = {k: v for k, v in result.items() if k not in ("journal", "environment", "comparison")}
        if "comparison" in result:
            public["comparison"] = {k: v for k, v in result["comparison"].items() if k != "cases"}
            public["failed_cases"] = [{"name": c["name"], "errors": c["errors"]}
                                      for c in result["comparison"]["cases"] if not c["passed"]]
        print(json.dumps(public, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

"""Supplemental cuts for written order, outside the frozen 90-row inventory."""
import uuid

import driver_cases


BASELINE = "inner-order-baseline"
NEGATIVE = "inner-argument-order"
CONTROLS = (BASELINE, NEGATIVE)
SOURCE = "def main[x]=sub[add[x,1],2]"
PREFIX = "trace.argument-order"


def cut(base, reversed_order=False):
    if base["id"] != PREFIX or base["source"] != SOURCE or base["argv"][-2:] != ["--fuel", "3"]:
        raise ValueError("inner order cut needs the original argument-order fixture")
    # After entry and one child, a second child is unaffordable. Its
    # uncommitted invoice is structural: only one unit of work.
    index, symbol, event = (0, "x", "variable") if reversed_order else (1, "1", "literal")
    child_offset = SOURCE.encode().index(("[x," if index == 0 else ",1]").encode()) + 1
    if SOURCE[child_offset] != symbol:
        raise ValueError("inner order cut has moved")
    expected = dict(base["expected"], balance=["2", "2", "0"],
                    at=["0", ["0", str(index)], str(child_offset)],
                    invoice={"A": "0", "R": "0", "T": "0", "W": "1", "total": "1"},
                    facts={"event": event, "failed_operation_debit": "0"})
    return dict(base, id=PREFIX + ".inner-cut", argv=[*base["argv"][:-1], "2"], expected=expected)


def classify(prefix, cut_result, alternate_errors):
    if not prefix["passed"]:
        return "invalid_prefix"
    fields = {error["field"] for error in cut_result["errors"]}
    if fields == {"at", "facts", "report_bytes"} and not alternate_errors:
        return "named_detector_met"
    return "named_detector_not_met"


def check(core, args, directory, env, journal, result, module, base, contract, snapshot_pin):
    exe, rec = module.verify(directory, "normal", result)
    snapshot = rec["snapshot_sha256"]
    if args.control == BASELINE and snapshot != snapshot_pin:
        raise ValueError("normal subject differs from the committed snapshot")
    folder = directory / ("conformance-" + args.control + "-" + uuid.uuid4().hex)
    folder.mkdir()
    cases = [base, cut(base)]
    prefix, inner = [driver_cases.run(core, exe, folder / str(index), case, "normal",
                                    env, journal, contract, snapshot)
                     for index, case in enumerate(cases)]
    alternate = cut(base, reversed_order=True)
    path = folder / "1"
    observed = (path / "stdout.bin").read_bytes()
    alternate_errors, _ = driver_cases.compare(alternate, driver_cases.source_bytes(alternate),
                                               observed, inner["native_exit"], contract, snapshot,
                                               path / "program.loom")
    verdict = classify(prefix, inner, alternate_errors)
    summary = {"schema": "loom-b-inner-order-cut/1", "section": "supplemental; not in the 90-row census",
               "cases": [prefix, inner], "ordered_cut": cases[1], "reversed_cut": alternate,
               "detector_verdict": verdict, "alternate_errors": alternate_errors}
    note = folder / "ORDER-CUT.json"
    core.save(note, summary)
    result.update(order_cut=summary, executable_sha256=rec["executable_sha256"],
                  build_snapshot_sha256=snapshot, data_files={note.name: {
                      "path": str(note), "sha256": driver_cases.checksum(note.read_bytes())}})
    module.verify(directory, "normal", result)
    if args.control == BASELINE:
        return 0 if prefix["passed"] and inner["passed"] else 1
    # Preserve the generic negative exit; unexpected evidence is not a
    # successful detection. The opt-in verdict uses success for verification.
    if verdict != "named_detector_met":
        return 2
    return 0 if args.require_control_detector else 1

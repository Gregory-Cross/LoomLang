"""Replay the 0080 controls against a pinned checkout (legacy or patched).

The constructed driver and observer captures are author test inputs, not
native observations. The optional product entry points are in REPORT.md.
"""
from argparse import ArgumentParser
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

parser = ArgumentParser(description=__doc__)
parser.add_argument("repo", type=Path)
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--legacy", action="store_true")
mode.add_argument("--prior", action="store_true")
args = parser.parse_args()
repo = args.repo.resolve()
sys.path.insert(0, str(repo / "compiler"))

import conformance as con
import conformance_compare as comp
import conformance_data as data
import driver_cases as drv


def jsonfile(path):
    return json.loads(path.read_bytes())


def load_cases(path):
    return {r["id"]: r for r in data.json_lines(path.read_bytes())}


def refused(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("the planted input passed")


cases = load_cases(data.EXTRA)
committed = load_cases(data.PROJECT / "fixtures/driver/cases.jsonl")
catalog = jsonfile(data.CATALOG)
contract = catalog["contract_manifest_sha256"]
snapshot = data.BASE_SNAPSHOT

# F1. The fuel-three report cannot expose a permutation of only the two
# equal-paid inner operand reads. At fuel two the unpaid identity differs.
base = cases["trace.argument-order"]
raw = drv.source_bytes(base)
prefix = drv.expected(base, raw, contract, snapshot, None)
trace = catalog["finite_traces"][base["id"]]
swapped = dict(trace, paid=[trace["paid"][0], *reversed(trace["paid"][1:])])
assert comp.projection(base, None, prefix, 2, None, trace, None) == []
assert comp.projection(base, None, prefix, 2, None, swapped, None) == []
if args.legacy:
    assert [c for c in cases.values() if c.get("source") == base["source"]] == [base]
    print("F1 legacy: transposing inner paid events still passes; no fuel-two fixture")
else:
    import conformance_order as cut
    import conformance_subject as subjects

    want, mutant = cut.cut(base), cut.cut(base, reversed_order=True)
    assert want["expected"]["at"] == ["0", ["0", "1"], "22"]
    assert mutant["expected"]["at"] == ["0", ["0", "0"], "20"]
    positive = drv.compact(drv.expected(want, raw, contract, snapshot, None))
    otherwise = drv.compact(drv.expected(mutant, raw, contract, snapshot, None))
    passed, _ = drv.compare(want, raw, positive, 2, contract, snapshot, "program.loom")
    failed, _ = drv.compare(want, raw, otherwise, 2, contract, snapshot, "program.loom")
    alt, _ = drv.compare(mutant, raw, otherwise, 2, contract, snapshot, "program.loom")
    assert not passed and {r["field"] for r in failed} == {"at", "facts", "report_bytes"} and not alt
    assert cut.classify({"passed": True}, {"errors": failed}, alt) == "named_detector_met"
    assert cut.classify({"passed": True}, {"errors": passed}, [{"field": "at"}]) == "named_detector_not_met"
    assert cut.classify({"passed": False}, {"errors": failed}, alt) == "invalid_prefix"
    assert cut.classify({"passed": True}, {"errors": [*failed, {"field": "streams"}]}, alt) == "named_detector_not_met"
    with TemporaryDirectory() as directory:
        target = Path(directory) / "order"
        subjects.subject(target, cut.NEGATIVE, create=True)
        subjects.subject(target, cut.NEGATIVE, create=False)
        assert (target.with_name("order-sources") / "src" / "eval.ml").read_text().count(subjects.AT_INNER_ADD) == 3
    print("F1 patched: same fuel-three projection still passes; fuel-two plant fails exact site and event")

# F2. Equal net drops but different numbers of lost IDs.
headers = [{"id": name, "claim": "one", "expected_outcome": "returned", "exclusion": None}
           for name in "abcd"]
population_captures = [{"name": name, "passed": True, "observed_outcome": "returned",
                        "passed_program_check": name != "a", "reached": name in "ab",
                        "observed_code": "fixture-" + name} for name in "abcd"]
report = con.population(headers, population_captures, list("abcd"))
assert report["largest_drop"]["from"] == "generated"
if args.legacy:
    assert "largest_id_loss" not in report
    print("F2 legacy: largest_drop lists one ID and masks a two-ID loss")
else:
    assert report["largest_net_drop"]["from"] == "generated"
    lost = report["largest_id_loss"]
    assert (lost["from"], lost["to"], lost["ids_lost"], lost["ids_gained"], lost["net_drop"]) == (
        "passed_program_check", "reached", 2, 1, 1)
    assert [row["id"] for row in lost["lost"]] == ["c", "d"]
    assert [row["id"] for row in lost["gained"]] == ["a"]
    assert all(row["net_drop"] == row["ids_lost"] - row["ids_gained"] for row in report["transitions"])
    print("F2 patched: both maxima reported; lost c,d and gained a")

# F3. Substitute only the child-process capture. Use the actual driver
# compare, projection, population, control observation and harness exit.
name = "trace.renamed-offset"
case = cases[name]
gold = drv.expected(case, drv.source_bytes(case), contract, snapshot, None)
assert gold["at"]["source_offset"] == "20" and case["expected"]["exit"] == 3
offset = deepcopy(gold)
offset["at"]["source_offset"] = "21"


class Core:
    payload = b""
    exit_code = 3
    stderr = b""

    @staticmethod
    def save(path, obj):
        path.write_bytes(drv.compact(obj))

    def launch(self, cmd, folder, env, journal):
        (folder / "stdout.bin").write_bytes(self.payload)
        (folder / "stderr.bin").write_bytes(self.stderr)
        self.save(folder / "process.json", {"exit": self.exit_code, "pid": 1,
                                             "argv": [str(arg) for arg in cmd[5:]]})
        return {"exit_code": self.exit_code, "stdout": b"", "stderr": b""}


class Subject:
    @staticmethod
    def verify(directory, variant, result):
        return "not-run", {"snapshot_sha256": snapshot, "executable_sha256": "not-run"}


def attempt(payload, strict=False, exit_code=3, stderr=b""):
    core = Core()
    core.payload = payload
    core.exit_code = exit_code
    core.stderr = stderr
    suite = catalog, dict(cases, **{"source.refusal-b": committed["source.refusal-b"]}), {}, {name: "pre-run"}, b""
    with TemporaryDirectory() as directory:
        d = Path(directory)
        status = con.check(core, SimpleNamespace(control="wrong-offset", require_control_detector=strict),
                           d, {}, [], {}, Subject, suite)
        rec, = d.glob("*/CONTROL-OBSERVATION.json")
        return status, jsonfile(rec)


def changed(value):
    report = deepcopy(gold)
    report["at"]["source_offset"] = value
    return drv.compact(report)


unrelated = deepcopy(offset)
unrelated["facts"]["code_point"] = "36"
missing = deepcopy(gold)
del missing["at"]["source_offset"]
rows = [
    ("intact", drv.compact(gold), 3, b"", False, False, 0),
    ("valid +1", drv.compact(offset), 3, b"", True, True, 1),
    ("exit only", drv.compact(gold), 1, b"", False, False, 1),
    ("empty", b"", 1, b"", True, False, 1),
    ("empty correct exit", b"", 3, b"", True, False, 1),
    ("malformed JSON", b"{", 3, b"", True, False, 1),
    ("null offset", changed(None), 3, b"", True, False, 1),
    ("missing offset", drv.compact(missing), 3, b"", True, False, 1),
    ("noncanonical offset", changed("021"), 3, b"", True, False, 1),
    ("wrong displacement", changed("22"), 3, b"", True, False, 1),
    ("unrelated field", drv.compact(unrelated), 3, b"", True, False, 1),
    ("extra stream", drv.compact(offset), 3, b"stray", True, False, 1),
    ("wrong exit with +1", drv.compact(offset), 1, b"", True, False, 1),
    ("extra raw byte", drv.compact(offset) + b" ", 3, b"", True, False, 1),
]
for label, raw, exit_code, stderr, prior, revised, default in rows:
    actual, _ = attempt(raw, exit_code=exit_code, stderr=stderr)
    assert actual == default, (label, actual, default)
    if not args.legacy:
        credited = prior if args.prior else revised
        status, note = attempt(raw, strict=True, exit_code=exit_code, stderr=stderr)
        assert status == (0 if credited else 1), (label, status, note)
        assert note["verdict"] == ("named_detector_met" if credited else "named_detector_not_met")
        print(f"F3 {label}: default={actual}, opt-in={status}, {note['verdict']}")
if args.legacy:
    print("F3 pin: all 14 default outcomes matched")

# F4. The probe must establish the missing-path premise independently of
# synthetic subject output, and the report must not credit that output's prose.
missing = committed["paper.T-source-io"]


class FakeOpen:
    def __init__(self, create):
        self.create = create

    def launch(self, command, directory, env, journal):
        argv = [str(x) for x in command[5:]]
        path = Path(argv[argv.index("--program") + 1])
        if self.create:
            path.touch(exist_ok=False)
        invented = str(path) + ": arbitrary substitute diagnostic text"
        raw = drv.compact(drv.expected(missing, None, contract, snapshot, invented))
        (directory / "stdout.bin").write_bytes(raw)
        (directory / "stderr.bin").write_bytes(b"")
        (directory / "process.json").write_bytes(drv.compact({"argv": argv, "pid": 1, "exit": 4}))
        return {"exit_code": 4, "stdout": b"", "stderr": b""}


with TemporaryDirectory() as directory:
    def run(path, create):
        return drv.run(FakeOpen(create), "not-run", Path(directory) / path,
                       missing, "normal", {}, [], contract, snapshot)
    healthy = run("absent", False)
    assert healthy["passed"]
    if args.legacy:
        assert "diagnostic_scope" not in healthy and run("created-by-fake", True)["passed"]
        print("F4 legacy: arbitrary path-bearing prose passes and an untrue absence premise was not checked")
    else:
        scope = healthy["diagnostic_scope"]
        assert scope["fixture_open_before"] == scope["fixture_open_after"] == "ENOENT"
        assert not scope["subject_error_category_verified"] and not scope["subject_error_prose_verified"]
        refused(run, "created-by-fake", True)
        print("F4 patched: false premise refused; arbitrary prose explicitly unverified")

# F5. Exact mates remain the frozen exhibits, not fabricated ordinary runs.
b3 = repo / "compiler/m2/frozen/A1/batch-B"
names = ("CV1b", "CVmiss")
for name in names:
    assert not (b3 / "offers" / (name + "-ordinary.json")).is_file()
    assert (b3 / "offers" / (name + "-linked-exact.json")).is_file()
assert jsonfile(b3 / "offers/G20-ordinary.json")["selection"] == ["d1", "n0", 1]
if args.legacy:
    assert not (repo / "compiler/m2/check_ordinary_visits.py").is_file()
    print("F5 legacy: exact controls exist; neither selected ordinary contrast is covered")
else:
    def load_module(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    visits = load_module("ordinary_visits", repo / "compiler/m2/check_ordinary_visits.py")
    for name in names:
        _, start = visits.fixture(name)
        raw = (b3 / "streams" / (name + "-linked-exact.jsonl")).read_bytes()
        records = [json.loads(p) for p in raw.splitlines()]
        for r in records:
            r["observer"] = "ordinary"
        last = records[-1]["projection"]
        for field in ("available", "selected_debit"):
            del last[field]
        s = lambda rows: b"".join(drv.compact(r) for r in rows)
        assert visits.check_capture(name, start, s(records), b"", 0) == visits.PUBLIC
        for field in ("available", "selected_debit"):
            leak = deepcopy(records)
            leak[-1]["projection"][field] = [0, 0]
            refused(visits.check_capture, name, start, s(leak), b"", 0)
        marker = deepcopy(records)
        marker[1]["start_context"]["selection"][-1] = 4
        refused(visits.check_capture, name, start, s(marker), b"", 0)
    print("F5 patched: 2 synthetic returns pass, 4 field leaks and 2 marker substitutions refused")

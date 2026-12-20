"""Desk replay: replace child process captures, not the comparator."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

repo, arm = Path(sys.argv[1]).resolve(), sys.argv[2]
assert arm in {"R1", "R2"}
sys.path.insert(0, str(repo / "compiler"))
import conformance as con
import conformance_data as data
import conformance_subject as subjects
import driver_build
import driver_cases as drv

catalog = json.loads(data.CATALOG.read_bytes())
cases = {r["id"]: r for r in data.json_lines((data.PROJECT / driver_build.FIXTURES).read_bytes())}
contract, snapshot = catalog["contract_manifest_sha256"], data.BASE_SNAPSHOT


class SyntheticProcess:
    def __init__(self, payload, exit_code, stderr):
        self.payload, self.exit_code, self.stderr = payload, exit_code, stderr

    @staticmethod
    def save(path, record):
        path.write_bytes(drv.compact(record))

    def launch(self, cmd, folder, env, journal):
        (folder / "stdout.bin").write_bytes(self.payload)
        (folder / "stderr.bin").write_bytes(self.stderr)
        self.save(folder / "process.json", {"exit": self.exit_code, "pid": 17,
                                             "argv": [str(arg) for arg in cmd[5:]]})
        return {"exit_code": self.exit_code, "stdout": b"", "stderr": b""}


class SubjectReceipt:
    @staticmethod
    def verify(directory, variant, result):
        return "synthetic-child", {"snapshot_sha256": snapshot, "executable_sha256": "not-run"}


def run(control, what, report, child_exit, strict, stderr=b""):
    name = catalog["control_targets"][control]["case"]
    core = SyntheticProcess(report if isinstance(report, bytes) else drv.compact(report), child_exit, stderr)
    suite = catalog, cases, {}, {name: "pre-run"}, b""
    with TemporaryDirectory() as directory:
        root = Path(directory)
        status = con.check(core, SimpleNamespace(control=control, require_control_detector=strict),
                           root, {}, [], {}, SubjectReceipt, suite)
        verdict = json.loads(next(root.glob("*/CONTROL-OBSERVATION.json")).read_bytes())
        selected = json.loads(next(root.glob("*/COMPARISON.json")).read_bytes())["cases"][0]
    assert selected["name"] == name, (control, what)
    return status, verdict, selected


def expected(name):
    case = cases[name]
    return drv.expected(case, drv.source_bytes(case), contract, snapshot, None)


def set_path(record, path, value):
    output = deepcopy(record)
    target = output
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return output


for control, case, comparison_case, paid, remain in (
        ("wrong-read-debit", "paper.F-variable", "paper.R-identity", "1", "0"),
        ("wrong-debit", "paper.F-none-one-less", "paper.R-wrong-kind-none", "3", "2")):
    prefix = expected(case)
    good = expected(comparison_case)
    for key in ("source_sha256", "source_bytes", "entry", "input", "limits"):
        assert good[key] == prefix[key]
    assert prefix["execution"]["used"] == paid and prefix["execution"]["remaining"] == remain
    good["execution"] = dict(prefix["execution"])
    assert good["status"] == "returned" and good["invoice"] is None and good["facts"] == {}
    with TemporaryDirectory() as directory:
        build = Path(directory) / "fake-build"
        staged = Path(directory) / "fake-build-sources"
        subjects.subject(build, control, create=True)
        path, edits = subjects.MUTATIONS[control]
        source = (repo / "compiler" / path).read_text()
        for old, new in edits:
            assert source.count(old) == 1
            source = source.replace(old, new)
        assert (staged / path).read_text() == source
    rows = [
        ("intended, complete return", good, 0, b"", False, True, 1),
        ("intact input outcome", prefix, 2, b"", False, False, 0),
        ("absent report", b"", 0, b"", False, False, 1),
        ("same-boundary stray old event", set_path(good, ("facts", "event"), "return"), 0, b"",
         control == "wrong-read-debit", False, 1),
        ("same-boundary stray old invoice", set_path(good, ("invoice",), {"total": "0"}), 0, b"",
         control == "wrong-debit", False, 1),
        ("wrong returned value", set_path(good, ("value",), None), 0, b"", False, False, 1),
        ("wrong paid prefix", set_path(good, ("execution", "remaining"), "9"), 0, b"", False, False, 1),
        ("wrong channel", good, 0, b"stray", False, False, 1),
        ("wrong child exit", good, 2, b"", False, False, 1),
    ]
    for what, report, child_exit, err, old, new, default in rows:
        status, verdict, selected = run(control, what, report, child_exit, True, err)
        wanted = old if arm == "R1" else new
        assert status == (0 if wanted else 1), (control, what, status, verdict)
        assert verdict["verdict"] == ("named_detector_met" if wanted else "named_detector_not_met")
        if what == "intended, complete return":
            assert selected["reached"] and len(verdict["evidence"]) == 1
            assert verdict["evidence"][0]["field"] == catalog["control_targets"][control]["field"]
            assert verdict["evidence"][0]["actual"] is None
        assert run(control, what, report, child_exit, False, err)[0] == default
        print(f"{arm} {control} {what}: opt-in={status}; default={default}")

control = "wrong-cause"
normal = expected("paper.P-unknown-flag")
named = set_path(normal, ("code",), "invoke.arguments.duplicate_flag")
path, before, after = driver_build.PLANTS[control]
assert (repo / "compiler/src" / path).read_text().count(before) == 1
assert after.split('"')[1] in named["code"]
for what, report, child_exit, stderr, old, new, default in (
        ("intended alternate refusal", named, 3, b"", True, True, 1),
        ("JSON false code", set_path(normal, ("code",), False), 3, b"", True, False, 1),
        ("same-boundary wrong string", set_path(normal, ("code",), "invoke.arguments.other"), 3, b"", True, False, 1),
        ("correct code, wrong token", set_path(named, ("facts", "token"), "--else"), 3, b"", True, False, 1),
        ("correct code, dirty channel", named, 3, b"stray", True, False, 1),
        ("correct code, wrong exit", named, 1, b"", True, False, 1),
        ("absent report", b"", 3, b"", False, False, 1),
        ("intact refusal", normal, 3, b"", False, False, 0)):
    status, verdict, selected = run(control, what, report, child_exit, True, stderr)
    wanted = old if arm == "R1" else new
    assert status == (0 if wanted else 1), (control, what, status, verdict)
    assert verdict["verdict"] == ("named_detector_met" if wanted else "named_detector_not_met")
    if what == "JSON false code":
        assert not selected["reached"] and verdict["evidence"][0]["actual"] is False
    assert run(control, what, report, child_exit, False, stderr)[0] == default
    print(f"{arm} {control} {what}: opt-in={status}; default={default}")

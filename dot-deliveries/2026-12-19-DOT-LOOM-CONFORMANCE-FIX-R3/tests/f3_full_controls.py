"""Test the full F3 check path using synthetic launches; run the real decimal oracle."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

repo, version = Path(sys.argv[1]).resolve(), sys.argv[2]
assert version in {"R2", "R3"}
sys.path.insert(0, str(repo / "compiler"))
import conformance as con
import conformance_compare as comp
import conformance_data as data
import conformance_subject as subjects
import driver_build
import driver_cases as drv

catalog = json.loads(data.CATALOG.read_bytes())
cases = {r["id"]: r for path in (data.PROJECT / driver_build.FIXTURES, data.EXTRA)
         for r in data.json_lines(path.read_bytes())}
contract, snapshot = catalog["contract_manifest_sha256"], data.BASE_SNAPSHOT
NAMES = {
    "wrong-call-debit": "paper.F-call", "argument-order": "trace.argument-order",
    "tuple-order": "paper.R-order-a", "wrong-sum": "paper.R-wide-add-carry",
    "wrong-product": "paper.R-wide-product",
}


class Captures:
    def __init__(self, rows):
        self.rows = iter(rows)
        self.oracle_runs = 0

    @staticmethod
    def save(path, record):
        path.write_bytes(drv.compact(record))

    def launch(self, cmd, folder, env, journal):
        if Path(cmd[2]).name == "natural_oracle.py":
            p = subprocess.run(cmd, cwd=folder, capture_output=True, timeout=10)
            self.oracle_runs += 1
            return {"exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
        report, status, extra = next(self.rows)
        (folder / "stdout.bin").write_bytes(report if isinstance(report, bytes) else drv.compact(report))
        (folder / "stderr.bin").write_bytes(extra)
        self.save(folder / "process.json", {"exit": status, "pid": 17, "argv": [str(x) for x in cmd[5:]]})
        return {"exit_code": status, "stdout": b"", "stderr": b""}


class SubjectReceipt:
    @staticmethod
    def verify(directory, variant, result):
        return "synthetic-child", {"snapshot_sha256": snapshot, "executable_sha256": "not-run"}


def run(control, rows, strict=True):
    core = Captures(rows)
    suite = catalog, cases, {}, {name: "pre-run" for name in cases}, b""
    with TemporaryDirectory() as directory:
        root = Path(directory)
        status = con.check(core, SimpleNamespace(control=control, require_control_detector=strict),
                           root, {}, [], {}, SubjectReceipt, suite)
        verdict = json.loads(next(root.glob("*/CONTROL-OBSERVATION.json")).read_bytes())
        result = json.loads(next(root.glob("*/COMPARISON.json")).read_bytes())
        assert core.oracle_runs == int(control in ("wrong-sum", "wrong-product"))
        assert next(core.rows, None) is None
    return status, verdict, result


def gold(name):
    case = cases[name]
    return deepcopy(drv.expected(case, drv.source_bytes(case), contract, snapshot, None))


def patch(record, path, value):
    changed = deepcopy(record)
    obj = changed
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] = value
    return changed


def start_of_callee(name):
    source = cases[name]["source"]
    assert source == "def main[x]=id[x] def id[y]=y"
    return str(source.rindex("=") + 1)


def sample(control, name):
    good = gold(name)
    if control == "wrong-call-debit":
        good["at"].update(definition_index="1", source_offset=start_of_callee(name))
        good["facts"]["event"] = "variable"
    elif control == "argument-order":
        text = cases[name]["source"]
        assert text == "def main[x]=sub[add[x,1],2]"
        good["at"].update(expr_path=["0", "0"], source_offset=str(text.index("add[") + len("add[")))
        good["facts"]["event"] = "variable"
        good["invoice"] = dict.fromkeys(("A", "R", "T"), "0") | {"W": "1", "total": "1"}
    elif control == "tuple-order":
        left, right = good["value"]["nodes"][1:]
        left["decimal"], right["decimal"] = right["decimal"], left["decimal"]
    else:
        op, a, b = catalog["decimal_requests"][name]
        good["value"]["nodes"][0]["decimal"] = str(int(a) - int(b) if op == "add" else int(a) + int(b))
    return good


probes = {
    "wrong-call-debit": (("facts", "event"), "literal"),
    "argument-order": (("at", "expr_path"), ["0", "1"]),
    "tuple-order": (("value",), {"root": "0", "nodes": [{"id": "0", "kind": "natural", "decimal": "4"}]}),
    "wrong-sum": (("value", "nodes", 0, "decimal"), "18446744073709551613"),
    "wrong-product": (("value", "nodes", 0, "decimal"), "36893488147419103233"),
}
for control, name in NAMES.items():
    pos = sample(control, name)
    original = gold(name)
    path, other = probes[control]
    boolpath = ("value",) if control in ("wrong-sum", "wrong-product") else path
    status = cases[name]["expected"]["exit"]
    rest = [(gold(n), cases[n]["expected"]["exit"], b"") for n in catalog["controls"][control][1:]]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / "scratch"
        subjects.subject(folder, control, create=True)
        src, edits = subjects.MUTATIONS[control]
        reference = (data.PROJECT / src).read_text()
        for before, after in edits:
            assert reference.count(before) == 1
            reference = reference.replace(before, after)
        assert (folder.with_name("scratch-sources") / src).read_text() == reference
    print(f"{version} {control}: source plant staged; not compiled")
    for label, raw, child_exit, err, credit_r2, credit_r3, normal in (
            ("exact intended plant", pos, status, b"", True, True, 1),
            ("single false field in healthy capture", patch(original, boolpath, False), status, b"", True, False, 1),
            ("well-formed unrelated replacement", patch(original, path, other), status, b"", True, False, 1),
            ("single false field in intended plant", patch(pos, boolpath, False), status, b"", True, False, 1),
            ("known positive with corrupt second field", patch(pos, ("profile",), False), status, b"", True, False, 1),
            ("same intended payload with extra stderr", pos, status, b"stray", True, False, 1),
            ("unchanged healthy", original, status, b"", False, False, 0),
            ("no report", b"", status, b"", False, False, 1)):
        rows = [(raw, child_exit, err), *rest]
        code, verdict, result = run(control, rows)
        expected = credit_r2 if version == "R2" else credit_r3
        assert code == (0 if expected else 1), (control, label, code, verdict)
        assert verdict["verdict"] == ("named_detector_met" if expected else "named_detector_not_met")
        if "false field in healthy" in label:
            assert result["cases"][0]["reached"] and any(e["actual"] is False for e in verdict["evidence"])
        assert run(control, rows, False)[0] == normal
        print(f"{version} {control} {label}: opt-in={code}; default={normal}")
    if rest:
        rows = [(pos, status, b""), (patch(rest[0][0], ("facts", "event"), False), rest[0][1], b"")]
        code, verdict, result = run(control, rows)
        assert code == (0 if version == "R2" else 1), (control, verdict)
        print(f"{version} {control} corrupted companion: opt-in={code}")

for control in sorted(comp.EVIDENCE_CONTROLS):
    name = catalog["control_targets"][control]["case"]
    original, status = gold(name), cases[name]["expected"]["exit"]
    assert run(control, [(original, status, b"")])[0] == 0, control
    bad = patch(original, ("execution", "started"), False)
    if original == bad:
        bad = patch(original, ("at", "source_offset"), False)
    code, verdict, _ = run(control, [(bad, status, b"")])
    assert code == (0 if version == "R2" else 1), (control, verdict)
    print(f"{version} {control} canonical baseline passes; corrupted baseline opt-in={code}")

for control in ("missing-id", "duplicate-id", "zero"):
    rows = [(gold(name), cases[name]["expected"]["exit"], b"") for name in catalog["controls"][control]]
    assert run(control, rows)[0] == 0, control
    print(f"{version} {control} roster verdict unchanged")

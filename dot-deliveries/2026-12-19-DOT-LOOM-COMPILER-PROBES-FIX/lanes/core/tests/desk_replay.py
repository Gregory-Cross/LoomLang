"""Exercise the real meter check with synthetic probe bytes, not an OCaml build."""
from contextlib import nullcontext
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import importlib.util
import json
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
assert subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip() == (
    "59ef6266349dd11985c4d234f4d8b16f2762df45")
sys.path.insert(0, str(repo / "compiler"))
import meter_build as new
import meter_oracle as oracle


def base(path):
    return subprocess.check_output(["git", "-C", str(repo), "show", "HEAD:" + path])


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def sha_bytes(raw):
    return sha256(raw).hexdigest()


class Core:
    def __init__(self, probed_table, records):
        self.probed_table = probed_table
        self.records = records

    @staticmethod
    def slots(kinds, journal):
        assert kinds == ("run",)
        return nullcontext()

    @staticmethod
    def save(path, value):
        path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")

    def launch(self, argv, directory, env, journal):
        if argv[0] == sys.executable:
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=10, check=False)
            return {"exit_code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
        binary, requests, actual = argv
        assert binary.read_bytes() == b"no native binary was run"
        lines = requests.read_text(encoding="utf-8").splitlines()
        outputs = []
        for line, row in zip(lines, self.records, strict=True):
            name, mode, amount, fault, steps = line.split("\t")
            assert row["id"] == name and mode == "trace" and int(amount) >= 0
            # Native receives the already planned budget. Force the desk model
            # to use precisely it, even if the native pricing differs.
            with patch.object(oracle, "budget_for", return_value=int(amount)):
                _, data, _ = oracle.model(self.probed_table, row)
            outputs.append(name + "\t" + data + "\n")
        actual.write_bytes("".join(outputs).encode("utf-8"))
        return {"exit_code": 0 if lines else 2, "stdout": f"PROCESSED {len(lines)}\n", "stderr": ""}


METER = base("compiler/src/meter.ml")
assert METER == (repo / "compiler/src/meter.ml").read_bytes()
a = b"Sub_row,        (Sum_parts, Left_part,      Zero, Max_part);"
assert METER.count(a) == 1
altered = METER.replace(a, a.replace(b"Left_part", b"Max_part"))
fixtures = repo / "compiler/fixtures/meter/cases.jsonl"
rows = list(map(json.loads, fixtures.read_text(encoding="utf-8").splitlines()))

with TemporaryDirectory() as directory:
    d = Path(directory)
    old_file = d / "old_meter_build.py"
    old_file.write_bytes(base("compiler/meter_build.py"))
    spec = importlib.util.spec_from_file_location("old_meter_build", old_file)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)

    def run(edition, control, table, ordinal):
        work = d / f"case{ordinal}"
        project, build = work / "project", work / "build"
        for target in (project / "src", project / "fixtures/meter", build):
            target.mkdir(parents=True)
        (project / "src/meter.ml").write_bytes(table)
        (project / "meter_oracle.py").write_bytes(base("compiler/meter_oracle.py"))
        (project / "fixtures/meter/cases.jsonl").write_bytes(fixtures.read_bytes())
        variant = control if control == "wrong-price" else "normal"
        build_meter = edition.wrong_price(table) if variant == "wrong-price" else table
        (build / "meter.ml").write_bytes(build_meter)
        exe = build / "meter_probe.exe"
        exe.write_bytes(b"no native binary was run")
        result = {"source_bindings": {"stub": "for desk control only"}}
        Core.save(build / "METER-BUILD.json", {"inputs": result["source_bindings"],
                  "variants": {variant: {"executable": exe.name, "executable_sha256": sha(exe),
                                         "meter_source_sha256": sha(build / "meter.ml")}}})
        with patch.object(edition, "PROJECT", project):
            selected = edition.select(control)
            core = Core(oracle.price_table(build / "meter.ml"), selected)
            status = edition.check(core, SimpleNamespace(control=control, wait_seconds=0), build, {}, result, [])
        artifacts = [Path(result["data_files"][name]["path"]).read_bytes()
                     for name in ("selected.jsonl", "requests.tsv", "expected.tsv", "actual.tsv",
                                  "derivations.json", "COMPARISON.json")]
        return status, result, artifacts

    for branch, control, returncode in [(0, "normal", 0), (2, "wrong-price", 1), (4, "zero", 2)]:
        before = run(old, control, METER, branch)
        after = run(new, control, METER, branch + 1)
        assert before[0] == after[0] == returncode
        assert before[2] == after[2]  # All existing harness receipt bytes identical.
        if control == "normal":
            assert after[1]["processed"] == len(rows)
            assert after[1]["literal_sub_floor"]["passed"]
        else:
            assert "literal_sub_floor" not in after[1]
        print(f"healthy table / {control}: identical legacy artifacts, exit {returncode}")

    before = run(old, "normal", altered, 6)
    after = run(new, "normal", altered, 7)
    assert before[0] == 0 and after[0] == 1
    assert before[1]["comparison"]["failed"] == after[1]["comparison"]["failed"] == 0
    assert before[2] == after[2]
    assert not after[1]["literal_sub_floor"]["passed"]
    assert sum(row["passed"] for row in after[1]["literal_sub_floor"]["checks"]) == 0
    print("shared row fault: old gate passes all rows; new literal gate rejects both anchors")
    short = d / "short.tsv"
    raw = after[2][3]
    a = next(line for line in raw.splitlines() if line.startswith(b"arithmetic.sub-floor.exact\t"))
    short.write_bytes(a + b"\n" + a + b"\n")
    malformed = new.literal_sub_floor(short)
    assert not malformed["passed"] and [len(row["observed"]) for row in malformed["checks"]] == [2, 0]
    print("literal check rejects duplicate exact anchor and missing short anchor")

driver = {row["id"]: row for row in map(json.loads, base("compiler/fixtures/driver/cases.jsonl").splitlines())}
paid = driver["paper.R-sub-floor"]["expected"]
short = driver["paper.F-sub-one-less"]["expected"]
assert paid["balance"] == ["13", "13", "0"] and short["balance"] == ["12", "3", "9"]
assert short["invoice"] == dict(A="5", R="2", T="0", W="3", total="10")
assert new.SUB_FLOOR["arithmetic.sub-floor.exact"] == ["budget=10;sub(5,2,0,3,10)", "paid"]
assert new.SUB_FLOOR["arithmetic.sub-floor.one-less"] == ["budget=9;sub(5,2,0,3,10)", "fuel.insufficient"]
print("existing independent driver anchors rebound and agree with the literal meter observations")

probe = "compiler/src/value_probe.ml"
before, after = base(probe), (repo / probe).read_bytes()
needle = b'      Printf.sprintf "%b %d %d" (relation a b) before (L.Store.interned_count ())\n'
addition = (b"      let same = relation a b in\n"
            b"      (* Matching content and table size do not report an escaped copy. *)\n"
            b"      if same && a != b then failwith \"equal interned value is not the canonical node\";\n"
            b'      Printf.sprintf "%b %d %d" same before (L.Store.interned_count ())\n')
assert before.count(needle) == 1 and after == before.replace(needle, addition, 1)
assert base("compiler/src/value.ml") == (repo / "compiler/src/value.ml").read_bytes()
assert base("compiler/fixtures/values/expected.tsv") == (repo / "compiler/fixtures/values/expected.tsv").read_bytes()

@dataclass(frozen=True)
class Node:
    value: int


def observe(a, b, before, after, monitor):
    same = a == b
    if monitor and same and a is not b:
        raise ValueError("equal interned value is not the canonical node")
    return f"{str(same).lower()} {before} {after}"


canonical = Node(7)
lookalike = Node(7)
assert observe(canonical, lookalike, 2, 2, False) == "true 2 2"
assert observe(canonical, canonical, 2, 2, True) == "true 2 2"
assert observe(canonical, Node(8), 2, 3, True) == "false 2 3"
try:
    observe(canonical, lookalike, 2, 2, True)
except ValueError:
    pass
else:
    raise AssertionError("the distinct-object plant was missed")
print("host identity: same-content copy passes the old observation and is refused by the new criterion")
print("value probe encoding and fixture bytes unchanged; no native OCaml was executed")

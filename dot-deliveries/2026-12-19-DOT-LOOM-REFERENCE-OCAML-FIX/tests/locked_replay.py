"""Compare full planned purchases and staged native inputs at the pin.
Does not compile, run evaluator.exe, or modify any pin.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
import ast
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
path = repo / "reference/ocaml/run.py"

def pinned(name):
    return subprocess.check_output(["git", "-C", str(repo), "show", "HEAD:" + name])

before = pinned("reference/ocaml/run.py")
after = path.read_bytes()
def load(name, raw):
    m = ModuleType(name)
    m.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), m.__dict__)
    return m

def unrelated(raw):
    return [ast.dump(item) for item in ast.parse(raw).body
            if not isinstance(item, ast.FunctionDef) or item.name not in ("run", "read_stream")]

assert unrelated(before) == unrelated(after)
old, new = load("legacy_lock", before), load("proposed_lock", after)
assert old.MODULES == new.MODULES
assert old.TOOLCHAIN_LOCK == new.TOOLCHAIN_LOCK
assert old.SITE_TABLES == new.SITE_TABLES and old.GUARD_SITES == new.GUARD_SITES
assert old.REFERENCE_IMAGES == new.REFERENCE_IMAGES
assert old.REFERENCE_RECORDS == new.REFERENCE_RECORDS
assert old.REFERENCE_DIAGNOSTICS == new.REFERENCE_DIAGNOSTICS
assert old.PROGRAM_DIAGNOSTICS == new.PROGRAM_DIAGNOSTICS
assert sorted(old.SUITES) == sorted(new.SUITES)
purchases = 0
for name in sorted(old.SUITES):
    pre, x = old.SUITES[name]
    post, y = new.SUITES[name]
    left, right = list(pre({})), list(post({}))
    assert left == right and x == y and sum(len(row[1]) for row in left) == x
    purchases += x
print(f"Locked fixtures: {len(new.SUITES)} unchanged suites and {purchases} byte-identical planned purchase arguments")

with TemporaryDirectory(dir=Path.cwd(), prefix="q85-stage-") as tmp:
    for profile in ("regular", "probe"):
        probes = profile == "probe"
        a, b = Path(tmp) / (profile + "-base"), Path(tmp) / (profile + "-patch")
        a.mkdir(); b.mkdir()
        row = "PROBE_SOURCES" if probes else "REGULAR_SOURCES"
        paths = []
        for out, r in ((a, old), (b, new)):
            locks = r.lock_entries(r.SOURCE_LOCK + r.SWITCH_LOCKS[profile], 18)
            outputs = r.stage_sources(out, probes, locks)
            expected = locks | {Path(name): r.expected_binding(name, entry)
                                for name, entry in getattr(r, row).items()}
            assert {Path(name): r.binding(out / name, name) for name in outputs} == expected
            paths.append(outputs)
        assert paths[0] == paths[1]
        for name in paths[0]:
            assert (a / name).read_bytes() == (b / name).read_bytes()
        print(f"{profile}: all {len(paths[0])} staged source files match pinned bytes and each other")
assert not any(item.startswith("reference/ocaml/src/") for item in subprocess.check_output(
    ["git", "-C", str(repo), "diff", "--name-only"], text=True).splitlines())
print("No native build or evaluator run")

"""Source staging, README roster and non-native source-order checks."""
import importlib.util
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

repo = Path(sys.argv[1]).resolve()
here = repo / "reference/ocaml"
spec = importlib.util.spec_from_file_location("loom_runner", here / "run.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
readme = (here / "README.md").read_text(encoding="utf-8")
table = {}
for line in readme.splitlines():
    if line.startswith("| `"):
        cells = line.split("|")
        name = cells[1].strip().split("`")[1]
        table[name] = int(cells[3].strip().split()[0])
assert table == {name: runs for name, (_, runs) in r.SUITES.items()}
for name, (starts, runs) in r.SUITES.items():
    purchases = [(key, observer)
                 for key, allowed, *_ in starts({}) for observer in allowed]
    assert len(purchases) == len(set(purchases)) == runs, name
print(f"README and actual fixture plans agree: {len(table)} suites, {sum(table.values())} purchases; no a3a suite")
with TemporaryDirectory(prefix="q83-staging-", dir=Path.cwd()) as tmp:
    for profile, overrides in (("regular", r.REGULAR_SOURCES), ("probe", r.PROBE_SOURCES)):
        out = Path(tmp) / profile
        out.mkdir()
        locks = r.lock_entries(r.SOURCE_LOCK + r.SWITCH_LOCKS[profile], 18)
        names = r.stage_sources(out, profile == "probe", locks)
        staged = locks | {Path(name): r.expected_binding(name, x) for name, x in overrides.items()}
        actual = {Path(name): r.binding(out / name, name) for name in names}
        assert sorted(actual) == sorted(staged) and actual == staged, profile
        print(f"{profile}: {len(actual)} staged source byte counts and hashes match the pin (no compile)")
# Locate source control-flow premises; these aren't compiled OCaml tests.
p = (here / "src/program.ml").read_text(encoding="utf-8")
d = (here / "src/driver.ml").read_text(encoding="utf-8")
assert p.index("let e3_mode = e3 tuple_name") < p.index("strict_output := e3 written.profile")
evaluate = p[p.index("let evaluate ~key"):p.index("let main ~key")]
assert evaluate.index("strict_output := e3 written.profile") < evaluate.index('then fail "argv[1]"')
assert 'with Malformed m ->\n    prerr_endline ("program: " ^ m);\n    exit 2' in evaluate
assert "with Sys_error _ -> raise Delivery" in p
assert "| Program.Delivery -> failed_exit 3" in d
assert "| _ when Program.sending_strictly () -> failed_exit 5" in d
assert '| Case_of _ -> fail (site_path d.name child) "analysis as a live primitive operand"' in p
assert '| occurrence, Case_of _ -> Some (missing "analysis"' in p
assert "| Unsettled diagnostic ->" in evaluate
print("Source guards: raw Malformed diagnostic after strict E3 selection; all-written analysis ground dominates pending-limits refusal")

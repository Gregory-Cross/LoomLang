"""Replay small real CLI and changed-call functional controls against one checkout."""
from graphlib import CycleError
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch


def bundle_controls(root, work, report):
    cli = root / "compiler/m2/machine/a1_bundle.py"
    fixture = root / "compiler/m2/frozen/A1/batch-A/starts/AG01.json"
    for mode in ("production", "development"):
        for finished in (False, True):
            options = ["--fill-frame", "48" if mode == "development" else "0"] if finished else []
            for sizes in ((32,), (16, 32), (32, 16), (32, 32)):
                key = "-".join([mode, "final" if finished else "sizing", *map(str, sizes)])
                out = work / key
                frames = [a for size in sizes for a in ("--frame", "root=" + str(size))]
                result = subprocess.run([sys.executable, "-B", str(cli), str(fixture), str(out),
                                         mode, *options, *frames], capture_output=True, text=True, timeout=15)
                contents = dict(sorted((p.name, sha256(p.read_bytes()).hexdigest())
                                       for p in out.iterdir())) if out.is_dir() else {}
                manifest = json.loads((out / "manifest.json").read_bytes()) if contents else {}
                ok = ((result.returncode == 0 and len(contents) == 15 and
                       (manifest.get("sizing_only") is True) == (not finished) and
                       (not finished or (manifest["frames"] == {"root": 32} and manifest["B"] == 32)))
                      if len(sizes) == 1 else
                      result.returncode == 2 and not out.exists() and "duplicate --frame for root" in result.stderr)
                report(key, ok, exit=result.returncode, stderr=result.stderr,
                       frames=manifest.get("frames"), fill=manifest.get("fill_bytes"), files=contents)
    fixture = root / "compiler/m2/frozen/A1/batch-B/starts/G18.json"
    frames = {"root": 32, "definition_1": 40, "definition_2": 48}
    for mode in ("production", "development"):
        key = mode + "-distinct-names"
        out = work / key
        flags = [a for name, size in frames.items() for a in ("--frame", f"{name}={size}")]
        result = subprocess.run([sys.executable, "-B", str(cli), str(fixture), str(out),
                                 mode, "--fill-frame", "56" if mode == "development" else "0",
                                 *flags], capture_output=True, text=True, timeout=15)
        contents = dict(sorted((p.name, sha256(p.read_bytes()).hexdigest())
                               for p in out.iterdir())) if out.is_dir() else {}
        manifest = json.loads((out / "manifest.json").read_bytes()) if contents else {}
        report(key, result.returncode == 0 and len(contents) == 15 and
               manifest.get("frames") == frames and manifest.get("B") == 80,
               exit=result.returncode, stderr=result.stderr, files=contents)


def changed_controls(root, report):
    sys.path.insert(0, str(root / "compiler/m2/development"))
    import a1_frames as suite
    verify = suite.CI.planned_bound

    def run(replacement=None):
        calls = 0
        changed = 0
        rows = {}
        def observed(plan, manifest, record):
            nonlocal calls, changed
            calls += 1
            try:
                return verify(plan, manifest, record)
            except (suite.GateError, CycleError) as fault:
                if not changed and replacement is not None:
                    new = replacement(fault)
                    if new is not None:
                        changed += 1
                        raise new
                raise
        with patch.object(suite.CI, "planned_bound", observed):
            suite.changed(lambda case, ok, **details: rows.update({case: {"pass": bool(ok), **details}}))
        return rows, calls, changed

    def weak_value_error(fault):
        if isinstance(fault, suite.GateError) and fault.record.get("check") == "planned stack bound":
            return ValueError("unrelated functional refusal")

    def wrong_bound_values(fault):
        if isinstance(fault, suite.GateError) and fault.record.get("check") == "planned stack bound":
            r = fault.record
            return suite.GateError("MISMATCH", r["check"], unit=r["unit"], symbol=r["symbol"],
                                   actual=r["actual"] + 1, expected=r["expected"])

    def wrong_call_values(fault):
        if isinstance(fault, suite.GateError) and fault.record.get("check") == "planned calls":
            r = fault.record
            return suite.GateError("MISMATCH", r["check"], unit=r["unit"], symbol=r["symbol"],
                                   actual=r["expected"], expected=r["expected"])

    def weak_cycle_value_error(fault):
        if isinstance(fault, CycleError):
            return ValueError("unrelated cycle-arm refusal")

    def wrong_cycle_witness(fault):
        if isinstance(fault, CycleError):
            return CycleError("cycle", ["definition_1", "definition_1"])

    for replacement in (None, weak_value_error, wrong_bound_values, wrong_call_values,
                        weak_cycle_value_error, wrong_cycle_witness):
        rows, calls, changed = run(replacement)
        label = replacement.__name__ if replacement is not None else "genuine records"
        failed = [k for k, row in rows.items() if not row["pass"]]
        ok = (calls == 68 and len(rows) == 9 and
              (changed == 1 and len(failed) == 1 and rows[failed[0]]["wrong"]
               if replacement is not None else changed == 0 and not failed))
        report(label, ok, calls=calls, injected=changed, failed=failed,
               wrong={k: rows[k]["wrong"] for k in failed if "wrong" in rows[k]})


def main():
    root, work = map(lambda s: Path(s).resolve(), sys.argv[1:])
    work.mkdir()
    checks = {}
    def report(name, ok, **details):
        checks[name] = {"pass": bool(ok), **details}
    bundle_controls(root, work, report)
    changed_controls(root, report)
    print(json.dumps(checks, indent=2, sort_keys=True))
    return 0 if all(row["pass"] for row in checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

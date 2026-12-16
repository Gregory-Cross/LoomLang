"""One independently selected launch. Caller owns slots, cap and evidence directory."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "integration"))
import m2_run
from receipts import frozen_table, intake, same
from development.twins import require, sha


def one(raw_mapping, row, plan_path, plan_sha, comparison_path, comparison_sha,
        original_path, original_sha, fresh, *, control=None, arm=None):
    """Run in a fresh Python process with the G2 overlay first on the import path."""
    frozen = frozen_table(raw_mapping)["rows"][row - 1]
    ident = frozen["identity"]
    require(row == frozen["row"], "unregistered row")
    plan = m2_run.read_plan(plan_path, plan_sha)
    static_bytes = m2_run.blob(comparison_path, 8_000_000)
    require(sha(static_bytes) == comparison_sha, "independent static comparison")
    static = m2_run.read_json(static_bytes)
    require(static["plan_sha256"] == plan_sha and static["status"] == "MATCH", "static gate")
    manifest = m2_run.checked_file(plan["g2"]["manifest"])
    source = m2_run.read_json(manifest)
    require(source["tag"] == ident["tag"] and source["subject"] == frozen["subject"]
            and source["control"] == control and source["arm"] == arm, "image selection")
    if control is not None:
        require(source["row"] == row, "control row selection")
    raw = m2_run.blob(original_path, 8_000_000)
    require(sha(raw) == original_sha, "independent original document")
    observer = ident["observer"]
    launcher, offer = m2_run.production_launcher(raw, m2_run.checked_file(plan["subject"]), observer)
    wire, _ = launcher.prepared_input(plan, raw, observer)
    require(same(wire, frozen["offer"]), "frozen transport before any plant")
    fresh = Path(fresh).resolve()
    fresh.mkdir(parents=True, exist_ok=False)
    path, cwd = fresh / "launch.json", fresh / "child"
    wrapper_exit = None
    if ident["mode"] == "wrapper":
        argv = [sys.executable, "-B", str(HERE / "integration/m2_run.py"),
                "--build", plan["build"]["path"], "--plan", str(plan_path),
                "--plan-sha256", plan_sha, "--comparison", str(comparison_path),
                "--comparison-sha256", comparison_sha, "--offer", str(original_path),
                "--observer", observer, "--new-cwd", str(cwd), "--receipt", str(path)]
        if control:
            argv.extend(["--control", control])
        wrapped = subprocess.run(argv, capture_output=True, timeout=45)
        wrapper_exit = wrapped.returncode
        m2_run.write_record(fresh / "wrapper.json", dict(argv=argv, exit=wrapper_exit,
                            stdout=wrapped.stdout.hex(), stderr=wrapped.stderr.hex()))
    else:
        require(ident["mode"] == "in-process", "route")
        receipt = launcher.run(plan, static, raw, observer, cwd, control=control)
        receipt.update(plan_sha256=plan_sha, comparison_sha256=comparison_sha)
        m2_run.write_record(path, receipt)
    data = m2_run.blob(path, 64_000_000)
    receipt = m2_run.read_json(data)
    require(receipt.get("offered_sha256") == original_sha, "launched original")
    report, sample = intake(raw_mapping, row, receipt, manifest, route=ident["mode"],
                            wrapper_exit=wrapper_exit, plan_sha256=plan_sha,
                            comparison_sha256=comparison_sha, control=control, arm=arm)
    report["receipt_sha256"] = sha(data)
    m2_run.write_record(fresh / "comparison.json", report)
    return report, sample, receipt

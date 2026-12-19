"""Exercise the pinned runner with Python-controlled, inert child streams.
No binary is executed. The stub supplies output and launch outcomes only.
"""
from argparse import Namespace
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import importlib.util
import json
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("loom_runner", repo / "reference/ocaml/run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
line = b'{"kind":"private-event"}\n'
diag = b'{"step":"marker"}\n'

def test(case, root):
    build = root / "build"
    build.mkdir()
    (build / "evaluator.exe").write_bytes(b"not an executable\n")
    image = runner.binding(build / "evaluator.exe", "evaluator.exe")
    (build / "build.json").write_text(json.dumps({
        "profile": "probe", "toolchain_root": str(root / "tools"), "executable": image,
    }))
    (root / "tools").mkdir()
    cap = 64
    expected = {
        "child-exit": (line, diag, "ValueError", True, 7),
        "timeout": (line, diag, "TimeoutExpired", False, None),
        "stdout-one-over": (b"s" * (cap + 1), diag, "ValueError", False, None),
        "stderr-one-over": (line, b"d" * (cap + 1), "ValueError", False, None),
    }
    canonical, diagnostic, expect_error, expect_receipt, expect_exit = expected[case]
    launches = []

    def fake_child(argv, *, stdout, stderr, timeout, **kwargs):
        launches.append((tuple(argv[1:]), timeout))
        stdout.write(canonical)
        stderr.write(diagnostic)
        if case == "timeout":
            raise subprocess.TimeoutExpired(argv, timeout)
        return subprocess.CompletedProcess(argv, 7 if case == "child-exit" else 0)

    with ExitStack() as stack:
        stack.enter_context(patch.object(runner, "STREAM_LIMIT", cap))
        stack.enter_context(patch.object(runner, "environment", return_value={}))
        stack.enter_context(patch.object(runner, "verify_inputs", return_value={}))
        stack.enter_context(patch.object(runner.subprocess, "run", fake_child))
        stack.enter_context(patch.dict(runner.REFERENCE_IMAGES, {
            "probe": (image["bytes"], image["sha256"]),
        }))
        stack.enter_context(patch.dict(runner.SUITES, {
            "baseline": (lambda _: [("toy", ("ordinary", "trial-exact"), "unused")], 2),
        }))
        args = Namespace(suite="baseline", observer="ordinary", build=build, out=root/"capture")
        try:
            runner.run(args)
        except (ValueError, subprocess.TimeoutExpired) as exc:
            actual_error = type(exc).__name__
        else:
            raise AssertionError("expected runner failure")

    assert launches == [(("toy", "ordinary", "unused"), 12)]
    assert actual_error == expect_error
    receipt = args.out / "capture.json"
    records = (args.out / "records.jsonl").read_bytes()
    diagnostics = (args.out / "diagnostic.jsonl").read_bytes()
    assert receipt.exists() == expect_receipt
    if expect_receipt:
        assert records == canonical and diagnostics == diagnostic
        assert json.loads(receipt.read_text())["runs"][0]["exit"] == expect_exit
    else:
        assert records == diagnostics == b""
    print(f"{case:16} saw={actual_error:<15} fixture_receipt={expect_receipt}"
          f" kept_both={records == canonical and diagnostics == diagnostic}"
          f" canonical_bytes={len(records)} diagnostic_bytes={len(diagnostics)}")

# Keep all writes under the caller-selected card scratch.
with TemporaryDirectory(prefix="q83-capture-", dir=Path.cwd()) as tmp:
    for arm in ("child-exit", "timeout", "stdout-one-over", "stderr-one-over"):
        path = Path(tmp) / arm
        path.mkdir()
        test(arm, path)

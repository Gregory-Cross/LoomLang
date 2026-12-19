"""Compare pinned run() with current scratch run.py using inert child doubles."""
from argparse import Namespace
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
from unittest.mock import patch
import json
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
source = repo / "reference/ocaml/run.py"
base = subprocess.check_output(["git", "-C", str(repo), "show", "HEAD:reference/ocaml/run.py"])

def module(name, data):
    m = ModuleType(name)
    m.__file__ = str(source)
    exec(compile(data, str(source), "exec"), m.__dict__)  # main() does not run
    return m

old = module("base_capture", base)
new = module("new_capture", source.read_bytes())
cap = 64
line = b'{"kind":"private-event"}\n'
side = b'{"step":"marker"}\n'
arms = {
    "healthy-exact-cap": [(line, b"r" * cap, 0)],
    "child-exit": [(line, side, 7)],
    "timeout": [(line, side, None)],
    "stdout-one-over": [(b"s" * (cap+1), side, 0)],
    "stderr-one-over": [(line, b"d" * (cap+1), 0)],
    "success-then-timeout-both-over": [(line, side, 0), (b"n" * (cap+1), b"d" * (cap+1), None)],
}

def run(r, root, purchases):
    build, tools = root / "build", root / "tools"
    build.mkdir(parents=True); tools.mkdir()
    (build / "evaluator.exe").write_bytes(b"not executable\n")
    image = r.binding(build / "evaluator.exe", "evaluator.exe")
    (build / "build.json").write_text(json.dumps({
        "profile": "probe", "toolchain_root": str(tools), "executable": image,
    }))
    out = root / "capture"
    attempts = []
    def fake_child(argv, *, stdout, stderr, timeout, **kwargs):
        assert timeout == 12
        n = len(attempts)
        attempts.append(argv[1])
        a, b, code = purchases[n]
        stdout.write(a)
        stderr.write(b)
        if code is None:
            raise subprocess.TimeoutExpired(argv, timeout)
        return subprocess.CompletedProcess(argv, code)

    # Challenge the match flags with exact byte equality even on an incomplete
    # capture. A bounded prefix can coincide with an expected byte stream.
    expected = [b"".join(p[idx][:cap] for p in purchases) for idx in (0, 1)]
    def bind(x): return len(x), r.sha256(x)
    with ExitStack() as stack:
        stack.enter_context(patch.object(r, "STREAM_LIMIT", cap))
        stack.enter_context(patch.object(r, "verify_inputs", return_value={}))
        stack.enter_context(patch.object(r, "environment", return_value={}))
        stack.enter_context(patch.object(r.subprocess, "run", fake_child))
        stack.enter_context(patch.dict(r.REFERENCE_IMAGES, {"probe": bind(b"not executable\n")}))
        stack.enter_context(patch.dict(r.REFERENCE_RECORDS, {"baseline": {"ordinary": bind(expected[0])}}))
        stack.enter_context(patch.dict(r.REFERENCE_DIAGNOSTICS, {"probe": {"ordinary": bind(expected[1])}}))
        stack.enter_context(patch.dict(r.SUITES, {"baseline": (
            lambda _: [(f"toy{i}", ("ordinary", "trial-exact"), "unused") for i in range(len(purchases))],
            2*len(purchases))}))
        error = None
        try:
            r.run(Namespace(suite="baseline", observer="ordinary", build=build, out=out))
        except (ValueError, subprocess.TimeoutExpired) as exc:
            error = type(exc).__name__
    assert len(attempts) == len(purchases)
    receipt = out / "capture.json"
    return (error, json.loads(receipt.read_text()) if receipt.exists() else None,
            (out / "records.jsonl").read_bytes(), (out / "diagnostic.jsonl").read_bytes())

with TemporaryDirectory(dir=Path.cwd(), prefix="q85-captures-") as tmp:
    for label, trials in arms.items():
        before = run(old, Path(tmp)/label/"old", trials)
        after = run(new, Path(tmp)/label/"new", trials)
        expected_streams = tuple(b"".join(p[idx][:cap] for p in trials) for idx in (0, 1))
        assert after[2:] == expected_streams
        if label in ("healthy-exact-cap", "child-exit"):
            assert before[2:] == after[2:]
            assert before[0] == after[0] == (None if label == "healthy-exact-cap" else "ValueError")
            assert "incomplete_capture" not in after[1]["runs"][-1]
            assert after[1]["counts"] == before[1]["counts"]
            if label == "healthy-exact-cap":
                assert after[1]["matches_reference_records"] and after[1]["matches_reference_diagnostic"]
            print(f"{label}: exact healthy/nonzero status and bytes unchanged")
            continue
        reason = "timeout" if trials[-1][2] is None else "stream-byte-limit"
        assert before[1] is None and before[0] == ("TimeoutExpired" if reason == "timeout" else "ValueError")
        assert before[2:] == tuple(b"".join(p[idx] for p in trials[:-1]) for idx in (0, 1))
        assert after[0] == "ValueError"
        report = after[1]
        assert not any(report[k] for k in ("matches_reference_records", "matches_reference_diagnostic"))
        attempt = report["runs"][-1]
        assert attempt["incomplete_capture"] == {
            "reason": reason,
            "canonical_truncated": len(trials[-1][0]) > cap,
            "diagnostic_truncated": len(trials[-1][1]) > cap,
        }
        assert attempt["exit"] == trials[-1][2]
        assert not attempt["counts"] and attempt["diagnostic_lines"] == 0
        assert report["counts"] == ({"private-event": 1} if len(trials)>1 else {})
        for key, raw in zip(("canonical", "diagnostic"), trials[-1][:2]):
            assert attempt[key+"_bytes"] == min(len(raw), cap)
            assert attempt[key+"_sha256"] == new.sha256(raw[:cap])
        print(f"{label}: legacy lost attempted evidence; patch preserves prefixes and rejects")

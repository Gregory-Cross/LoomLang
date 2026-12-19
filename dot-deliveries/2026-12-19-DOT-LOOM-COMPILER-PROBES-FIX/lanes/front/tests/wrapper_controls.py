"""Replay the real wrapper check functions with a tiny stand-in probe and no native build."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import importlib
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch


PIN = "59ef6266349dd11985c4d234f4d8b16f2762df45"
CASES = {
    "reader": ["literal.zero", "bytes.accept"],
    "checker": ["accept.identity", "accept.forward"],
}
ANSWERS = {
    "literal.zero": "ok|main[x]=0",
    "bytes.accept": "ok|main[x]=tuple[x,42]",
    "accept.identity": "ok|entry=0|0:main[x]=$0",
    "accept.forward": "ok|entry=0|0:main[x]=call#1($0)|1:later[z]=$0",
    "io.missing": "tool.source_io|operation=open|system_error=present",
}


def sha(raw):
    return sha256(raw).hexdigest()


def run_cases(repo, scratch):
    sys.path.insert(0, str(repo / "compiler"))
    results = {}
    for lane in CASES:
        subject = importlib.import_module(lane + "_build")
        fixtures = {row["id"]: row for row in subject.select("normal")}
        installed_inputs = subject.inputs()
        choices = {
            "canonical": (0, 0),
            "before-source-extra-space": (0, "staged source differs"),
            "after-source-same-length": (0, "staged source differs"),
            "no-final-lf": (0, 1),
            "crlf": (0, 1),
            "reverse-rows": (0, 1),
            "wrong-answer": (1, 1),
            "zero": (2, 2),
            "no-success-marker": ("probe did not process", "probe did not process"),
        }
        if lane == "reader":
            choices["expected-absence"] = (0, 0)
            choices["unexpected-present"] = (0, "unexpected staged source")
        for label, expected in choices.items():
            ids = ["io.missing"] if label in ("expected-absence", "unexpected-present") else ([] if label == "zero" else CASES[lane])
            assert all(fixtures[k]["expect"] == ANSWERS[k] for k in ids)
            case_rows = [fixtures[k] for k in ids]
            simulated_answer = [(k + "\t" + ANSWERS[k] + "\n").encode("utf-8") for k in ids]
            directory = scratch / (lane + "." + label)
            directory.mkdir()
            executable = directory / (lane + "_probe.exe")
            executable.write_bytes(b"stand-in process identity")
            ledger = {"inputs": installed_inputs, "executable_sha256": sha(executable.read_bytes())}
            (directory / (lane.upper() + "-BUILD.json")).write_text(json.dumps(ledger), encoding="utf-8")
            seen = {"launched": False}
            record = {"source_bindings": installed_inputs}

            @contextmanager
            def slots(*_):
                (case,) = directory.glob("check-*")
                first = case / "0000.loom"
                if label == "before-source-extra-space":
                    first.write_bytes(first.read_bytes().replace(b"=", b"= ", 1))
                elif label == "unexpected-present":
                    first.write_bytes(b"def f[x]=x")
                yield

            class Core:
                @staticmethod
                def launch(argv, *_):
                    _, request, output, _ = argv
                    raw_request = request.read_bytes()
                    assert [r.split(b"\t")[0].decode() for r in raw_request.splitlines()] == ids
                    seen["launched"] = True
                    seen["request_sha256"] = sha(raw_request)
                    wanted_rows = simulated_answer
                    raw = b"".join(wanted_rows)
                    if label == "after-source-same-length":
                        first = output.parent / "0000.loom"
                        old = first.read_bytes()
                        alternate = old.replace(b"def ", b"def\t", 1)
                        assert old != alternate and len(old) == len(alternate)
                        first.write_bytes(alternate)
                    elif label == "no-final-lf":
                        raw = raw[:-1]
                    elif label == "crlf":
                        raw = raw.replace(b"\n", b"\r\n")
                    elif label == "reverse-rows":
                        raw = b"".join(reversed(wanted_rows))
                    elif label == "wrong-answer":
                        raw = b"".join([wanted_rows[0].rstrip(b"\n") + b"!\n", *wanted_rows[1:]])
                    output.write_bytes(raw)
                    seen["actual_sha256"] = sha(raw)
                    if label == "no-success-marker":
                        return {"exit_code": 2, "stdout": "", "stderr": "synthetic close fault"}
                    return {"exit_code": 0 if ids else 2, "stdout": "PROCESSED " + str(len(ids)), "stderr": ""}

                @staticmethod
                def save(path, value):
                    path.write_text(json.dumps(value), encoding="utf-8")

            with patch.object(subject.shared, "held_slots", slots), patch.object(subject, "select", lambda _: case_rows):
                try:
                    code = subject.check(Core(), argparse.Namespace(control="zero" if not ids else "normal",
                                                                      wait_seconds=0), directory, {}, record, [])
                except (RuntimeError, ValueError) as error:
                    code = next((hint for hint in expected if isinstance(hint, str) and hint in str(error)), None)
                    assert code is not None, (lane, label, str(error))
            seen["observed"] = code
            seen["base_expected"], seen["patch_expected"] = expected
            if "staged_sources" in record:
                seen["staged_sources"] = record["staged_sources"]
                assert set(seen["staged_sources"]) == set(ids)
                for key in ids:
                    row = seen["staged_sources"][key]
                    intended = fixtures[key].get("text" if lane == "reader" else "source")
                    assert row["sha256"] == (None if intended is None else sha(intended.encode("utf-8")))
                    assert row["bytes"] == (None if intended is None else len(intended.encode("utf-8")))
                if label in ("before-source-extra-space", "unexpected-present"):
                    assert not seen["launched"]
                if label == "after-source-same-length":
                    assert seen["launched"]
            if "comparison" in record:
                seen["comparison"] = record["comparison"]
            results[lane + "." + label] = seen
    return results


def main():
    repo, scratch = map(lambda arg: Path(arg).resolve(), sys.argv[1:3])
    mode = sys.argv[3]
    assert mode in ("base", "patched")
    assert subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip() == PIN
    scratch.mkdir()
    result = run_cases(repo, scratch)
    golden = mode + "_expected" if mode == "base" else "patch_expected"
    assert all(row["observed"] == row[golden] for row in result.values()), result
    failed_patch_requirements = [key for key, row in result.items() if row["observed"] != row["patch_expected"]]
    assert len(failed_patch_requirements) == (11 if mode == "base" else 0), failed_patch_requirements
    print(json.dumps({"mode": mode, "selected": len(result), "missed_patch_requirements": failed_patch_requirements,
                      "results": result}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

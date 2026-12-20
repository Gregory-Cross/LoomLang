"""Run the two marker contrasts on an already bound OCaml program-mode subject.

This supplements, but does not amend, the frozen A1 roster. Pass the subject
from the reviewed toolchain; the resulting hashes name the author run only.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess


FROZEN = Path(__file__).resolve().parent / "frozen" / "A1" / "batch-B"
CASES = {"CV1b": 2, "CVmiss": 3}
PUBLIC = {"later_readable_state": {}, "public_actions": [], "result": 2}
# Visit, activation and paid ordinal agree in both frozen linked-exact mates.
VISIT_COMMITS = ((1, 2, 4), (2, 3, 7))


def unique_object(items):
    obj = dict(items)
    if len(items) != len(obj):
        raise ValueError("duplicate record field")
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def fixture(name):
    raw = (FROZEN / "reference-inputs" / (name + ".json")).read_bytes()
    start = decode(raw)
    if (start["batch"], start["start"], start["grant"], start["selection"]) != (
            "B3", name, {"W": 9, "C": 0}, ["d2", "n0", CASES[name]]):
        raise ValueError("wrong reference-input identity, grant or marker")
    return raw, start


def matches_visit_commit(row, visit, activation, ordinal):
    terminal = row.get("terminal")
    commit = terminal.get("commit") if isinstance(terminal, dict) else None
    identity = {"site": "d2.n0", "definition": "d2", "occurrence": "n0",
                "visit": visit, "activation": activation}
    return (row.get("phase") == "Commit"
            and isinstance(commit, dict)
            and all(type(row.get(key)) is type(value) and row[key] == value
                    for key, value in identity.items())
            and all(type(commit.get(key)) is type(value) and commit[key] == value
                    for key, value in dict(identity, commit_ordinal=ordinal).items()))


def check_capture(name, start, stdout, stderr, exit_code):
    if exit_code != 0 or stderr or not stdout.endswith(b"\n"):
        raise ValueError("non-completing ordinary transport")
    records = [decode(line) for line in stdout.splitlines()]
    if any((r.get("observer"), r.get("batch"), r.get("start")) != ("ordinary", "B3", name)
           for r in records):
        raise ValueError("wrong observer, batch or start")
    if ([r["kind"] for r in records] != ["private-event"] * 9 + ["public-projection"]
            or type(records[-1]["projection"].get("result")) is not int
            or records[-1]["projection"] != PUBLIC):
        raise ValueError("ordinary projection must return 2 and omit the bought fields")
    private = records[:-1]
    if any(r["start_context"]["selection"] != start["selection"] for r in private):
        raise ValueError("private marker differs from the supplied start")
    visits = [r for r in private if r["site"] == "d2.n0"]
    if (len(visits) != len(VISIT_COMMITS)
            or not all(matches_visit_commit(row, *expected)
                       for row, expected in zip(visits, VISIT_COMMITS))):
        raise ValueError("private event contrast lacks the two expected d2.n0 commits")
    return records[-1]["projection"]


def run(executable, output):
    executable = executable.resolve(strict=True)
    executable_hash = sha256(executable.read_bytes()).hexdigest()
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    previous = None
    for name in CASES:
        raw, start = fixture(name)
        premises = {k: value for k, value in start.items() if k not in ("start", "selection")}
        if previous is not None and premises != previous:
            raise ValueError("visit contrast changed another start premise")
        previous = premises
        proc = subprocess.run([executable, "B3/" + name, "ordinary", "program", raw.hex()],
                              capture_output=True, timeout=30, check=False)
        (output / (name + ".stdout.jsonl")).write_bytes(proc.stdout)
        (output / (name + ".stderr")).write_bytes(proc.stderr)
        projection = check_capture(name, start, proc.stdout, proc.stderr, proc.returncode)
        rows.append({"key": "B3/" + name, "observer": "ordinary", "selection": start["selection"],
                     "start_sha256": sha256(raw).hexdigest(), "exit": proc.returncode,
                     "stdout_sha256": sha256(proc.stdout).hexdigest(),
                     "stderr_sha256": sha256(proc.stderr).hexdigest(), "projection": projection})
    if sha256(executable.read_bytes()).hexdigest() != executable_hash:
        raise ValueError("reference executable changed during run")
    report = {"scope": "supplemental comparison; no change to frozen roster",
              "executable_sha256": executable_hash, "runs": rows}
    (output / "ORDINARY-VISITS.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.executable, args.output)

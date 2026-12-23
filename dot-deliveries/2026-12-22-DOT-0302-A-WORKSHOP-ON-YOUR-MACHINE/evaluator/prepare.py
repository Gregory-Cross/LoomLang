"""Stage only the pinned public regular evaluator and its named fixture dependencies."""
import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

PIN = "9485e685588adab3aa95dece386ba0d9df7aff95"
RUN_SHA = "00c306f126b3f2db51947529ed576235b5b7d498953662cd319832951ed96b31"
CHECKS_SHA = "6fa767dcaf502cd8e92aa55693c1c4edd19bb80e6a513e393a945efd2a5620f1"
PREFIX = "reference/ocaml/"
E3 = "compiler/m2/editions/E3/"
FIXTURES = (
    "add-descriptor.json", "sub-descriptor.json", "add-graph-starts.json",
    "sub-graph-starts.json", "add-obtained-starts.json", "sub-obtained-starts.json",
    "add-grid-starts.json", "b2-program-starts.json", "b3-program-starts.json",
    "b4-program-starts.json", "b6-program-starts.json", "b8-program-starts.json",
    "b14-program-starts.json", "a3b-program-starts.json", "b15-program-starts.json",
    "b16-admission-starts.json", "b13-certificate-starts.json",
    "b13-program-starts.json", "b13-author-starts.json",
    "graphs/add-three.json", "graphs/carry.json", "graphs/fresh-off-schedule.json",
    "graphs/literal-five.json", "graphs/local.json", "graphs/sub-seven.json",
)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def module(path):
    spec = importlib.util.spec_from_file_location("bound_loom_run", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def save_json(path, val):
    path.write_text(json.dumps(val, indent=2) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--git-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    root = args.out.resolve()
    root.mkdir()
    rows = []
    def take(path, expected=None, size=None):
        b = subprocess.check_output(["git", f"--git-dir={args.git_dir.resolve()}", "show", f"{PIN}:{path}"])
        sha = digest(b)
        if (expected is not None and sha != expected) or (size is not None and len(b) != size):
            raise ValueError(f"hash/length mismatch: {path}")
        dst = root / "public" / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(b)
        rows.append(dict(path=path, commit=PIN, bytes=len(b), sha256=sha,
                         authority="source/input lock" if expected else "necessary fixture at pinned public commit"))
        return dst
    script = take(PREFIX + "run.py", RUN_SHA)
    run = module(script)  # inspected definitions; does not call main automatically
    locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS["regular"], 18)
    for name, lock in locks.items():
        path = "probe_switch_regular.ml" if name.name == "probe_switch.ml" else name.as_posix()
        take(PREFIX + "src/" + path, lock["sha256"], lock["bytes"])
    for name in FIXTURES:
        take(PREFIX + name)
    check_path = take(E3 + "checks.json", CHECKS_SHA)
    checks = json.loads(check_path.read_bytes())
    for key, row in checks["examples"].items():
        take(E3 + row["file"], row["sha256"], row["bytes"])
    for key in checks["derived_predictions"]:
        take(E3 + "derived/" + key + ".json")
    staged = root / "staged"
    staged.mkdir()
    names = run.stage_sources(staged, False, locks)
    expected = {name.as_posix(): row for name, row in locks.items()}
    for name, (size, sha) in run.REGULAR_SOURCES.items():
        expected[name] = dict(path=name, bytes=size, sha256=sha)
    actual = [run.binding(staged / name, name) for name in names]
    if any(expected[row["path"]] != row for row in actual):
        raise ValueError("regular staged source lock mismatch")
    save_json(root / "DEPENDENCIES.json", dict(pin=PIN, files=rows, staged=actual))
    print(f"{len(rows)} public dependency files verified or bound at PIN; {len(actual)} regular staged source locks match.")


if __name__ == "__main__":
    main()

"""Run the stage-five author refusal controls on exact positive check inputs.

Place this script beside the checker and run it with Python -B under the Loom
memory cap and run slot. FRESH must be a new directory. Each trial uses its own
copies of the check inputs and records the result without invoking the evaluator.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


PROFILES = ("regular", "probe")
SOURCE_FILES = (
    "admission-sites.json", "admission.ml", "admission.mli",
    "arithmetic.ml", "arithmetic.mli", "core.ml", "core.mli", "driver.ml",
    "guard-sites.json", "json.ml", "json.mli", "json_in.ml", "json_in.mli",
    "nat.ml", "nat.mli", "probe_switch_probe.ml", "probe_switch_regular.ml",
    "program-sites.json", "program.ml", "program.mli",
    "resolved_graph.ml", "resolved_graph.mli",
)
STAGED_FILES = (
    "admission.ml", "admission.mli", "arithmetic.ml", "arithmetic.mli",
    "core.ml", "core.mli", "driver.ml", "json.ml", "json.mli", "json_in.ml",
    "json_in.mli", "nat.ml", "nat.mli", "probe_switch.ml", "program.ml",
    "program.mli", "resolved_graph.ml", "resolved_graph.mli",
)
TOOL_FILES = ("stage5.py", "edition5.json", "scan2.ml", "controls2.ml", "baseline5.txt")
DIAGNOSTIC_KEYS = {"profile", "file", "line", "column", "expected", "found", "reason"}


def replace_once(data, old, new):
    if old == new or data.count(old) != 1:
        raise ValueError(f"Expected one exact occurrence of {old!r}")
    return data.replace(old, new, 1)


def first_difference(before, after):
    return next(
        (index for index, (old, new) in enumerate(zip(before, after)) if old != new),
        min(len(before), len(after)),
    )


def line_at(data, offset):
    start = data.rfind(b"\n", 0, offset) + 1
    if start == len(data):
        return None
    end = data.find(b"\n", offset)
    return data[start:end + 1 if end != -1 else len(data)].decode("utf-8")


def byte_refusal(profile, file, before, after, reason=None):
    offset = first_difference(before, after)
    line = before.count(b"\n", 0, offset) + 1
    column = offset - before.rfind(b"\n", 0, offset)
    diagnostic = dict(profile=profile, file=file, line=line, column=column,
                      expected=line_at(before, offset), found=line_at(after, offset))
    if reason is not None:
        diagnostic["reason"] = reason
    return diagnostic


def flag_refusal(edition, profile, field, value):
    line = {"regular": 445, "probe": 537}[profile]
    expected, = (
        row for row in edition["check"]["flags"][profile]
        if (row["file"], row["line"], row["column"], row["kind"]) == ("program.ml", line, 7, "constructor")
    )
    return dict(profile=profile, file="program.ml", line=expected["line"], column=expected["column"],
                expected=expected, found={**expected, field: value})


def controls(root, scans, tools):
    program_path = Path("root/src/program.ml")
    runner_path = Path("root/run.py")
    edition_path = Path("tools/edition5.json")
    program = (root / "src" / "program.ml").read_bytes()
    runner = (root / "run.py").read_bytes()
    edition_bytes = (tools / "edition5.json").read_bytes()
    edition = json.loads(edition_bytes)

    nested = replace_once(
        program,
        b"    let alpha = (let _loom_ord5_174754_0 = ((Nat.of_int a)) in\n"
        b"                 let _loom_ord5_174754_1 = ((Nat.of_int b)) in\n"
        b"                 Nat.add (_loom_ord5_174754_0) (_loom_ord5_174754_1)) in\n",
        b"    let alpha = Nat.add (Nat.of_int a) (Nat.of_int b) in\n",
    )
    after_read = b'                               let _loom_ord5_210359_1 = ("committed_prefix_after", i !commits) in\n'
    before_read = b'                               let _loom_ord5_210359_2 = ("committed_prefix_before", i !commits) in\n'
    swapped = replace_once(program, after_read + before_read, before_read + after_read)
    added = program + b"let _review_0002 n = Nat.add (Nat.of_int n) (Nat.of_int n)\n"
    runner_extra = runner + b"\n"
    for label, target, before, after, profile, file in (
        ("restore_nested", program_path, program, nested, "source", "src/program.ml"),
        ("swap_shared_reads", program_path, program, swapped, "source", "src/program.ml"),
        ("add_nested", program_path, program, added, "source", "src/program.ml"),
        ("unreviewed_runner", runner_path, runner, runner_extra, "runner", "run.py"),
    ):
        yield label, target, before, after, byte_refusal(profile, file, before, after)

    def changed_edition(alter):
        candidate = json.loads(edition_bytes)
        alter(candidate)
        return (json.dumps(candidate, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    # AG explicitly sequenced the old digits_of pair. Challenge the surviving
    # decoder constructor in the active profile, leaving history untouched.
    for label, profile, field, value in (
        ("edit_flag_line", "probe", "line", 536),
        ("edit_ghost_type", "probe", "ghost", 0),
        ("edit_float_column", "regular", "column", 7.0),
        ("edit_flag_column", "regular", "column", 8),
    ):
        diagnostic = flag_refusal(edition, profile, field, value)
        rows = edition["check"]["flags"][profile]
        index = rows.index(diagnostic["expected"])
        def edit(candidate):
            candidate["check"]["flags"][profile][index][field] = value
        yield label, edition_path, edition_bytes, changed_edition(edit), diagnostic

    first = edition["check"]["flags"]["regular"][0]
    if first["file"] != "nat.ml":
        raise ValueError("First regular flag is not Nat")
    scan = (scans / "regular.tsv").read_bytes()
    row_prefix = f'P\t{first["file"]}\t{first["start"]}\t{first["end"]}\t'.encode()
    row, = (line for line in scan.splitlines(keepends=True) if line.startswith(row_prefix))
    for label, blank in (("empty", b""), ("spaces", b"   ")):
        inserted = row.replace(b'P\tnat.ml\t', b'P\t' + blank + b'\t', 1) + row
        changed = replace_once(scan, row, inserted)
        yield (f"{label}_scan_filename", Path("scans/regular.tsv"), scan, changed,
               byte_refusal("regular", "regular.tsv", scan, changed, "blank flag filename"))
        def insert(candidate):
            flags = candidate["check"]["flags"]["regular"]
            flags.insert(0, {**first, "file": blank.decode("ascii")})
        changed = changed_edition(insert)
        yield (f"{label}_edition_filename", edition_path, edition_bytes, changed,
               byte_refusal("edition", "edition5.json", edition_bytes, changed, "blank flag filename"))

    digest = edition["result"]["src/program.ml"].encode("ascii")
    replacement = (b"2" if digest.startswith(b"1") else b"1") + digest[1:]
    def edit_result(candidate):
        candidate["result"]["src/program.ml"] = replacement.decode("ascii")
    drifted = changed_edition(edit_result)
    diagnostic = byte_refusal(
        "edition", "edition5.json", edition_bytes, drifted,
    )
    yield "edit_result_digest", edition_path, edition_bytes, drifted, diagnostic


def copy_check_inputs(case, root, typed, scans, tools):
    root_files = ("run.py", *(f"src/{name}" for name in SOURCE_FILES))
    staged_files = tuple(f"{profile}/{name}" for profile in PROFILES for name in STAGED_FILES)
    scan_files = tuple(f"{profile}.tsv" for profile in PROFILES)
    for directory, origin, files in (
        ("root", root, root_files),
        ("typed", typed, staged_files),
        ("scans", scans, scan_files),
        ("tools", tools, TOOL_FILES),
    ):
        for file in files:
            destination = case / directory / file
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origin / file, destination)


def check_refusal(case, expected):
    command = [
        sys.executable, "-B", str(case / "tools" / "stage5.py"), "check",
        str(case / "root"), str(case / "typed"), str(case / "scans"),
    ]
    process = subprocess.run(command, capture_output=True, timeout=60)
    lines = process.stderr.splitlines()
    if process.returncode != 1 or process.stdout or len(lines) != 1:
        raise ValueError(
            f"{case.name} exit {process.returncode}, "
            f"stdout {process.stdout[:500]!r}, stderr {process.stderr[:500]!r}"
        )
    diagnostic = json.loads(lines[0])
    if type(diagnostic) is not dict or diagnostic.keys() != DIAGNOSTIC_KEYS:
        raise ValueError(f"{case.name} malformed diagnostic {diagnostic!r}")
    reason = diagnostic["reason"]
    observed = {key: diagnostic[key] for key in expected}
    # Canonical JSON retains the differences between false, 0, 33 and 33.0.
    if (type(reason) is not str or not reason.strip()
            or json.dumps(observed, sort_keys=True) != json.dumps(expected, sort_keys=True)):
        raise ValueError(f"{case.name} expected {expected!r}, received {diagnostic!r}")
    return diagnostic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("root", "typed", "scans", "fresh"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    root, typed, scans, fresh = (path.resolve() for path in (args.root, args.typed, args.scans, args.fresh))
    tools = Path(__file__).resolve().parent
    fresh.mkdir()
    records = []
    for label, target, before, after, expected in controls(root, scans, tools):
        case = fresh / label
        case.mkdir()
        copy_check_inputs(case, root, typed, scans, tools)
        changed = case / target
        if changed.read_bytes() != before:
            raise ValueError(f"{label} input changed during copying: {target.as_posix()}")
        changed.write_bytes(after)
        diagnostic = check_refusal(case, expected)
        records.append(dict(
            case=label, path=target.as_posix(), exit=1,
            changed_first_byte=first_difference(before, after),
            sha256_before=hashlib.sha256(before).hexdigest(),
            sha256_after=hashlib.sha256(after).hexdigest(),
            diagnostic=diagnostic,
        ))
    if len(records) != 13:
        raise ValueError("Expected thirteen controls")
    with (fresh / "results.json").open("x", encoding="utf-8", newline="\n") as result:
        result.write(json.dumps(records, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(records)} negative controls passed")


if __name__ == "__main__":
    main()

"""Builds the OCaml reference evaluator on Linux and checks it against its recorded suites.

    python3 -B build_reference.py --ocaml PREFIX --cc PREFIX --out NEW_FOLDER [--probe]

PREFIX/bin has ocamlopt.opt and ocamldep.opt 5.5.2, or gcc. The official build in
reference/ocaml/run.py is pinned to a Windows toolchain, so this script copies reference/ocaml to
the new folder, outside the repository, and imports the copied run.py without a change.

Kept from run.py: how it prepares the sources, their hashes, the compile flags, the link order,
the suites, the starts that must be refused with their messages, and the recorded sizes and hashes
of what the suites print.
Replaced: the locks of the Windows toolchain and link inputs, the Windows link flags, the check of
the Windows file format, and the comparison of the executable's own hash.

A failed step never shows the compiler's output, because it can quote the sources.
"""

import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]


def load(copy):
    spec = importlib.util.spec_from_file_location("reference_run", copy / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def environment(folder, ocaml, cc):
    return {
        "PATH": f"{ocaml}/bin:{cc}/bin:/usr/bin:/bin", "HOME": str(folder), "TMPDIR": str(folder),
        "LC_ALL": "C", "SOURCE_DATE_EPOCH": "0", "OCAML_ERROR_STYLE": "short", "OCAML_COLOR": "never",
    }


def build(run, folder, options):
    variant = "probe" if options.probe else "regular"
    locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS[variant], 18)
    expected = locks.copy()
    prepared = run.PROBE_SOURCES if options.probe else run.REGULAR_SOURCES
    for name, bound in prepared.items():
        expected[Path(name)] = run.expected_binding(name, bound)
    folder.mkdir()
    names = run.stage_sources(folder, options.probe, locks)
    staged = [run.binding(folder / name, name) for name in names]
    if staged != [expected[path] for path in sorted(expected, key=Path.as_posix)]:
        sys.exit("the prepared sources differ from the hashes in run.py")
    print(f"{variant}: {len(names)} prepared sources have the hashes in run.py")

    def step(tool, *arguments):
        command = [options.ocaml / "bin" / tool, *arguments]
        env = environment(folder, options.ocaml, options.cc)
        done = subprocess.run(command, cwd=folder, env=env, stdin=subprocess.DEVNULL, capture_output=True)
        if done.returncode:
            sys.exit(f"{tool} {arguments[-1]} failed with exit {done.returncode}")
        return done.stdout.decode()

    version = step("ocamlopt.opt", "-version").strip()
    print("OCaml", version)
    if version != "5.5.2":
        sys.exit("the official build uses OCaml 5.5.2")
    edges = run.prerequisites(names, step("ocamldep.opt", "-modules", *names))
    compiled = set()
    while edges:
        for name in [name for name in sorted(edges) if edges[name] <= compiled]:
            step("ocamlopt.opt", *run.COMPILE_FLAGS, name)
            compiled.add(name)
            del edges[name]
    step("ocamlopt.opt", "-o", "evaluator.exe", *[f"{module}.cmx" for module in run.MODULES])
    return folder / "evaluator.exe"


def check(run, executable, folder, options):
    """Runs every recorded suite and compares size and SHA-256 of both output streams."""
    folder.mkdir()
    variant = "probe" if options.probe else "regular"
    env = environment(folder, options.ocaml, options.cc)
    total, faults, refused = 0, 0, set()
    for suite in sorted(run.SUITES):
        starts, count = run.SUITES[suite]
        plan = [
            (name, observer, *arguments)
            for name, observers, *arguments in starts({})
            for observer in observers
        ]
        if len(set(plan)) != count or len(plan) != count or not count:
            sys.exit(f"{suite} has {len(plan)} runs, run.py says {count}")
        streams, exits = [bytearray(), bytearray()], Counter()
        for arguments in plan:
            done = subprocess.run([executable, *map(str, arguments)], cwd=folder, env=env,
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
            status, error = done.returncode, done.stderr
            if arguments[0] in run.REFUSALS:
                # As in run.py: exit code 2, no record, and this last line, which is not kept.
                *before, last = error.splitlines(keepends=True) or [b""]
                bound = last.rstrip(b"\r\n") == run.REFUSALS[arguments[0]]
                if status == 2 and not done.stdout and bound:
                    status, error = "refused as bound", b"".join(before)
                    refused.add(arguments[0])
                else:
                    status = "not refused as bound"
            streams[0] += done.stdout
            streams[1] += error
            exits[status] += 1
        wanted = [run.REFERENCE_RECORDS[suite][None], run.REFERENCE_DIAGNOSTICS[variant][None]]
        if options.probe:
            wanted[1] = run.PROGRAM_DIAGNOSTICS.get(suite, wanted[1])
        found = [(len(stream), hashlib.sha256(stream).hexdigest()) for stream in streams]
        same = [tuple(a) == tuple(b) for a, b in zip(found, wanted)]
        faults += not all(same) or not set(exits) <= {0, "refused as bound"}
        total += count
        words = ["match" if s else "DIFFER" for s in same]
        print(f"{suite:12} {count:4} runs, exits {dict(exits)}, records {words[0]}, stderr {words[1]}")
    print(f"{total} runs in {len(run.SUITES)} suites, {faults} suites with a difference")
    print(f"{len(refused)} of {len(run.REFUSALS)} starts that must be refused are refused")
    return faults == 0 and refused == set(run.REFUSALS)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ocaml", type=Path, required=True)
    parser.add_argument("--cc", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--probe", action="store_true")
    options = parser.parse_args()
    out = options.out.resolve()
    if out.is_relative_to(REPOSITORY):
        sys.exit("choose a folder outside the repository")
    out.mkdir(parents=True)
    shutil.copytree(REPOSITORY / "reference/ocaml", out / "ocaml")
    run = load(out / "ocaml")
    executable = build(run, out / "build", options)
    matches = check(run, executable, out / "suites", options)
    print("executable:", executable)
    sys.exit(0 if matches else 1)


if __name__ == "__main__":
    main()

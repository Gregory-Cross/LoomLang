"""Build the reference evaluator with an ordinary OCaml, for test/compare.mjs.

reference/ocaml/run.py builds only with a recorded Windows distribution. This
script takes the same staged sources, checks them against run.py's locks, and
compiles them with any ocamlopt. The program is then not the recorded image, so
it has to earn trust another way: it must reproduce the recorded output digests
of every suite in run.py before this script reports success.

    python3 build_reference.py --ocamlopt /path/to/ocamlopt --out NEW_FOLDER
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "reference" / "ocaml"))
import run  # noqa: E402  reference/ocaml/run.py


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ocamlopt", default="ocamlopt")
    parser.add_argument("--out", type=Path, required=True, help="a folder that does not exist yet, outside the repository")
    args = parser.parse_args()
    args.out.mkdir(parents=True)

    locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS["regular"], 18)
    names = run.stage_sources(args.out, False, locks)
    expected = dict(locks)
    expected.update({Path(name): run.expected_binding(name, bound) for name, bound in run.REGULAR_SOURCES.items()})
    if [run.binding(args.out / name, name) for name in names] != [expected[path] for path in sorted(expected, key=Path.as_posix)]:
        sys.exit("the staged sources differ from the locks in run.py")
    print(f"staged sources: {len(names)} files, all equal to the locks in run.py")

    version = subprocess.run([args.ocamlopt, "-version"], capture_output=True, text=True, check=True).stdout.strip()
    print(f"compiler: OCaml {version} on {platform.system()} {platform.machine()} (recorded: 5.5.2 on Windows x64)")
    files = [name for module in run.MODULES for name in ([module + ".mli"] if module in run.INTERFACES else []) + [module + ".ml"]]
    subprocess.run([args.ocamlopt, "-c", *files], cwd=args.out, check=True)
    subprocess.run([args.ocamlopt, "-o", "evaluator", *(module + ".cmx" for module in run.MODULES)], cwd=args.out, check=True)

    evaluator = str((args.out / "evaluator").resolve())

    def purchase(arguments):
        # Exit 0 gives a record and no message. Exit 2 refuses the start: a message and no record.
        done = subprocess.run([evaluator, *arguments], capture_output=True, stdin=subprocess.DEVNULL)
        if (done.returncode, bool(done.stdout), bool(done.stderr)) not in ((0, True, False), (2, False, True)):
            sys.exit(f"{arguments[0]} {arguments[1]}: exit {done.returncode}, {len(done.stdout)} bytes of record, message: {done.stderr[:200]!r}")
        return done.stdout

    failed = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for suite, (starts, count) in run.SUITES.items():
            plan = [(name, observer, *rest) for name, observers, *rest in starts({}) for observer in observers]
            answers = list(pool.map(purchase, plan))
            records = b"".join(answers)
            refused = answers.count(b"")
            same = len(plan) == count and (len(records), hashlib.sha256(records).hexdigest()) == run.REFERENCE_RECORDS[suite][None]
            failed += not same
            print(f"suite {suite}: {len(plan)} runs{f' ({refused} refused)' if refused else ''}, {len(records)} bytes, {'same digest as recorded' if same else 'DIFFERENT from the record'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

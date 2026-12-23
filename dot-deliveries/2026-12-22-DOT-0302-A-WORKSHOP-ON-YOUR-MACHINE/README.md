# Rebuilding and running the Linux workshop

## Commands

From this public delivery folder, with Git, curl, GCC and Python present, a bare checkout containing the pinned public base, and a fresh writable folder:
```sh
bash workshop.sh PUBLIC_BARE_REPO NEW_EMPTY_WORKSHOP
```
This is the composite command for the card: official archive retrieval and verified source toolchain installation, regular evaluator staging and compilation, frozen suites and E3 prediction checks, repository emitter and Linux child, comparison. Each subcommand is also listed separately in the lane READMEs. No need for private files. The tool install script does not preserve existing data on an accidental rerun: it refuses nonempty folders. If a build fails, logs remain; step 4 can be replayed separately with `bash compiler/replay.sh PUBLIC_BARE_REPO NEW_EMPTY_DIR BUILD_LOCK CHECK_LOCK` (existing writable parent for locks). The composite command assembles the tested stages; it is not a claim that a second complete source-install replay has already run.

Given the workshop from that command and an explicit folder of public or owner-authorized single start JSON documents (not a combined JSONL bank):
```sh
bash run-folder.sh WORKSHOP PUBLIC_START_FOLDER NEW_RESULTS_DIR
```
It reports file, observer, ending, result, work, construction, paid-event count and canonical record SHA-256. Both observers are attempted. It saves original stdout bytes in the new output folder. The individual evaluator build already present in Dot's lasting scratch has a slightly different relative layout; the direct equivalent is `python -B evaluator/check.py folder --exe PATH_TO_LINUX_EVALUATOR --folder EXPLICIT_PUBLIC_START_FOLDER --out NEW_RESULTS_DIR`, under the same lock and resource caps.

## Standing

Every run is **run on Linux by Dot**, bounded author evidence, not the installed Windows evaluator/compiler or independent review. The 13 suite identities are pinned SHA-256/length comparators, not the original expected byte files; the E3 predictions are a different comparator. See per-lane records and REPORT.md for actual outcomes and omissions. No permission changes, no private sources, no changes to main.

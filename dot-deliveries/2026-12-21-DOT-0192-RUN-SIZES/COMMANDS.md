# Bounded commands and file roles

**SOURCE.** Base pin for the listed rules/grammar pages: `c48a3d2a6696188463b1b80b868f7884a90f2941`; prior 0185 pin for the listed delivery technical inputs: `5504fad163688bd979bb7bb72af2472049d62b70`. The pinned public bytes were acquired via shallow bare fetch of each exact pin on the cloud computer, with no repository hooks or credential helper and no checkout; extract only the manifest rows into the corresponding path under `inputs/`. All the extracted files passed their listed SHA-256 checks before use. Read and hash the input public offer and profile; do not run any tool found in those input files.

**INFERENCE.** Nominal environment: Python 3.12.16 and one standard-library stream counter at a time. The following commands are taken from the author run (shell loop shown in reusable form). In a reproduction use your own scratch copy of the delivered material, with an `inputs/` sibling populated with the manifest's identical bytes. The lock is shared with the independent runs to prevent timing overlap within this card. `timeout` is a desk transport safety limit and not an incurred Loom allowance.

```sh
cd delivery
for t in 4 6 8; do
  for mode in exact W-short C-short; do
    flock ../check.lock bash -c '
      ulimit -v 1048576
      exec timeout 180s python -B count_runs.py ../inputs "$1" "$2"
    ' _ "$t" "$mode" > "recheck-H${t}-${mode}.json"
  done
done
flock ../check.lock bash -c 'ulimit -v 1048576; python -B verify_summaries.py ../inputs'
```

Each emitted JSON summary is small: local timing and diagnostics, not the event transcript. One current serialized record and one most recent parsed record are retained; observer stop/return lines are serialized only after the private prefix. Timing is explicitly non-deterministic. The included versioned record caps are 3,000,000 node dispatches, 2,500,000 logical private rows, 8,192 bytes in one logical row, 100,000 value identities, 64 actual sequential model frames, width 128 natural bits, and 32,768 bytes read per fixed offer. In a cap branch, keep the committed private **serialized prefix** hash and partial totals only, and do not fabricate a successful whole-output digest. H8 completed within all author caps. Timeouts would be separate from a modeled allowance refusal.

`cross/run.sh` and `cross/` logs/aggregate JSON record the separate interpreter. The independent private-paper adapter re-expresses the prior byte schema; the independent compact array view is intentionally different. No result creates an installed E3 or native wire claim.

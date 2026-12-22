# Execution ledger

SOURCE: Python 3.12.16 (full sys.version in DESK.json), standard library only. Shell commands were run in the already verified separate cloud scratch for this card. Times are from the UTC clock. The author created only new delivery files; neither repository source was changed.

1. Read the five explicitly listed public blobs; no import or execution of repository code.
2. Wrote Multiplication.lean, desk.py and FREEZE.md; froze with `sha256sum Multiplication.lean desk.py FREEZE.md > PRE-RUN.sha256` before the finite run.
3. From the common scratch root, executed:
   ```sh
   flock queue-check.lock bash -c 'ulimit -v 1048576; python -B q0250/delivery/desk.py > q0250/delivery/DESK.json'
   ```
   Exit status 0. The cap is 1,048,576 KiB. All comparisons and input SHA-256 checks passed. No competing finite check shared that lock.
4. Returned to delivery and ran `sha256sum -c PRE-RUN.sha256`; all three entries OK. No changes to frozen Lean source or model followed.
5. Report, per-theorem human proof, expected core facts and uncertainty ledger assembled from the frozen inputs and outputs. Binding file written last.

Lean 4 actual tool/version/compile/axiom listing: NOT RUN, explicitly forbidden in the author card. No C execution, native code or external mathematical software used. START.utc and END.utc delimit packet preparation.

# Commands and exact scope

Run from a fresh delivery copy, with EVALUATOR pointing to the installed Linux reference executable at the named public source and LOCK to the workshop shared serial lock. Never use the owner's PC or Codex/Work tasks. All outputs stay in scratch.

The baseline document's own replay manifest is REPLAY.sha256. The pre-review and native freeze manifests preserve the original workspace-relative filenames as evidence. The source bindings are INPUT_BINDINGS.json.

## Mathematical and paper checks

    flock "$LOCK" bash -c 'ulimit -v 1048576; timeout 150 python -B independent.py'
    flock "$LOCK" bash -c 'ulimit -v 1048576; timeout 180 python -B model-controls.py'
    flock "$LOCK" bash -c 'ulimit -v 1048576; timeout 120 python -B model.py SELFCHECK-start.json'

Use the direct combinatorial oracle for each admitted table: shape, bits, symmetry and diagonal, then all 2,380 four-sets. The paper model walks the actual generated AST and applies exact E3 prices; it does not validate machine addresses, tickets, private-record bytes or cleanup.

## Native checks

    sha256sum -c REPLAY.sha256
    python -B generate.py
    (ulimit -v 1048576; python -B native.py --exe "$EVALUATOR" --lock "$LOCK" --out native-logs --which baseline --budget 900 --timeout 30)
    (ulimit -v 1048576; python -B native.py --exe "$EVALUATOR" --lock "$LOCK" --out native-logs --which controls --budget 900 --timeout 30)

The driver holds the lock separately for each baseline or supplemental execution, and in bounded groups of up to 200 or five seconds for cheap controls, makes a fresh exact JSON input, uses the ordinary or linked-exact reference CLI with program-stdin and original byte length, streams the output SHA-256/count, and checks successful exit plus a complete single public projection. The last private event supplies the committed pair and paid-event number. It records caps, stops, pre-entry reports and non-return separately. Stdout 2 GiB and line 16 MiB caps cause incomplete status. Native log fragments preserve per-case input SHA, stream SHA, result, time, and counts; they are not full archived receipt streams. Stderr is capped separately. The control loop can resume by reading earlier ledger IDs; a prior attempt is never silently removed.

The exact review start was separately run with the same streaming routine, after paper comparison. Review start bytes were matched to their sealed SHA without normalization drift.

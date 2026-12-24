Use named public inputs verified by SHA256 in INPUT_BINDINGS shards. Fresh scratch and empty olean tree; stage.sh takes absolute input and scratch paths and applies only scoped public patches. For 06/07:

    python3 -B rebuild.py "$WORK" "$LEAN434" "$LOCK" Carried.Double Carried.Difference LoomE4.Edition3.Same LoomE4.Edition3.Entry
    cp Audit06_07.lean AuditOldOps.lean Eligible06_07.lean "$WORK/tree/reference/lean/E4-shelf/Carried/"
    python3 -B rebuild-more.py "$WORK" "$LEAN434" "$LOCK" Carried.Audit06_07 Carried.AuditOldOps Carried.Eligible06_07

Each child gets 8GiB virtual-memory cap, 150s, -j1, stack allowance -s65536, shared lock wait180s. Additional targets are rebuilt using rebuild-more.py (retains old Loops helpers), see exact completed module ledger.
Native regular evaluator OCaml4.14.1: build bound Linux quickstart unchanged, or reuse only source-matched qualified cache (all 18 source lock rows in REFERENCE-SOURCES.json). See named executable hash in REPORT. make-panel.py "$WORK/tree" starts creates frozen starts and PANEL.json on stdout; compare PANEL-FREEZE. Use run-panel.py "$WORK" "$DELIVERY" "$LOCK" "$NEW_LOG"; R2 replay same exact two selected starts with proper stdout hash. New output paths only. 4GiB cap, 60s, 64MiB stdout, 8MiB line, 1MiB stderr. No raw event capture published.

# Replay author paper forecasts, not a native evaluator

Materialize q0633/inputs exactly from INPUT_BINDINGS and verify hashes/lengths. The two unmodified model files count.py and alive.py are individually bound 0563 sources; copy these exact files from the staged input directory into a temporary replay copy of this packet, verify MODEL-SOURCES.json before running. Only the small frozen ordinary documents are executed by this card. Source generator Build helper is copied from named 0563 panel.py, program shapes and hand equations are new; no generator calls model before freeze.

From packet directory:
  python3 -B generate.py
Compare DOCS-01..05, HAND-01..05, READER-DOCS and PAGE-ORIGINAL hashes to FREEZE.sha256. HAND-PLAN.md contains the actual hand equations. The model comparison:
  flock -w 180 LOCK bash -c 'ulimit -v 4194304; exec timeout 120 python3 -B "$1"' _ compare.py
Use an actual shared lock path LOCK. It runs sequentially, 4GiB virtual cap and 120s aggregate timeout. Four distinct allowances on each 150, two paper models; exact internal-event equality checked in process only, public protected metadata omitted. Output is mathematical aggregate/request sequence and terminal mathematical result or stop, no private raw events.
Compare-reader.py compares frozen separately staged independent PREDICTIONS.json, author hand and model aggregate plus first positive maximum site/visit. Again one slot, cap4GiB, timeout120. Read reader/REVIEW.md for independence. Run report-controls.py after verifying REPORT-CONTROLS-FREEZE; report-copy only, not model mutation. No native build or physical/live-limit stress. No unsafe rule change.

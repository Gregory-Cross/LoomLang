# Commands actually executed
From q0453 scratch:
- All 324 staged files rehashed and length checked against public-inputs.json in panel.py before imports. Old/new checker only read from sealed 0438/0449.
- Wrote delivery/FREEZE.md and digest, then panel.py and PANEL-FREEZE.sha256 before execution.
- `(ulimit -v 4194304; timeout 120s flock -w 90 ../loom-workshop-r5/build.lock python -B delivery/panel.py) >delivery/TRIAL.log 2>delivery/TRIAL.err` (exit0). No limits hit. Regenerates exact 505 canonical texts, validates 0449 archive shards and all 165 blind pair hashes, 65 fresh transformations, static verdicts, mixed reader packet.
- `python -B delivery/pack.py` packed 65 benign C texts + ten C/start pairs + verdicts; verifies recovery and records exact compressed/uncompressed digests. Original canonical/blind panel recoverable by exact staged sources and panel.py.
- Independent reader's separate ten-text desk judgments recorded in INDEPENDENT-REVIEW.md. No compiler or evaluator executed for 0453 as yet.
- run-native.py is an inert-by-default prospective runner, not an executed script. Current command-plan generation and exact ABI/source audit remain required after owner approval; source manifest and frozen command plan must be supplied explicitly. This is not a shim or stand-in for running actual Loom C.

# Run on Linux by Dot: reproduction
From card scratch with hash-checked inputs and the existing OCaml 4.14.1 workshop prefix:
- python -B delivery/build.py (use the bound run.py regular stage_sources and exact source lock; no Windows build tool invocation)
- python -B delivery/patch.py build/program.ml
- timeout 180 bash delivery/compile.sh (4GiB address-space, serial flock, OCaml4.14.1, bound 0302 Compat only; output BUILD.log)
- Save a baseline copy of build/, replace program.ml with staged-before.ml, then timeout 180 bash delivery/build-baseline.sh. The copied binary itself is not the baseline until a successful new link.
- LOOM_LIGHT_CHECKS=yes timeout 60 python -B delivery/panel-r0.py panel (preserve R0 pre-entry refusals)
- LOOM_LIGHT_CHECKS=yes timeout 60 python -B delivery/panel.py hand; same command with panel for revised translation.
- LOOM_LIGHT_CHECKS=yes timeout 60 python -B delivery/BRANCH-CONTROLS.py; repeat with FIXTURE-CONTROLS.py, STOP-CONTROLS.py, WIDE-CONTROLS.py, serial.
- timeout 120 python -B delivery/TIMINGS.py (paired heavy tests under common lock; five seconds per run, 4GiB). Small panel tests are serial light checks capped at 128MiB/.5s each, not timed benchmarks; they may run concurrently with another card's heavy run. Five selected fixture timings were queued separately with CONTROLS.py but baseline comparison requires verified link.
- The real driver is invoked as evaluator E3/start ordinary program-stdin N, with exact N input bytes. Named trial via environment LOOM_LIVE_PROFILE=live-room-trial; LOOM_LIVE_LIMIT canonical natural if desired. Trial diagnostics on stderr, canonical output on stdout. No change to repository files.
- Supplementary early refusal confirmation: LOOM_LIGHT_CHECKS=yes timeout 60 python -B delivery/PREENTRY.py. Directly records 200 actual report causes instead of inferring from an empty event list.
- Supplementary hand paid-pair and W/C/L priorities: LOOM_LIGHT_CHECKS=yes timeout 60 python -B delivery/HAND-PAID.py and PRIORITY.py.
- Old-image regression only after distinct binary link; CONTROLS.py now explicitly refuses same executable bytes. Light per-case controls under 128MiB as above; no old-image timing claim.

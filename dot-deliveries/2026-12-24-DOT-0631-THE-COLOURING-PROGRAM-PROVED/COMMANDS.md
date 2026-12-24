# Reproduce in source-bound scratch on Linux
Verify all bytes and SHA against INPUT_BINDINGS shards. Use new scratch T, official Lean4.34.0 binary L and one shared lock LOCK, wait180s, Lean virtual cap8GiB, timeout150s per invocation, one thread. Stage bound Way A and final E4 Lean sections exactly with stage631.py from parent containing q0631/inputs. CACHE.tsv names 13 verified source/object pairs; compile from exact source or reuse only the corresponding checked exact objects, not an unrelated installation.

Copy proof modules to T. Set LEAN_PATH=T/olean:T/reference/lean/E4:T/reference/lean/E4-shelf:T and LEAN_NUM_THREADS=1. In this order:
PackedColour, PlainColour (bound dependency of ActualLeaves, not a second selected runnable graph), ActualLeaves, ColourMath, ColourGraph631, ColourGraphFacts631, ColourGraphErrors631, ColourLoops631, ColourPrefix631, ColourMain631, ColourWhole631, ColourErrors631, ColourTyped631, ColourTheorem631, FirstError631, Price631, PriceJoin631, PriceExamples631.

For each, from T:
    flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 150 "$@"' _ "$L" -j1 -s65536 -o olean/MODULE.olean MODULE.lean
Concrete price checks are individual modules under concrete/; MAP.json binds each prior observation to the one corresponding mathematical start. Copy and invoke separately under the same cap. They use returns_of_computed and kernel rfl, not a trusted external native decision. Independent graph frame: run DumpPacked.lean with --run, and frame-json.py packed.json; compare bytes locally, publish digest only.

Reference native contribution details in native/MEASUREMENT.md; all 18 staged source bindings, GCC/OCaml dependencies and exact executable digest there. Use its separate pre-run freezes and replay instructions. Native runs (4GiB VM, 60s timeout, line and stream caps) stream public aggregates, digests and durations only. Reader graph follow-up is reader-run/REPORT.md and freeze. For price calculation use python3 -B price/price.py PRIOR626 with the bound prior delivery path; current-ratios.py recomputes ratios against frozen current native plan. Kernel allowance premises vs hand source-specific induction explained in PRICE-PROOF.md.

New-file patches 13–18 are standalone proposed extension after one-shelf patch12. Apply to a new scratch tree only, patch --batch --fuzz=0 -p1, compare seven plus proof source images as appropriate. Registration, series installation, full shelf integration and independent compiler acceptance NOT RUN. Do not publish private raw event records.

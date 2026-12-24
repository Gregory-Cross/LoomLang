# Commands, versions and caps

All 271 explicit public SHA-256 files verified before use. Root-staged public base and bound prior deliveries only. No Git modification by workers. Shared build/run slot flock on loom-workshop-r5/build.lock, one heavy process at a time. Each heavy lead frontier layer locks and releases; lock-acquire scheduling changed separately (initial nonblocking starved, intentional Ctrl-C at completed layer1, see SCHEDULER-REVISION). No mathematical code/cap changed in that revision.

Lead compile: g++ -O3 -std=c++17 frontier.cpp -o frontier-r2 (locked, 4 GiB, 30s cap).
Lead runs (each own outer 1205s timeout, ulimit -v 4194304):
    ./frontier-r2 11 26 1200 2000000 LOCKFILE
    ./frontier-r2 12 28 1200 2000000 LOCKFILE
Executable acquires same shared flock internally per width, not external nested lock. Full E11/E12 completed no time/state/address cap. Elapsed lock waits due other queued jobs separated from layer computation. E11 summed4.063s, E12 summed13.973s lead layer ms. State cap 2M, peak693,248. Initial interrupted layer1 log preserved; no claim for it.

Independent first E11/E12: python -B reader_search.py 11 26 or 12 28 (4GiB, 180s, frozen 600k cap); E11 completes, E12 hits cap. Independent W24 complete rerun uses same code/cap. Separate authorized R2 only CAP literal to 2M, 4GiB/180s unchanged:
    python -B reader_search_r2.py 12 28
Full E12 R2 completes, algorithm 28.336754s. All original logs preserved. Run compare_classes.py DELIVERY PRIOR_0539_E10_JSONL; all shared exact maps equality asserted. No code sharing between lead/reader.

Multiplier exact direct search from bound 0539 search.cpp with only internal seconds→milliseconds change, recompiled g++ -O3 -std=c++17; first plan 269 targets, each 500ms and external2s, batches 40 under 4GiB/lock; target retries first20 remaining, 2000ms and external3s. Every result either exact or explicit interval; code and logs delivered. Reproduce table: python -B multipliers.py VERIFIED_DOT_DELIVERIES_ROOT DELIVERY; replay_multipliers.py DELIVERY verifies each new path cost. No execution of program purchases. Data sources prior 0531 exact SEARCH lines, 0539 exact target logs, reader/lead completed low-excess classifications. Unknown target interval lower from strongest completed finite class and direct exhausted budgets, upper binary route or exact-known smaller values.

Restricted transport: python -B transport-initial.py VERIFIED_0531_DELIVERY; separately freeze alternate pair policy then transport.py same input. Each under 4GiB and20s cap, completed. No new optimum search inside transport. 

Lean: generate candidate state/witness data using gen_cert.py N K data.txt, assemble_cert.py Finite-core.txt data.txt Finite.lean. N8 K15 attempted first 4GiB, -j1 -s16384, kernel failed allocation, preserve failed source/log. N5 K11 separately frozen, Lean 4.34.0 core Init, -j1 -s4096, 4GiB/90s, success. Generation/assembly repeated byte-identically final. No native_decide, no sorry; all final axioms standard. Toolchain version record separate.

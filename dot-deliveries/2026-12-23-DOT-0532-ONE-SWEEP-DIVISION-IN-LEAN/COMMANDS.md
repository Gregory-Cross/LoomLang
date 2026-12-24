# Reproduce
Linux by Dot, Lean 4.34.0 (x86_64, release, 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b), core Init only; no mathlib. In an isolated directory containing delivered Lean files and scripts, replace LEAN_BIN and BUILD_LOCK with your local toolchain executable and your dedicated build lock. Actual runs used one shared lock, -j1, -s131072. Proof builds and mutations capped at 8 GiB virtual address space and 120s per command, 180s max lock wait; panel capped at 4 GiB and 180s. Host reported ~9.7 GiB RAM, no swap. Time limit and lock are not evidence of kernel resources not measured; no elapsed timing comparison asserted.

1. Verify SHA256 against INPUT_BINDINGS at each full commit, then verify deliverable index.
2. Run the proof modules:
   flock -w 180 "$BUILD_LOCK" bash -c 'ulimit -v 8388608; exec timeout 120s "$@"' _ "$LEAN_BIN" -j1 -s131072 -o OneSweep.olean OneSweep.lean
   LEAN_PATH="$PWD" flock -w 180 "$BUILD_LOCK" bash -c 'ulimit -v 8388608; exec timeout 120s "$@"' _ "$LEAN_BIN" -j1 -s131072 -o ActionContract.olean ActionContract.lean
3. LEAN_PATH="$PWD" same locked/capped Lean command on Audit.lean; only declared core axioms permitted, no sorry/native_decide.
4. LEAN_PATH="$PWD" flock -w 180 "$BUILD_LOCK" bash -c 'ulimit -v 4194304; exec timeout 180s "$@"' _ "$LEAN_BIN" -j1 -s131072 --run Panel.lean
5. Set LEAN_BIN, BUILD_LOCK; python -B faults.py creates five local mutant copies, each checked with the same lock/memory/time cap. Expected nonzero kernel exit with theorem errors and independently concrete #eval witness. No mutation to original bytes.
6. No OCaml/C compiler or installed evaluator run; no code beyond the explicitly sealed public inputs read for mathematical/source comparisons. Deliver just this packet, not source-tree edits.

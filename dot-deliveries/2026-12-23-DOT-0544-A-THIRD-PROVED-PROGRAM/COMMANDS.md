# Reproduction, all isolated cloud Linux
Verify exact per-file SHA256/length from INPUT_BINDINGS parts. Actual 401 exact bytes checked. Copy these deliverables into a new scratch directory and keep public source tree read-only. No Codex/Work/Windows task.

Set LEAN_BIN to Lean 4.34.0 release commit 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b, E3_CACHE to a built core whose transitive module sources equal the bound base (CACHE-BINDINGS; actual 11 source matches to prior full build and reused compiled artifacts), BUILD_LOCK to your own shared lock. For a truly fresh replay build the exact E3 core from the bound base first; this card reused the exact matched cache, not a fresh aggregate. Use one thread, -s131072, max virtual address 8GiB, 120s/module, up to180s lock wait. Core library only.
 
    mkdir -p olean/Shelf
    python -B resolve.py PROGRAM.json > Shelf/DoubleJSON.lean
    for f in ProofTools ProofCompact DoubleStatement DoubleJSON DoubleExpanded DoubleLemmas DoubleCompact DoubleScope; do
      ./run.sh -o "olean/Shelf/$f.olean" "Shelf/$f.lean"
    done
    ./run.sh Shelf/Audit.lean

ProofTools/ProofCompact are exact new-file bytes from supplied 0002-walk-proofs.patch verified by full postimage identity. Baseline and compact proof do not import each other. DoubleControls.lean executes Lean model with actual bound source:

    LEAN_PATH="$PWD/olean:$E3_CACHE" flock -w 180 "$BUILD_LOCK" bash -c 'ulimit -v 4194304; exec timeout 180s "$@"' _ "$LEAN_BIN" -j1 -s131072 --run Shelf/DoubleControls.lean
    python -B mutations.py

Five fault invocations should fail Lean proof checks; #eval prints concrete wrong result and price. Script uses copy of statement, exact JSON theorem and expanded proof, no source mutation outside scratch. Mutant log has no raw private event records.

Actual Linux by Dot build: exact supplied reference/ocaml/linux-quickstart.py (read before use), run.py and source locks from 875e89 base. In a separate build directory outside staged source, PATH contains OCaml4.14.1 and GCC14.2.0; use script's build branch with one lock, 4GiB outer cap (script tightens to 1GiB), 120s overall. It stages regular sources and writes exact Compat module. Native executable and source digests in NATIVE-* bindings. 

    python -B native_controls.py /path/to/bound-input-tree /path/to/evaluator "$BUILD_LOCK"
    python -B native_schedule.py /path/to/bound-input-tree /path/to/evaluator "$BUILD_LOCK"
 
Native scripts use the bound examples/run.py make_start and ordinary observe for healthy/mutated resource cases; schedule supplement verifies returned projection stop and total summed debit. Native variants change JSON only in memory; run under per-run 1GiB cap, 30s timeout, one lock at a time. 32 actual native runs, all pass. No raw emitted records in delivery. Public result categories, paid sums, lengths/digests only.

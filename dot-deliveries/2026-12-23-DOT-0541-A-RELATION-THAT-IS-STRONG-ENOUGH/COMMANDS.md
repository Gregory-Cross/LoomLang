# Reproduction (cloud Linux scratch; no owner-PC execution)
All paths relative scratch root. Use named public inputs only; verification reads original inputs and SHA-256 manifests, not withheld/external files. Initial/revised relation and grammar hashes and source snapshots preserved. Author model tests use pure Python; final program test under shared heavy slot and 1 GiB address-space cap; initial/revised short interpreter calculations were not compiler builds, no raw output streams. Script commands:
    ulimit -v 1048576
    timeout 90s python -B q0541/delivery/model-initial.py 1000
    timeout 90s python -B q0541/delivery/model-revised.py 1000
    flock -w 90 loom-workshop-r5/build.lock timeout 90s python -B q0541/delivery/model.py 1000
    timeout 30s python -B q0541/delivery/model-targeted.py
    timeout 30s python -B q0541/delivery/relation-faults.py
The model final source freezes in MODEL-FAULT-FINAL.sha256. Initial and intermediate source snapshots retained with their corresponding logs. The targeted 13 probes executed revised model (prior to entry supplier normalization in final), same AST set and stage logic.

Lean run on installed official core Lean:
    L=q0327/toolchain/lean-4.34.0-linux/bin/lean
    "$L" --version
    flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 120s "$1" -j1 -s8192 q0541/delivery/RelationInstructions.lean' _ "$L"
Initial 28 successes, extension failed reserved prefix field (retained failed draft as txt), final corrected 34 theorem outputs. Never assume error-recovery axioms are accepted theorem; final output only allowed axioms. No C native, emitter, compiler checker, imported Lean project, or installation run.

Input bindings: INPUT_BINDINGS.json is an index. Concatenate each ordered part's raw bytes without adding separator, verify per-part SHA and byte count, then original SHA, byte and line counts; parse as JSON with 1,067 distinct records. Exact original staged manifest preserved byte-wise in parts.

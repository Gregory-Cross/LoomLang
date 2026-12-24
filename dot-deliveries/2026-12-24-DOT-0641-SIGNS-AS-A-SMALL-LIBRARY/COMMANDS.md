# Reproduction — Linux author evidence, exact named public inputs

Q is absolute staged card root (Q/inputs contains 632 exact hash/length-bound paths); D is this delivery, W new empty scratch, LOCK single shared heavy lock. Verify INPUT_BINDINGS and shards first. No source outside named inputs, no user PC. Exact named final patches applied scoped (reference/ocaml and compiler/m2/editions), not full integrated proof shelf installation. Existing official OCaml4.14.1 and Lean4.34.0 on PATH or explicit path.

    mkdir -p "$W/tree/reference" "$W/tree/compiler/m2"
    cp -a "$Q/inputs/reference/ocaml" "$W/tree/reference/"
    cp -a "$Q/inputs/compiler/m2/editions" "$W/tree/compiler/m2/"
    cp "$Q/inputs/.gitattributes" "$W/tree/"
    for p in "$Q"/inputs/cloud-deliveries/2026-12-24-last-lines-four/series/[1-8]-*.patch; do
      (cd "$W/tree"; git apply --check --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p"; git apply --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p")
    done
    flock -w 180 "$LOCK" timeout 150 python -B "$W/tree/reference/ocaml/linux-quickstart.py" "$W/ref-build" build
    python -B "$D/generate.py" "$W/programs"
    python -B "$D/panel.py" "$W" "$Q"
    python -B "$D/reader-panel.py" "$W"
    for group in hand price det; do
      python -B "$D/run.py" "$W" "$W/ref-build/evaluator" "$LOCK" "$W/$group-results.jsonl" --group "$group"
    done
    python -B "$D/run.py" "$W/reader" "$W/ref-build/evaluator" "$LOCK" "$W/reader-results.jsonl" --group reader
    mkdir "$W/decimal"
    ln -s "$W/programs" "$W/decimal/programs"
    python -B "$D/decimal-panel.py" "$W/decimal" "$Q"
    python -B "$D/run.py" "$W/decimal" "$W/ref-build/evaluator" "$LOCK" "$W/decimal-results.jsonl" --group price
    flock -w 180 "$LOCK" sh -c 'ulimit -v 8388608; ulimit -c 0; timeout 150 lean -j1 -s65536 "$1"' sh "$D/SignedMath.lean"

For replay from the distributed delivery, panel.py needs the frozen HAND-CASES.tsv at Q/delivery/HAND-CASES.tsv (use Q with copied original file, unchanged SHA). Compare generated program files and plan shards with exact distributed hashes and start hashes before running. The actual regular evaluator quickstart uses an internal1GiB VAS and outer150s deadline; reference execution 4GiB VAS, 60s cap, stdout128MiB, line8MiB, stderr1MiB; one shared lock per observer, 180s wait; no private raw events retained or published. Lean core proof 8GiB VAS, one thread, 65536 KiB stack, timeout150s and lock180s. No actual compiler/native/installed run. Math theorem pure S and Int, no actual source/Runs bridge or integrated eleven-patch shelf kernel package claim. Decimal supplement separate frozen panel. Actual hand/reader/determinant both observers, width price panels ordinary.

Freeze sidecars normalized to logical delivery filenames, exact hash bytes preserved. MATH-R1/R2 failed source/log preserved, final successful theorem is SignedMath.lean with MATH-R3.log.

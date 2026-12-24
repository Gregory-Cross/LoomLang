Stage exact public-inputs SHA paths. Reconstruct E4 only in new work: git apply --check --include='compiler/m2/editions/E4/**' followed by git apply --include for nine patches in order. No repository writes.
In q0526: flock ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 300s python -B delivery/schedules.py'
Same flock and cap for retention-check.py, candidate-c.py (120s), order-check.py (30s), workloads.py (60s).
Model copy exact 0521 model-revised/blind.mjs and admission.mjs; python -B delivery/variants.py on fresh exact copy (already applied, don't repeat on amended file).
For arms old A B AB B-independent:
    flock ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 120s env DIVISION_PROPOSAL="$1" node delivery/run-variant.mjs' bash "$arm" >"$arm-private.jsonl"
Then python -B delivery/compare-variants.py >delivery/VARIANT-SUMMARY.jsonl. Requires all five local digest-only summaries. Full output bodies not persisted. No altered reference/compiled runs.

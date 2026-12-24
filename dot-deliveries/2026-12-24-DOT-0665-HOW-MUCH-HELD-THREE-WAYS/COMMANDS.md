All commands use a fresh temporary workspace and a shared blocking build/run slot. Set ROOT to the verified staged card input directory, D to this delivery directory, T to a fresh temporary directory, PRIOR to the exact verified earlier Linux reference build directory and LOCK to the shared slot. No raw record files are retained. Source verification must pass before the prior binary is reused.

    python -B "$D/verify-source.py" "$ROOT" "$T/verified" "$PRIOR"
    python -B "$D/panel.py" "$ROOT/inputs/examples" "$T/starts"
    python -B "$D/supplement.py" "$ROOT/inputs/examples" "$T/starts"

Concatenate the scratch PANEL.json and SUPPLEMENT.json arrays, maintaining order, in the scratch index only; compare to the frozen original and supplement hashes in this delivery. Original source start digests are the authority for replay. Run model-panel.py from D with the frozen retrospective model installed as hold-model.py in an isolated copy for R1, then run with the final prospective model for R2. Do not modify the originals in delivery.

    flock -w 180 "$LOCK" bash -c 'ulimit -v 4194304; timeout 120s python -B "$@"' bash "$D/model-panel.py" "$T/starts" "$T/model.jsonl"
    flock -w 180 "$LOCK" bash -c 'ulimit -v 4194304; timeout 150s python -B "$@"' bash "$D/reference-panel.py" "$T/starts" "$PRIOR/evaluator" "$ROOT/inputs/cloud-deliveries/2026-12-24-show-alive/tool/alive.py" "$T/reference.jsonl" "$T/model.jsonl" shelf-low

Repeat the final command with shelf-high and own, serially; append to the same scratch aggregation. The actual reference replay used R1 mathematical predictions. The prospective refinement changes only the model's last-read policy. Compare the eight R2 peak values to the already recorded aggregate peer maxima without new execution. No need to rerun peers to recalculate the R2 comparison. Linux OCaml prior image validated against exact staged patch 1 locks, no fresh compiler claim.

No invocation of the historical tool's resource-limit simulation option or modification of the reference evaluator was made.

Use only the exact staged public card inputs. Set Q to the staged card root, D to this delivery directory, T to a fresh temporary directory, PRIOR to the earlier exact-source-matched Linux reference build directory, and LOCK to the shared build/run slot.

    python -B "$D/reconstruct-page.py" "$Q" "$T/page"
    python -B "$D/verify-source.py" "$Q" "$T/verified" "$PRIOR"
    python -B "$D/positive-model.py" "$T/starts"
    flock -w 180 "$LOCK" bash -c 'ulimit -v 4194304; timeout 90s python -B "$@"' bash "$D/run-positive.py" "$T/starts" "$PRIOR/evaluator" "$T/observations.jsonl"

Compare the generated forecast bytes to FORECAST.json, all raw/regular source identities and the exact Linux image digest to SOURCE-CHECK.json, and compare aggregate result/paid pairs with OBSERVATIONS.jsonl. Host time and stream digests associated with an identical start are separate fields; elapsed time is not a logical price. No raw record files are written. Do not claim a build from the twelve-patch page; only eleven were supplied, and the reused image is source-matched to the supplied regular reference code.

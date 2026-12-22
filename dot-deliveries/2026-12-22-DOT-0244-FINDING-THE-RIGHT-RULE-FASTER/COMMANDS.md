# Reproduce the desk test only

From an empty writable directory containing model.py:

    flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B model.py'

Executed in q0244/delivery with stdout/stderr in MODEL.log, exit 0. Inputs separately rehashed against INPUT_BINDINGS.json; VERIFIED counts: pairs/equal, match+unmatch, heads/rejected, heads+unreached, freshness saved equals cache hits, cache lookups equal baseline retrievals, failure-kind sums. See VERIFY.log. No original compiler source was executed or built. MODEL.log reflects whole run, not per-arm elapsed timings. JSONL files regenerate from the frozen code/seeds; full output hashes in GENERATED-HASHES.json.

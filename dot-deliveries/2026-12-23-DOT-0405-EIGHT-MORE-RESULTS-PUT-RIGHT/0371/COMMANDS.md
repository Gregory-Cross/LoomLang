Cwd card scratch containing inputs/ and delivery/. Rehash all files in public-inputs manifest before use. Patches applied with patch -p1 for flat 0348/0354 page/proofs in scratch, patch -p3 for 0353 full delivery paths in scratch. Bound original untouched, no Git action. 
    python -B delivery/make_templates.py 
    python -B delivery/make_examples.py
Actual native panel and checks (one child at a time, shared lock):
    (ulimit -v 1048576; timeout 180 python -B delivery/test_gallery.py . ../workshop-base356/build/evaluator ../loom-workshop-r5/build.lock)
    (ulimit -v 1048576; timeout 120 python -B delivery/revalidate.py . ../workshop-base356/build/evaluator ../loom-workshop-r5/build.lock)
    (ulimit -v 1048576; timeout 120 python -B delivery/controls.py . ../workshop-base356/build/evaluator ../loom-workshop-r5/build.lock)
    (ulimit -v 1048576; timeout 90 python -B delivery/test_supplement.py . ../workshop-base356/build/evaluator ../loom-workshop-r5/build.lock)
    (ulimit -v 1048576; timeout 15 python -B delivery/gallery.py groups delivery/reader/B/claim.json --evaluator ../workshop-base356/build/evaluator --lock ../loom-workshop-r5/build.lock --start work/B-retry.start.json --record work/B-retry.jsonl)
Template generation reproduces exact template files and rows from bound inputs; catalog SHA anchored in gallery.py. If regenerated SHA differs refuse. For user run from delivery directory, commands in START-HERE. No shell invocation from user JSON. 
Sample archive: strip LF, concatenate base64 parts in manifest order, decode, gzip decompress and read tar, verify each member hash. Complete primary/supplement raw record bank not delivered (large); raw lengths/SHA/start hashes in logs, exact JSON examples and graph templates regenerate byte-identical starts. No 64MiB incomplete prefix delivered; original/retry hash in reader/B and B-RETRY, exact new input stored. 

0405 correction commands from corrected folder with trusted exact historical evaluator, actual shared slot:
    python -B bind_gallery.py --evaluator "$EVALUATOR" --lock "$LOCK" --out my-binding.json
    python -B gallery.py prime examples/01-prime.json --evaluator "$EVALUATOR" --lock "$LOCK" --binding my-binding.json
    python -B retest_stops.py "$EVALUATOR" "$LOCK"
    python -B replay_controls.py "$EVALUATOR" "$LOCK"
Use fresh outputs. Retest_stops expects delivered HISTORICAL-BINDING as test evidence. Wrap parent in 1GiB/timeout per REPORT. Original sample archive parts >100000 bytes split losslessly; concatenate pieces listed in ARCHIVE-RECHUNK.json, check original part hashes, then ordinary archive decoding. Original reports/manifest refer to original bytes.

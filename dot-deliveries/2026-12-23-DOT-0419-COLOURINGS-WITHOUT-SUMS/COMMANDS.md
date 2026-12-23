# Replay commands and tool boundary
All Python invoked -B; memory cap 1GiB address space. All native children serialized on same shared lock and each had 5s wall timeout, 64MiB output cap. Actual historical evaluator (bound prior author binary, same digest):
c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad.
SOURCE 0393/NATIVE-BINDINGS.json and 0371/gallery.py name this digest; 0393's report records Linux OCaml4.14.1, GMP6.3.0, Zarith1.13, m4 1.4.19. This card checked the existing binary SHA before every native harness series. No new build, no base-current-source equivalence or installation claimed. Native adapter reads only the SHA-bound historical gallery.py for paid prefix/result-record decoding, not its semantic checker. Independent model is model.py, and separate pattern enumeration in panels.py. 

From delivery directory and with bound inputs staged in ../inputs, create ../work. Use EVAL and LOCK variables to identify the same evaluator and shared lock; no reader should substitute an unverified binary. Commands as executed in the cloud, with tool paths parameterized:

    flock -w 120 "$LOCK" bash -c 'ulimit -v 1048576; timeout 120 python -B panels.py; timeout 120 python -B upper.py'
    (ulimit -v 1048576; timeout 180 python -B native.py "$EVAL" "$LOCK")
    flock -w 120 "$LOCK" bash -c 'ulimit -v 1048576; timeout 120 python -B structure.py'
    (ulimit -v 1048576; timeout 120 python -B chunk.py "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 180 python -B upper_chunk.py "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 120 python -B hand_control.py "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 120 python -B price_audit.py)

Historical R0 records in r0/ intentionally retain wrong-kind incomplete observations. R1-CODE.sha256 refers to then-current e3.py, exact recovered snapshot is r1/e3.py (same SHA). Other R1 files unchanged by optional structure/chunk specialization, except native harness extensions before subsequent frozen passes. FINAL-CODE.sha256 binds current sources. Verify 8 unstructured lower program digest identities against LOWER-MODEL.jsonl; optional mapping/segment defaults unchanged. Upper program/tree files are generated deterministically by upper.py. CHUNKS.jsonl/UPPER-CHUNKS.jsonl bind program and start bytes, record hashes and lengths, not all massive raw records. Two retained complete native record samples (S2-valid, W3-valid) are gzip-compressed base64: decode to gzip then decompress and verify native recorded SHA/byte length. No cap stream treated as a complete proof. R0 code snapshot not retained, logs identify specific corrected behavior; R1 inputs/graphs and all current evidence reproducible by current source. 

Final cut and sample audit: (ulimit -v 1048576; timeout 120 python -B final_audit.py). No native invocation. FINAL-AUDIT.log verifies all 65 batch model/record result bindings in ledger and cut prefix group coverage, and retained lower raw sample hashes.

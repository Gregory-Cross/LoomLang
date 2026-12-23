# Replay commands (public scratch; no owner PC)
From new scratch containing exact staged card inputs and delivery code:
    python -B delivery/stage.py inputs/reference/ocaml build > delivery/STAGED.json
    cp inputs/dot-deliveries/<0413-delivery>/compat.ml build/compat.ml
    timeout 180 bash delivery/build.sh OCAML_PREFIX SHARED_LOCK build > delivery/BUILD.log
Primary stream driver uses scratch build/evaluator and shared lock beside scratch (loom-workshop-r5/build.lock); adapt location to a single exclusive lock common to your jobs. No output cap and 4GiB address-space cap. Run sequentially (not a new concurrent campaign):
    python -B delivery/stream.py base > delivery/RUNS.log
    python -B delivery/larger.py > delivery/LARGER.log
For separate timing-only sample:
    python -B delivery/profile.py build profile-build > delivery/PROFILE-STAGED.json
    timeout 180 bash delivery/build.sh OCAML_PREFIX SHARED_LOCK profile-build > delivery/PROFILE-BUILD.log
    python -B delivery/profile-run.py > delivery/PROFILE-RUN.log
Primary stream has no output size cap. Profile intentionally produces stderr timing rows, which generic primary matcher flags MISMATCH (expected silent primary); rely on explicit same_raw and exit0 fields for profile byte-identity. This is not a primary evaluator error. Numeric timings are observations, not reproducible byte assertions.
For final archive/table/report:
    python -B delivery/pack.py
    python -B delivery/table.py
    python -B delivery/finish.py
SAMPLE-ARCHIVE.json lists all sample chunks, member raw record hashes/lengths/line counts. Concatenate numbered base64 parts in listed order, decode to xz, decompress to tar containing raw JSONL members. Temporary per-sample gzip hashes are provenance of the scratch spool, not archive member encoding. Reader audit is read only; pass the decoded 0423-petersen-full.last.jsonl sample as argument, verify SHA 3327724dcea2a10e8b505525bc75e3f7653fa7114dd26fd2cd86182ec9a0279b before use. For profile, checksum is same original full stream; per-category timing wrappers are documented in PROFILE-FREEZE, profile.py and staged digests.

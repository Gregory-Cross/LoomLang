Run in a scratch workspace from the card's verified public files, not the owner's PC. Python standard library, no native program execution. Python version recorded separately.

1. Before reading any implementation: compute SHA-256 of RELATION.md, RUNTIME.md, THEOREM.md and all manifest files. Freeze independent.py, FREEZE.md (FIRST-FREEZE.sha256).
2. Only after freeze read textcheck.py, corpus.py, bank.py and a1_emit.py. Run

```sh
flock -w 120 build.lock bash -c 'ulimit -v 4194304; timeout 120 python -B delivery/experiment.py inputs'
```

The actual lock is the one shared with other cloud jobs; relative paths here are placeholders to keep the report portable. The command used a 4 GiB virtual-memory cap, 120-second wait and execution caps. First harness failed on a malformed descriptors string; corrected without changing frozen checker. First fault pass found 30 mutations, two recipes failed to recognize actual declaration/conditional syntax. The second pass corrects those two patterns only; preserve first results. No runtime scripts from prior unbound revisions executed. No C executable, Lean proof, or installed build run.

The second invocation had a 120s lock wait and did not start. The subsequent invocation waited up to 240s and ran both experiment.py (120s cap) and reader-control.py (10s cap) in the same slot, 4 GiB cap. Exited 0. Both controls and all 50 distinct changed text digests in experiment.log. No native code run.


Independent checker-reader replay from card scratch root: copy the untouched delivery/checker-reader-probe.py to the card root (where public-inputs.json and inputs/ exist), then run python -B checker-reader-probe.py under a 1 GiB address-space cap and 30s timeout. This executes only the frozen token checker, not mutated C. Its frozen prediction digest is in checker-reader-freeze.sha256.

Input-binding reconstruction: read INPUT_BINDINGS.json as index, concatenate parts in array order without adding separators. Verify each part's byte count and SHA-256 and the reconstructed original byte count, line count and SHA-256, then parse that byte string as the original JSON. Example (standard library):
    import hashlib, json, pathlib
    p = pathlib.Path(".")
    i = json.loads((p/"INPUT_BINDINGS.json").read_text())
    chunks = [(p/x["path"]).read_bytes() for x in i["parts"]]
    assert all(len(b)==x["bytes"] and hashlib.sha256(b).hexdigest()==x["sha256"] for x,b in zip(i["parts"], chunks))
    b = b"".join(chunks)
    assert len(b)==i["original_bytes"] and len(b.splitlines())==i["original_lines"]
    assert hashlib.sha256(b).hexdigest()==i["original_sha256"]
    original = json.loads(b)
    assert len(original["files"])==i["original_file_records"]

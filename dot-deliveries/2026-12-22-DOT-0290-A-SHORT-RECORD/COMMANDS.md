# Reproduction (from this delivery directory)
All reads were from the seven named public blobs only. Input hashes are in INPUT_BINDINGS.json. For the model, run serial under a 1 GiB address-space cap, stdlib Python, no packages, no installs:
```sh
flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B run.py > RUN.log 2>&1'
```
The first run was stopped by packaging a raw LF string (after assertions); corrected by using the same decoded JSON record objects; final run produced the listed JSONL and RUN.log. To reproduce the full original line bytes of a row of TOY-RUNS.jsonl, parse that row and encode each object in its full or short array with wire.canon. No address-space cap hit. Replaying replaces generated logs, so do it in a separate scratch copy. No native code or external tool was built/run.

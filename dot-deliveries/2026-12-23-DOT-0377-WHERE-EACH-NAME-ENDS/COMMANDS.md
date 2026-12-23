From delivery directory, under 1GiB virtual address cap (ulimit -v 1048576):
- python -B mark.py SOURCE.loom OUTPUT writes OUTPUT.loom and OUTPUT.json. --library requires bound library SHA file.
- timeout 600s python -B replay.py --scope SCOPE_EVALUATOR --last LAST_EVALUATOR --lock SHARED_LOCK --peaks PEAKS (binary SHA pinned, --first/--end subsets). Without exe flags model only. Draw.py generates exact starts; --peaks includes sample peak roots in log.
- timeout 60s python -B checker_panel.py BOUND_0374_PACKET --scope SCOPE_EVALUATOR --last LAST_EVALUATOR --lock SHARED_LOCK --out NEW_OUTPUT, then separately frozen --maxevents 10000. Archive member digests checked; native transport same.
- change.py exact local paired replay uses sibling bound executables and shared lock in relative scratch layout, not owner path.
- provenance.py verifies reused sibling artifacts against bound 0302 manifest and peer patch hashes; no unbound source text read.
- Archive: concatenate named b64 parts stripped of trailing LF, decode and gunzip JSON. Member values base64 of exact log/checker files; verify SHA/size against ARCHIVE.json.

Under 1GiB virtual memory limit (ulimit -v 1048576), scratch only:
- python -B suggest.py DOCUMENT.json (suggestions only); --emit NEW_SCRATCH.json explicit candidate generation, output must not exist.
- timeout 10s python -B historical.py > HISTORICAL.jsonl (exact source packet directory and checked archive, no unbound imports).
- timeout 80s python -B native.py > RUN-R0.jsonl (uses bound 0361 originals and previously verified Linux evaluator path relative to scratch, shared lock, 5s/1GiB/8MB per child).
- timeout 30s python -B supplement.py > RUN-R1.jsonl (only two-equations with separately frozen 64MiB stream, unchanged time/memory). It references initial run log and generated exact candidate; preserve these at same relative paths.
Native logs hash original and changed start/record, distinguish caps. Actual candidate starts delivered separately; old original bytes fetched via input manifest. Replay do not change grant/schedule. All price/reader counterexamples by hand, not native.

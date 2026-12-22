Public pin 1ed640407fbb42eec97961bb06c82008104670e8; parent verified SHA-256 on Acer using read-only pinned blobs, acquired only listed blobs from exact public bare fetch in cloud scratch, checked FETCH_HEAD and digest. Independent helper rehash of extracted public files recorded in INPUT-RECHECK.log. Python 3.12.16 and git 2.56.1. All model execution only Python standard library, sequential and virtual memory capped 1,048,576 KiB; no native or repo executable/import; own new files only.

Model runs (relative to q0211/delivery; shared scratch lock written here portably as absolute-root path placeholder; actual shared lock named queue-check.lock):
- `flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py'`
- `flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B run_checks.py checker' | tee CHECKER.log`
- `flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B semantic_controls.py' | tee SEMANTIC-CONTROLS.log`
- `python -B derive_evaluator.py` (source transformation only, no project code); `wc -l checker.py matched_evaluator.py desk.py run_checks.py`.
- Derived emitter 35 controls performed in a single bounded inline Python block, re-run command in LOC-COMPARATOR.py.
- `flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B scope_controls.py 3000' > SCOPE-INITIAL.log 2>&1` exit 1 (9,000 lines, below cap; control setup expectation mistaken, not checker issue); corrected count `4000` yielded 12,000 rows and CAPPED, four controls passed. Traceback cloud-local absolute scratch prefix omitted in saved initial log. Initial inline cap test had same mistaken multiplier and failed assertion, repeated scripted to preserve explicit output.
- SHA freeze file first path is relative to q0211, second relative to delivery, independently rechecked both by basename from delivery with Python hashlib after all runs. First checker bytes unchanged and seal matches.
- Rechecked all 42 source/start blobs, verified local output JSON and all bound digests; output bindings written last.

No actual E3 record stream, descriptor body or compiled/reference native run, no actual release gate. NOT RUN. Model largest corpus 40 scoped observer trials, 15 own records, 2,102 mutations, 4 scope controls and 35 non-independent matched derived emitter controls. CAPPED only one deliberately exceeded model line-count cap; no intended ordinary trial capped. All counts in REPORT and machine-readable outputs.

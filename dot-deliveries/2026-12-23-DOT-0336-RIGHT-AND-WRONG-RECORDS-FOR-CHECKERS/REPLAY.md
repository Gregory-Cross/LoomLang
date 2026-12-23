# Replay without external dependencies
The checker protocol is one compact JSON envelope per process over stdin, with doc_b64, record_b64, observer and question. No expected label or ID is passed. Exact standard output is one of right/wrong/unknown followed by LF; nonzero exit, other output, timeout or cap is incomplete and fails the runner. A different implementation can replace checker.py in the argv below. 

In scratch, put this delivery's files in a folder called delivery and create own shared lock if not already in the workshop's serial native slot. Decode exact corpus and explanation ledger; optionally verify OUTPUT_BINDINGS manifest first. All commands use 1GiB address cap. The actual campaign used existing workspace serial lock at loom-workshop-r5/build.lock; when using an independent machine use its dedicated shared slot instead.

    python -B delivery/decode_archive.py requests.jsonl > requests.jsonl
    python -B delivery/decode_archive.py index.jsonl > explanations.jsonl
    export CHECK_LOCK="$PWD/checker-slot.lock"
    ulimit -v 1048576
    timeout 180s python -B delivery/runner.py delivery/INDEX.tsv requests.jsonl -- python -B delivery/checker.py

Runner requires exact fixed 884 row inventory, unique IDs, identical label counts, full matching SHA for each request; INDEX.tsv is deliberately small. To use arbitrary checker, replace the arguments after -- only, use an independent language implementation, no source dependencies of ours. Per subprocess 4 s and 1 MiB channel bound. Program checkers must implement the three-valued protocol, including external authenticity/intent question returning unknown. Do not mistake a generic external query for malformed record.

To recreate generation: in a scoped cloud scratch with verified public inputs under q0336/inputs and exact regular Linux old evaluator at workshop-base3332/build/evaluator plus shared loom-workshop-r5/build.lock, place the delivery positive.py, analysis_more.py, bank.py, valid_pairs.py in q0336/work. Python -B under 1GiB then run those in that order; positive.py reads 0307 strict adapter from pinned input and uses old actual 0333 archives complete only. It creates new small starts and captures under lock, finite timeout and byte caps. analysis_more adds explicitly pre-frozen subject cut cases. bank creates immutable synthetic copies only, not operational variants. valid_pairs separate postfreeze positive controls. Their exact archived bytes mean native replay is optional. The E3 page does not claim newer descriptor binding; no fresh actual reference evaluator was run. Use the pre-run freeze files and exact raw input hashes to compare original attempts, not simply trust a regenerated ledger. 

Runner negative controls use runner_controls.py (copy into q0336/work) and exact decoded corpus there. Bound total outer timeout, checker slot and child caps. The three /bin/echo verdict constants are harmless stubs, not mutated actual runtime.

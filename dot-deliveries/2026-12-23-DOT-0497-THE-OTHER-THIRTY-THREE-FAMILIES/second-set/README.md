# Second set for another evaluator
This is a bounded, Linux reference-derived comparison set.
It is not an installation or conformance qualification.
The 28 documents were selected from static edge maxima,
not from detected mutation outcomes.
See ../EDGES.json for the underlying syntax census.
The complete selection is in selection.json.
Its hash was frozen before replay and mutant execution.
See ../SECOND-FREEZE.md and ../SECOND-FREEZE.sha256.
Each document contains one trailing LF, for storage.
The actual program-stdin payload omits that last LF.
The request arguments are the batch/start key,
observer, program-stdin, then exact payload byte count.
Two observers are called for each document:
ordinary and linked-exact.
The expected file lists both exact answer digests.
It also lists the exit and byte count for each answer.
No private returned record bodies are redistributed.
Each admitted record is less than 200,000 bytes.
The maximum on this run is 63,491 bytes.
An answer must have the specified exit,
the specified exact bytes (by SHA-256),
and no stderr for these successful starts.
Run from any working directory:
`python -B run.py /path/to/evaluator`
The helper finds documents relative to itself.
This does not distinguish a shared evaluator defect.
It records byte equality, not mathematical correctness.
See capture.json for every tested document.
A timeout or crash is never an accepted match.

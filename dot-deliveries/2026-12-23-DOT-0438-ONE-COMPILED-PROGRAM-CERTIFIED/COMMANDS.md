# Reproduction (Linux cloud; no native compile)
SOURCE binding: verify INPUT_BINDINGS.json against staged exact bytes before use; prior manifests expanded by coordinator. Trial imports only bound writer Python files and the 0406 corrected page evaluator. Edition function replaced only to return exact E3 proposal descriptor pin, because descriptor.json and checks.json not sealed. No change to writer source.
- FREEZE.md and CHECKER-SPEC.md before writer panel; CHECKER-FREEZE.sha256 and PANEL-GENERATOR.sha256 before panel; python -B panel.py generates DOCS.jsonl and PANEL-FREEZE.sha256.
- In card delivery directory: (ulimit -v 4194304; flock -w 180 SHARED_LOCK timeout 180 python -B trial.py); likewise python -B mutation.py. Shared serial lock from root; no concurrent heavy check. First trial lock wait timed out without any rows; later run separate.
- Checker CLI: python -B checker.py EXAMPLES/sum.json EXAMPLES/sum.c (without writer import).
- Mutants never built or run. Mutation counterparts are only source docs run in bound earlier page interpreter; not observed C behavior.
- No current runtime image, executable, native agreement or checked machine code.

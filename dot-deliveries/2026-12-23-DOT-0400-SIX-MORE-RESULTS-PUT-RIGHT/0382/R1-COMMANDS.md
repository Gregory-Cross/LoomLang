Prior card inputs from public intake: 125 exact 0382 paths incl peer
review and patch, plus exact bound 0302 evaluator dependency manifest.
Review read before patch. Input SHA/size verified then copy artifacts;
archive manifests preserved, old OUTPUT renamed ORIGINAL-OUTPUT_BINDINGS.
q0400 delivery/0382 new scratch owns all files.
Patch applied per file in scratch with patch explicit destination;
prior text archived. Additional WRITER wording and REPORT/HANDOFF.
Source locks hash-only at prior exact and current base via git show,
no unbound source code was used to select semantics; prior image
verified and used on Linux by Dot.
Sequential commands from corrected folder, each under ulimit -v 1048576:
    timeout 12 python -B r1-bind-source.py > R1-BINARY-BINDINGS.json
    timeout 60 python -B r1-tests.py plan > R1-plan.log
    sha256sum R1-PLAN.jsonl > R1-PLAN.sha256
    timeout 600 python -B r1-tests.py replay > R1-native.log
    timeout 60 python -B r1-fallback.py model > R1-fallback-model.log
    sha256sum R1-FALLBACK-PLAN.jsonl > R1-FALLBACK-PLAN.sha256
    timeout 300 python -B r1-fallback.py native > R1-fallback-native.log
    timeout 60 python -B r1-two-level.py model > R1-two-level-model.log
    sha256sum R1-TWO-LEVEL-PLAN.jsonl > R1-TWO-LEVEL-PLAN.sha256
    timeout 120 python -B r1-two-level.py native > R1-two-level-native.log
All per-child reference runs acquire shared build.lock, cap 1GiB AS,
8,000,000-byte stdout/stderr files, timeout 12. All campaign and plan
exit0 records retained. R1-TEST-FREEZE-R0 and R1-PLAN-R0 preserve
initial hand Add invoice typo corrected before actual, requested
28 rather than 29; both original model passes preserved. No source or
test result fitted after native observations.

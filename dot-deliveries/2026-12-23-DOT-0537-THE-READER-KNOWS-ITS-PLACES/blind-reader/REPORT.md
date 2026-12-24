# Blind 0537 independent panel

Plan was constructed strictly from NAMES.md, START-TABLE.md, FREEZE.md and prior bound edition rules; neither second repair nor any previous author's generated panel was opened until plan.py and PLAN.jsonl were frozen. Plan contains exactly 600 unique (start hash,record hash) pairs, 300/300 across 30 independent mutation families × ten distinct starts. No oracle or actual evaluator records used. SHA256 plan.py b432bd6e2e63a590ac3981f80eacb26cbf57251476ca51a0f60d6ccc35794b3f, PLAN.jsonl 416035583aa2cf7b89d1bb87f84877cfd608f05f0b83cb0715f8a3bf13cae13b. Both full synthetic inputs generated in memory, only digests, indices/mutation recipes, verdicts persisted. Control recipe is same baseline generator, not a refitted answer. Names-only hand review NAMES-REVIEW.md, SHA256 0dfca41071fb081255a266ac75ebf05abc27178be9775f59f7a9017ccbbd7e76.

Start panel: 300 syntactically illegal document mutations, nonempty coherent or stale record accompanying each; admission-only classifier should DOCUMENT_REFUSED, complete nonempty record NO, empty record YES under permitted-stdout meaning. An UNVERIFIED response is not a correct refusal. Record panel: 300 linked-exact wrong records for ten legal ruled/arm collision programs, including equal-payload controls. Start classifier should ADMITTED, record NO; a document refusal is not success. Each underlying healthy ordinary or linked-exact baseline tested independently before interpreting mutations. Separate roles/lexical identities and exact record evidence are varied; not evidence of actual evaluator/native run or full admission theorem.

After final lead signal, SECOND-REPAIR.sha256 verified all four candidate source hashes; driver selects second only. Lock and cap: every invocation under flock loom-workshop-r5/build.lock and ulimit -Sv 4194304; timeout 30s per control/batch. Driver compares generated spec metadata to the pre-frozen manifest before testing and reports only safe metadata. No changes to plan after reveal.

Healthy controls completed: 20/20 ADMITTED and YES (10 ordinary minimal local roots, 10 linked-exact legal lexical collision roots). This includes equal-content payload controls (i0 and i9); no false positive counted merely from underlying invalid start. Six immutable 100-specimen batches queued separately under shared lock.

## Final result: PASS (bounded panel)

All six batches exited zero, 100 rows each. 300/300 changed starts classified DOCUMENT_REFUSED; 300/300 nonempty accompanying records NO; 300/300 empty record probes YES (permitted stdout only). No unverified or wrong class. 300/300 changed records on legal starts classified ADMITTED and record NO; no false acceptance or unexpected start refusal. All 20 baseline controls ADMITTED+YES. 600 unique frozen pairs preserved; source SHA and PLAN hashes verified unchanged after runs. No timeout/cap was reached once the lock acquired; waiting time on shared lock was not a test failure. No broader correctness/completeness conclusion; only this adversarial panel.

Record reasons: 30 winning-witness, 30 projection; 20 lexical-binding, 20 read-result, 20 pending-frame, 20 commit-debit, 20 unexpected-line; 10 each branch-binding, let-binding, branch-number, analysis-visit, subject-origin, callee-activation, control-site/activation, call-prepayment, call-bindings, holds-released, phase-order, projection-accesses, missing-line, structure-members. This includes 10 coherent expired-branch-source pairs (two same value and reference), all rejected via lexical binding check. Ordinary malformed selection shapes are document errors even though ordinary observer ignores well-typed selection faults. Illegal-start verdict separately confirmed rather than treating arbitrary record rejection as correct start admission.

Reproduction:
    (cd q0537 && sha256sum -c SECOND-REPAIR.sha256)
    flock loom-workshop-r5/build.lock bash -c 'ulimit -Sv 4194304; timeout 30s python -B q0537/blind-reader/run.py controls' > q0537/blind-reader/CONTROLS.jsonl
    for lo in 0 100 200 300 400 500; do hi=$((lo+100)); flock loom-workshop-r5/build.lock bash -c "ulimit -Sv 4194304; timeout 30s python -B q0537/blind-reader/run.py $lo $hi" > "q0537/blind-reader/RUN-$lo.jsonl"; done

All outputs contain only safe toy-specimen metadata, SHA256 and verdicts, no record bytes. No raw private evidence used.

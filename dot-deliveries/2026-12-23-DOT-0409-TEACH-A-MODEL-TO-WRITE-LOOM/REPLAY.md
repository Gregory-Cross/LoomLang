# Replay (historical Linux, no installation)
Verify input binding shards and output manifest, use original historical image whose SHA-256 equals HISTORICAL-IMAGE.sha256 (OCaml 4.14.1, official 0302 workshop). SOURCE-LOCK.json proves all 19 reference entries at historical 49c match bound 0302 dependency list. Current base f2d9 differs in 3 entries; do not reuse image as today's E3. Copied bound 0400/0374 notation.py and name_rule.py exactly; grader independently provides compound tuple pool/start envelope. Historical image invocation remains counted stdin, earlier source site semantics, not current. Verify current user permission to run, use shared native lock and caps.

From this folder:
```sh
export EVAL=/path/to/historical-verified-evaluator
export LOCK=/path/to/shared-native.lock
(ulimit -v 1048576; timeout 180 python -B grade-r1.py round1/json-submission json "$EVAL" "$LOCK")
(ulimit -v 1048576; timeout 180 python -B grade-r1.py round1/notation-submission notation "$EVAL" "$LOCK")
(ulimit -v 1048576; timeout 180 python -B grade.py round2/json-submission json "$EVAL" "$LOCK")
(ulimit -v 1048576; timeout 180 python -B grade.py round2/notation-submission notation "$EVAL" "$LOCK")
(ulimit -v 1048576; timeout 180 python -B grade.py round3/json-submission json "$EVAL" "$LOCK")
(ulimit -v 1048576; timeout 180 python -B grade.py round3/notation-submission notation "$EVAL" "$LOCK")
```
Run commands sequentially. Each child 1GiB virtual memory, 4.8s timeout, 64MiB limit stdout/stderr, shared lock acquired/released for each. Exact result and measured W/C/E plus bytes/digest, fault, tool return and diagnostic are logged in *-GRADE.jsonl. The grader records result/paid pairs, not rederivation of every record field. Grader-control first used unchanged reversed-chain identity on test task3 in both formats: 2 right, 3 wrong exactly, not a learner episode. In round2 classifier changed only runtime tool error after positive paid events from PRE_ENTRY to WRONG (void prefix); preserved R1 grader bytes. No such errors observed in first two waves. The expected inputs were fixed before any learner or grader invocation; there are 58 test cases, no withheld owner data. Test-level and strict all-tests task-level results are separate. 
Feedback control's initial scratch adapter attempted task1 inputs and got expected pre-entry error across all five, but logical intended function is x+1 on natural, not task1; authoritative control is run-control.py invoked on natural2, grant100/10:
```sh
(ulimit -v 1048576; timeout 60 python -B feedback-control/run-control.py feedback-control/PLANTED.loom "$EVAL" "$LOCK")
```
Only actual diagnostic (not hidden tests) provided to feedback reader after first attempt freeze. Comparison tests whether this one message can indicate a correction, not that diagnostics improve every model.
Final review task only: invoke grade.py final-review notation with same environment; grade only task04 (other files deliberately absent, raw generic grader entries not part of review score). Feedback repair exact command:
```sh
(ulimit -v 1048576; timeout 60 python -B feedback-control/run-control.py feedback-control/fixed.loom "$EVAL" "$LOCK")
```
Final reviewer was a new fork-none learner given only final notation sheet and task4 before feedback. No independent claim over our own checker/evaluator.

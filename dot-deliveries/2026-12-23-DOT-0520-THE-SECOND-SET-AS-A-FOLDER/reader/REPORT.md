# README-only independent reader check

I read only `delivery/contrib/second-set/README.md` (not the runner, test source, fixture bytes or author code) and followed its documented interface. Before invoking the runner I wrote `reader-run/frozen-choice.md` (SHA-256 `7c40fbf7039f985ab6ccf5c8fbcae8e28d6c2e40f60c2050ddbac46086eb6034`) and `reader-run/fault-wrapper.sh` (SHA-256 `41d7fd5ef0ec51f4f044bf537517ddb0ede7f4d7a7c41cab55f763ebcb3366cd`). Choice: total public stdout loss while preserving evaluator args, stdin, stderr and exit. I predicted two healthy matches and two faulty differences. Selected the README's example `get-33-16`, both observers. README SHA-256 `994cb49707742d57bdbe29c37dad42b51ec9f590c3565c4b3a8051c9cb3920a5`. Evaluator SHA-256 `a89b0fde391e77b6c8eb12edfa3654400d4ab5ff7dbf7bc5db6102e51f1e6b09` (run on Linux by Dot).

From the README folder, run both `python -B run.py --case get-33-16 --jsonl -- PATH_TO_EVALUATOR` and the same command with PATH_TO_WRAPPER instead, exporting LOOM_READER_EVALUATOR pointing to the evaluator. Used shared workshop `flock` and `ulimit -v 4194304` (4 GiB virtual memory per process); documented 20s default timeout and output cap unchanged.

| Observer | Healthy | Expected/healthy bytes | Faulty | Faulty bytes |
| --- | --- | ---: | --- | ---: |
| ordinary | MATCH | 8551 | DIFFERENT | 0 |
| linked-exact | MATCH | 8627 | DIFFERENT | 0 |

All four direct child exits 0; all four statuses COMPLETE; stderr bytes 0 throughout. Healthy runner exit 0, faulty runner exit 1. Both faulty SHA-256 values equal that of empty bytes, unlike expected digests. Public digest/length/exit summaries in `reader-run/{healthy,faulty}.jsonl`. No private raw event data viewed or retained by reader.

**Caught:** both observations detected the precommitted stdout writer fault, while the same healthy evaluator passed. The README alone sufficed to find the invocation and run the contrast with no fixture/author knowledge. This is one bounded public-output loss contrast, not an independently implemented evaluator, evidence of all 72 witnesses running, evidence of a semantic fault in the reference or a qualification gate. No other cases attempted independently here.

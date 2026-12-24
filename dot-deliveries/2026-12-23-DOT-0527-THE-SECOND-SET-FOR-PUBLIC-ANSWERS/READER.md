# Independent README reader check

Read README, then used runner --help, then the public rust.json protocol field mapping and the requested document only. No oracle, model, stand-in or raw private records inspected. I independently selected index 16 (zero-based) of the admitted tuple 100..132, obtaining 116; a single entry, local, literal (one work each) plus in-range get at 2+bits(16)=7 gives total (10,0), sample (7,0), available (999990,1000000). Own small client computes these from the document rather than relying on expected results. Direct command produced JSON with exact derived numeric fields.

All comparator runs are under flock loom-workshop-r5/build.lock, ulimit -Sv 4194304. `cd q0527/delivery/contrib/second-set-public; python -B run.py --description rust.json --case get-33-16 --documents <absolute requested documents directory> -- python -B <absolute q0527/reader_get.py>`.

Initial guess `end:"return"` was marked INCOMPLETE or INVALID on both observers; neither had a single field comparable. Repeated with start-schema/argv diagnostic confirmed expected keys and --linked-exact switch; no child exception occurred. The protocol descriptor names the path end but the README does not enumerate valid ending values. A successful child process can therefore be classified INVALID with no explanation in the returned summary. Subsequent test using `end:"returned"` pending shared build lock.

Changing only ending to `"returned"` gave exit 0: ordinary PUBLIC MATCH (ending, paid, result equal; events not_said), linked-exact PUBLIC MATCH (available, ending, paid, result, selected_debit equal; events not_said). Total 2 failed 0. The schema value rather than mathematics caused the initial invalid runs.

A wrong-output control changes result 116 to 117, leaving end, paid and sample unchanged. Running under same cap and lock using `-- python -B <client> --wrong`.
Wrong-output comparator exit1: both ordinary and linked-exact DIFFERENT with only result different. Other fields remained equal; events not_said. Total 2 failed 2.

PASS WITH NITS on this bounded public-answer integration. Document `end:"returned"` and accepted ending enums, ideally report why an invalid line failed. README gives path mapping but not enum/schema example, hence avoidable false start. No claim about event counts, full-wire comparison, Rust actual runs or other documents.

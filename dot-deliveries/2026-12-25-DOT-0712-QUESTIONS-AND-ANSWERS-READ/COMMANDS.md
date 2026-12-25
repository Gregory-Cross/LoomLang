Commands used on Linux, source hashes checked before execution. For build, use the card-bound staged input tree, exact Linux quickstart and its regular mode only:
  export PATH="$WORKSHOP/prefix/bin:$PATH"
  flock -w 90 "$WORKSHOP/build.lock" -c 'ulimit -v 8388608; timeout 100 python -B <bound-input-tree>/reference/ocaml/linux-quickstart.py <fresh-build>/regular build'
The quickstart sets 1 GiB RLIMIT_AS and verifies its raw/staged regular locks. No probe or suites executed. OCaml 4.14.1.
For the sample reproduction layout, place this delivery directory at REVIEW/delivery and copy delivery/safe-starts to REVIEW/safe-starts. R0 used run_safe-r0.py and SAMPLE-EXPECTATIONS.json, ending with its known reader assertion as in SAMPLES-R0.jsonl. R1 used run_safe.py and SAMPLE-EXPECTATIONS-R1.json:
  flock -w 90 "$WORKSHOP/build.lock" -c 'timeout 60 python -B REVIEW/delivery/run_safe.py REVIEW <fresh-build>/regular/evaluator branches-in-another-order fresh-tail-small'
The launcher imposes 1 GiB virtual memory, small file cap, eight seconds per healthy observer; no cap reached or retried. Only aggregate observations, no raw streams. Source verification through sha256 of card-bound files, independent archive field extraction only (no invalid start run).

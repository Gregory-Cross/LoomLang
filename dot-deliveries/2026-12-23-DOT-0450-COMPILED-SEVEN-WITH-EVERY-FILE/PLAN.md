# Exact planned build and run
Prior 0446 names eight missing mandatory preimages plus one conditional dependency. All additional source hashes remain pending owner rule approval. In preference to broad unspecified scratch copies, if approved, bind every regular tracked path from the named full base commit to its Git blob ID and SHA-256, excluding explicitly prohibited path families. Verify all individually named input hashes first. Read scripts before execution. Review part 8 requires this exact patch sequence:

1. evaluator 1-bitwise, 1-pins, 2-mul-and-divmod, 2-pins.
2. reviewer corrected compiler 1-bitwise, author compiler 2-mul-and-divmod, 3-development-tests.
3. reviewer 4-kept-test.

Use full patch checks before each application, verify all postimage hashes. No change to check pins or weaken tests. Use author shim and reviewer both.py build logic, copied unchanged to q0450/tools. The evaluator locked builds use the evaluator peer checks/build.py, with documented OCaml compatibility list and 18 exact source pins. The prior exact rebuilt executable image and six controls are already documented in 0446; do not count them as new. New harness run.py streams both records, digests and lengths, sets a timer, collects wall/user/sys/RSS, reports terminal and live ownership, caches only compiled image by exact byte identity. It records semantic comparison only for successful complete paired output; cap or abort isn't a pass. This harness is not yet executed.

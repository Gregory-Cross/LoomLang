# Edition 3, second set
This supplemental set is a regression test of the E3 program-stdin evaluator, not a qualification gate. It combines 58 preserved prior witnesses and 14 selected later witnesses. From this folder, run:

    python -B run.py -- path-to-evaluator [fixed arguments ...]

Use Python 3.8+ (standard library only). Quote shell arguments containing spaces; the runner sends an argument vector, never a shell command. It appends start identifier, observer, `program-stdin`, input byte length, and supplies the exact document bytes minus the last stored LF on stdin. Both ordinary and linked-exact observers are checked. Large documents are plaintext shards with a digest of their exact reconstruction. No raw records are stored. The answer files bind expected exit, byte length, SHA-256. A MATCH requires all three and empty stderr; any mismatch, timeout, output limit, abnormal process/launch error or missing/invalid fixture makes the command exit nonzero. Default 20 seconds per run, 60 for counter cases, output cap max(16 MiB, expected bytes + 64 KiB) for each stream. A limit is not equivalence. Use an external OS memory cap (Linux replay used 4 GiB); only the direct evaluator process is managed. Windows native run NOT RUN.

    python -B run.py --case get-33-16 -- path-to-evaluator
    python -B run.py --jsonl -- path-to-evaluator

Optional repeated `--case`, `--observer ordinary|linked-exact`, `--timeout SECONDS`, `--max-bytes N` before --. `python -B test_runner.py` tests transport and limit controls with synthetic subprocesses (not Loom semantics).

| 0513 fault families | Frozen E3 | Supplemental evidence |
|---|---|---|
| F1, F4, F7, F11 (wrong slot, clipped arity, late slot, binding) | passed | detected |
| F2, F3 (index rollover 256/65536) | passed | detected |
| F5, F12 (formation/activation rollover 1000) | passed | detected |
| F8, F10 (compare digit, missed scheduled hold) | detected | detected |
| F9 (wide carry) | passed | detected |
| F106, F107, F110, F111, F115 (wide pricing/arithmetic) | passed | detected |
| F6 (formation counter rollover 100000) | passed smaller cases | 0520 detected by separate ordinary large-threshold test |

No claim that untested families pass or that a finite set proves evaluator correctness. F6 passed earlier completed small comparisons. Separate 0520 ordinary threshold evidence: both clean and source-mutant completed at 26.189 s and 27.983 s respectively; clean maximum emitted formation identifier 110012 versus mutant 99999, different wire digest. The companion delivery gives generator, logs and digests; this is not one of the 72 portable cases. A run hitting a bound is NOT RUN. Earlier packed purchases were NOT RUN in 0513. This folder does not include evaluator source or a compiler. Independent authors should derive their own implementation; do not train against expected record bytes.

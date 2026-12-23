# 0471 — independent static prediction, frozen before runs

Read only repair-a.patch, repair-b.patch, READER-CASES.md. No author source, logs, test results or actual starts read. Predictions refer to the repairs applied, not a claim about unchanged implementation.

A changes one generated image field formerly hardwired "3" to the digits obtained by stripping the first character of the profile's edition name. Thus if edition_name(A4 profile) is E4 and edition_name(A3b profile) is E3, positions previously carrying 3 now carry 4 and 3 respectively. The function and struct definitions are absent; this expected mapping is inferred from case labels rather than proved from their code.

B adds one stderr fprintf on the LOOM_A4 cancel path, ahead of cleanup. Its exact format is `loom limit: %s; site=%s; visit=%llu\n`. The selected reason is r->resource if non-null, else "record transport" if r->transport_stop, else "memory guard" only if e.state==HOST and neither controlled nor planted_guard; no line if r->fault or none of those reasons. The patch does not directly write the public report or change the return path. It also does not prescribe process exit codes. Numeric exit status and whole stdout records cannot be reconstructed without the unchanged caller/driver; the exit/output **classes** below are predictions.

| # | Start | Predicted result/exit class | Predicted stderr contribution |
|---|---|---|---|
| 1 | A4 duplicate builtin | Pre-entry duplicate-builtin refusal/report, edition E4. Not a successful program evaluation; exact process exit integer undetermined. | None from new diagnostic, because this rejection is before any reached event. |
| 2 | A3b duplicate builtin | Same E3 pre-entry duplicate-builtin report class as before; exact exit integer undetermined. | None; A4 diagnostic is compile-guarded and pre-entry report is not cancel of a reached event. |
| 3 | E4 left shift 1 by 2^62, W,C=2^80 | Predict physical/build resource stop instead of normal result or allowance refusal. The mathematical result has 2^62+1 binary digits, and the stated grant exceeds that digit count. Actual invoice and stop cause remain unbound. | Predict one new line `loom limit: <resource reason>; site=<shift site>; visit=1` if it reaches the specified A4 cancel path without fault. Reason is the actual resource string or "record transport"; if only unguarded/uncontrolled HOST applies, exactly "memory guard". Static patch does not specify which host check first fails. |
| 4 | E4 left shift 1 by 1, funded | Ordinary completed return of natural 2; expect success (normally exit 0, but exit convention not supplied). | No new diagnostic on normal return. |
| 5 | E4 loop, repeated shift site, first succeeds, second reaches resource limit "record bytes", no fault or controlled stop | Resource/transport incomplete stop on the second visit; not a normal returned result. Exit integer undetermined. | Exactly `loom limit: record bytes; site=<the repeated shift's resolved site>; visit=2` followed by newline for this cancel. No line for first successful shift. The case description does not provide literal site name. |

For case 3 a different precise output such as an allowance denial, a pre-entry refusal, or no reached-event diagnostic would refute the host-stop path prediction. For case 5 the given branch premises select "record bytes" directly, independent of host or transport flags. One line per reached cancel is what the added code guarantees; unknown outer cancel paths prevent asserting absence of unrelated diagnostics. No predicted numeric exit code is passed off as a source fact.

## Input bindings (SHA-256)
60695f4f15f9fe5967649ba39b5edbf6a292de21caba0bb11df3ff1a96063da1  q0471/delivery/repair-a.patch
676ce10e24725485f6500f9aab23c7ae2a45c8e370b08d9dd76b1b18f2904461  q0471/delivery/repair-b.patch
368f758e570a3801591ec302eb20489f66acb4c853e249518b30fd572a2d5cfb  q0471/delivery/READER-CASES.md

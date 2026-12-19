# SEALED · 0 confirmed evaluator bugs, 2 issues, 1 nit, 2 separate ideas

At the assigned LoomLang pin, the fixture runner loses evidence on timeout or stream-cap refusal in a bounded Python control. Separately, a source path can label a failed E3 error-diagnostic send as an internal exception. A live-operand guard is dormant under the current E3 admission table. No wrong computed value, extra debit or partial generation publication was established.

## Top three

1. **F1, issue — source + bounded Python execution.** An ordinary child failure preserves both streams and a receipt. A timeout or either stream exceeding the read cap loses that failed trial's streams and receipt. No failing arm was accepted.
2. **F2, issue — source argument, native not run.** After E3 is selected, the raw `Malformed` diagnostic uses a different send path. If it raises a send `Sys_error`, the driver reaches exit 5 rather than the contract's delivery exit 3. Healthy stderr keeps exit 2. This is a tool-status issue, not a payment fault.
3. **F3, nit — source dominance proof.** Each written analysis establishes an E3 ground before the zero-ground-only `pending_limits` branch. Its E3 live-analysis check cannot decide a refusal today.

See [FINDINGS.md](FINDINGS.md) for exact locations, smallest controls, failed alternatives and proposed fixes. [IDEAS.md](IDEAS.md) contains proposals only.

## Source cross-check

**SOURCE.** Pinned public repository `59ef6266349dd11985c4d234f4d8b16f2762df45` (detached, no repository edits). The A3a payment/publication change was identified using the public commit metadata for `361aae3b7348e839960f3a60b8b59e93eb563f56`; findings bind the assigned tree, not the earlier commit's hunks.

**SOURCE.** Read the Core account and view operation surface and representative success/stop paths (`reference/ocaml/src/core.ml:73–231`, `core.mli:14–55)); E3 entry/observer checks, Stage root and fork, argument holders, hold and Commit cuts, ordered retirement and projection (`program.ml:703–717,1185–1261,1498–1729,4091–4444,4534–4888,6139–6275,6410–6480,6527–6832`); and route, probe and failure status in `driver.ml:60–145` and `program.mli:39–57`. Looked at relevant companion readers, natural/arithmetic handling, README and program-input contract, not every row of the generated ordinal tables or every path in `admission.ml`.

**INFERENCE — controls against tempting false positives.**

- In the inspected normal E3 publish path the record and successor are prepared while a hold remains live. A single `a.current <- next` installs the ledger and publication after checking preparation (`core.ml:188–231`); the producer cell is filled before the producer probe callback, and send precedes `finish_owners` (`program.ml:4657–4700`). A probe may report a staged identity earlier; the contract explicitly denies authority to use that identity before publication (`PROGRAM-INPUT.md:212–216`). No evidence here that those lines split the payment or transfer binding authority before a successful call send.
- Missing a textual `admission_mode` does not suppress E3 let records: the decoder selects it internally for this profile (`program.ml:1073–1076`), and the structural line precedes the holder move (:5889–5921). Stop-at-hold evidence for generic events includes reached as well as released pairs (:4717–4750,4818–4827); the pre-render calculation's no-hold balance equals the post-release balance. It is not a hidden paid event.
- The E3 catalogue graph check has a work stack and an active-cycle test (`program.ml:1195–1261`); E3 installation uses a separate explicit stack (:3998–4027). Site-tree repetition is also refused except the named within-primitive pair case (:1559–1629). The E3 live-callee discovery has a reached bit per definition (:1802–1824). A self-call is not by itself an unbounded-loop finding: runtime entry/call/read cost positive work at the checked event boundary (:6206–6220,6547–6552), and B13's hypothetical completion search has its separate 4,004-event cap (:3652–3674). No general physical resource bound follows; expanded observation size is already open (`PROGRAM-INPUT.md:147`).

## Executed, and not executed

**SOURCE.** Ran the pinned Python fixture-plan generation against the local sources: 12 suites, 888 distinct within-suite purchases, matching the README table; no suite is dedicated to E3. Independently ran both source-profile staging transformations and checked all 18 output byte-count/SHA-256 entries per profile against the pinned runner's locks; no compilation. The four-arm runner failure contrast exercised the pinned running function with harmless streams and no child process. All checks passed as characterized, logs include UTC and tool versions. Reproduce with `python -B DELIVERY/tests/capture_status.py PINNED_CHECKOUT` and `python -B DELIVERY/tests/desk_checks.py PINNED_CHECKOUT` from an empty scratch work directory.

**SOURCE — NOT RUN.** No pinned Windows build, OCaml executable, native fault injection, historical replay, full suite, source-gate qualified image, or end-to-end E3 result. The fixture roster and staging checks are author desk evidence, not recompilation or an installed change. No changes to the repository, gates or review standing.

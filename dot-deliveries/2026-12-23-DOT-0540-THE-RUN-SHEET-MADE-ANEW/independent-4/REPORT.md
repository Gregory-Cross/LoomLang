# Fourth-frozen independent retest — PASS for the bounded wrapper controls

SOURCE: FOURTH.sha256 frozen candidate script `68c8a8fc191b4833d2042211c01fd20d7763915f6e5f4462b65bc65025ce00d6` verified before copying into independent scratch. Reused bound E3/Bare-unmatched start as input and independent synthetic line generator, not a native evaluator output. Added full named stop members to positive synthetic controls following E3/EDITION.md lines 142–144; wrong-scope changes only limiting_scope, missing-stage changes only scheduled_stage. Under shared lock, Linux 1GiB cap and outer 30-second timeout, all 19 controls completed. No author test reads, edits or private record data emitted in this review.

| Control | Ending | check exit | Finding |
|---|---|---:|---|
| Healthy synthetic complete | result | 0 | positive |
| WorkCheck cut with correct scope | cut | 0 | positive |
| WorkCheck cut, wrong scope | incomplete | 3 | refusal terminal members |
| Scheduled, after-commit complete members | stop | 0 | positive |
| Scheduled, omitted scheduled_stage only | incomplete | 3 | interruption terminal members; R3 NIT CLOSED |
| Stop then result | incomplete | 3 | previous F1 closed |
| Stop then another event | incomplete | 3 | previous F1 closed |
| Missing applicable terminal | incomplete | 3 | preserved |
| No terminal projection | incomplete | 3 | preserved |
| Wrong label | incomplete | 3 | preserved |
| Duplicate key | incomplete | 3 | preserved |
| Missing final LF | incomplete | 3 | preserved |
| CRLF | incomplete | 3 | preserved |
| Recognized document-refusal diagnostic | document-refusal | 2 | diagnostic shape only |
| SIGTERM (signed exit −15) | incomplete | 3 | preserved |
| Fatal stderr plus result | incomplete | 3 | preserved |
| Descendant retaining pipes, 0.2s timeout | incomplete | 3 | timed_out=true, 0.385s total incl check, F2 closed |
| Paid commit plus allowance cut | incomplete | 3 | axis refusal cannot commit, F1a closed |
| Prefix rewind | incomplete | 3 | committed prefix rewind or gap, closed |

All earlier independent material findings and subsequent specific nit are closed in these exact tests. No new substantive problem observed in the bounded retest. PASS is limited to this finite independent panel; not proof of semantics, provenance, exhaustive schema checking, native evaluator agreement, persistence under power failure or Windows behavior. The page's qualifications remain important. No further author change requested by this reader.

# Third-frozen independent review — PASS WITH NITS on retested ending faults

SOURCE: THIRD.sha256 script hash `0f5da2c7ae98b1271ba0722df8d5d43abad031dc49f7d0f0c3827b28fc8996ec` matched the frozen copy independently. Unchanged page hash `6d937590c437b143de293d9d031294523e0f5abbb66b1c053efaf9d9d6acf864`. Same synthetic emitter technique, bound E3/Bare-unmatched start (not evaluator output); 17 actual Linux controls under shared lock, 1GiB virtual cap, 30s outer cap, all completed. No author's test code read or modified. No Windows proof.

| Control | Ending / check exit | Finding |
|---|---|---|
| Healthy synthetic entry+result | result / 0 | positive |
| Unpaid stop then result | incomplete / 3 | closed |
| Stop then another commit | incomplete / 3 | closed |
| Missing private-event terminal | incomplete / 3 | closed |
| Missing last projection | incomplete / 3 | preserved |
| Wrong label | incomplete / 3 | preserved |
| Duplicate key | incomplete / 3 | preserved |
| Missing LF | incomplete / 3 | preserved |
| CRLF | incomplete / 3 | preserved |
| Exit2 + document-refusal text + empty stdout | document-refusal / 2 | preserved; shape only |
| SIGTERM, signed exit−15 | incomplete / 3 | preserved |
| Fatal stderr with exit0 | incomplete / 3 | preserved |
| Descendant retaining pipes, 0.2s timeout | incomplete / 3 | closed, timed_out=true, elapsed 0.358s including check |
| Paid Commit plus work-axis cut | incomplete / 3 | CLOSED, axis refusal cannot commit |
| Duplicate ordinal1, prefix before resets0 | incomplete / 3 | CLOSED, committed prefix rewind or gap |
| Scheduled after-commit cause, correct start marker | stop / 0 | positive, no false refusal |
| Same scheduled stop with scheduled_stage omitted | stop / 0 | NIT below |

**Verdict: all earlier demonstrated contradictory ending and drain faults now closed in these exact controls.** The prior paid-cut RETURN is resolved; the legal scheduled cause+after-commit control passes. A remaining narrow NIT: a fabricated scheduled stop that has the correct cause and edge but omits `scheduled_stage` still passes. E3/EDITION.md lines142–144 include scheduled_stage=after_commit. This is incomplete private record-member validation, not disagreement about the observed ending itself. The page states terminal-form inspection/limited evidence rather than verification of every E3 record member. Do not market it as complete semantic or record-schema checking; if claiming full schema coverage later, require this exact field and the other named stop members. No new substantive RETURN on the selected tests. The sheet's provenance, substitution and no proof-of-execution qualifications remain necessary. A direct child/process-group Linux test does not establish Windows tree-drain behavior. No raw private records included.

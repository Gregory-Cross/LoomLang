# Independent synthetic deep-stream reader test

**Result: 5/5 intended checked faults refused; 5/5 unsupported alterations passed listed checks. Healthy synthetic envelope passed.**

Read only the supplied reader.py and HELP.md. No author outputs/corpora were inspected. FREEZE.md and FREEZE.sha256 were written before execution. This panel constructs invented rows (not a real E3 evaluator run, not an assertion that these envelopes are admitted E3 records). Each checked fault differs at a late row, so an initial-prefix-only test would miss it. Test positions are 19,991 of 20,000 paid events, plus a two-row analysis pair and one final projection. No event bodies saved or shared; RESULTS.json contains only reader summaries and prefix digests.

| Case | Predicted | Observed | Lines consumed | Bytes consumed |
|---|---|---|---:|---:|
| healthy | pass listed checks | PASS LISTED CHECKS | 20003 | 13083502 |
| balance | refuse | REFUSED balance-chain | 19991 | 13076982 |
| prefix | refuse | REFUSED prefix-after | 19991 | 13076982 |
| commit-copy | refuse | REFUSED commit-copy | 19991 | 13076982 |
| analysis-stack | refuse | REFUSED analysis-stack | 19993 | 13077499 |
| quote-price | refuse | REFUSED unit-price | 19991 | 13076982 |
| event-kind | pass listed checks | PASS LISTED CHECKS | 20003 | 13083514 |
| quote-omitted | pass listed checks | PASS LISTED CHECKS | 20003 | 13083466 |
| fragment-order | pass listed checks | PASS LISTED CHECKS | 20003 | 13083502 |
| projection | pass listed checks | PASS LISTED CHECKS | 20003 | 13083506 |
| wrong-arithmetic | pass listed checks | PASS LISTED CHECKS | 20003 | 13083504 |

Five soft gaps are distinct: unknown operation names; no required Quote phase; no ordering check between Commit and FullHold; no projection-value correspondence; internally consistent non-unit operation debit not checked against an operation tariff. The last is intentionally unsupported, not a verified price fault for a particular admitted E3 expression. The reader itself expressly limits its claim.

Replay: python -B q0502/reader/run.py under common lock and 4 GiB cap. Generator streams each invented row; no full record files. Each reader invocation timeout 25 seconds, cap 4 GiB virtual address space. All actual tests completed. Reader checks only output prefix; a refused run need not consume rest. No independent check of E3 semantics, no installed result.

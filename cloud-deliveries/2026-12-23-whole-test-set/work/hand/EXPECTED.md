# Four starts, worked out by hand from the page before any run

INFERENCE. Written from `EDITION.md` of dcb7e11 (E3-b prices, E3-c names, E3-e observation), before an evaluator saw one of these starts. Pairs are work / construction.

G21 has two readings. Edition 3 calls B11's start G21 (contract 25, contract 28); its form for a3a-pair doesn't stand in the repository as a file. It is made here from `compiler/m2/frozen/A1/addenda/E2-A2B/starts/B11-G21.json` by the steps of E3-f: profile a3a-pair, `builtin_pool` appended, its two entries appended to the pool, `declarations` as a list. `gaps/Gap21.json` of edition 3 has a3a-pair already, but is another program. Both go in.

| Start | Events in order | Paid in all | Result | Selected event, and what is left after it |
|---|---|---|---|---|
| M20-two-site | entry 1/0, local 1/0, local 1/0, add of two cases 1+1+1 = 3/0 | 6/0 | option.0(⟨⟩), the admitted none | d.a: 3/0, left 93/99 |
| M30-one-site | entry 1/0, local 1/0 | 2/0 | 1 | the entry: 1/0, left 98/99 |
| G21-a3a | entry 1/0, literal 5 1/0, literal 6 1/0, empty tuple 1/1, case 1+2 = 3/2, tuple 3+3+1+3+1 = 11/4, local 1/0, get inside 2+2 = 4/0 | 23/7 | option.0(⟨⟩), the field, called formed 2 | d0.n0: 4/0, left 17/0 |
| Gap21 | entry 1/0, two literals 1/0 each, get outside 1+2+1 = 4/0 | 7/0 | option.0(⟨⟩), the admitted none of the pool | d.n0: 4/0, left 0/0 |

Names formed: none in M20, M30 and Gap21. In G21 the empty tuple is formed 1, though the pool has an equal one, the case is formed 2, also with an equal one in the pool, and the outer tuple is formed 3.

## Correction, appended after the comparison

The table above is as it was frozen. **Its row Gap21 is wrong**: `v3` has three fields, so index 2 lies inside. The right row: get inside 2+2 = 4/0, paid 7/0, result 0, which is called canonical zero, left 0/0. The numbers agreed only by chance. The other answer, `by-page.jsonl`, was written by a separate reader (a subagent) who saw neither this table nor an evaluator; it had this right. All eight records there equal those of the evaluator of dcb7e11 byte for byte (`compare.txt`), and the other three rows here agree with them.

## Five more documents, for sentences that had no test

INFERENCE. Proposed by the subagent that bound the sentences (`work/sentences/proposed`). It ran them; I worked these out from the page without having seen what came out, and froze them before my own run.

| Start | Events or reason | Paid | Result | Left | Selected (the entry) |
|---|---|---|---|---|---|
| a-formed-none-chooses-its-branch | entry 1/0, empty tuple 1/1, case 3/2, branch 0, local 1/0 | 6/3 | 1 | 93/96 | 1/0, left 98/99 |
| cut-of-work-in-add-after-construction-was-paid | entry 1/0, empty tuple 1/1, length 2/1, local 1/0, add of 0 and 1 asks 1+1+2+16+4 = 24 and has 4 | 5/2 | cut work, deficits [20,null], C in symbolic_deficit 1, possible widths 1 and 2, undetermined | 4/1 | 1/0, left 8/3 |
| report-a-missing-construction-grant-alone | report missing-required-grant, locus export b | - | - | - | - |
| the-payment-of-a-bare-none-below-a-bare-none | entry 1/0, local d.v 1/0, two analyses outside, call 1/0, local 1/0. The call's argument: paid by Commit 2 at d.v, origin d.y | 4/0 | option.0(⟨⟩) | 95/99 | 1/0, left 98/99 |
| there-is-no-format | document error at /format | - | - | - | - |

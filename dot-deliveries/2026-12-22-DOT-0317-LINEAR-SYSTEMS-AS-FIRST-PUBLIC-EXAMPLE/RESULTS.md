# Actual Linux runs (INFERENCE, author evidence)

Each case ran both observers, paid prices/count equal, with complete record and byte identity checked against the separate rerun. Projection shape below is actual linked-exact (for compactness stopped runs list axis). All starts and both digest/projection records are in starts/ and EXPECTED.json.

| Start | Reason / input | Actual result | Paid W,C | Commits |
|---|---|---|---:|---:|
| full-half | 2x=1; d=2,z=(1) valid | solution.0(⟨⟩) | 1503,101 | 361 |
| full-half-W-minus-one | last literal work refused | work stop | 1502,101 | 360 |
| full-contradiction | x=0,x=1; y=(1,-1) yields zero and −1 | contradiction.0(⟨⟩) | 2434,157 | 570 |
| full-unit | 1x=2; x=2 | solution.0(⟨⟩) | 1502,101 | 361 |
| full-zero-row | 0x=1; y=1 | contradiction.0(⟨⟩) | 1458,94 | 364 |
| full-empty | empty system trivially consistent | solution.0(⟨⟩) | 452,34 | 132 |
| full-two-row | I₂x=(1,2); x=(1,2) | solution.0(⟨⟩) | 3139,210 | 720 |
| full-late-row | first row true, second 3≠2 | truth.0(⟨⟩) | 3076,206 | 707 |
| full-late-column | yA first col=0, second=−1, yb=−1 | truth.0(⟨⟩) | 2638,171 | 617 |
| full-negative-valid | second entry −2 matches | solution.0(⟨⟩) | 3139,210 | 720 |
| full-wrong-sign | second entry +2 vs −2 | truth.0(⟨⟩) | 3069,206 | 707 |
| full-negative-zero | signed.1(0) forbidden, even zero arithmetic | truth.0(⟨⟩) | 1368,92 | 332 |
| full-short-vector | one entry for two columns | truth.0(⟨⟩) | 1206,82 | 294 |
| full-extra-vector | three entries for two columns | truth.0(⟨⟩) | 1212,83 | 294 |
| full-late-shape | second matrix row has length 1, n=2 | truth.0(⟨⟩) | 554,38 | 139 |
| full-zero-denominator | d=0 forbidden | truth.0(⟨⟩) | 655,43 | 171 |
| full-system-substitution | new 1x=3, x=3 internally valid; intended 1x=2 differs | solution.0(⟨⟩) | 1502,101 | 361 |
| scalar-solution | 1x=2, x=2 | solution.0(⟨⟩) | 203,14 | 50 |
| scalar-solution-W-minus-one | final literal work refused | work stop | 202,14 | 49 |
| scalar-unit | 1x=1, x=1 | solution.0(⟨⟩) | 201,14 | 50 |
| scalar-unit-W-minus-one | final literal work refused | work stop | 200,14 | 49 |
| scalar-contradiction | 0x=1, y=1 | contradiction.0(⟨⟩) | 201,14 | 50 |
| scalar-zero-ok | 0x=0, arbitrary x=2 | solution.0(⟨⟩) | 200,14 | 50 |
| scalar-wrong-x | 1x=2, x=1 | truth.0(⟨⟩) | 199,14 | 50 |
| scalar-outside-coefficient | a=2 outside the checked domain | truth.0(⟨⟩) | 81,6 | 23 |
| scalar-wrong-y | y=0 cannot witness contradiction | truth.0(⟨⟩) | 142,10 | 37 |
| scalar-non-natural | signed case where natural required | option.0(⟨⟩) | 117,8 | 34 |
| scalar-extra-field | input length 4, not 3 | truth.0(⟨⟩) | 37,5 | 10 |
| scalar-missing-field | input length 2, not 3 | truth.0(⟨⟩) | 39,4 | 10 |
| scalar-wrong-tag | truth rather than certificate | option.0(⟨⟩) | 111,8 | 29 |

**Totals:** 30 unique documents; 60 observer runs; 18 solution outcomes, 6 contradiction, 30 false/malformed refusals, 6 work cuts; 60/60 match the frozen mathematical/model predictions and separately 60/60 exact capture identities on replay. No diagnostic, incomplete stream, time or memory bound reached. 50,196,512 stdout bytes/20,912 record lines in first panel. Full raw records preserved read-only in scratch after capture; six small first-example records copied into records/ and the event extracted into EVENT.json. The 60 canonical SHA-256/byte-length bindings are public in EXPECTED.json.

# Independent ordinary semantics reader — 0645

Read only PAGE-EXCERPT.md and STARTS.json; verified the two required SHA-256 bindings (94877c1a2381bca9ee0a73ab2dee3ad2d73e1ccda05b9af641af2e3e8505b284 and 6beb471b714472a1517c9099867d3fb7fb5c683aecbb89fcd309e7668c6e6c6a). These are page-only paper predictions for the fifteen fully funded ordinary starts, not execution evidence. No implementation, other source, author outcomes or private records read. No evaluator run.

| Start | Ordinary outcome class | Public result/cause | Paid W,C |
|---|---|---|---:|
| add-4 | return | 5 | 35,3 |
| mul-4 | return | 8 | 66,4 |
| div-4 | return | ⟨2,0⟩ | 72,6 |
| wrong-kind-4 | return | option.0(⟨⟩) | 8,0 |
| outside-4 | return | option.0(⟨⟩) | 6,0 |
| unmatched-4 | failure | unmatched call f(4) | 3,0 |
| add-7 | return | 8 | 35,4 |
| mul-7 | return | 14 | 66,4 |
| div-7 | return | ⟨3,1⟩ | 72,6 |
| wrong-kind-7 | return | option.0(⟨⟩) | 8,0 |
| outside-7 | return | option.0(⟨⟩) | 6,0 |
| unmatched-7 | failure | unmatched call f(7) | 3,0 |
| planned-before-quote | scheduled interruption | reader-request, before-quote | 2,0 |
| planned-hold | scheduled interruption | reader-request, hold | 2,0 |
| planned-commit | scheduled interruption | reader-request, commit | 5,2 |

Arithmetic:
- All 12 non-scheduled starts have a paid work entry (1), a paid local read (1), and either a paid literal read (1) or unmatched ordinary call (1); no construction at those sites. The unmatched unary call has no applicable option.1 rule for a natural argument, so its body does not run and there is no extra fee.
- Addition: both 4 and 7 have width 3, 1 has width 1, m=3, p=bits(12)=4. Primitive W=4+12+16=32. Result widths are respectively 3 and 4. Adding the three preceding work units gives 35.
- Multiplication: a=3,b=2,p=bits(14)=4. Primitive W=25+32+6=63. Output widths 4 for both 8 and 14; total W=66.
- Division: a=3,b=2,p=4,R=7,B=3,K=2. Primitive W=(3+2+7)+(3+2+32)+(3+2·4+2+7)=12+37+20=69. Quotient width2, remainder width1, tuple C=3+2+1=6. Total 72,6.
- Wrong-kind multiplication: h(empty tuple)=1, h(natural 4 or 7)=3, hence W=1+3+1=5 and C=0 for the primitive; total 8,0. The admitted none is returned, not a mathematical failure. Out-of-range access to singleton tuple at index 1 has W=1+1+1=3 for get, total 6,0.
- Scheduled tuple starts: entry and its one field read have already paid (2,0). The one-field tuple would pay (1+1+1,1+1)=(3,2). Before-quote and hold do not pay it. Commit retains the event's payment, giving (5,2), but scheduled interruption is the outcome, not delivery of a tuple result.

The page supplies the outcome classes and schedule cause, not the exact textual wire representation of unmatched-call or interruption records. I therefore state their class and semantic cause rather than inventing a machine spelling. The ordinary none rendering is specified explicitly. Allocation was sufficient for every forecast; no refusal from a deficient grant predicted.

**NOT RUN.** These forecasts were not checked against any author result, raw record, or implementation.

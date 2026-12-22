# Measured size and 0207 estimates

SOURCE: 0207 LINES.md at prior pin measures 34 physical / 134 wrapped
mathematical lines and 249 physical Python lines. Its estimates for the
extension were 93–176 wrapped math lines, 180–365 Python lines, excluding
full reader/bytes. Frozen six amendments add 124 physical lines
(Stage 1 18; 2 19; 3 20; 4 24; 5 25; 6 18); including Stage 0, 169.
Integrated DEFINITION.md is 128 physical and wrapped lines at width 96.
That restatement does not imply negative extension cost: earlier text was
rewritten and moved details to CHOSEN.md, RECORD-CONTRACT.md and PROOFS.md.

| File/group | Physical lines |
|---|---:|
| Prior corrected model | 249 |
| Common support | 191 |
| Direct recursive model | 237 |
| Model A + common support | 428 |
| Second independent engine | 263 |
| Model B + common support | 454 |
| Current harness | 161 |
| Previous incremental estimate | 180–365 |
| Actual difference, expanded A + support vs prior | 179 |

INFERENCE: 179 is near prior lower estimate, but compact Python statements,
bounded rather than complete admission, guard trial rather than complete
guard/result-check and no canonical codec make this a lower-scope trial.
Not a measurement of full compiler implementation cost. Sharing logical Q
saved duplication. The new pieces mainly affect forwarding, ordered head
matching, guard and tail continuations. At 40–45 print lines/page unified
128 lines are about three pages, not counting stages, contract and proofs.
Method: splitlines / wc -l, sum len(textwrap.wrap(line,width=96,
break_long_words=False,break_on_hyphens=False)) or 1; comments/blanks included.

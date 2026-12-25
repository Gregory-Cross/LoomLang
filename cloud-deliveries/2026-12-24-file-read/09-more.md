# 9. Which programs could have the same theorem?

SOURCE, run here (four processors, other work beside it). *Seconds*: Lean's kernel reads the shelf's `program.json` and finds the program of the proofs, once. All ten passed. The rest of a theorem is some ten lines that carry over what is proved of the program already.

| Program | Sites, longest definition | Seconds | Proved of the program | From the file |
|---|---|---|---|---|
| 02, 05 | 6; 2 | 1 | answer and price of every input | cheap, but there is nothing to claim |
| **03 the sum** | 11 | 1 | the same | **done**: `sum_any` |
| 04 the sum of a tuple | 15 | 1 | the same | cheap |
| **06 a double** | 16 | 1 | the yes means n = 2q | **done**: `double_any` |
| 07 a difference | 14 | 1 | answer, failure and price | cheap |
| 14 a changing table | 66 | 2 | the sum of the numbers last written | cheap; its statement speaks of an input of the right shape, `anyInput` of all |
| 09 a shortest walk | 152 | 6 | three kinds of yes | **the program is no hurdle, the theorem is**: `shortestRun` supposes that the input is one that `run.py` can make (`lift q.encode`). A file may hold any value. First the proof must say "a yes, so the input had that shape", as those of 08, 10, 11, 12 and 13 do |
| 11 a planar graph | 111 | 12 | the yes means Euler's count | cheap: `rotationRun` is for any input |
| 12 no factors | 237 | 19 | irreducible | cheap: `irreducibleRun` is for any input |
| 15 to 25 | up to some 200 (INFERENCE) | NOT RUN | most have a yes for any input | `coded_program` with the profile of edition 4; the comparison of names is the same |

**03 and 06 are the two cheapest that claim something about the numbers in the file.** Together 1.6 s and 60 lines in `Shelf4/FromFile/Small.lean`, patch 36. Both hold for both profiles, for blanks and for a planned interruption.

**Next, if wanted: 11 and 12**, some 30 s and 20 lines together. PROPOSED.

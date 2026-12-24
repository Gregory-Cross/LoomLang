# Two visitors, from the front page

Both were subagents (language models, not people) with a copy of the patched pages. The solution of the exercise had been taken out of the second one's copy.

| | A, negative numbers | B, the exercise |
|---|---|---|
| Task | two temperatures: difference, half of the sum with remainder, the lower one | the greatest common divisor |
| Way | README, RUN, WRITE, NEGATIVE, SHEET, signed.json | README, PROVE, RUN |
| Result | three runs, each as predicted, no error message ([temps-1.json](temps-1.json)); I worked the answers out by hand | [a proof](EuclidProof-by-visitor.lean) of 26 lines, no hint opened; I had Lean check it again, no `sorry` |
| Guessed | how a tuple of signed inputs looks; that `three` and `ten` belong to the old `main` | that the induction goes over a + b; how a pair is written in the statement |
| Mended after it | both, one line each | the statement stands on the page in Lean; `LEAN_PATH` in a new terminal |

So whether the hints give away too much was judged by me alone: no visitor needed them. The mended pages weren't walked again: NOT RUN.

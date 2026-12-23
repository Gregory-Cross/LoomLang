# Simulated learner A (independent first look)
Only EXERCISES 3 and 5 and bound newcomer pages were used to derive starts and frozen predictions; no answer material or prior reader records. This is a simulation, not a human-reader observation.
Timing UTC: start 10:53:27.301 (after loading exercise text), freeze shortly before 10:53:49.853, evaluator batch 10:53:49.853–10:53:49.912 approximately, finish recorded in end-time. Eight ordinary direct counted-stdin invocations against the supplied pinned Linux evaluator with shared exclusive lock, AS 1GiB, file 8 MiB, 12s timeout; all exit 0. See FREEZE.sha256 and raw *.record. The prediction file remains unchanged.

## Exercise 3
Inputs 0,1,3; outputs respectively 0,1,6, with 1,2,4 paid calls. The recursive program uses distinct local sites, compare then case_of, and returning call within addition. All result and call counts match predicted. Every nonzero branch decreases n by 1 and is evaluated before recursive dispatch, and the zero branch never recurses; unwind performs additions.

Whole actual pairs are [30,2], [107,6], [276,18] versus predicted [26,2], [91,6], [260,18]. Post-run error attribution: I miscounted bits(8) as 3 instead of 4. This changes comparison between one-bit n and zero from W20 to W24, and similarly n=1 subtraction W19->23 and n=1 addition W20->24. This is arithmetic error by simulated learner, not demonstrated evaluator or page error. All construction predictions correct; corrected predictions are the observed totals. The exercise asks for paid call count not whole price; the extra price prediction surfaced this arithmetic error. 
Confusing wording: “a, b are the bits” in SHEET could mean the bit string rather than width (immediately followed by “not the numbers” and bits(n) definition, so resolvable). A worked very small example such as bits(8)=4 could catch counting slip. “loop” in heading could imply iterative construct, but explicit recursive guidance resolves it. No blocking ambiguity. main's top entry is an entry event separate from main's ordinary call to sum.

## Exercise 5
Exact [32,3]: returned 5, last requested [29,3], paid [32,3], left [0,0].
W-short [31,3]: work stop, deficits [1,0], paid [3,0], left [28,3].
C-short [32,2]: construction stop, deficits [0,1], paid [3,0], left [29,2].
Both-short [31,2]: work stop, deficits [1,1], paid [3,0], left [28,2].
Each stopped event requested [29,3], had debit [0,0]; restored [10000,1000] returned 5 with [32,3] total paid. All predictions match; no ambiguity. “last private-event line” distinguishes requested and debit clearly when read with RECORD; the public projection only gives stop axis, not deficits.

# Paid tuple reuse: predictions fixed before checking

UTC: 2026-12-21T22:21:04Z

**SOURCE premise.** Apply the pinned Milestone B provisional scalar meter to an admitted normal-mode ASCII expression. Entry costs 1, each bound-slot read costs 1, return costs 0. A tuple with k obtained fields prices (A,R,T,W) = (sum of field parts,k+1,0,0). A natural's part is max(1, bit_length(n)); a tuple's part is 1. These are not the separate final design's work/construction accounts.

**INFERENCE, fixed model.** If w is the input part, postorder costs of E, P and N are [1], [1,1,2w+3], and [1,1,5]. Wrap three of them between [1] (entry) and [7,0] (outer tuple, return). Costs before the zero return are strictly positive. Each reached paid tuple, including an equal occurrence or a preload hit, must invoke exactly one wrapped store call. A paid call inserts iff its complete ordered content is not in preload content and has not appeared in a preceding paid call. A refused tuple has no wrapped call or raw lookup and changes neither accounts nor store. A refusal does not undo prior payments or insertions.

**INFERENCE, six original rows.** All have input 4, entry main, mode normal. Balances below are (used,remaining); each callback item is balance:added:content. Each tuple stop is at owner 0, root path [], byte 12; debit for the failed event is 0.

| Row | Budget | Terminal | End balance | Ordered probe callbacks |
| --- | ---: | --- | --- | --- |
| empty.exact | 2 | T0 | (2,0) | 2,0:0:T0 |
| empty.one-less | 1 | tuple, invoice (0,1,0,0,1) | (1,0) | none |
| pair.exact | 12 | T2,N4,N4 | (12,0) | 12,0:0:T2,N4,N4 |
| pair.one-less | 11 | tuple, invoice (6,3,0,0,9) | (3,8) | none |
| nested.exact | 8 | T2,T0,T0 | (8,0) | 2,6:0:T0; 3,5:0:T0; 8,0:1:T2,T0,T0 |
| nested.one-less | 7 | tuple, invoice (2,3,0,0,5) | (3,4) | 2,5:0:T0; 3,4:0:T0 |

**INFERENCE, generated grid.** Each input part (1, 3 or 61) gives 459 distinct budgets summed across the 27 programs after per-case deduplication, hence 1,377 budget/case points and 4,131 runs at three preloads. No run needs more than 12 meter attempts or 6 stored values. The entry, tuple and return boundary balances, path of first unpaid operation, debits and semantic outcomes are invariant under the preload. In EEE at budget 11, deltas (none/empty/pair columns) are 101, 000, 000, 111 for the four calls. With EEE/0/budget 4/preload none, three E calls have deltas 1,0,0; only the outer request refuses, retaining E. The zero budget refuses entry at a site with no path or offset. The largest total is 389 and its plus-one budget is 390 (PPP at input 2^60).

**PROPOSED rejection controls.** Free hits change the empty boundary and final fuel. Skipped hit callbacks change probe rows even with equal balances; skipped second equal expressions change the nested boundary. A wrapper invoked too early exposes a pre-commit balance; an unwrapped premature insertion may be invisible on a refused tuple (nested.one-less), and counted as a hit at a later paid wrapper. Miscounting a hit as fresh changes its delta. Dropping an already inserted child on failed parent can leave all current probe fields equal (EEE/0/budget 4/preload none); a final inventory or ordered raw store instrumentation is required. These are simulated defects, not findings about the compiler.

# B's allowance

0596 gives, by hand, for a valid input (numbers, every row < 2^(n+1), w in range, no schedule): W = C = 128·D·A with D = n + m + 10, L = ⌈log2 max(1, n)⌉, A = 1 + 1000·(1 + 2(m + 1) + m(L + 1)).

## The argument (checked against table E4-b of the edition)

Its two halves: every event costs at most 128·D work and D + 1 construction, and a run has at most A events. SOURCE, read against `compiler/m2/editions/E4/EDITION.md` (E4-b) and the sheet of edition 3:

- *Widths.* With w < 2^n every v = row and w is below 2^n, and so is each `xor`/`shr` in the fold; the xor of chosen rows stays below 2^(n+1); the shifts form 2^(n+1), 2^n, 2^m. So every number has at most D binary digits. True.
- *Per event.* `shl` of 1 by y has R = a + u with u = 2^bits(y) − 1 ≤ 2y + 1, so w ≤ 1 + b + 2R + 4p ≈ 4·max(n+1, m); the others are a few multiples of D plus 4p with p ≈ log2 of 4D. Each ≤ 128·D for D ≥ 10: true with a factor of 20 to spare. Construction ≤ D + 1: true.
- *Events.* One entry; `rowsValid` and `sat` m + 1 activations each, `unsat` m + 1, the fold at most L + 1 per row (s = 1, 2, 4, … while s < n). Under 1000 events per activation, the helpers `eq`, `le`, `lt` counted in: true, with a factor of about 30 (the largest body, `main`, has 87 sites).

So the argument holds (INFERENCE, my reading; it is a hand count, like 0596's). Its weak spot is one of statement, not of arithmetic: it speaks of "valid" inputs, and an invalid one can need more than any formula in n and m (a row of a billion digits costs a billion work to compare). The page and the formula must say "valid".

## A valid input that needs more?

None found. SOURCE, [tools/allowance.py](tools/allowance.py):
- *all* 7,528 inputs that get a yes with n, m ≤ 3 ([results/allowance-small.txt](results/allowance-small.txt)): the most expensive used 46 % of the tighter formula below;
- the widest inputs that get a yes (every row 1…1 with the right side that fits, all unknowns 1, all rows chosen) at 15 shapes up to n = m = 512, both kinds ([results/allowance-wide.jsonl](results/allowance-wide.jsonl)).

Inputs that get no yes stop earlier, so they cost less (INFERENCE: every loop runs to its end only on a yes).

## Much larger than the need

At n = m = 512 the formula gives 813,567,876,352 for each of W and C; the widest input needs 19,081,209 work and 4,771,904 construction: 43,000 and 170,000 times less.

**Tighter, and still easy to state** (PROPOSED): with b the least number with 2^b ≥ n,

    k = (m + 1)(b + 2)(n + 40),   W = 10·k,   C = 4·k.

Why it has this shape (INFERENCE): per row the fold runs at most b + 1 rounds; a round costs about 7n work (`shr` ≤ 3n, `xor` ≤ 4n) plus a small constant for `lt`, `add` and the reads; the rest of a row (`and`, the right side, `rowsValid`'s comparison) costs about 8n, one more "round". Construction per round is at most 2n plus a little. 40 covers the constants, m + 1 the last test of each loop.

| widest input | W used of 10·k | C used of 4·k |
|---|---|---|
| n = m = 32, solution | 48 % | 18 % |
| n = m = 128, solution | 57 % | 31 % |
| n = m = 512, solution | 61 % | 38 % |
| n = m = 512, none | 7 % | 2 % |
| n = 1, m = 4, solution | 41 % | 6 % |

The test can fail: with W = 6·k one input is over, with 5·k five (computed from the same runs). The share for "solution" grows slowly with n (the constant 40 matters less), so the factor 10 is the part to watch: the per-round cost bound 7n + c gives a limit near 70 % (INFERENCE).

## A proof in Lean: how far

Neither formula is proved. What a proof needs (INFERENCE, from A, where it was done): an exact price function mirroring the program, as A's `Cost.lean` (320 lines) and `PowerCost.lean` (141) do for its definitions, with `Computes` lemmas for each body. B is harder than A in one place: the price of a fold round depends on the width of v, which depends on the data, so the price is a sum over rows of a sum over rounds. An exact price as a recursive function, proved by induction over rows and rounds like `sat_from`, is about as long as A's (400 to 600 lines). An upper bound like 10·k needs that plus inequalities on widths: more work than the exact price, not less. A day for an author who knows the folder's tools.

# What the delivered theorems say, and what they don't

SOURCE unless marked. `Runs P none x k o`: o is the outcome of a run of P on x with allowance k that nobody interrupts.

| | 10, `dot/0684` | 23, `dot/0687` | 25, `dot/0695` |
|---|---|---|---|
| Main theorem | `PellWhole684.typed_funded` | `every_typed_price`, `every_typed_enough` | `whole_typed_theorems` |
| Says | with exactly the formula there is a run, every run returns, and pays no more | no run pays more, whatever its allowance; with exactly the formula one returns | the same |
| Assumed of the input | six naturals, rows of three naturals, all widths ≤ B, B ≥ 3 | a table of naturals; the first m rows have two entries, all others at least two; all widths ≤ B, B ≥ 2 | terms and weights of naturals, exponents below t = 2h − 1, in squares below h, nine bounds on widths |
| Right or wrong evidence | both | both | both, also weights below 0 |
| The program | the term `ShelfPell.program` | a copy, the same definitions as `Refute.program`; only the lines about `value` are left out | a copy, the same as `Squares.program` in that sense |
| Same as the shelf's file | yes: the shelf's audit reads `data/…json` and compares it with that term whole. For 23 and 25 the page's file must have the same bytes as that one | yes | yes |
| Idle? | no | no | no. `d < t ∧ d < t` stands twice, and `1 ≤ t`, `h ≤ t`, `bits h ≤ B` follow from others: harmless |

**The program of 10 is the one for edition 4**, `examples/10-pell-least-solution/edition-4`. The program that opens the page, for edition 3, and the faster one have no cap.

**What was missing**, in all three: the theorems speak of a B that somebody has to choose. That the numbers which `run.py` hands over fit it was argued on paper only. The statements in patches 41 to 43 have no B: the cap is a function of the question, and the width is worked out in it. For 10 and 23 nothing at all is assumed beyond the form; for 25 only that the exponents are within h.

**Is that last premise needed?** INFERENCE: probably not for the truth, only for the proof. 3000 random questions with h made too small, down to 1, and s changed: none cost more than the cap. For h = 0, which `run.py` never hands over, the formula makes no sense.

## An input of another shape

- `run.py` hands over nothing else for 23 and 25: it refuses the file. So their caps cover every question that can be asked there.
- For 10 `run.py` takes rows of any length. The program answers no at the first row that hasn't three fields; its price up to there is covered by no theorem, and `--cap` says so.
- Start documents written by hand can hold anything. There the price can be larger than any formula in the numbers of this page, for example with a number of a million digits where a tuple is expected: `length` then costs a million (its price for no tuple, SHEET.md).

Each page now says this in one sentence.

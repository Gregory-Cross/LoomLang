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

## 25 once more: `dot/0699`

It came after the caps on this branch and mends the same delivery, `dot/0695`, in two ways: a tighter cap, and a short form in the four letters V, m, k, B. **I keep the cap of this branch.** Compared with [checks/against.py](checks/against.py), [results/against-0699.txt](results/against-0699.txt):

| Work, times the price | least | middle | most | a² + b² + c² | Motzkin |
|---|---|---|---|---|---|
| this branch, on the 60 | 1.4 | 3.4 | 34 | 130,306 | 873,310 |
| 0699, tight | 3.4 | 42 | 374 | 1,348,805 | 25,889,563 |
| 0699, short form | 4.0 | 170 | 2517 | 7,990,427 | 82,915,355 |

- **Why the short one is so high.** It rounds up the old cap of 0695, not the tighter one of 0699 itself; its REPORT says so. Easier to work out, but for Motzkin 95 times the cap here. So it isn't on the page.
- **Why the tight one is higher.** It still takes a square's polynomial to be as long as the final sum, and pays for seven full products where three are needed. It names the cure itself (`FINE-SQUARE.md`) but doesn't prove it to the end; here it is proved.
- **What it does better:** it takes the greatest number that the exponents really make, not tⁿ − 1. In a search of 25,483 questions this made it cheaper than the cap here 56 times in work. Both ideas together would save 15 % in the middle (2.9 in place of 3.4), a third for a² + b² + c². PROPOSED for later, not made: the reader would have to work out a number to the base t for each term.
- Its statement `whole_typed_tight`: for right and wrong evidence, on the program of the shelf, not idle; like 0695 it leaves the widths L, J, E to whoever uses it. SOURCE for the text; its proof I didn't build: NOT RUN, since nothing of it is used.

# What hangs on the price of the long division

The row `divmod.funded`: y > 0 and at least as many digits in x as in y. Its work is a + b + R + T + γ with R = a+4, T = B+8p, γ = 2B + 2K(3B+1) + 2b + 3, B = b+1, K = a−b+1.

**In short: no theorem of the Lean text hangs on this formula.** SOURCE: in a copy I made γ greater by 1 and built. Two worked examples fail, `Checks4.lean` lines 39 and 45. Every other file builds, with every proof. Then check 5 shows 44 differences and 11 documents with other digits, and check 9 shows 52 of 552 documents. That is how a change without its page would be noticed.

This holds as long as the work depends on the two widths alone. See "Other changes" for the rest.

## In the folder `reference/lean/E4`

| File | What hangs on it | Kind |
|---|---|---|
| `LoomE4/Price.lean` | `divmodQuote`, its last branch, field `work`; the third point of its comment; the quotation of the row | **the one definition** |
| `LoomE4/Checks4.lean` | lines 39 and 45: the worked numbers 100, 100, 96 and 130, with the comments that work them out and the quotation "so w = 4+2+8+43+73 = 130" | examples |
| | `division`, near line 129: 100 is written into an event made by hand. It still builds, but then shows a price that doesn't exist | example |
| `LoomE4/Steps.lean` | nothing. It quotes DIVISION-PRICE.md three times, all for the short division | quotations |
| `LoomE4/DivisionRange.lean` | nothing in the theorems. One quotation of DIVISION-PRICE.md | quotation |
| `checks/pins.json` | digests of `EDITION.md`, `DIVISION-PRICE.md`, `descriptor.json`, and of `MEMBERS.md` if it changes | pins |
| `checks/later.jsonl` | grants of the documents that are named "one unit short", "paid to the last unit" and the like | documents |
| `checks/later-expected.jsonl`, `later-digits.jsonl` | 26 of the 305 answers have a paid division of this kind; 44 differences in all, since the refused ones change too | stored answers |
| `checks/faults.py` | two faults replace a piece of this formula: "a division pays for one round less" and "a division forgets its buffer". Two more replace a piece of the range, `max 5 (a - b + 4)`, which has nothing to do with the price | faults |
| `OPERATIONS.md`, `README.md` | the row in each table (in README "roughly 6(a − b + 1)(b + 1)"); in OPERATIONS also the paragraph on steps | words |

**They mention the price and stay as they are,** because they name `divmodQuote` and not its number: `computes_divmod` (Rules), `Euclid.price`, `Euclid.fullPrice`, `Euclid.solves`, `divmod_cons`, `divmod_range`, `prim_work`, `quote_range`, `event_range` (Width), `div_exact`, `divmod_attained` (DivisionRange), `digits_enough` (Digits), `division_event`, `construction_is_cost` (Names/Paid), `short_steps_enough` (Steps: another row).
Their *meaning* changes where the price is part of it: the price of the greatest common divisor is another number then, under the same words. Check 7 can't show that, and says so in its head. No statement in `statements.txt` changes.

## Other changes than the formula

| If | Then also |
|---|---|
| R of the row becomes more or less than a+4 | `lo` and `hi` in `divmodQuote`, `divmod_range`, `divmod_attained`, item 12 of THEOREMS, if the range shown follows R |
| the construction changes | `divmod_cons`, `div_exact`, `divmod_attained`, `construction_is_cost`, `Halves` not |
| the schedule reads the digits in other ranges | `divisionDigits`, `digits_inside`, `digits_enough`, `later-digits.jsonl` |
| **the work depends on digits**, for example on the number of 1s in the quotient | `digits_enough` and the order "work before digits" in the page. That is another design, not a price |

## Outside of it

| Where | What |
|---|---|
| `compiler/m2/editions/E4/EDITION.md` | the row in table E4-b; the paragraph "Why the price is so" if it names it; the worked record 13 ÷ 3 near line 260; the digests of the files beside it |
| `DIVISION-PRICE.md` | sections 1 and 2: the table, the schedule, the count N and its proof |
| `descriptor.json`, `checks.json` | the member `gamma` of the row, and the digest of the descriptor |
| `reference/ocaml/src/program.ml` | `steps` before `make Funded`; then both tables of places and the pins in `run.py` |
| `compiler/m2/runtime/a4_nat.c` | `gamma` of `A4_FUNDED`, line 72 |
| `compiler/m2/development/plan_runs.py` | the price of a division, line 148; its stored numbers for `divmod-45-6` |
| `compiler/m2/editions/E4/tests` | starts, records, tables and digests: 52 of the 552 documents |
| `compiler/m2/development` | `a4_set.json`, `a4_compared.json`, `stream_compare_test.json`, `a4_ends.json`: look at each. NOT RUN |
| `../order/9-decisions-and-set.patch` and `../b/patches/four/` | the tables of places and the pins. **`../b/patches/main/` isn't touched** |

## What to do, in this order

1. **Page.** DIVISION-PRICE.md with its proof, the descriptor, `checks.json`, then EDITION.md, which names their digests.
2. **Evaluator:** `program.ml`, the tables, `run.py`. **Runtime:** `a4_nat.c`. **Planner:** `plan_runs.py`. Each written from the page.
3. **The test set** of edition 4, by its writer from the page alone. Evaluator and set must agree before anybody goes on.
4. **Lean, definition:** the branch in `Price.lean`, with comment and quotation. `lake build` now fails only in `Checks4.lean`.
5. **Lean, examples:** work out the numbers of lines 39, 45 and 129 by hand from the page. Then `lake build` passes. If a theorem fails, the change was more than a formula: go to "Other changes".
6. **Stored answers.** Give the documents named after a grant their new grant (`tools/regrant.py` of the delivery before this one shows how). Then `python3 -B checks/later.py --evaluator PROGRAM --write checks/later.jsonl`, with the evaluator of step 2. Look at the differences: only documents with this row may change.
7. **Words:** the rows in OPERATIONS.md and README.md; the two faults in `faults.py`.
8. **Quotations, then pins:** checks 1 and 2 name what is still old. Write the new digests into `pins.json` last, after reading what changed in the page.
9. **All nine checks, then `faults.py` whole.** Check 7 must pass without a new `statements.txt`. If it asks for one, a theorem changed.
10. The patch anew, and its two digests in INSTALL.md.

Steps 4 to 8 change six text files, `pins.json` and three stored files.

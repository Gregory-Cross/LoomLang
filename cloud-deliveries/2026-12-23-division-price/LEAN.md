# The Lean text of edition 4 with changes 1 and 2

Two patches, made by a subagent and checked by me from nothing in a clean clone. They go on `E4.patch` of claude/cloud-2026-12-23-lean-four-final, in a tree that has the matching page patch: `lean-1` after `1-division`, `lean-2-after-1` after `2-after-1`. For change 2 without change 1 there is no Lean text: NOT DONE.

## What is proved

For all naturals, at the level of single digits, with Lean's three axioms and no `sorry`. A machine carries out a list of actions. An action is handed at most one digit of each operand and the digit at its own place of the buffer or the store, and never sees the numbers themselves.

| Theorem | It says |
|---|---|
| `LongDivision.division_steps`, change 1 | for d > 0 with bits(d) ≤ bits(n): the list, made from the two widths alone, forms exactly the digits of ⌊n/d⌋ and of n mod d and the three cells of the pair. It has 2B + 2K(B+1) + 2b + 3 entries, and the price is a + b + R + T and these |
| the same, with change 2 | the list has B + K(B+1) + b + R entries, with T = B + K + 8p |
| `LongDivision.buffer_enough` | the signed value stays from −d to d−1 after the load and after each round. No action has a place above b |
| `LongDivision.schedule_reads` | each digit of n is read once, from a−1 down to 0; each round reads d from 0 up to b−1. These are the two ranges of the page |
| `LongDivision.size_pass_keeps`, `emission_copies`, change 2 | the size pass leaves the digits of both numbers in store and buffer; the emission reads no operand |
| `LongProduct.product_steps`, change 2 | the list of ab + 2R entries forms the digits of xy, and the price is a + b + R + T and these |

**Not proved,** since it can't be: that one entry counts as one step. That is the page's unit. The eight fields of p digits aren't counted in Lean either; the proof of the page and the machine in C cover them.

## Which theorems change

The draft's text has 674 theorems. The full list with names: [results/lean-changed.md](results/lean-changed.md).

| | change 1 | both changes |
|---|---:|---:|
| statement in other words | **0** | **0** |
| same words, but a price or a range under them changed | 314 | 314 |
| untouched in every way | 360 | 360 |
| new | 38 | 60 |

- Of the 314 only three speak of the digits read: `digits_enough`, `digits_inside`, `short_steps_enough`. The other 311 rest on the new prices through the price table alone. Not one of their proofs had to be edited.
- One proof was edited by hand: `digits_enough`, for the new range of the divisor.
- `divmod_right`, `div_exact` and all width theorems stay as they are: the answer, the construction and the set S don't change.

## Checks

SOURCE: the nine checks of the folder's README, run by me from nothing in a clean clone, once with `lean-1` and once with both: all exit 0. Among them: the kernel reads all files again; 305 stored answers, 0 differences; 552 documents of the matching test set, only "same".

The subagent ran the folder's own list of planted faults on the text with both changes, ten of them about the two new schedules, such as a wrong start of the carry, a sweep one place short, no correction, a list one step longer: **58 of 58 noticed** ([results/lean-faults.txt](results/lean-faults.txt)). I didn't run that list again. On the text with change 1 alone the subagent ran only the eight faults that touch the division, all noticed.

Three things to know, from the subagent's report:
- With the wrong start of the carry the build stops at a timeout, not at a refuted goal. The machine without proofs, run on 2,668 small pairs, gives a wrong result for every one of them, so the fault is real.
- Of the small numbers beside buffer and store, Lean proves only for the product's column sum that it fits into p digits.
- The page doesn't fix the order of the products within a column, nor the direction in which a product's digits are copied. Both are choices of the Lean text, marked there.

A reader who isn't the author: NOT DONE. Windows: NOT RUN.

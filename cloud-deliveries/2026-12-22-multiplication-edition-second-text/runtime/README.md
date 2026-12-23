# The arithmetic in C, second text

**PROPOSED, for a later edition. Author's evidence only; an independent review of this exact text is open.**

`a4_nat.c` and `a4_nat.h` multiply, divide, shift and combine digits (and, or, xor) of naturals of any length. For each operation there is
- a **price** (`a4_price`), a function of the two widths, a mark for the divisor 0, and for `shl` the width of the work that is left;
- a **size pass** (`nat_size_*`), which finds the exact width of the result and builds nothing;
- an **emission** (`nat_mul`, `nat_bits`, `nat_shl`, `nat_shr`, `nat_divmod`), which writes the result.

Both passes tell which digits of the operands they use, as ranges, through `a4_reads`. They build on `m1_nat` and `a1_nat` in `compiler/m2/runtime`.

## What changed from the first draft, and why

| Change | Reason |
|---|---|
| Division with a ≥ b has γ = 2B + 2K(3B+1) + 2b + 3, with B = b+1 and K = a−b+1 (before: 8a(b+1) + 2R) | SOURCE: the shorter schedule of the division report. The first b−1 digits need no round |
| `nat_divmod` is told its row, and holds it against the operands | SOURCE: the review. 5 by 2 without scratch answered *true* with quotient 0. Now it answers *false* |
| The emission tells its ranges too, and a division tells `compare` and `subtract` | SOURCE: the review, faults 3 and 5 |
| `nat_bits` gets the width `c` from the size pass, and takes no word above its result | INFERENCE: the draft looked at the words above, to refuse a destination that is too short. Those reads lay outside the emission's ranges |
| Limits: ab ≤ M/4 for `mul`, KB ≤ M/8 for a division, b ≤ D−2 for `shl` (M = SIZE_MAX, D its width) | INFERENCE: still safe, less tight. Equally long operands of a division now fit up to the common limit. `a4_nat.h` names all limits, one line for each operation |
| Comments: the guards refuse many prices that would fit; the set 5..R of a division holds numbers that never occur; the divisor's zero comes from a recorded mark | SOURCE: the review |

The products, the division method, its proof and the shifts are the draft's.

## Run again

In `check-c`, with any empty folder outside the repository as SCRATCH:

    python3 -B compare.py SCRATCH
    python3 -B plants.py SCRATCH

Each takes under half a minute on four cores. `judge.py` works out every answer from Python integers and the pages' formulas; `driver.c` prints what the C functions say. No test runs C to get an expected answer.

## Results

INFERENCE, from `RESULTS-compare.txt` and `RESULTS-plants.txt`:

| Build | Questions | Differences |
|---|---:|---:|
| gcc -O1, address and undefined, size_t of 64 digits | 977,520 | 0 |
| clang -O1, undefined (trap), size_t of 64 digits | 977,520 | 0 |
| gcc -O3, no hook, size_t of 64 digits | 977,520 | 0 |
| clang -O3, no hook, size_t of 64 digits | 977,520 | 0 |
| gcc -m32 -O2, size_t of 32 digits | 446,704 | 0 |
| clang, any wrap in a price traps, size_t of 64 digits | 846,354 | 0 |
| clang -m32, any wrap in a price traps, size_t of 32 digits | 315,492 | 0 |
| clang, address checker | NOT RUN | not on this machine |

**What the questions cover**
- Prices: all pairs of widths 1..130 for each of the seven operations; widths beside every power of two up to the machine word; widths beside each limit. In the last two builds any wrap in a price stops the program. None did.
- Values: all pairs of operands below 64, and random and chosen ones up to 400 words. The division family reaches the added-back step 4,525 times and the capped estimate 3,649 times, counted by a separate model.
- For each operation: price, width, ranges of both passes, result, unchanged operands.
- Touched words (builds with the hook): the words taken in a pass are **exactly** the words in which the digits of its ranges lie. One exception: the emission of a zero product takes only word 0 of each operand, while the ranges tell the page's whole scan.
- Misuse: a wrong destination, a missing scratch, a wrong row or a wrong width gives *false* and no range.
- Sets of widths: for all operands below 2^6 (shift amounts below 32), every width that occurs is in its set. Only sets of divisions hold others.

**Planted faults:** 87, of which 85 were noticed and 2 are proved to change nothing. The two are redundant checks; the proofs are in the results file.

## Not run, and not claimed

- **NOT RUN:** the pinned Windows compiler; any compiled Loom program; the reference evaluator; clang's address checker; time measurements.
- `nat_size_divmod` has no answer to refuse with. Its caller must not call it with a missing scratch; that would stop the program, not give a number.
- A short destination of `nat_bits` is found by the width `c`. If the caller passes a wrong `c` and a destination to match, this is found only if the top word shows it.

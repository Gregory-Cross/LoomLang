# 2. Which numbers of the shelf stay small, why, and what share of the time they are

SOURCE unless marked. Tree: main at `9100b7f1`, the eleven patches of `last-form`, patch 1 of `short-run` (runs without the list), and the five newer programs of `after-the-freeze`. Linux, gcc 13.3.

**How.** [bounds.py](tools/bounds.py) reads a start and works out, without running it, an upper bound for each place where a number is made, and by which reason. *Small* means below 2^63: one bit of the word tells a number from an address. [clock.py](tools/clock.py) puts a clock into today's compiled programs that books all time between two payments to the later step. [shares.py](tools/shares.py) puts both together and compares each bound with the widest number that really came: no bound was too low in 49 runs. With the allowance's part planted away the comparison notices it, and it found a real mistake of mine at first.

**The reasons**, as in [01](01-first.md):

| | |
|---|---|
| **A** | the program alone |
| **B** | also the numbers and the shape of the input |
| **C** | also the allowance: a number that only grows by sums with a bounded other part is at most start + (work allowed / 24) · that part, since every sum costs at least 24. Proved in [Pass.lean](lean/Pass.lean), `grows_bound` |
| **D small** | no bound found, but it stayed small in this run: only a test while running knows it |
| **D large** | really became 2^63 or more |

## Of all steps that make a number

| Per cent of these steps, mean over the runs | A | B | C | D small | D large |
|---|---:|---:|---:|---:|---:|
| the shelf's own inputs, 30 runs in which a number is made | 6 | 50 | 21 | 19 | 4 |
| 13 long runs | 8 | 15 | 35 | 9 | 34 |

**So the program alone says almost nothing, and the start with the allowance says most of it.** My first page had expected that C covers most; on the shelf it is B. What stays without a bound though small: sums and shifts whose amount is only known to be below n by a comparison before (`search.s59` in program 20), and all that comes after them.

## Of the time

Per cent of today's run, without the list.

| Run | making numbers, bound known (A, B, C) | making, no bound, small | making, large | comparing numbers | reading variables and constants | calls | the rest |
|---|---:|---:|---:|---:|---:|---:|---:|
| 08-a, prime of 22 digits | 0 | 0 | 29 | 9 | 54 | 4 | 4 |
| 10-a, numbers up to 1,585 digits | 1 | 4 | 57 | 6 | 26 | 2 | 4 |
| 13-a, code | 8 | 0 | 0 | 9 | 65 | 11 | 6 |
| 16-a, numbers of 1,800 to 3,600 digits | 0 | 0 | 96 | 1 | 3 | 0 | 0 |
| 19-a, primes below 30,000 | 0 | 0 | 0 | 0 | 67 | 15 | 18 |
| 20-a and 20-42, graphs | 15 | 1 | 0 | 17 | 60 | 8 | 0 |

1. **Where all numbers are small, making them is 0 to 16 % of the time, comparing them another 0 to 17 %.** This includes what is around each such step: its payment, its owners, its place. The arithmetic itself is 0 to 9 % (`bare-time`, 02).
2. **Most time goes into reading variables**, 54 to 67 %. A step that fetches a value takes as long as one that adds.
3. So in today's form, knowing that numbers are small can save at most a tenth to a sixth. INFERENCE: a factor of 1.1 to 1.2, not 300.
4. Where numbers are large (10, 16) they *are* the time, and no knowledge about small ones helps. There a good library for long numbers does ([03](03-trial.md)).

**Limits.** The bounds are for one start each, with its allowance; the table in [shares-long.json](results/shares-long.json) has every site. Programs 07 and 14 don't compile today. The clock itself costs time too, some 25 of the 800 ticks of a step (INFERENCE).

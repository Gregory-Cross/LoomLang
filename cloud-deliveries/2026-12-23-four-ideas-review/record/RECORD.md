# Where else a record grows faster than what was paid or given

**Answer.** Yes. Exponential growth stands in two members of the last line, and the table of 0391 removes only the smaller one. The rest of the record grows as a polynomial, but of degree four in the size of start and grant, not linearly. With a table, the bound of DESIGN §15.13 holds only with one more term, and one of its old terms doesn't describe today's record.

Numbers are INFERENCE from my own runs of the evaluator of edition 3 (Linux, OCaml 4.14.1, 18 sources equal to their pins; `grow.txt`, `lastline.txt`). Formulas for degree and storage are arguments, not runs.

## 1. The last line: the list of accesses is the larger part

SOURCE: E3-e asks for `private_projection_accesses` with "every repeated access". Doubled pair, k levels:

| k | paid (built in the run) | paid (given in the start) | answer, bytes | accesses, bytes | share of accesses in the last line |
|---:|---:|---:|---:|---:|---:|
| 8 | 58, 24 | 2, 0 | 2,041 | 120,440 | 98.2 % |
| 14 | 100, 42 | 2, 0 | 131,065 | 7,732,979 | 98.3 % |

The answer has 8·2^k − 7 bytes, the list 4·2^k − 3 entries. **So an edition that takes the table and keeps the list saves under 2 % of that line, and stays exponential.** The byte columns are for the built runs; the given ones are 6 % shorter in the list. 0391 says this in RECORDS.md ("Most important limit") but not in the first lines of its report as a condition of the decision.
PROPOSED: decide both together. The list has one entry for each body header and slot reached, in the order of the table's walk. For k = 14 that is 43 entries, 5,596 bytes. Or drop it, since it then follows from the table and the names of the formed values.

A failure with three arguments that share the value has both members three times over: 6.6 MB for a price of (5, 0) at k = 12. One table with several roots, as in 0391, cures it.

## 2. The lines of the events

| What repeats | Smallest family | Measured | Grows as |
|---|---|---|---|
| operands that wait, one operation with k operands | call, k = 64, 128, 256 | 0.42, 1.42, 5.23 MB | k² |
| **waiting frames of all open activations** | f(x) = p nested tuples around f(x), stopped by W | p = 1: 0.56, 1.85, 6.65 MB for W = 100, 200, 400; p = 40, W = 200: **61 MB from a start of 1.5 KB and a price of 200** | p·W² |
| the same with a long definition name (n characters) | n = 1,000, p = 40, W = 50, 100 | 57, 221 MB from a start of 6.4 KB | **p·n·W²: degree 4** |
| rules that fail | R = 100 heads, depth 20, W = 200 | 68 MB, one line per call | R·depth·W |
| context, choice names, grant, labels, in each line | one name of 5,000 characters, W = 200 | 0.36 MB becomes 1.4 (choice), 4.4 (label), 5.4 (grant) | n·W |
| analyses closed at a stop | p = 20, name of 500, W = 100 | 9.5 MB, 2,000 lines | p·n·W |

0391 lists these places and calls the frames d(d−1)/2, NOT RUN there. The measured growth is worse than that by the factor p·n, because one paid call opens p frames and each repeats the definition's name.

**Is degree four the end?** INFERENCE, sketch: there are at most W+1 event lines. A line holds the context (≤ I) and at most W+1 activations with at most p frames each. A frame has a bounded number of names, and its finished operands, each paid once. So the waiting part of a line is O(p·n·W + W·n), and all lines O(p·n·W²). Lines without a price number at most I for each activation, and the heads tried for one call read at most I places. So nothing else in the record is exponential, once the last line is cured.

**Need this be solved for the next edition? No.** It is large, not explosive, a reader can take it line by line, and the frames can be kept as changes later. But "the record is as long as what was paid" must not be promised. Cheapest first step, PROPOSED: number the definitions, sites and choices once at the head and use the numbers in the lines. It takes away the factor n everywhere.

## 3. The memory bound of §15.13

- **Today.** The largest last record belongs to B. Written whole, it is exponential, so no affine B exists. Written in pieces, it needs a stack as deep as the answer, up to about (I + C₀)/2 levels, which the example formula for B doesn't name either.
- **With the table.** The maker keeps for each body reached a row number, an entry of the index and a place in the walk. A body has at least one cell, so there are at most I + C₀ + 3 bodies: a term g·(I + C₀ + 3), g with the digits of a row number. The existing i·C₀ is near it but leaves out I, and a start of (2, 0) shows that I alone can be the whole answer. The bound keeps its form.
- **The term doesn't add to the peak of the frames.** The table is made when all frames are gone, so the larger of the two counts, not the sum. The simple text takes the sum.
- **The third limit L** (draft 8e5e418d): the maker's room is no block and no frame, so L doesn't count it, as with the room of a division. PROPOSED: say so. The room is at most g times what is alive at the end plus the start.
- **T** is wrong for today's lines: a line that repeats all frames isn't "metadata attributable to a single paid event" of fixed size. The bound holds only if lines are let go once sent.

PROPOSED text: `design-15-13.patch` (applies to dcb7e119). NOT RUN: a measurement of real memory; compiled programs.

**Checks.** `lastline.py --plant` shifts one formula: 8 of 10 rows are then reported wrong. `grow.py` only measures and has no planted fault.

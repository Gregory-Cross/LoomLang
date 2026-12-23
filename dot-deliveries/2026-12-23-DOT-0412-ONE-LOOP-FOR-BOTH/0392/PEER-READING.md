# Reading of 0392, a table made by a rule

**RETURN, for one price.** The table form reads the digits of its count and nobody pays for that. One extra event repairs it (`1-count.patch`); no result changes, and each row made costs bits(n)+1 more work. Everything else I checked holds. Paths below are in the study's folder unless named.

## Faults

1. **The count is read for free** (MEANING.md:5; also in the formula at MEANING.md:14). SOURCE: DESIGN.md:1973, decided: for new prices a quote depends only on validated sizes and on fields already recorded, and a pass over a value that the quote needs is a separate, earlier, paid event. The study's quote (n+1, n+1) needs the value of n. Smallest pair: n=2 and n=3 both have 2 digits, but the quotes are 3 and 4. With grant (5,4), n=2 passes the reserve, and n=3 stops there having paid only entry and read (`cuts.out`, D). The study does not mention this rule. PROPOSED: first an event (h(n)+1, 0), the same for every kind of count. Then n=0 costs (5,1) instead of (3,1), and a count that is no natural costs (4,0) as before. Other answer: pay slot by slot, as the study's private builder does. No quote then needs the value of n, but the early stop is lost.
2. **Text overtaken since the study's pin** (MEANING.md:7 and 11, "interning", "intern hit/miss"). SOURCE: today's E3-c names every formed value by a counter and interns none. The study's own copy of E3 still interned, so this is no mistake of the author. Now it must be said which event gives the row and the index their numbers.
3. **Small.** ALTERNATIVES.md:39 prices the construction of `make` as n+1. DESIGN.md:1965 (proposed) gives 3+bits(ν)+n, so for n=0 it is 4, not 1. DESIGNERS.md:46 leaves out that much of the gain is a lower fee for the same control: for squares n=4 the chain pays 238 for its compares and advances, the table 10 for its turns.

## 1. Order, life, stops

- SOURCE: the count is evaluated once, first. Then come the reserve, and for each i the index, the body and the fill. The row is published after the last fill.
- All 105 grants from (0,0) to (14,6) for `table i<n of i`, n=2, stop at the first unpaid event with exactly the earlier events paid. Counts and controls as the study says: n=0 (3,1); not a natural (4,0) and `none`; 2^100 with grant (1000,1000) stops at the reserve after (2,0); no matching rule at i=0 (8,3); nested n=2 (20,9).
- After a stop the memory goes back, the paid amounts do not, and there is no part of a row. INFERENCE: a body that fails leaves construction paid for a row that never exists (n=1: 2 of the 3 cells). DESIGN 15.13 says that completed constructions sum *exactly* to the debits (DESIGN.md:1995). That becomes "at most". The study does name this as an owner choice (DESIGNERS.md:50).
- Life: DESIGN.md:2007 is newer than the study. The full n+1 cells count from the reserve. The study does not say when the count lets go, and this shows under a limit: `table i < add(x,x) of i`, x=1, peaks at 5 cells if the count goes at the reserve and at 7 if it stays (without frames, whose size is open). PROPOSED in the patch: it stays to the end, as DESIGN proposes for a loop.

## 2. Is a price too low?

Only at the count. The header and n slots are paid by the reserve, the index digits by its turn, and the read of an entry by its fill. The last test i=n and the clearing at a stop have no event of their own. INFERENCE: the elementary steps stay within a fixed factor of the paid work (at most 5 for n=0 to 199, 1000 and 5000, with generous counting), so nothing that grows is hidden. E3's `get` also tests its position within 2+bits(i). The sums are consistent.

## 3. Rebuilt programs

Hand numbers first (`HAND.txt`), then runs. The chain ran on the E3 reference evaluator, the table on my own model.

| | chain, E3 | table | table with fault 1 repaired |
|---|---|---|---|
| squares n=4 | 928/72 | 660/53 | 664/53 |
| polynomial sum | 612/60 | 402/46 | 405/46 |
| reverse (no hand number) | 591/47 | 313/28 | 317/28 |

All agree with the study. All six of its chain programs give its prices on the evaluator, and my model gives all six of its table prices. A true E3 run of `tuple(cell(0),..,cell(3))` costs 647/47; adding turns (10,6) and three reads and calls gives 660/53.

## 4. What it can and cannot say

- It can say something E3 cannot. INFERENCE: in E3 each formed tuple has a width written in the text, so no program can return a flat row whose length depends on its input. Otherwise it is shorter to write and cheaper, not stronger.
- No entry sees an earlier one. Smallest case: prefix sums. A table alone computes each sum anew; the carried chain is plain E3. For n ones: n=8, 935/88 carried against 2899/224; n=64, 9701/985 against 249313/22758. The sieve with marks, filtering and an unknown length have the same need. The study says so fairly, and also that a private builder in a general loop covers more. I agree that the two should be compared before the table gets rules of its own.

## Checks

`e3run.py` 39 and `cuts.py` 11 checks pass; the planted faults are caught (`faults.out`). Patches: `1-count.patch` (faults 1, 2 and the life of the count) and `2-text.patch` (fault 3, new totals); both pass `git apply --check`. NOT RUN: append programs, the study's scripts and traces, any real implementation of the table, stops from outside, frames in the live count.

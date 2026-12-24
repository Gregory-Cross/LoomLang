# The numbers

SOURCE unless marked. Evaluator built here from the base with the eight patches, OCaml 4.14.1. Raw rows: `results/systems.jsonl`, `results/primes.jsonl`, `results/matching.txt`. Seconds were taken with up to three other runs beside them, so they are rough. MB is a million bytes.

## B: n equations with n unknowns, my own random systems

Work / construction, record, lines. "chain" is mine, for edition 3 (`tools/bits.py`): a row is a chain of cases, one for each digit, and rules take a digit off for nothing.

| Claim, n | B, bits, edition 3 | B, bits, edition 4 | B, rows as numbers | chain, **edition 3** |
|---|---|---|---|---|
| no solution, 8 | 21,124/1,297; 14.9 MB | 20,836/1,261; 14.2 MB | 3,262/232; 1.6 MB; 716 | 554/92; 1.8 MB; 540 |
| no solution, 16 | 76,539/4,848; 51.4 MB | 75,451/4,712; 48.9 MB | 7,217/584; 2.9 MB; 1,276 | 1,650/308; 5.9 MB; 1,624 |
| no solution, 32 | 302,660/19,689; 191.8 MB | 298,172/19,128; 181.8 MB | 18,047/1,737; 5.4 MB; 2,400 | **5,664/1,190**; 23.7 MB; 5,547 |
| no solution, 64 | NOT RUN | NOT RUN | 49,724/5,657; 10.5 MB; 4,644 | 20,702/4,552; 111.0 MB; 20,342 |
| solution, 8 | 19,490/1,214; 13.3 MB | 19,298/1,190; 12.9 MB | 12,385/770; 5.7 MB | 440/0; 1.5 MB |
| solution, 16 | 74,086/4,740; 48.5 MB | 72,934/4,596; 46.0 MB | 49,304/3,853; 19.1 MB | 1,376/0; 5.2 MB |
| solution, 32 | 288,222/19,130; 176.4 MB | 284,894/18,714; 168.8 MB | 216,752/20,701; 69.8 MB | **4,784/0**; 18.3 MB |
| solution, 64 | NOT RUN | NOT RUN | 1,205,530/160,129; 267.6 MB | 17,744/0; 69.4 MB |

**B's own numbers are right, its comparison isn't fair.** The bit version asks `lt` and `eq` through helper calls, adds 1 to an index and fetches by position: about 285 work for each digit. A chain needs 4 to 6. B's report says "94.1 % work reduction" at n = 32. Against the chain it is **3.2 times more** work for "no solution" (18,047 to 5,664) and **45 times more** for "solution" (216,752 to 4,784). The chain has the same digits as input in another shape, and refuses rows of unequal length. On 240 small random questions it agrees with the mathematics; with 1 + 1 = 1 planted, 5 answers go wrong (`results/chain-test.txt`).

**What is left for edition 4 is the record.** At n = 64: 10.5 MB against 111, 4,644 lines against 20,342, 0.3 s against 2.5. Part of the chain's bytes come from additions that wait for each other, so another chain program could write fewer. The lines are the safer number.

**B's program can gain too.** With rows and marks as chains and no index, "no solution" (`tools/packed2.py`, a measuring aid without proof):

| n | rows as numbers, no index | chain, edition 3 |
|---|---|---|
| 32 | 7,182/686; 1.7 MB; 609 lines | 5,664/1,190; 23.7 MB; 5,547 |
| 64 | 22,929/2,443; 3.4 MB; 1,189 | 20,702/4,552; 111.0 MB; 20,342 |
| 128 | 80,354/9,233; 6.7 MB; 2,349 | 79,002/17,804; 607.0 MB; 77,772 |
| 512 | 1,119,082/136,718; 26.9 MB; 9,273 | start too long: over 8 MB (INFERENCE) |

So the honest best is: **about the same work, half the construction, and at 128 a record with 33 times fewer lines.**

**Folding won't turn "solution" round** (INFERENCE, from the price table, all folds at full width). A row of 32 digits costs about 1,540, of 64 about 3,270; all rows of 64 about 209,000, against 17,744 for the chain. That is six times better than now and still twelve times dearer than edition 3. The later version of B should lead with "no solution".

## C: primes

| Digits | Edition 3, program 08 | Edition 4, C |
|---|---|---|
| 1 (n = 7) | 8,626/630; 5.4 MB | 5,734/383; 2.8 MB |
| 10 | 2,329,127/240,249; 440 MB; 149,019 lines; 10.4 s | 251,714/13,377; 16.2 MB; 6,661 lines; 0.5 s |
| 20 | NOT RUN | 3,009,405/92,507; 41.1 MB; 1.8 s |
| 50 | NOT RUN | 36,254,774/485,756; 86.3 MB; 5.1 s |
| 100 | NOT RUN | 289,963,966/1,982,280; 162.0 MB; 61,645 lines; 28.9 s |

All of C's units come out the same. Its bytes differ by about 1 %, since a start's name stands in each line. C compares nothing with edition 3; I added the first column. That one is fair: same certificate, same checks. A better program for edition 3 could save about a third (INFERENCE: each binary digit of a factor needs one or two additions of about 5 work a digit, and a comparison), not a factor of nine.

## A: the largest matching

| Complete graph | A, edition 4 | shorter, **edition 3** | a row as one number, edition 4 |
|---|---|---|---|
| 2 × 2 | 7,302/437; 6.9 MB | 2,813/191; 2.0 MB | 1,003/56; 0.6 MB |
| 4 × 4 | 37,655/2,419; 51.3 MB | 13,874/980; 8.9 MB | 2,116/130; 1.1 MB |
| 7 × 7 | 179,749/12,287; 424.5 MB | 62,574/4,479; 35.7 MB | **4,234/286**; 1.9 MB |
| Definitions, sites | 16, 357 | 10, 274 | **5, 165** |

`tools/matching.py`. All three agree with the mathematics on 150 random graphs with right and wrong certificates, 122 of them right; a matching that uses a left place twice can't be written for the third and was left out there.

- **A pays for the new operations and gets nothing.** `and` of two answers costs 21, a choice nothing. The same input checked with choices on edition 3 costs a third.
- **A row as one number: yes, shorter and cheaper**, 42 times at 7 × 7. The cover needs no counting: every point of the cover must be matched, and no matched edge may have both ends in it. I don't claim this against the best program for edition 3. By B's lesson a chain may well pay less still (INFERENCE).
- **Which of the sixteen can go:** `allRange` (a cover of the right size can't hold a wrong point: proved in A's own `tight_cover_good`); the range check of the matching, since its edges are in the graph; `eqResult` and `ltResult` (a choice does it); `edgeOK` and `edgeEq`, each used once; most of the shape test in `main`. That gives ten definitions, tested above, not proved.

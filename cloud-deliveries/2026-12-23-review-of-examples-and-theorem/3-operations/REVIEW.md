# Review of 0316 and 0323

Written 2026-12-23T07:32:53Z. Reader 3. E2 to E4 are editions; W, C, E are work, construction and count of events. "Second text" and "third text" are the two versions of the draft of E4.

## Verdicts

**0316: PASS WITH NITS.** The four libraries and both gcd programs give right answers, and their prices are the prices of the text. Every table that I recounted is right. Two sentences need a change (1 and 2 below).

**0323: PASS WITH NITS.** The 2555 completed rows are what the report says. The one difference that it reports, the digit range of `mul` with a zero factor, is **no fault of the evaluator and none of the text**. It comes from an old copy of the second evaluator: that `e4.mjs` was written from the second text, and the correction came later. With the `e4.mjs` that belongs to the third text the difference disappears.

**Can we use them, and for what?**
- Yes, as a bank of programs with known answer, W, C and E for the seven new operations, before E4 is adopted. The start documents can be rebuilt from the data files alone.
- Yes, as evidence that the two patches of the reference evaluator price and compute `mul`, `divmod`, `and`, `shl` and `shr` as the third text says, on these programs. `or`, `xor` and the certified stop of `shl` don't occur in them.
- Yes, for the statement that a linear system with 155 rows fits into ten million units of work. I ran it (below); in 0316 and 0323 it is only a model price.
- No, as expected records of E4: the patched evaluator still has the old names. No, as a test that a linear certificate is refused: see 2.

## What must be corrected

1. **0316, REPORT.md line 55.** The sentence says that the peer keeps the full range "despite corrected T10/T11 choice". That blames a program for a rule that did not exist when it was written. PROPOSED text for that sentence:
   > The peer `e4.mjs` (commit 5bcbe505, SHA-256 48ac1bf1…) was written from the second text of E4, whose table gives the emission of `mul` the full range. It is right for that text. T10 and T11 changed the table later. The third text (commit 6ff70a23) has a corrected `e4.mjs` (SHA-256 55d3205b…). Values and prices are the same.
2. **0316, REPORT.md line 18** (table row "Linear certificates"). SOURCE, counted: all 500 rows answer `truth.1`, so a program that always says "true" passes them. PROPOSED sentence after the table:
   > All 500 linear systems have a right certificate and the answer true. This panel does not test that a wrong certificate is refused.

   The library itself is right: I ran 280 changed systems, 229 of them with the answer "not true" (evidence D).
3. **0323, REPORT.md line 21**, "Corrected E4-b favors patch": true, but the reason is missing. PROPOSED addition:
   > The peer used here belongs to the second text. The `e4.mjs` of the third text, in the same commit as the patches, gives 0..0 as the patch does.
4. **0323, REPORT.md line 67**, "until fresh naming and T10 peer range are reconciled", and HANDOFF.md line 4, "correct peer T10 ranges". PROPOSED: "until fresh naming is done in the patch; the T10 range is already corrected in the `e4.mjs` of the third text". Only the names stay open.
5. **0323, REPORT.md line 52.** "The sole non-name difference is system301" is right for its 31 pairs, but it makes the difference look rare. With the same peer, 27 of my 209 compared rows show it. PROPOSED addition: "It occurs in every record with a zero factor whose other factor has two digits or more."

None of the five touches a number, a program or a ledger.

## Evidence

**A. Prices by hand.** [HAND-PRICES.md](HAND-PRICES.md), written before I saw the prices that they are compared with. Eight single operations: mul(6,13), mul(0,9), divmod(9,0), divmod(5,20), divmod(100,7), and(12,5), shl(5,3), and shr(40,9) in the far row. Three whole calls: the shifting gcd of 3 and 1 (457/29/59), the dividing gcd of 2 and 1 (184/12/27), and 1 divided by −5 in the integer library (154/17/34). All eleven agree in W, C and E with the evaluator that I built; the three calls also agree with both ledgers. One unit less of W or of C stops each of the eight single starts.

**B. Replay.**
- Build: [build.sh](build.sh), base feefe95b, the four patches in the given order without fuzz. `program.ml` has the author's SHA-256 (4f86415e…). The 18 staged sources equal the locks of `run.py`. On the old suite b14 the patched and the unpatched program both give the bytes that `run.py` demands (841,304 bytes).
- Rule, fixed in [EXPECTED.md](EXPECTED.md): first byte of SHA-256(key) mod 10 = 3. Selected 256 of 2604. My script [starts.py](starts.py) rebuilds all 256 documents with the right hash.
- 248 of the 256 completed for the author, and all **248 match** in result, whole projection, W, C, event count and raw SHA-256 of the output. This includes 33 prime starts, two of them linked. 214 are rows of 0316 and also agree with my own oracle.
- The other 8: one row that the author's file limit stopped is stopped here at the same byte with the same hash. Seven rows not launched by the author reach the same limit of 128 MiB. No result is claimed for these 8 here.
- Oracle ([oracle.py](oracle.py), Python integers and Fractions): agrees with all 2289 library rows of the ledgers of 0316, there with the old and the new answer (the 110 gcd rows have only one).
- Planted faults: expected W plus 1 (25 of 25 noticed), other output hash (25 of 25), another number in the start (16 of 25). Of the other 9, 8 had no number to change; in 0588-cmp the changed size is never read, since the signs decide. Truncating instead of Euclidean division in the oracle: noticed, 135 disagreements.
- Rows without a result: read through a pipe, without the file limit, 14 of the 49 now complete, and all agree with the oracle and with the prices of the model ([long.py](long.py)). Among them are all five capped rows, both unlaunched gcd rows, the polynomial square with 48 terms, and the linear systems of size 128 and **155 (9,891,947 / 739,037 / 1,390,326; 4.6 GB of records; 216 s)**. So these caps were limits of the file size and not of the evaluator.

**C. The digit range, and the names.**

SOURCE, three texts:

| Text | Emission of `mul.natural` in table E4-b |
|---|---|
| second text (38edc4eb, 03:54 UTC) | "\| `add.natural`, `sub.natural`, `mul.natural` \| operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` \| the same \|" |
| T10 (24a64546, 04:35 UTC), marked "choice" | "operand 1, 0 to min(a,c)−1, `column`; operand 2, 0 to min(b,c)−1, `column`. That is the whole width unless a factor is 0" |
| T11, "Goes with T10" | "and in the rows of `mul`, `and`, `or`, `xor` c is the construction" |

The third text (bde1c720, 05:11 UTC) contains T10 and T11 word for word. For mul(0,2): a = 1, b = 2, c = bits(0) = 1. So the third text forces operand 2, 0 to min(2,1)−1 = 0. The second text forces 0 to 1. Neither leaves a choice.

`e4.mjs` was committed at 04:07 UTC (aa4ddde1), after the second text and before T10. Commit 5bcbe505, which 0316 and 0323 cite, contains that file unchanged beside the page that proposes T10. The third text brings its own `e4.mjs`. The two files differ in one comment and in the line for `mul`. The patches were written against the third text. [small.py](small.py) runs all three programs:

| Start | Patched evaluator | Peer of the second text | Peer of the third text |
|---|---|---|---|
| mul(0,2), Stage, operand 2 | 0..0 | 0..1 | 0..0 |
| mul(2,0), Stage, operand 1 | 0..0 | 0..1 | 0..0 |
| mul(0,9), Stage, operand 2 | 0..0 | 0..3 | 0..0 |
| mul(1,2), mul(5,2) | full | full | full |

The size pass is the same in all three. Whole records ([records.py](records.py)), my selected rows with at most 1500 events, 209 rows: against the peer of the second text 27 differ, all only in this member. Against the peer of the third text **none differs**, apart from names and the two members about names. The map of the names is a function in each run.

*Names.* Both texts say the same in E4-c, as DECIDED: "the k-th value formed in the run has the name `["formed",k]`", and "there is no look-up of equal contents". A computed zero is `["formed",k]` too. Both versions of `e4.mjs` do this. The patch does not: for mul(0,2) it writes `["canonical","natural-zero"]`. So here the evaluator departs from the text. Its own page says so (FOR-THE-REVIEWER.md, item 2: "The patch keeps the old names and `interned`"). It is a known open part of the patch, to be done before E4 can be frozen. 0323 describes this correctly.

**D. Do the claims follow from the data?** [recount.py](recount.py); numbers in [RESULTS.txt](RESULTS.txt).
- 0316: the sums, the less/equal/more counts, the width table, the three envelope lines, the bracket 141/142 and 155/156, the gcd table, the coverage table (1497 + 6 + 4 + 756 = 2263) and the three examples that became dearer are all as stated. The formula for 0·x (6w + 27 + 8·bits(2(w+3)) against 48) holds at all 20 widths. "All sampled … new W lower" is true for the four families named there.
- 0323: 2555 / 5 / 11 / 33, 1790 + 765, the counts per library, 2000 panel rows, 310 prime rows, the six equal raw hashes and 241 wrong certificates are all as stated.
- Same answers, old and new: the ledgers agree on all 2000 panel rows, 148 curve rows and 31 refined systems. I also ran 201 old library starts on the unpatched evaluator: input hash, answer and price equal the ledger. By the program text, the old and new libraries differ in only 1 to 4 functions (`nmul`, `div`, `q_rem`, `q_quot`; `mul` for the systems) and in the removed helper. Entry, guards, pool and declarations are the same.
- PROOFS.md: the step from the old ladder to `divmod` is right (divisor > 0 at every call, weight 1). Euclid's part is right. The shifting gcd is right: the cases a = 0, b = 0, both even, one even, both odd and equal, both odd and different are complete, and a+b falls in each recursion. The simplified price formulas are the formulas of table E4-b. Small gap: the gcd bank has no zero. I ran both programs on 0..20 × 0..20, 882 runs, all right, gcd(0,0) = 0 included.
- Linear systems with one change (40 systems, 280 changed inputs, [extra.py](extra.py)): old and new library always agree with each other. For 5 of the 280 both return `option.0`, not `truth.0`: a certificate of the wrong kind has a number or a tuple where a signed number belongs. No wrong certificate gets `truth.1`. This is behaviour of the older library and not a fault of 0316.

## NOT RUN

- 35 of the 49 rows without a result: 30 refined systems, dense 96, 160 and 192, and the polynomial squares with 64 and 96 terms. The largest polynomial point (W 8,411,239) stays a model price.
- Times and memory of 0323: not repeated. They are single measurements on another machine.
- Whole records of rows with more than 1500 events against the peer. `or`, `xor`, certified stops, interruptions: not in these programs.
- The probe build, the source gate, Windows images, and any compiled program.
- The prime programs as mathematics: only replayed here; another reader judges them.

Lessons: Name the text version of every program that serves as judge. Two programs with a difference may both be right, each for its own text.
New ideas: (1) Count the answers by kind in each panel before calling it a test; here one library had only "true". (2) Read long records through a pipe and keep only the hash, the last pair and the projection; then the size of the file is no limit. (3) `records.py` can judge the coming change of names: afterwards the count of names that differ must be 0.

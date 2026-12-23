# 0278 · Small graphs up to isomorphism · review

**Verdict: PASS WITH NITS.** The counts, the three proofs, all 18 prices and the six envelopes are right.
No wrong input gave a positive answer: 207,502 wrong inputs on the own meter, 70 on the evaluator.
For each arm and each n there is exactly one accepted input. That is stronger than the report claims, and it is proved below.

Labels: SOURCE = read or run here; INFERENCE = argued here; PROPOSED = a suggestion.

## Still open
- Nothing blocks use at n<=5. The nits are in the text, not in the programs.
- canonical at n=6, and all three programs at n=7, cannot be offered to the evaluator as they are: the walk limit refuses them.
- certify at n=6 has a price from the own meter only (see NOT RUN).

## Nits (REPORT line)
1. Line 71. The start-up part 20+(n+2)^2+5(m+2) is said to cover "triangle, factorial/powers". Taken alone it does not, from n=6 on.
   `fact` multiplies by repeated addition: mul(k,(k-1)!) opens (k-1)!+1 bodies. The sum is 160 at n=6 and 881 at n=7.
   Measured start-up helpers (canonical and certify): 192 against 169 at n=6. For burnside: 176 against 169 at n=6, 899 against 216 at n=7.
   The total V still holds, because the part per row is far too large (n=6: at most 79,201 needed, 728,640 allowed).
   Repair: add sum of (k-1)!+1 for k=1..n to V, or say that the row part pays for it. The published numbers are bounds either way.
2. Line 34. "zero explicitly rejects an invalid catalogue". Right kinds give 0; wrong kinds give the admitted none. The same line says so later.
   Repair: "0 or none rejects; only a positive natural is an answer".
3. Line 73. "543 written sites across the document set" reads like a total. It is the largest single definition (`catRows`).
   The totals are 1,202 (burnside), 1,608 (canonical) and 1,663 (certify).
4. Lines 92-96. The table prints raw Python dictionaries in the column "normal/Burnside/third".
5. Line 84 stops at the canonical list for n=6. At n=7 the tables P and R alone are refused as well (run here), so n=6 is the last n for every arm.
6. Line 48 says rightly that the checker is not short for large n. One reason is missing: `quot` finds n!/s by repeated subtraction,
   and the sum of all n!/s is 2^m. So the checker opens 2^m + q quotient bodies, whatever the length of the list.
   Seen: 32,924 at n=6 (= 2^15 + 156), 2,098,196 at n=7 (= 2^21 + 1,044): one step per labelled graph, plus one closing step per orbit.

## Proof check
- **Orientation.** g^p has entry g[r_p(i)] at i. Over all p this runs through the whole orbit, since p -> inverse of p permutes S_n. The minimum is the same. Holds.
- **Direction.** `lex` and `routeCmp` give 0 for smaller, 1 for equal, 2 for larger. `stabilizer` stops with 0 as soon as the image is smaller than g.
  `catRows` and `graphRows` accept 0 only: earlier row strictly smaller. All three uses agree. Holds.
- **n! rows, each a permutation of 0..n-1, strictly increasing: enough?** Yes. The rows are distinct members of a set of n! elements, so they are the set. Holds.
  The order also fixes P itself, so there is one accepted P.
- **R.** `routeWalk` recomputes each entry from P, and the row length must be m. So one R is accepted. The R of the inverse permutations would give the same count, and is still refused.
- **A.** canonical: 2^m distinct bit rows are all rows. certify: the accepted list is the increasing list of all least members, so it is unique too.
- **Orbit sizes.** g^p = g^q exactly if p and q differ by a fixing permutation, so each image is met s times and the orbit has n!/s members. s >= 1 because the identity is in P.
- **Distinct least members, disjoint orbits.** An orbit has one least member. Two orbits that meet are equal, so they have the same one. Different least members therefore lie in different orbits. Holds.
  The sum is then the size of the union, and it is 2^m only if no orbit is missing. Holds.
- **Burnside division.** The divisor is the length of R, already checked to be n! >= 1, so there is no division by 0. The sum is a multiple of n! by the double count.
  A remainder would give 0, not a rounded count. Holds.
- **Cycle count.** `cycleMin` walks from r(i) until it is back at i (1) or below i (0). Each cycle is counted at its least position. It ends because r is a checked permutation. Holds.
- **Wrong kinds (INFERENCE, missing from the report).** Every case analysis in the three documents has a written Compare as its subject (asserted by the translator).
  A Compare with anything that is not a natural gives none, and the analysis then gives none without choosing an arm. No later step turns none into a natural.
  So a positive answer means that every Compare on the way had two naturals. The proof for right kinds then covers all inputs.
- **n=0 and n=1.** One empty permutation or one point, one empty edge row, one empty graph. All three give 1.
- **Which n?** The answer is a bare count. n is part of the offered input, so a reader has to keep the input with the count. A table of another n is refused.

## Counts (counts.out)
| n | grown edge by edge, explicit isomorphism test | conjugacy classes | least members |
|---|---|---|---|
| 0..5 | 1, 1, 2, 4, 11, 34 | same | same |
| 6 | 156 | 156 | 156 |
| 7 | 1,044 | 1,044 | 1,044 (seven.out) |

The delivered inputs and CERTIFICATE.json equal the own n=4 construction. The 27 definitions are the same wherever two documents share one. The values agree with OEIS A000088 (from memory).

## Prices (prices.out, six.out, seven.out)
The meter is a C program made from the delivered document. It pays every event singly. The author's code was read, not run.
n=0..5: result, W, C and paid of all 18 cases are equal in the report, the own meter and the reference evaluator.

| n | arm | W | C | paid | W envelope / W |
|---|---|---|---|---|---|
| 5 | canonical | 8,120,544 | 532,435 | 1,294,843 | 13,533 |
| 5 | burnside | 1,193,472 | 80,803 | 170,226 | 5,375 |
| 5 | certify | 2,916,769 | 193,506 | 447,289 | 3,093 |
| 6 | canonical (meter) | 326,161,649 | 21,614,530 | 49,973,616 | 111,730 |
| 6 | burnside (evaluator and meter) | 11,002,321 | 756,865 | 1,488,299 | 7,283 |
| 6 | certify (meter) | 59,963,029 | 4,233,196 | 8,754,266 | 4,085 |
| 7 | burnside (meter) | 112,163,981 | 7,846,842 | 14,563,686 | 9,838 |
| 7 | certify (meter) | 2,605,318,286 | 201,311,445 | 342,699,819 | 5,960 |

## Envelopes at n=6 and 7
- All 18 numbers of the envelope table come out again.
- G: 1 + (m+1) + (m+1) bodies per graph, 2m+10 allowed. Holds.
- S: per graph p+1 stabilizer bodies, at most p(m+1) comparison bodies and 1 counter; (p+1)(m+3)+5 allowed. Holds.
- Burnside per row: m+1, at most m*m, at most m+1, and 1; m(m+1)+3m+8 allowed. The quotient takes q+1. Holds.
- certify: each quotient takes at most p+1 bodies; q(p+2)+10 allowed. Holds.
- V: holds as a whole; nit 1 is about one part.
- E: the sites form a tree, so a body pays each site at most once. The largest definition has 543. Holds.
- Every natural made is <= pL: largest seen 32,768 (canonical, certify) and 112,320 (burnside) at n=6; pL = 23,592,960. For n=0 and 1 it fails (4 against 1), but the report claims it for 6 and 7 only.
- One event: add 5B+3+4h, sub 5B+2+4h, compare 4B+4+4h; 5B+4+4h allowed. Holds.
- The envelope is loose mainly in canonical: it charges 720 row tests per graph, and a graph meets a smaller image after about 9 rows.

## n=6 on the evaluator (walk.out, run6.out)
| arm | document | offered walk | outcome |
|---|---|---|---|
| canonical | 3,550,079 bytes | 540,853 | refused: "the walk of the admitted roots reached its bound of 100000 entries" |
| burnside | about 166,000 bytes | 16,565 | returned 156; W, C and paid as in the table; 1,831,670 lines, 6.1 GB, 365 s; grant exactly (W,C) |
| certify | about 197,000 bytes | 19,061 | fits; NOT RUN to the end |

So the report's claim about canonical at n=6 is true, and it was run here. The byte limit of 8,000,000 is not what stops it.
The refusal starts between 5,000 and 5,210 of the 32,768 graphs.

## Wrong inputs
- **Own meter (attack.out).** 85,081 + 64,775 + 65,563 inputs: every single change at every place for small n, sampled changes at n=3 and 4, double and triple changes, aimed ones.
  7,917 of them were the right input after all; those gave the right count. Wrong positives: 0.
- **Evaluator (evalattack.out), n=3.** Refused with 0: swapped rows in P and R; swapped rows in R alone; R of the inverses; a doubled row; a missing row; five fields; n=2 or 4 with tables of 3;
  a point or edge number 2^200; a graph left out; a graph with entry 2; four entries in a graph; 010 in place of 001; 001 and 010 both; an empty list.
  Refused with none: a tuple, none or order.1 as n; a natural as P or as a graph; a tuple as a point; none as an edge number or a graph entry; a natural or none as the whole input.
  n = 2^200: the work grant ends the run, no answer.

## Planted faults, all seen to fail
- One check taken out of the program, then the same attack: distinct values 8 wrong positives, row length 236, R row length 363, R against P 207, graph row length 277, bits below 2 43, orbit sum 106.
- Three wrong coefficients in the meter: each differs from the evaluator. A grant one short in W or C: the run stops on that axis.
- Isomorphism test replaced by degree lists: 30, 98, 333 in place of 34, 156, 1,044.

## NOT RUN
- certify at n=6 on the evaluator: 8.75 million events, half an hour or more at the speed seen (4,000 to 8,000 events a second).
- canonical at n=7, by any route. A proof check of report 0265 itself (a second look opened it: digest as bound, rule names used rightly). The evaluator's second observer, except in the shared run at n=4.
- A web search. No compiler, no wire form beyond the evaluator's own.

## Worth
- **Test: yes.** burnside at n=4 is small and uses calls, get, length, compare and exact division. certify at n=3 with the list of wrong inputs is a good refusal test, for 0 as well as for none.
- **Published example: yes, certify.** It shows a claim ("these 11 graphs are all") that a stranger can check. Use n=4 and fix nits 1 to 3 first.
- **Larger run: not in this form.** PROPOSED: build P, R and the labelled graphs inside the program, or walk rows with a next-permutation step. That lifts the walk limit.
  PROPOSED: replace the repeated subtraction by a certificate that offers each orbit size t, checked by t*s = n!, with a doubling product.

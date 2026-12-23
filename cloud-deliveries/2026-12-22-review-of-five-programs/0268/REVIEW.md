# Review of 0268: R(4,4) >= 18 by hand and by two Loom runs

**Verdict: PASS WITH NITS.** The theorem is right and the hand proof is complete, up to one unstated sentence (N1). Every number I recomputed agrees. Both
delivered documents ran on the reference evaluator: 1 and 1, with exactly the reported prices. But "1 and 1" alone does not prove the theorem.
The report says so itself (line 43: that the input is a well-formed table is "external"). The missing table checks are supplied below.
Labels: SOURCE = read or run here, INFERENCE = argued here, PROPOSED = suggestion. The author's scripts were read, never run.

## Repairs (all small)
- **N1, line 11.** R(4,4) is never defined, and "the definition of the Ramsey number gives R(4,4)>17" skips a step. Add: "R(4,4) is the least n such
  that every red/blue colouring of the edges of K_n has a one-coloured K4. The property passes from n to n+1 (restrict the colouring). So one good
  colouring of K17 excludes every n <= 17."
- **N2, lines 3 and 11.** "Classical" and "old" bound without a source. Cite "Combinatorial relations and chromatic graphs",
  Canadian Journal of Mathematics 7 (1955), 1-7: the same colouring by squares mod 17, and R(4,4) = 18.
- **N3, line 79.** The six definitions are said to generalise to every colouring with n <= 17; funding is reopened only if the cap changes. That is too
  much. With the delivered grant, K17 in one colour STOPS on work at (999,994; 71,695) and gives no answer (SOURCE, run). Say: right for n <= 17
  *if the grant is large enough*; the grant 1,000,000 was shown sufficient for these two tables only.
- **N4, line 92.** The table conditions are sufficient, but the exact need is smaller. The program reads only entries above the diagonal, and reads
  0 / not 0. The two runs prove the bound if both have 17 rows and no pair u<v is 0 in both tables. Symmetry and diagonal do not matter.
- **N5, lines 3 and 100.** "Not executed" is now out of date for the reference evaluator (below). It stays true for a compiled run.

## What I would still ask before believing the theorem from the RUN
Supplied by this review (SOURCE):
1. Did it run? Yes: result 1 twice, both observers alike; one unit less of W or of C stops each (`../shared/refrun.out`).
2. Is the input the intended colouring? Yes. Decoded from the documents: 17 x 17, 0/1, symmetric, zero diagonal, red = squares (Euler's criterion),
   blue = exact complement off the diagonal (`check_run.out`).
3. Same program in both? Yes, equal; the documents differ only in `start` and `pool`.
4. Did the search see all four-sets? The evaluator's own record answers this **without the invariant proof**. Each record holds the values read:
   292 (red) and 354 (blue) looks, covering all 136 pairs u<v. I took only those values. Each of the 2,380 four-sets has a pair recorded
   as 0, in both runs. Planted fault: one recorded 0 changed to 1 leaves 3 four-sets uncovered, and the check reports them.
5. Can the program answer 0? Yes (plants below). Without such a run, a program that always answers 1 looks the same, at the same price.

Still open:
6. A tie from the prose sentence to the document bytes. Here my decoder does it; the documents do not check themselves. PROPOSED: SELFCHECK, below.
7. The evaluator is one implementation. No compiled run and no second evaluator has run these documents. My interpreter agrees on result, W, C,
   paid events, kinds of event and order of looks, but it is a review tool.
8. `K0`, `H0` and "paper-only" are labels. The documents do not name the digest of the E3 descriptor.
9. The step from "no one-coloured K4 in this K17" to "R(4,4) >= 18" is a hand step (N1). No proof kernel has checked anything.
10. No receipt: digests of both records are now in `record_digests.out`, but nobody else has reproduced them.
11. (Corrected.) The rules R0-R15 and premises A1-A6 come from report 0265, public on its own branch (commit c4e08b7). A second look opened it:
    its digest is the bound one, and the table of section 3 uses every rule name for the right thing. The rules themselves are paper rules that this
    review has not proved sound; A3 (the evaluator does what the page says) is a premise there, not a result.

What the answers mean: 1 says only "above the diagonal, no four rows are joined by non-zero entries, and there are at most 17 rows".
0 is ambiguous: more than 17 rows, or a K4. Other endings are none (wrong shape) and a stop (grant). Only 1 may be used, and only after check 2.

## Malformed inputs on the evaluator (red document, `malformed.out`; mine agrees on every finished run)
| Input | Author's program | SELFCHECK |
|---|---|---|
| all-zero table | **1** | 0 |
| K4 on 0,5,11,16 planted, symmetric | 0 | 0 |
| the same K4 only above / only below the diagonal | 0 / **1** | 0 / 0 |
| all entries below the diagonal 1; diagonal all 1 | **1**; **1** | 0; 0 |
| all 1 replaced by 7 | **1** | 0 |
| one red pair erased (then in neither colour) | **1** | 0 |
| first 16 rows; first 3 rows; empty tuple | **1**; **1**; **1** | 0; 0; 0 |
| 17 rows of 18 zeros; last row replaced by the number 0 | **1**; **1** | 0; none |
| 18 rows, no edges at all | 0 | 0 |
| row 3 cut to 4 entries; the number 17 as input | none; none | none; none |
| K17 all one colour | stop on work | 0 |
All-zero given to both documents would "prove" the bound for any n <= 17. So check 2 is needed.

## Planted K4s
- My interpreter, all 2,380 four-sets, red and blue document (`plants_all.out`): filled into the document's table: 0 every time. Alone in an empty graph:
  0 every time. Alone with one of its six pairs missing: 1 in all 14,280 cases. So no four-set is skipped and none is reported falsely.
- Evaluator, 110 random sets per document: 220 alone -> 0; 220 alone minus a pair -> 1; 44 in Paley -> 0. Result, W, C and paid equal mine
  in all 484 runs (`plants_eval_red.out`, `plants_eval_blue.out`).
- Every set planted into SELFCHECK, in either colour: 0 in all 4,760 cases.

## Changed programs: what the two runs do not notice (`mutants.out`, `controls.out`; my interpreter)
436 one-place changes, 361 runnable. 63 still answer 1 and 1. 49 of the 63 are wrong programs for n = 17. Examples: final answer always 1;
`edge` reads g[u][u]; `k+1` becomes `k-1`; the range starts empty; `best` is dropped.
- Price notices most: only the 4 changes "main.s22: 0 becomes something else" are wrong at n = 17 and cost the same. "Always 1" is one of them.
- best<5 for best<4 (named in the card): 1 and 1, same price, also on the evaluator. A K4 planted **into Paley** does not notice it on either table I
  used, because the clique then has 5 vertices. A **K4 alone** notices it. Dropping the filter is noticed. `tail` read as `head` is noticed.
- Filter keeping the other colour: 1 and 1, with the two prices exchanged (evaluator).
- With four control runs (two K4 in Paley, two K4 alone) 14 silent changes are left. I read all 14: none is wrong for 17 rows (INFERENCE).
PROPOSED: deliver at least one control run with a lone K4, for instance on 13,14,15,16: answer 0, price (11,948; 620).

## The hand proof, step by step (all correct, INFERENCE)
- Squares {1,2,4,8,9,13,15,16}; 17 is prime, x and -x have the same square, so 8 squares, index two. -1 = 4^2, hence S = -S: well defined.
- x -> a(x-u), a the inverse of the square v-u: keeps red, sends u,v to 0,1. The others lie in S and in 1+S = {2,3,5,9,10,14,16,0}: {2,9,16}.
- Differences 7, 7, 14: 7 and 14 are not in S (14 = -3). So no two of {2,9,16} are red-adjacent, and there is no red K4.
- 3 is not a square, so x -> 3x exchanges S and its complement. A blue K4 would give a red one. {0,1,2} and {0,3,6} are triangles: maximum 3.

## Program proof and tables (SOURCE unless marked)
- Read from the sites, not from the readable text: the 108 sites are the program shown in lines 20-41. The invariant is right (INFERENCE).
- Termination: expand 2l+1, siblings 2l; the falls are 1, at least 1, and 2. `range` and `filter` fall in n and in length. Correct.
- Section 3 table: each row's content is right against E3-b and the event kinds. R11 is really unused. The rule names agree with 0265 (item 11).
- Section 5 table: right, with N3 and N4.
| | cliques of size 0..4 | nodes | looks | paid | W | C | let | analyses | argument origins |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| red | 1, 17, 68, 68, 0 | 154 | 292 | 12,111 | 34,051 | 2,046 | 326 | 1,218 | 4,091 |
| blue | 1, 17, 68, 68, 0 | 154 | 354 | 13,351 | 37,663 | 2,170 | 326 | 1,342 | 4,463 |

All equal the report. Looks also counted without the program: one per pair inside each clique's candidate list. The last three columns were recomputed by
formula: 2+17+Q+X, 20+2Q+2X+2L, 36+4Q+4(X+Q)+3(X+L)+3L with Q = 154, X = 153, L = looks. The price formulas of line 63 are those of E3-b.

## PROPOSED: SELFCHECK-start.json (E3, runs today)
One start, one table, 187 sites, 8,412 bytes. It checks 17 rows of 17, entries 0/1, symmetry and zero diagonal; then no four vertices with all entries 1
and none with all entries 0. It returns 1 only then. It uses another search (is there a k-clique, with or without the first vertex), not the author's.
- Evaluator: **1, W = 105,562, C = 6,816**, 27,455 paid events; exact grant returns, one unit less of W or C stops (`selfcheck_run.out`).
- Faults, all answer 0: each of 289 single entries flipped; each of 136 pairs flipped both ways (so changing any one edge of Paley makes a K4).
  40 random renamings answer 1. Malformed tables: above, on the evaluator.
- Of 673 changed SELFCHECKs 126 are silent on the one run; 27 stay silent after 11 control tables. I read the 27: none can cause a false 1.
  My first eight controls missed three real faults (only vertices 0..3 searched; only cliques with vertex 0; columns skipped). Three were added.
- A return of 1 gives the theorem with N1 and the correctness of 187 sites; no second document and no outside decoding of the table.

## NOT RUN
Compiled run; second evaluator; all 2,380 plants on the evaluator (sample only); the author's scripts; mutants on the evaluator except three; a proof check of 0265 itself.
The upper bound R(4,4) <= 18 is not claimed. Literature: seen through search results only (Cambridge page of the paper, arXiv 1510.06102); the 1955
text itself was not opened.

## Worth
Yes, as a published example, after N1-N3 and with SELFCHECK or the decoding check beside it. As a test: red, blue, one lone K4, and SELFCHECK make a good small
set with known prices. A larger run of the same bound adds nothing. PROPOSED: the record check of item 4 is the piece to reuse.

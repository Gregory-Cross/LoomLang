# Review of five programs with their proofs: 0264, 0268, 0273, 0278, 0280

| Card | Subject | Verdict | In one sentence |
|---|---|---|---|
| 0268 | R(4,4) >= 18 | **PASS WITH NITS** | The theorem and the hand proof are right; the two runs prove it only together with a check of the table, which is now supplied |
| 0264 | largest clique, two programs | **PASS WITH NITS** | Both programs are right; the pruned one does win, from 8 vertices on, where the report's panel could not see it |
| 0273 | graphs as numbers | **PASS WITH NITS** | All numbers are right; "does not save work" holds for random graphs, not for every graph |
| 0278 | graphs up to isomorphism | **PASS WITH NITS** | Counts, proofs and prices are right; no wrong input gets a positive answer |
| 0280 | common divisor with evidence | **PASS WITH NITS** | Theorem, prices and checker are right; the checker accepts no false certificate of the stated shape |

**No result has to be withdrawn. All 19 start documents of edition 3 now run on the reference evaluator, and every ending, result, work and construction equals the report.**

**Still open**
1. *Owner or Claude A (0268):* may the paper be published as "proved by a run"? Lean (PROPOSED): yes for "run on the reference evaluator", after nits N1 to N3 and with
   `0268/SELFCHECK-start.json` beside it. No for "compiled" or "machine-checked proof": neither exists.
2. *Owner or Claude A (0264 section 8):* the proposed new operation (test of a bit, 23 W saved for each edge look) is not needed for this program. Writing the matrix entries as `truth`
   cases saves 25 W for each look in edition 3 as it is (`0273/truth-raw-paley13.json`, run). Lean: do not add the operation on this evidence.
3. *Author of 0280:* a refusal can cost 2^k steps for a false certificate of about 2k digits. Repair: test q_a <= a and q_b <= b first (NOT RUN).
4. NOT RUN anywhere: compiled programs, a second evaluator, and the proposed operations (And, Xor, shifts, Mul, Divmod), which the evaluator refuses.

**How it was done.** One reader for each card, apart from the others: expectations first (`EXPECTED.md`), then the proofs, then own checks with planted faults. The author's scripts were read, never run.
Then I read each review and checked the decisive findings again with my own scripts: part 7. The details are in `REVIEW.md` in the folder of each card.
SOURCE = read or run here, INFERENCE = concluded, PROPOSED = advice.

## 1. The reference evaluator on Linux

SOURCE. It builds with OCaml 4.14.1 in seconds (`shared/build_reference.sh`, taken from the earlier cloud review; four small library functions are added for the older OCaml). The staged sources equal their locks,
and the records of six suites (a3b, b3, b4, b6, b8, b14; 418 runs) equal the bound captures byte for byte. All starts use `a3b-pair`; none uses `a3a-pair`.

| Start | Result | W | C | Paid | Equals the report |
|---|---|---:|---:|---:|---|
| 0264 raw / colour, Paley 13 | 3 / 3 | 17,101 / 20,901 | 1,043 / 1,566 | 6,197 / 7,067 | yes |
| 0268 red / blue | 1 / 1 | 34,051 / 37,663 | 2,046 / 2,170 | 12,111 / 13,351 | yes |
| 0278 canonical, n=4 | 11 | 406,938 | 26,284 | 67,457 | yes |
| 0278 Burnside, n=4 | 11 | 145,639 | 9,644 | 22,046 | yes |
| 0278 certify, n=4 | 11 | 252,731 | 16,364 | 40,766 | yes |
| 0280 six producers and six checkers | as stated | e.g. 1,147 and 1,969 for (48,18) | 81 and 150 | 147 and 271 | yes |
| 0280 proposed future form | **refused** | | | | the report says it is not edition 3 |
| 0273 | no start delivered | | | | |

Planted fault: each start was run again with exactly its price (returns), with one unit of W less and with one unit of C less (each stops on that axis). Full list: `shared/refrun.out`.

**The refused document.** Smallest change that runs: profile `a3b-pair`, and calls of helper definitions in place of the primitives `divmod` and `mul`. Changing the profile name alone is not enough.
It then returns (6, 8, 3, -1, 3) at W 2,188, C 148 (`0280/START-FUTURE-E3.json`) against 1,793 and 79 at the proposed prices.

## 2. 0268 as a referee: what I would still ask before I believe the theorem from the run

The hand proof alone is enough for the theorem, and it is right step by step. The question is what the run adds.

| Question | Answer now |
|---|---|
| Did it run at all? | Yes: 1 and 1, at the stated prices |
| Is the table the intended colouring? | Yes: decoded twice by different scripts: 17 x 17, 0/1, symmetric, zero diagonal, squares mod 17, exact complements. **The program itself does not check this**: a table of zeros also gives 1 |
| Is it the same program both times? | Yes |
| Did the search miss a four-set? | No, and this needs no trust in the program: in the evaluator's own record of each run every one of the 2,380 four-sets has a pair that was read as 0. With one such 0 hidden, 3 four-sets are uncovered |
| Can the program say 0? | Yes: all 2,380 planted K4s give 0 (own interpreter; a sample on the evaluator). The author ran no such control; "always 1" would have looked the same at the same price |
| Does 1 for both colours give R(4,4) >= 18? | By one step in words that the report leaves out: a good colouring of 17 vertices gives good ones of all smaller sizes |
| Is the evaluator right? | One implementation, one build, no compiled run. **Open** |
| Do the documents bind the edition? | No, `K0` and `H0` are labels. **Open** |

Repairs: define R(4,4) and add that step; cite the source of 1955 (Canadian Journal of Mathematics 7, 1-7); say that the grant of 1,000,000 is not enough for every table of 17 vertices (one colour everywhere stops).

PROPOSED, and run: `SELFCHECK-start.json`, one start with one table. It checks size, entries, symmetry, diagonal and both colours, and says 1 only then (W 105,562, C 6,816). It answered 0 to every single changed entry,
every single recoloured edge and all 4,760 planted K4s. With it, the sentence "the run returned 1" is close to the theorem.

## 3. 0264: the two programs, and one day at a microsecond for each paid event

SOURCE. The raw program costs exactly 30 + 7n + 42(Q-1) + 20L paid events (Q cliques with the empty one, L edge looks).

- **Up to 7 vertices raw always has the lower work** (all labelled graphs). From 8 vertices on, the pruned program wins on dense graphs: K8 costs 43,448 against 37,667 W, K12 727,475 against 148,999.
- On random graphs with half the edges the mean work crosses at n=18; at 17 the pruned one already wins on 33% of them. On sparse graphs raw wins further up.
- So "raw is lower on 1,303 of 1,303" is true and says little: apart from Paley 13 and 17 the panel stops at 10 vertices.

| One day = 8.64e10 paid events | Random graph, half the edges | Every graph |
|---|---|---|
| raw | n = 451 on average (exact mean 8.56e10; about half the runs end); n = 443 with a margin | n = 30 (exact) |
| pruned | n about 595 (570 to 610, measured at that size) | at least 28, fails at 50 |

These graphs can't be offered to the reference evaluator today: a matrix of more than 315 vertices exceeds its limit of 100,000 entries. The evaluator itself also pays only about 7,000 events a second here.

## 4. 0273: does writing graphs as numbers save work?

**In general no; for some graphs yes.** What decides is the number of edge looks for each clique, not the density. Work of the best number program found here divided by work of the raw program, at the proposed prices:

| Graph | n=17 | larger |
|---|---:|---:|
| random, half the edges | 2.27 | about 2, no crossover seen |
| complete, in two halves | 1.02 | 0.85 at 30, 0.64 at 60 |
| perfect matching | 0.74 | 0.38 at 60 |
| star, no edges | 0.64, 0.61 | 0.32, 0.32 at 60 |

INFERENCE. A number saves the edge looks of a whole row at once, but pays for the width of the row at each clique and for a scan to find each next vertex. On random graphs there are only about two looks for each clique, so there is little to save.
The report's own three variants lose by a factor of 7 to 9 on Paley 13; a cursor that never restarts is far cheaper, and it is the one that wins above.
Edition 3 has no bit operations. The cheapest program within it is the `truth` matrix: 13,601 against 17,101 W on Paley 13. It is as cheap as or cheaper than raw on all 1,103 exact fixtures.

## 5. 0278 and 0280

**0278.** SOURCE. The counts 1, 1, 2, 4, 11, 34, 156 (and 1,044 for n=7) came out by three other ways and agree with OEIS A000088 (seen in a search result; the page itself was not reachable). All 18 prices for n=0 to 5 agree on the evaluator.
207,502 wrong inputs gave no positive answer. New: Burnside for n=6 runs on the evaluator: 156, W 11,002,321, C 756,865, 365 seconds. The canonical program for n=6 is refused at the limit of 100,000 entries, as the report says.
Nits: one part of the estimate for n=6 and 7 leaves out the cost of the factorial (the total still holds); "zero rejects" must be "zero or none rejects".

**0280.** SOURCE. All 3,721 pairs, the 50 random pairs and the 148 refusals agree. About 1.5 million certificates, true, false and of wrong kinds, gave no wrong answer.
Nits: the length of the certificate is not tested, so a sixth field is accepted; the price of a refusal has no bound in a and b; R13 is cited for observations, but in report 0265 it is the rule for Get.

## 6. What is it worth?

| Card | Published example | Test | Larger run |
|---|---|---|---|
| 0268 | **yes**, after the repairs, with the self-checking start | yes: red, blue, a lone K4 (must be 0), the self-check | no, the bound is old |
| 0264 | yes, with the sentence on dense graphs | yes: Paley 13 (raw wins) and K8 (pruned wins) | only with another way to write the graph |
| 0273 | no; the `truth` matrix instead | yes, for price tables | no |
| 0278 | yes, certify at n=4 | yes, with the wrong inputs | not in this form |
| 0280 | **yes**: shows honestly that checking can cost more than computing | yes, with a sixth field and a wrong kind | no; again when Divmod and Mul exist |

## 7. What I checked again myself

| Card | Checked | Result |
|---|---|---|
| all | the 19 starts and their planted faults; six suites against the bound captures | agrees |
| 0264 | the exact mean at 443 to 452 and K30, K31; five graphs on the evaluator (`shared/second_look_0264.py`) | agrees |
| 0268 | the tables; the cover of all four-sets from the record; eleven tables for the self-check (`shared/second_look_0268.py`) | agrees |
| 0268, 0278, 0280 | the names of the proof rules against report 0265 | one wrong name, in 0280 |
| 0273 | the claim "numbers win only on nearly empty graphs" (`0273/structured.py`) | **false; review corrected** |
| 0278 | the counts by cycle types; four wrong catalogues on the evaluator (`shared/second_look_0278.py`) | agrees |
| 0280 | the refused form after repair; the sixth field | agrees |

Not repeated by me: the large sweeps of the reviewers (day-size runs, 207,502 and 1.5 million inputs, mutants) and Burnside for n=6. Not checked by anyone here: the soundness of the rules in report 0265.
Literature was seen only in search results, not in the papers themselves.

Pinned inputs (from git):
- dot/0264-largest-clique-in-loom: `b872a0bff0438e37230481161d8dbaea1fd7a0fb`
- dot/0268-ramsey-number-of-four-as-a-paper: `048972d6691b1e8cb5aa0659abe72f23beeb3708`
- dot/0273-graphs-as-numbers: `e7a636ddee6b498afb0a7aeceff000c5446fe52d`
- dot/0278-small-graphs-up-to-isomorphism: `b7971a8c8e8e22775c5724e7c0816d2f007eb2a1`
- dot/0280-common-divisor-with-evidence: `f306030eb74aa437a53377e6be1e5d7129607337`
- dot/0265-how-to-prove-a-program: `c4e08b7a18ccc9d20063e126e0cc2d0748b28e1d`

Lessons: a panel of small cases can show 0 wins in 1,303 for a method that wins just past its edge; vary size, density and structure before stating a comparison. And a run whose only good answer is 1 needs a control that must answer 0.
New ideas: use the evaluator's record as the certificate (a short script over the values read replaces trust in the search); ask every checker program for a price bound on refusals; for validators that accept exactly one input, generate the wrong inputs by script.

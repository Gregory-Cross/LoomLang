# Review of 0306: eighteen points, second text

**Verdict: PASS WITH NITS.** Reviewed: `ee947f7e4003f75dd1dcbefe7702512c2a5ca3f5`. Both halves of the proof of R(4,4) = 18 are right and complete. The program is right: I found no wrong table that it
accepts. The faults are in the text (written for insiders) and in what the author's controls are said to cover.
Labels: SOURCE = read or run here, INFERENCE = argued here, PROPOSED = advice. "Evaluator" = the reference evaluator, one build, on Linux.

**Usable for.** The mathematics: as it stands. The program: as a second, independent checker of a 17-point table. **For the public I recommend the mathematics of this text with the
other program**, the start of review 0268 (section D).

## A. The text as a referee reads it (TEXT.md, by line)
Checked and right (INFERENCE): definition with quantifiers and passage to larger n (4); squares, {2,9,16}, differences 7, 7, 14 (10-16); exchange of colours by 3 (18); all n <= 17 (20);
K6 (67); K9 by 9 x 3 = 27 odd (69); 17 = 9 + 8 (71); the sum-8 lemma (46), which uses section 4 but not the lower bound, so there is no circle. No case is missing.

| Line | Fault | Weight |
|---|---|---|
| 42 | "reject means return natural 0, not stop for insufficient grant" is false as a general statement: with the delivered grant a cell 2^1000000 **stops** on construction (2^100000 still gives 0). Line 52 has the condition, line 42 contradicts it | correct |
| 24, 54 | It is never said that the table in the file is the table of section 1. It is (SOURCE, decoded and compared) | correct |
| 36-44 | `has_four` is described, not given; the program really has two definitions (`clique`, `adjoin`) with seven arguments. A reader cannot check the program against the text | correct |
| 46 | A lemma is used 23 lines before it is proved; and it is not said that the sum test is needed for nothing: 1 is right without it | small |
| 69 | "blue-complete and thus at most three" and line 71 "apply the K9 result" leave out one reason each: four pairwise blue points are a blue four; take nine of the neighbours, and the statement also holds with colours exchanged | small |
| 65 | "NOT RUN" on a hand proof reads as "not checked" | correct |
| 73 | "elementary rederivation": the argument is the standard one. Say so and cite it for the upper bound too. The pages cited (3-4) I could not open: NOT RUN | small |
| 54 | "The paper model ... predicted those numbers before execution": the delivery is one commit, so a reader cannot check the order | small |
| 2, 8, 22, 48, 54, 56-63, 65 | Labels, "Dot", "card-0302 workshop", `LOCK`, "The selected entry paid (1,0)": meaningless to the public. The four commands need an evaluator that the text does not say how to get | correct |

REPORT.md 40 is right as far as it goes, but leaves out the larger gap of section C: **no control was ever refused by the test for 0/1, diagonal and symmetry.**

## B. What the answer 1 proves
**INFERENCE.** *If the evaluator follows the rules of edition 3 on this document, and the program is the delivered one, then the table in the document has 17 rows of 17 entries 0/1, is symmetric, has a
zero diagonal, and no four of its points have all six pairs alike.* By line 20 (hand step) R(4,4) >= 18. Argued from the sites (printed with my own printer `show.py`), not from runs:
- **Shape.** `main` wants length 17; `degrees(g,i)` goes i = 0..16, ends only at i = 17, and wants length 17 of each row before it reads it. Later reads g[a][b] have a, b < 17: never out of range.
- **Sums.** The 17 written positions are 0..16, each once. A cell that is no natural makes the sum none; none compared with 8 is none, and the rule turns that into 0.
- **Cells.** `validate_row` meets every ordered pair (i,j) once and goes on only if g[i][j] < 2 and, for i = j, it is 0, otherwise it equals g[j][i]. "Less" is order.0, which only two naturals give.
- **All four-sets, both colours.** `clique(g,c,k,u,v,w,t)` holds k <= 3 chosen points below t. For t = 0..16 it first tries t (if `adjoin` finds colour c to exactly the first k of u, v, w), then goes on without t.
  With k = 3 and one more fitting point it says 1. So it follows every increasing a < b < c < d unless a pair has the other colour. Each call raises t, so it ends at 17. `main` asks c = 0 and c = 1 and says 1 only after two 0s.
- **Converse** (a right table gets 1, given the grant): needs the sum-8 lemma, line 46.

**Not proved by the 1:** the upper bound; that the table is the one of section 1; that the evaluator is right (one implementation; no compiled run, no proof checker); which edition was used (`K0`, `H0` are labels).
And the answer has to be read from the last record: a stop and a refusal of the grant also end with exit code 0 (SOURCE).

## C. Trying to get a wrong table accepted (SOURCE): none was accepted
Every run below is on the evaluator; answer, work, construction and number of paid events were compared with my own interpreter (`model.py`), and the answer with my own checker (all 2,380 four-sets, no sums).
- **58 chosen tables** (`evaluate_named.out`): 55 wrong ones expected 0, got 0; 3 right ones got 1. Wrong size, too long and too short rows, table in a tuple, naturals, none and cases as rows or cells, big numbers,
  all rows equal; 14 with **all sums 8** (cells 2 or 8, marked diagonal, change only above or only below the diagonal, rows exchanged); 11 found by search with sums 8 and fours in one colour only or in both.
- **The hardest one** (`hidden_twos.out`): symmetric, zero diagonal, all sums 8, no four of 0s and no four of 1s, but 18 cells are 2. Got 0. With "< 3" planted for "< 2" the evaluator says **1**, so this one test carries the case.
- **400 random changes** of renamed right tables (`evaluate_random.out`): 61 were right again and got 1, 339 wrong and got 0; 0 differences over 9,915,324 paid events.
- **Refused by a failure, not by 0:** cell -1, 1.0, 01, true, null, text, a dangling name, a row that holds itself, the table twice in the pool, two offers: exit 2, no record. No table admitted, no W or no C: a report before the start.
  One unit less of W or of C, W = C = 0, a cell 2^1000000: a stop. The other nine definitions cannot be entered (two by rules, seven with several parameters): exit 2.
- **The search alone**, sum test removed (`search_part.out`): each four-set alone in the other colour is found, 4,760 of 4,760; with any one pair out, not, 28,560 of 28,560 (interpreter; 160 on the evaluator). Planted, candidates from 1: 1,120 missed.
- **Exactly one four in each colour:** NOT FOUND with sums 8 (1.8 million steps, capped), nor among the 65,536 ways to join the last point anew. So this case was run only as "one four alone" and "fours in one colour".
- **Planted fault for the comparison** (`evaluate_plant.out`): without the symmetry test the evaluator says 1 to a table wrong only below the diagonal; the comparison reports it.

**The author's controls.** All 5,486 ledger lines that can be rebuilt from their names agree with my interpreter in answer and price (`ledger.out`); ids and bytes add up as reported. `UNRUN-CONTROLS.txt` says: "None. All frozen
controls have a native return." True. The author lists as not run: a compiled program, a proof checker, the upper bound.
But of the 5,487 only 4 get past the sum test, and **0 are refused by `validate_rows`**. I planted 1,817 one-place faults (`program_faults_1.out`, `_2.out`; interpreter, answers only): 1,437 change an answer of the
author's controls, 380 do not, and **119 of these accept a wrong table of mine**. 47 of the 119 are in `validate_rows` and `validate_row`: with the whole test switched off, all the author's controls answer as before. The program is right;
the author's evidence does not show it for that part. (For silent faults in `main`, `is_equal`, `is_less` and `degrees` only every tenth control was used; every fault that accepts was checked with all.)

## D. This start or the start of review 0268
| | 0306 | review 0268 |
|---|---|---|
| sites; definitions; bytes | 378; 10; 15,000 | **187; 6; 8,412** |
| work; construction; paid events | 667,607; 44,718; 128,637 | **105,562; 6,816; 27,455** |
| record; my time for one run | 426 MB; 16 s | **110 MB; 4 s** |
| what 1 says | the same | the same |
| proof needs | sum-8 lemma for the converse | nothing beside the search |
| wrong table | always 0 (with enough grant) | 0, or none for a wrong kind or a short row (11 of my 55) |
| readable form | outline, search only described | seven equations that are the program |
| text for the public | yes, to be corrected | **none**: lines in a script |
| known faults | none in the program; controls miss `validate_rows` | none in the program |

SOURCE: `compare.out`, `evaluate_named_0268.out`; 47 of 58 as expected, 11 none, no wrong table accepted, the hidden one refused.
**Recommendation (PROPOSED): show the start of review 0268, with this text's sections 1 and 4, and a new section 2.** It is half as long and six times cheaper, its readable form is the program itself, and its proof needs no
lemma from the other half. Keep 0306 as the second checker: two different programs say 1 to the same table. **Still missing:** the corrected text; how to get the evaluator; a sentence that only the answer 1 counts;
the hidden table and one table wrong only below the diagonal as shown controls; a compiled run, if "compiled" is to be said; the owner's yes to publish.

## Sentences I would put (PROPOSED)
- **2:** "An old theorem, and a small exact computation that checks one half of it."
- **42**, if this program stays: "If the grant suffices, every wrong table is answered 0. A cell with several hundred thousand digits can use up the grant; the run then stops without an answer. Only the answer 1 is used."
- **46**, add: "The answer 1 is right without this shortcut. The lemma of section 4 is needed only to see that no right table is refused."
- **65:** "## 4. The upper bound (by hand; the computation says nothing about it)"
- **69:** "The red neighbours of a point are pairwise blue, since a red pair would complete a red triangle; so there are at most three, since four would be a blue four."
- **71:** "In K18 each point has 17 neighbours, so at least nine in one colour. Take nine of them. If that colour is red, the K9 result gives a red triangle, which with the point is a red four, or a blue four. If it is blue, exchange the colours."
- **73:** "The proof given here is the standard one."
- **54:** "The program below returned 1 on the reference evaluator of Loom. The run was not repeated by a compiled program, and no proof checker was used."
- **Section 2, for the start of review 0268:** "The program gets one table g and reads: `main(g)` = 1 if g has 17 rows, `table(g,17)` = 1, and `four(g,L,4,c)` = 0 for c = 1 and c = 0, where L is the list 0,...,16; otherwise not 1.
  `table` goes through the rows u: 17 entries, g[u][u] = 0, and for v < u the entry g[u][v] is 0 or 1 and equals g[v][u]. `four(g,p,k,c)` = 1 for k = 0; 0 for k > 0 and p empty; for p = u,t it is 1 if
  `four(g,t',k-1,c)` = 1, where t' are the points v of t with g[u][v] = c, or if `four(g,t,k,c)` = 1. By induction on the length of p it is 1 exactly when p holds k points whose pairs all have colour c: such a set contains u or it does not.
  So the answer 1 says that g is a colouring of the pairs of 17 points without a one-coloured four. The table delivered is that of section 1."

## NOT RUN, open
Compiled runs; a second evaluator; the 1955 paper itself; the author's scripts (read only); the faulty programs on the evaluator, except two; a rebuild of the evaluator; a table with exactly one four in each colour.
My price formulas are those of the language pages; the one for subtraction (review 0268 only) I took from the author's model; its totals agree with the evaluator. One small run of both starts came before `EXPECTED.md`, as said there.

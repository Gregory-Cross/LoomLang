Wed Dec 23 04:54:03 UTC 2026
# 0306 · What I expect, before opening the author's checks

Reviewed: the text TEXT.md, REPORT.md (read for the claims) and the program SELFCHECK-start.json at ee947f7. Not opened: generator, model, logs, oracles, PROOF-OF-CHECKER, REVIEW-COMPARISON, UNRUN-CONTROLS. Already done before this line: one run of the delivered start (answer 1, 128,637 events, work 667,607, construction 44,718) and one of the start of review 0268 (answer 1), to see the shape of the record. So those numbers are not predictions.

Expected true, by reading
- Witness proof: S has 8 elements, S and 1+S meet in {2,9,16}, differences 7,7,14, none in S. The translation and scaling step is right because v-u is in S. Blue from red by the factor 3.
- Upper bound: K6, then K9 by parity (9 x 3 = 27 odd), then 17 = 9 + 8. All steps right; two reasons are only implied (four red neighbours of one point; "nine of these neighbours").
- Program: main checks 17 rows; degrees checks per row length 17 and sum 8; validate_row checks for all i,j in 0..16 x<2, x=0 on the diagonal, else x=g[j][i]; clique walks t from 0 to 17 with k<=3 points chosen, k=3 and one more gives 1. Only then is answer 1 reached.
- Hence 1 implies: the offered value is a 17 by 17 symmetric 0/1 table with zero diagonal, 8 ones per row, no four points of one colour. Wrong kinds make add give none, none is not 8, so 0.
- The sum test is redundant for soundness; it needs the K9 lemma only for "a right table is never refused".

Expected doubtful
- "reject means return natural 0, not a stop": false for an enormous natural in a cell, where the additions exceed the grant; the text says elsewhere that the grant must suffice. Prediction: a cell of some hundred thousand digits gives a stop for work, not 0.
- The sum test may hide the interesting parts from tests: every one-edge change dies there. The tests that count are the tables with all sums 8. One table with exactly one four in one colour cannot reach the search unless all its sums are 8.
- The text is written for insiders (labels, card numbers, LOCK, "author evidence"); the four commands cannot be followed by an outsider.

Worked out by hand: a table of 16 rows stops at the first test: 13 paid events (entry; g; length; 17; call equal; a; b; compare; call is_equal; literal 0; literal 1; compare; literal 0), answer 0, work 1+1+6+1+1+2+44+1+1+1+24+1 = 84, construction 5+2+2 = 9.

How I will try to break it: wrong sizes, long or short rows, asymmetry, marked diagonal, 2 and larger with the sums kept at 8, tuples and none and cases as cells, huge naturals; tables with all sums 8 and a four in one colour only, found by my own search; swaps of edges that keep sums; other entry, small grants; random mutants. All against my own checker by all 2380 subsets, and my own interpreter of the program tree with prices. Then the same with faults planted in the program, to see each group of tests fail.

## Corrections, Wed Dec 23 06:31:43 UTC 2026
- The hand calculation for 16 rows was right: (84, 9), 13 events, on the evaluator.
- A huge cell: a stop, as expected, but on construction, not work, and later than I thought: 2^100000 still gives 0, 2^1000000 stops.
- "The sum test is redundant" is right for soundness, but I had not seen that a table with some 2s can have all sums 8 and no four of 0s or of 1s. One exists (hidden_twos.out); the test cell < 2 is what refuses it.
- I expected to find tables with all sums 8 and exactly one one-coloured four. The search did not find one (capped).

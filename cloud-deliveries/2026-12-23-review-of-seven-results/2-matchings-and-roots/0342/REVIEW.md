# 0342 Number of distinct real roots by a Sturm chain: PASS WITH NITS

The program and the proof are right. Faults, all outside the program:
1. REPORT.md:35 lists "exact count 0" for the zero polynomial. It has infinitely many roots, and the program refuses every count, also 0. The text at line 11 says it right.
2. panel.py:103: the tests for the multiplier A only set A = 0 and leave Q, R as they are, so the identity already fails. No test notices when the condition A > 0 is taken away. Then "x²+1 has 1 real root" is accepted, with the single row (0, 1, 0, 0).
3. No test has a polynomial with last coefficient 0, a product of the wrong length, or a wrong interval. The first two kinds are needed for truth (table below).
4. panel.py:97: all 133 false counts are too large. None is too small.
5. REPORT.md:8 and FIRST-ROOTS.md:37 don't say that a = b, a > b and half-lines are refused whatever the claim. PROOF.md says it.
`0342.patch` corrects 1 and 5 and states 2 to 4 in the report. `GAP-INPUTS.jsonl` has 18 inputs, in the form of DATA.jsonl, that close 2 to 4.

## Is it right?
Yes. INFERENCE, from my own proof in EXPECTED.md and the searches below. The answer `sturm.0(k)` establishes: the polynomial is not zero and has exactly k distinct real roots in (a, b], a < b fractions, or on the whole line.
Checked in the graph: the first element after p is p' itself, computed by the program (`s_deriv`), not supplied; the walk ends exactly at the first remainder 0, with no row left; signs are taken just to the right of each end, by the first nonzero derivative; at minus infinity the sign changes with odd degree.

PROOF.md, line by line: no wrong step and no gap. Its form (divide the chain by the greatest common divisor, for repeated roots; right limits, for roots at the ends) covers every special case of my list. PRICES.md: the statements on the two forms and the coarse bounds are right.

Where my EXPECTED.md was wrong: I expected the form test of a remainder R to be needed for truth. It is not, as long as the degree test stands. Take the first R with last coefficient 0. It must be divisor in the next row, since the chain ends only at an empty R. There Q·R is empty or its list ends in 0, and the next remainder is shorter than R and can't change the end. The left side ends in a nonzero coefficient and is longer than R. So the identity test refuses.

## Can we use it, and for what?
Yes, as a checker of a supplied count and as a teaching example. It finds no roots and no chain. Price by my walk, whole line, x(x-1)...(x-d+1), remainders without common factor: work 80,573 (d=4), 592,804 (d=8), 3,419,512 (d=12). So small degrees only within 10 million.
FIRST-ROOTS.md is true and clear. Its command works as written: I get the answer sturm.0(0) and the author's record byte for byte. It runs the constant 7, not the example x²-1 that the page explains. PROPOSED: ship the start for x²-1 too.
Before use as a tested part: add the 18 gap inputs.

## What I did
SOURCE for all counts: `search.out`, `guards.out`, `reference.out`, `oracle.out`. The program is the delivered PROGRAM.json; it equals the one in the delivered start.

| search | bound | runs | accepted | wrong answers |
|---|---|---:|---:|---:|
| counts | all 624 nonzero polynomials of degree <= 3, coefficients -2..2, right chains; 49 pairs of ends, also equal, reversed, infinite; k = 0..4 | 152,880 | 6,864 | 0 |
| rows1 | the 24 polynomials of degree 1, 2 and height 1; at each step all rows with a,b < 3, Q and R of at most 2 coefficients -2..2; 3 rows deep | 276,768 rows, 1,344 offers | 208 | 0 |
| rows2 | 6 more quadratics, a,b < 4 | 138,384 rows, 528 offers | 96 | 0 |
| odd | right offers of 9 polynomials, one odd value at every place; last coefficient 0 | 77,751 | 940 | 0 |
| big | degree up to 7, roots at the ends, repeated roots, random scalings, 1 to 3 changes | 64,649 | 11,774 | 0 |
| rows2 without b > 0 (planted) | | 1,744 offers | 352 | 144 |

My oracle counts roots by Descartes' rule and halving on the square free part, not by a Sturm chain (the author's oracle is a Sturm chain too, so it shares the theorem). It agreed with 2,000 products of known factors; counted with multiplicity (planted), 80 differ.
The program agreed in every run with my own test of a certificate, also on refusals.
Completeness: 6,864 = 624 · 11: every polynomial of the box has an accepted certificate on each of the 10 finite intervals and the whole line, for exactly one k. In `big` 4,906 of 4,906 good certificates were accepted. In general, division by the leading coefficient gives a chain for every nonzero polynomial (INFERENCE).
No odd value gave anything but sturm.1 or a right answer.
Reference evaluator: 111 runs (37 accepts, 74 refusals); value, work, construction, events equal mine in all. Planted fault in Compare: 16 of 16 differ.

## Guards taken away
47 changes of the graph, one at a time. "Author": do the 264 delivered inputs notice? "False": a false claim is accepted. Rows are written (a, b, Q, R), lowest coefficient first, whole line unless said otherwise.

| guard | author | what happens without it |
|---|---|---|
| a > 0 | **no** | false: x²+1 has 1 root, row (0, 1, [], []) |
| p in the agreed form; last coefficient not 0 | **no** | false: the zero polynomial written [0] has 0 roots |
| tail in the agreed form | **no** | false: [0,0] has 1 root, row (1, 1, [0,1], []) |
| identity, right side longer than left | **no** | false: x²+x+1 has 2 roots, rows (1,1,[2,-3,7],[1]), (1,1,[1,2],[]) |
| identity, left side longer than right | **no** | false: x²+1 has 1 root, row (1, 1, [], []) |
| b > 0 | yes | false: x² has 0 roots, rows (2,0,[0,1],[-2]), (1,1,[0,-1],[]) |
| p not zero | yes | false: [] has 0 roots |
| identity; its coefficient test; verification at all; remainder 0 at the end | yes | false: x²+1 has 1 root |
| count = k, both places; constant p: k = 0 | yes | false: any k |
| ends: triple, numerator, denominator > 0, tag 2 at the left | **no** | ends that mean nothing are answered |
| polynomial cell a pair | **no** | cells with a third part are answered |
| finite x = y; x > y; half-lines | **no** | only true claims: 0 on an empty interval, the right count on a half-line |
| degree of R falls | **no** | only true claims. My proof uses no degree: the chain ends anyway, as the list is finite |
| 5-tuple; 4-tuple row; Q, R in the agreed form; no row after the end | **no** | only true claims, certificate not in the agreed form |
| constant p: no rows | yes | the same |
| V(x) < V(y) | no | redundant: the theorem excludes it for ordered ends |
| k, tag, a, b, denominator natural; coefficient integer; tag < 3; "there is a further row" by itself | no | redundant: later tests get `none`, or the interval test names the tags 0, 1, 2 one by one |

"Only true claims" is shown by the argument given and by up to 140,749 small inputs each, not by an exhaustive search. The false claim for "right side longer" lies outside my box (coefficient 7); I found it by dividing power series, so the box alone was not enough there.
The reference evaluator also gives the false answers for the first two rows on the changed graphs.

PROPOSED: allow half-lines. The count is already right for them; only `s_interval` must change, to answer 1 for (finite, +infinity) and (-infinity, finite).

## Prices and labels
- My priced walk gives the author's value, work, construction and events on 264 of 264 inputs. PRICE-TABLE.tsv equals the ledger in all 40 rows, both prices. "17 lower, 3 equal" is right.
- 19 real runs, 236,779,317 bytes: right.
- PARTIAL: the reasons are stated right (245 inputs not run in the evaluator, the coming multiplication only as an assumed price, no outside review). Not stated: the test gaps above.
- RUN.md:6 works only if the folder is called `delivery`.

NOT RUN: the observer linked-exact; the assumed multiplication price (I only compared the table with the ledger); the author's scripts; degrees above 7 in the searches and above 12 in the prices.

Run: set RESULT, REF, REFPY as for 0330; `oracle.py`, `search.py counts|rows1|rows2|odd|big [plant]`, `guards.py part 6`, `reference.py [plant]`.

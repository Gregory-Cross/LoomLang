# Review of 0273 "graphs as numbers" — PASS WITH NITS
Reviewer: one independent Claude reader. EXPECTED.md was written before REPORT.md was opened (sha256 ecf0cccd…9c12).
All statements are SOURCE (read or run), INFERENCE or PROPOSED. I ran none of the author's scripts. My meter is a site-tree
evaluator of the E3 JSON start format (meter.py), not a per-program model like the author's model.py.

## Verdict
Every number I rechecked agrees exactly with REPORT.md. The proofs hold. The faults below are nits of scope and wording.
- Nit 1 (REPORT §5): "supplied counts Q=2,700,000 and Q=890,000,000". The report does not say where these come from. 0264 §7
  gives E[Q]=870,111 for G(134,1/2), so 2,700,000 is not that. The arithmetic is right *given* the counts (below). Repair: name the source.
- Nit 2 (header, §6 "keep raw E3 baseline"): the study compares only naive low-bit scans against the 0264 raw program. Better number
  programs and a better E3 baseline exist (below). "Numbers do not pay" stands for the panel and for random graphs at p=1/2, not in general.
  Repair: one sentence that the A/B/C margin is not a lower bound (the report half-says this in §4).
- Nit 3 (§4): "B is best or tied … in 1,303" was not rechecked per fixture (NOT RUN); only totals were.

## Still open (for the owner or Claude A)
- E3 today can beat the 0264 raw program with no new operation: matrix entries as `truth` cases, and `filter` analyses the edge directly.
  This saves exactly 25 W, 2 C and 2 paid events per edge look (reference evaluator, below). That is more than 0264 §8's proposed
  "bit branch" operation (23 W, 2 C per look). This bears on 0264 §8, not only on 0273.

## Proof check
- Price rows (§3), compared with docs/spec/evaluator/BITWISE.md and SHIFT.md, "Work invoice" tables. SOURCE. AND = a+d+min(a,d)+4p+2(m+1);
  XOR = a+d+m+4p+2(m+1); SHL = a+d+2R+4β(2(R+2))+d+1 with R=a+U_d (spec: a+b+R+T+γ, γ=(b+1)+R); SHR = a+d+2R+4β(2(a+2))+d·[d≤β(a)]
  with R=max(1,a−L_d). The C columns are the same too. Add, Sub, Compare, Get, Length, Tuple and Case match E3-b. All exact.
- Digit sets (§2). S(and)=∩ and S(xor)=Δ, digit by digit from the BITWISE equations. SHR(x,i) mod 2 is digit i. XOR with 2^u removes u
  exactly when u∈S(p). Smallest cases: n=0 gives root mask sub(shl(1,0),1)=0, so the loop returns at once. A lowest scan is only called
  on p≠0, so it stops by i=β(p)−1. The 0264 invariant moves over unchanged: S(t)=S(p)∖{u} is the later suffix. Termination: |S| goes down.
  No missing premise found.
- Row-count table A/B/C (§3). I tested it: on all 1,303 graphs × 3 arms, my meter's per-kind counts equal the table's formulas, with T=Σ over
  nonempty cliques of (last label+1). 0 mismatches (checks.out). The proof is by test, not by symbolic derivation.
- "Edition 3 does not have bitwise or shift operations." SOURCE: E3-a allows prim only for add, sub and compare. E3-b has no rows for them.
  The evaluator refuses them (below). Confirmed.

## Recomputed tables (own meter; panel1103.out, checks.out)
| 1,103 exact fixtures | W | C | | Paley 5 / 13 / 17 W (all arms) |
|---|---:|---:|---|---|
| raw | 2,447,731 | 164,237 | | 2,002 / 17,101 / 34,331 |
| A | 9,089,023 | 591,479 | | 6,773 / 150,750 / 418,078 |
| B | 8,198,946 | 533,420 | | 6,148 / 129,237 / 354,218 |
| C | 8,704,987 | 594,303 | | 6,521 / 139,496 / 389,553 |
All of these equal REPORT §4, and the C and paid columns of the Paley table too. Maxima 2, 3, 3 and Q 11, 79, 154 come from my own
subset-bitmask oracle. T = 34, 702, 1,802, as reported. Raw beats each of A, B, C on 1,103 of 1,103.
The 200 random graphs, rebuilt from FREEZE.md's words, give the report's all-1,303 totals: raw 3,221,400/214,151, A 13,368,879/885,018,
B 11,996,811/805,986, C 12,785,036/894,852. These graphs are a reconstruction, as the report says, not 0264's graphs.
Counterfactual index-low on A (the author's proposed row, re-priced by me): 5,181,501 W, 352,538 C. Equal. The bit counterfactual is NOT RUN.
134/344 (sym.py) under the stated L=2S, T=⌊(n+1)X/2⌋ and a cap literal of n: raw W 542,693,069–1,023,288,580 and 178,889,982,360–
355,999,969,556; B W 17,914,494,605–182,193,233,513 and 14,876,349,985,892–348,144,859,610,767. Equal. My first run was off by +1
and by −23. Both slips were mine: top counted twice, and cap 17 instead of n. So the check does see small differences. C is NOT RUN.

## Special question: do numbers save work? (sweep.out; one G(n,p) graph per cell, not an average)
My better number programs, all priced by my meter (progs.py):
- D, cursor: the scan cursor walks the siblings loop. Rows are upper rows row_i>>(i+1), given free as input like 0264's matrix.
  The child set is and(shr(c,1),u_i). There is no restart at 0, no singleton and no xor.
- E, binary search: as D, but the next member is found with pooled masks 2^h−1 (and and compare per level; shr and add on a skip).
- truth-raw: E3 today, described above.
On the 1,103 fixtures: D 3,957,535 W; truth-raw 2,100,656 W; raw 2,447,731 W. D beats raw on 0, truth-raw on 1,101 (2 ties, n≤1).
Best number program / raw, in W: empty graphs n=3: 1.31, n=6: 1.02, **n=8: 0.90**, n=17: 0.61, n=60: 0.32. G(60,.02): 1.17. G(100,.01): 0.98 (E).
G(30,.05): 1.68. G(60,.1): 2.47. G(30,.25): 2.97. G(17,.5): 2.27. G(20,.75): 2.31. G(17,.9): 1.77. G(20,.9): 1.87.
Truth-raw is below raw in every cell. It is below every number program except on empty graphs (D/truth 1.19 at n=8, 0.90 at n=17).
**Answer (corrected after a second check, structured.py).** On random graphs at p=1/2 or denser: no, about 2× raw, and no crossover seen.
But the first version of this review said "only on nearly empty graphs", and that is false. Structured graphs, best number program / raw, in W:
star n=17: **0.64**, n=60: 0.32; perfect matching n=8: 1.10, n=17: **0.74**, n=60: 0.38; complete bipartite in two halves n=13: 1.12, n=17: 1.02,
n=30: **0.85**, n=60: **0.64**; the same with alternating labels n=17: 1.46, n=40: 1.20; complete tripartite n=17: 1.36, n=30: 1.03.
The report's 1,103 fixtures could not show this: apart from Paley 13 and 17 they stop at n=5. Its own sentence, that this is no general bound, is right.
INFERENCE, the rule: what counts is the number of edge looks per clique, L/Q, not the density. Raw pays about 48 W per look plus about 120 W per
clique. A number program pays one AND per clique (≈5w+4β+2 W at width w: 91 at w=13, 334 at w=60) and one step per scanned position (≈260 W
at w=17). In G(n,1/2), E[L]=2(E[Q]−1−n), about 2 looks per clique at any n, so numbers lose. In the complete bipartite graph L/Q grows like n/4,
so numbers win from some n on. Against truth-raw the number programs win later: star n=17: 0.96, matching n=60: 0.60, bipartite n=60: 1.00.
E3 without bitwise operations: a natural row can only be read by comparing and subtracting powers of two (≥2 n-digit operations per digit),
or by table look-ups on small chunks. A chunk table is a matrix in disguise (Get costs 2+β(i)). INFERENCE, not built: no E3 number program
worth a start. The E3 program worth a start is truth-raw, built and run below.

## Evaluator (SOURCE, evalrun.out, val_ref.out)
- Meter validation: the 0264 raw start with 14 graphs (n=0..17: G0, G1, K2, labelled, Paley 5 and 17, G(n,p) from 0.2 to 0.9). Result, W, C,
  paid, per-kind counts and per-kind work all agree with ref on 14 of 14. The 0264 colour start agrees too (20,901/1,566/7,067).
- Refusal: arm B gives exit 2, `program: unknown E3 primitive at /program/definitions/main/sites/s11/1`. D gives the same text. The other
  number programs on the evaluator are NOT RUN.
- truth-raw (truth-raw-paley13.json, sha256 720c737c…68a1): returns 3, W=13,601, C=763, paid 5,917, against raw 17,101/1,043/6,197.
  Ref and my meter agree on P5, P13, P17, G(17,.5) and K5. The saving is 25 W per look on all of them (3,500/140 at P13).

## Planted faults (each seen to fail)
- Compare priced +1 W in my meter: P5 gives 2,031, not ref's 2,002. Caught.
- One edge flipped in P13: W 16,447, not 17,101. Caught.
- A wrong literal formula in the row table: 3,909 of 3,909 mismatches. Caught.
- truth-raw grants W−1 and C−1: stop for work and stop for construction. The exact grant returns.
- My own +1 and −23 slips in sym.py were caught by the comparison with the report.

## NOT RUN
The installed extended descriptor. Number programs on the evaluator (refused). C intervals for 134/344. The bit counterfactual.
The per-fixture "best or tied" claim. More than one graph per sweep cell. Graphs above n=100. Lean, native and compiled runs.

## Worth
The 0273 report: keep it as a test of tariff arithmetic. Its numbers are exact; its conclusion holds on its panel, not for every graph (see the special question).
Not worth publishing alone. truth-raw is worth a published example and a test: E3 today, it beats 0264 raw on every graph with an edge
look. It is a cleaner fact than 0264 §8's proposed new operation.

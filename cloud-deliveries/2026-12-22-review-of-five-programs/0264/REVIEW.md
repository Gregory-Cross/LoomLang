# Review of 0264, largest clique in Loom

**Verdict: PASS WITH NITS.** Both programs are right on their stated domain. Every number I recomputed is equal to the report's.
The nits concern wording, a silent answer above the cap, and what the panel can show. None changes a result.

## Nits, with the smallest repair
1. Lines 3 and 133: "raw W lower on 1,303/1,303" is true, and the report warns against reading more into it. But the panel cannot see the other
   side: apart from Paley 13 and 17 it stops at n=10. Inside the program's own domain (n at most 17) colour wins often. Repair: add the
   sentence "colour has lower W from n=8 on dense graphs, and on 33% of random half-dense graphs with 17 vertices".
2. Line 51: a graph with 18 or more vertices returns 0. That is also the right answer for the graph with no vertex, so a caller cannot tell
   them apart. Repair: return `option.0` above the cap, or state this beside the program and not only as "no interpretation" in line 10.
3. Line 112: "All nine priced-row identities were asserted". The script has nine assertions for eleven priced rows. The split of Get into
   list and graph, the case analyses and the let extensions (lines 104, 105, 109, 110) were not asserted. They are true (proof below; I also
   checked analyses and lets on all 1,303 raw rows). Repair: say so.
4. Line 79: 3n+12 is a true bound, but its proof is a sketch ("fixed helper margin"). The exact bound is 2n+3, for both programs (below).
5. Line 150: the interval for the mean W is needlessly wide (its ends differ by a factor 1.9). It can be cut to 2.7% (below).
6. Lines 1, 3, 53: "candidate, not run" is now out of date. The reference evaluator returns 3 for both, with the report's totals.

## Still open
- The largest cost of the coloured program over all graphs of a given size. I have a proved bound and one bad family, not the maximum.
- No compiled run. Native agreement is not claimed by anyone.

## Proof check (INFERENCE, each step followed)
- Raw: at each call the candidates are exactly the vertices above the last chosen one and adjacent to all chosen ones. Holds at the start,
  kept by `filter`, and each clique has one increasing order. So each clique is visited once. Correct.
- Colour bound: a class only takes a vertex not adjacent to any member; each pass takes at least one vertex; a clique meets a class at most once. Correct.
  Pruning when k+c <= b keeps the maximum, because b is the size of a clique already visited. Equality loses other largest cliques only. Correct.
- Premises needed: symmetric rows, zero diagonal, entries 0 or 1, full rows. Line 10 states them. Nothing checks them (see wrong inputs).
- n=0 and n=1: the formulas hold (30 and 79 paid events). Results 0 and 1.
- **Closed event count.** Let `siblings` be entered Q+X times (Q starts, X=Q-1 continuations), `filter` X+L times (X ends, L looks, S accepted),
  `range` n+1 times. Reads of locals: main 4, range 5n+2, expand with max 8Q, siblings 2Q+11X, filter with edge X+10L+S.
  Sum 6+5n+10Q+12X+10L+S, as in line 108. Literals 4+(2n+1)+4X+(X+3L+S), as in line 107. Calls 2+n+2Q+3X+2L = n+1+3Q+2X+2L, as in line 106.
  Gets 3X+4L+S. Compares 1+(n+1)+Q+L. Analyses 1+(n+1)+Q+(Q+X)+(X+2L). Each clique of size two or more is one accepted look, so S=X-n.
  The whole sum is short: **paid = 30 + 7n + 42(Q-1) + 20L**. Paley 5: 30+35+420+220 = 705. The report does not give this line; it should.
- **Depth.** With k vertices chosen, `expand` is open at 2k+2 and `siblings` at 2k+3. There, m <= n-k candidates remain, and `filter` with its pending
  accepted vertices and `edge` reaches at most n+k+3 with k <= n-1. In the coloured program `nonadj` reaches 2k+5 (k <= n-1), `edge` 2k+6 (k <= n-2).
  So the open depth is at most 2n+3 in both. The complete graph attains it: n=5 gives 13, n=17 gives 37. The report's 3n+12 is safe.

## Section 7, n=134, recomputed with exact fractions (`check_formula.out`)
All equal: E[Q] 870,111; E[L] 1,739,952; paid 71,344,648; sites 79,175,376; lines 86,135,862; W 174,885,428 to 329,760,739;
C 10,441,203 to 16,532,913; every row count in `symbolic-134.json`. The identity E[L] = 2(E[Q]-1-n) is right: a look needs all pairs but the last.
Sharper: every width except that of `best` has an exact mean, and best >= k-1. So E[W] lies between 214,212,485 and 220,022,230, and
E[C] = 12,136,571 exactly up to rounding. (Cap raised to 4000 there; changes W by a few units.)

## Tables recomputed (`panel_check.out`)
My meter is a hand transcription in C; it does not interpret the document. It equals the author's file in 2,606 of 2,606 rows
(answer, visits, looks, prunes, paid, W, C, open depth). The panel totals of line 133 are equal. Raw is lower in W and in paid on all 1,303.
The least ratio colour W / raw W is 1.222, on Paley 13. Tables of lines 21 to 31 (W and C), 118 to 125 and 161 to 165 are equal.
The largest category is Compare in all six histograms, as line 157 says. The byte column of line 21: only Paley 13, matrix, follows
from a delivered file (5,429 less 2 for the shorter name = 5,427); the other eight are NOT RUN.

## Reference evaluator (`evaluator_check.out`)
43 graphs, both programs, 86 runs, 0 different from my meter in result, W, C, paid events and nine event kinds. They include n=0, n=1, complete,
empty, a cycle, complete multipartite and 30 random graphs, 4 of them with the cap raised (n=18, 20, 25, 40). Results up to 18 vertices also equal a subset search.
The delivered starts give W=17,101 C=1,043 paid=6,197 lines=7,508 and W=20,901 C=1,566 paid=7,067 lines=8,677, equal to lines 122 and 123.

Inputs outside the domain (SOURCE, run): 18 vertices with cap 17: 0. A loop at each vertex of the triangle: 3 (harmless here). One-way edge 0->1: 2;
one-way edge 1->0: 1. Edge written as 2: counted as an edge. A row too short: `option.0`, or a normal answer if the missing place is never read.

## (a) Raw against colour (`crossover.out`, `min8.out`, `crossover_half.out`)
- n <= 7: colour never has lower W. Checked on every labelled graph, 2,097,152 of them for n=7 (least ratio 1.089). In paid events it wins on 9 graphs of n=7.
- **n=8 is the first size where colour wins in W.** All labelled graphs with 18 to 28 edges: the winners have 20 to 28 edges
  (102 of 3,108,105 at 20 edges; all at 27 and 28), none at 18 or 19. Fewer than 18 edges: NOT RUN.
- Share of random graphs where colour has lower W, and mean W ratio colour/raw:

| n | p=0.1 | p=0.3 | p=0.5 | p=0.7 | p=0.9 |
|---:|---|---|---|---|---|
| 8 | 0%, 1.78 | 0%, 1.71 | 0%, 1.59 | 0.2%, 1.38 | 38%, 1.04 |
| 10 | 0%, 1.74 | 0%, 1.62 | 0%, 1.44 | 20%, 1.11 | 96%, 0.66 |
| 12 | 0%, 1.71 | 0%, 1.54 | 1.4%, 1.31 | 59%, 0.91 | 100%, 0.41 |
| 17 | 0%, 1.64 | 0%, 1.40 | 33%, 1.04 | 99.5%, 0.56 | 100%, 0.12 |
| 25 | 0%, 1.57 | 0%, 1.20 | 100%, 0.80 | 100%, 0.34 | 100%, 0.02 |
| 40 | 0%, 1.44 | 40%, 1.02 | 100%, 0.54 | 100%, 0.15 | NOT RUN |

(1,000 graphs in each cell up to n=20, 20 graphs above.) At p=1/2 the mean W crosses at n=18, the mean of 4,000 graphs being 55,868 raw and 55,778 colour.
- Structured, paid events raw / colour: K17 8,126,211 / 172,211 (visits 131,072 / 154); K17 less a matching 878,911 / 61,927;
  17 vertices in 3 classes 24,875 / 16,650; Paley 17 12,415 / 18,245 (raw wins); 9-cycle 1,589 / 2,495 (raw wins).

## (b) Sizes for one day at one microsecond for each paid event (8.64e10 events)
| | random, p=1/2 | complete graph | every graph |
|---|---|---|---|
| raw | **n=451** (mean 8.564e10; 452: 8.689e10) | n=30 (6.66e10; 31: 1.33e11) | n=30, exact |
| colour | **about n=595** (570 to 610) | far beyond; n=24 costs 619,567 | n=28 proved; fails at 50 |

- Raw is exact: E[Q]=1.044e9. The standard deviation of Q is 6.0% of the mean there (exact), and 27% at n=17. So at 451 about half of the runs
  end in time. My three real runs at n=451: 8.83e10, 9.25e10, 7.91e10. With two standard deviations of margin, take about n=443.
- Raw, worst case: Q <= 2^n and L <= 2^n-1-n, both reached by the complete graph. Hence 30 is exact.
- Colour was measured directly at day size, not extrapolated (`big.out`, `big2.out`). Paid events, range over the runs: n=300 1.25e9;
  n=400 6.5 to 8.1e9; n=500 2.3 to 3.1e10; n=550 3.9 to 5.3e10; n=575 6.5 to 7.9e10; n=590 7.3 to 8.1e10 (4 of 4 end);
  n=600 7.5 to 11.4e10 (4 of 7 end); n=610 8.9 to 9.8e10 (0 of 4 end). At n=450 colour needs 6 times fewer events than raw.
- Colour, every graph: each visit has at most m candidates, m passes, m(m+1)/2 elements and m(m-1)/2 looks; summed over all vertex sets this gives
  at most 4.38e10 at n=28 and 8.75e10 at n=29. A bad family: k five-cycles joined completely (clique number 2k, colour bound 3k).
  Paid: n=40 2.58e9, n=45 1.81e10, n=50 1.26e11. So the true worst-case size lies from 28 to 49.
- These are times for a hypothetical machine. The reference evaluator pays 6,400 to 7,700 events a second here and writes about 4 kB for each event.

## Raising the cap, and which limit bites first (`limits.out`)
- The cap 17 is one pool number. With 1000 in its place the evaluator takes both programs: n=20 and 25 in 3 to 6 seconds, n=40 raw 45 s, colour 17 s, right answers.
- First hard limit: the walk of admitted roots, 100,000 entries. The matrix needs about n^2+n entries. **n=315 is admitted, n=316 is refused**, for both programs.
  So neither day size (451, 595) can enter as a matrix of 0/1 fields.
- Input size: 412 kB at n=315, far below 8,000,000 bytes. Depth: at most 2n+3 = 633 at n=315; it does not bite. I saw no refusal by depth.
- In practice time and output come first: 1.26 GB for raw at n=40.

## Planted faults (`planted.out`, end of `evaluator_check.out`), all caught
One edge added on one side; W off by one; Compare one too cheap in the meter (20,842 against 20,901); one changed visit count in a copy of the panel file;
E[L] two too high; branches of `nonadj` exchanged in the document: wrong answers on 4 graphs. The totals less one stop the delivered starts (`refrun.out`).

## NOT RUN
Compiled code; private records beyond their charges; the evaluator's own open depth (mine is from the meter); byte counts of eight comparison starts;
n=8 below 18 edges; the evaluator above n=40 with a full search; neighbour and tagged readers in the evaluator (only by hand formula); literature search.

## Erratum to EXPECTED.md
My three hand values for E[Q] (195, 2.77e5, 1.52e6) were wrong. Exact: 214.6 (n=17), 202,314 (n=100), 870,111 (n=134). The report was right.

## Worth
- As a published example: yes, after nits 1 and 2. It is short, has a full proof, and shows that fewer visits can still cost more.
- As a test: yes. K8 (colour wins) and Paley 13 (raw wins) make a cheap pair with exact totals.
- For a larger run: only with another encoding of the graph, because of the entry limit at 315. PROPOSED: rows as single naturals lift that limit,
  but they do not make the search cheaper in work on random graphs: the review of 0273 priced it at about twice the raw program at p=1/2.

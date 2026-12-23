# 0278 · expected, written before opening REPORT.md

Claim. Let E = n(n-1)/2. S_n permutes the n points, so it permutes the E edge slots and the 2^E labelled graphs.
The number of orbits is g(n). Three programs must return g(n) by three routes.

What proves each route
- Canonical minimum. Each orbit is finite and a total order gives it one least member. Counting A with A <= p.A for all p counts orbits.
  Needs: every permutation is really there; the edge action really comes from the permutation; every labelled graph is met once; the order is total.
  Pullback (A.p)(e)=A(p(e)) and pushforward run through the same orbit, since p runs over a group. So either orientation is fine, if one is used throughout.
- Burnside. g(n) = (1/n!) * sum over p of 2^(number of edge cycles of p). Needs: each p once, right cycles, exact division.
- Certificate. A list of k graphs. Each is the least of its own orbit; the list is strictly increasing; sum of n!/|Stab| = 2^E.
  Distinct least members lie in distinct orbits; distinct orbits are disjoint; the sum of their sizes is the size of their union.
  So the sum is 2^E exactly if no orbit is missing. Needs |Stab| counted over all of S_n, each p once.

What a program must show
- It checks its tables or computes them. n! rows, each a permutation of 0..n-1, strictly increasing, are all of S_n (distinct members, right number).
- It has to bind n: tables for another n must not pass under the wrong n. The caller must be able to see which n was counted.
- Wrong kinds: a Compare with a tuple gives none. A case analysis on order of none has no matching arm. Its value is then none, not an arm.
  The danger is a test written by its failing arm only ("greater -> reject, everything else accept").
- Extra fields, too large naturals and too long lists must be refused, or shown not to alter the count.
- n=0: E=0, one permutation (the empty one), one graph, count 1. n=1: same with one point. n=2: 2 permutations, E=1, both graphs fixed, count 2.
  In these cases 0! = 1, 2^0 = 1 and empty tuples have to work.

Values, by hand from cycle types (derived again by script)
- n=3: (2^3 + 3*2^2 + 2*2^1)/6 = 24/6 = 4.
- n=4: (2^6 + 6*2^4 + 3*2^4 + 8*2^2 + 6*2^2)/24 = (64+96+48+32+24)/24 = 264/24 = 11.
- n=5: (1024 + 10*128 + 15*64 + 20*16 + 20*8 + 30*8 + 24*4)/120 = 4080/120 = 34.
- n=6: 156; n=7: 1044 (from memory A000088; to be computed).
- Labelled graphs: 1,1,2,8,64,1024,32768,2097152. Rows: 1,1,2,6,24,120,720,5040.

Price, before looking: canonical costs about (sum over A of the number of rows until a smaller image is met) * comparisons per row;
Burnside about n! * E steps plus the table check; certificate about g(n) * n! * E plus the table check.
At n=6 the labelled graph list alone has 32768 tuples of 15 naturals: over 500,000 child positions, more than a walk limit of 100,000 would allow.

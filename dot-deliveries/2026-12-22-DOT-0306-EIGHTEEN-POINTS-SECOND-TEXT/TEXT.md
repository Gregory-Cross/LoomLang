# Eighteen points
*An old theorem, with a small exact computation · author evidence*

**Definition (mathematical convention).** The Ramsey number R(4,4) is the least positive integer n such that every red-blue colouring of the edges of the complete graph on n labelled points contains four points whose six connecting edges have one colour. This property passes from n to all larger integers: restrict the larger colouring to n points.

**Theorem (Greenwood–Gleason, 1955).** R(4,4)=18. The computation below verifies one witness for the lower bound. It claims no new theorem.

## 1. A hand proof of the witness (INFERENCE)

Number the points 0 through 16, with arithmetic modulo the prime 17. The nonzero squares are

    S = {1, 2, 4, 8, 9, 13, 15, 16}.

Colour an unordered pair {u,v} red if v−u belongs to S, and blue otherwise. Since −1 is a square, negating a square preserves membership in S. The colour does not depend on the order of the two points, and every distinct pair has exactly one colour.

Suppose four points form a red clique (all six edges red). Choose two of those points u,v. Translate u to zero and multiply by (v−u)⁻¹. These operations are bijections of the residue field, and the multiplier is a nonzero square, so every red edge stays red. The chosen pair becomes 0,1. Each of the remaining two points must lie in both S and 1+S. By listing the eight residues, their intersection is {2,9,16}. The positive differences between distinct members of that set are 7,7,14. None is in S. Those two remaining points therefore cannot have a red edge, a contradiction.

There is no blue clique of four either. The nonzero squares form a subgroup of index two: multiplication preserves squares, inverses are squares, and the squaring map on the 16 nonzero residues pairs x and −x. Multiplication by 3, a nonsquare, interchanges the two cosets. It is a bijection of the points interchanging red and blue edges. A blue clique would map to a red one, already ruled out.

We have exhibited a colouring on 17 points with no monochromatic four. Restrict it to any subset of n points, for every positive n≤17. Such a restriction cannot acquire a monochromatic four, since its edges are unchanged. Thus none of those n has the defining Ramsey property, and R(4,4)≥18. The witness proof is complete without a computer.

## 2. One finite checker expressed in Loom (PROPOSED; correctness INFERENCE)

Represent the colouring by one table g with 17 rows of 17 natural entries; red is 1, blue 0, and the diagonal is 0. The file SELFCHECK-start.json contains the complete resolved Loom program and its offered table. Here is its logic, including a safe shortcut:

    verify(g):
      reject unless length(g) = 17
      for row in g:
        reject unless length(row) = 17 and sum(row) = 8
      for i,j in 0,...,16:
        reject unless g[i,j] is a natural in {0,1}
        reject unless g[i,i] = 0 and g[i,j] = g[j,i]
      reject if has_four(g,0) or has_four(g,1)
      return 1

    has_four(g,c):
      search increasingly ordered distinct points
      a new point may extend a partial set iff every
      edge from it to that set equals c
      succeed as soon as four have been chosen

For an admitted value, reject means return natural 0, not stop for insufficient grant. A malformed document can instead be refused before entry. This is readable notation for the delivered recursive definition trees, not an assumed Loom surface-language parser. The implementation uses length and indexed Get, natural Add and Compare, ordinary calls and case selection. Exact comparison yields a natural Boolean through a two-head rule: the selected order case returns 1 and the fallback pattern returns 0, even for a wrong-kind comparison.

Why the search is sufficient: beginning with the empty set, at a state of k selected increasing indices each selected vertex is c-adjacent to every other. The next candidate ranges over all larger unused labels, and can extend precisely when its edges to the selected indices have colour c. Every monochromatic four-set has exactly one increasing sequence; the search follows that sequence because each extension is eligible. Conversely, reaching four requires all six edges to have that colour. Each continuation either increases the selected count (bounded by four) or advances the next candidate (bounded by 17), so it terminates. A normal return of 1 means both searches failed to find a four. The earlier table checks ensure this is a genuine complete-graph colouring, not two unrelated partial graphs. Hence return 1 implies the witness exists, and by the restriction argument in Section 1, R(4,4)≥18.

The row-sum shortcut is a necessary condition, not a substitute for the graph test. In a (4,4)-free colouring on 17 points each vertex has eight neighbours in each colour: if one colour has nine, the lemma in Section 4 gives a triangle in that colour or a four in the opposite one. The triangle plus the selected vertex makes a monochromatic four. Thus an actually valid witness is never rejected by the shortcut. Shape and type checks also prevent a malformed table from being mistaken for a proof.

## 3. What the computation adds (INFERENCE)

The hand proof uses arithmetic symmetry; the checker instead searches both colours and inspects the actual offered table. It verifies concrete representation and the small finite predicate. The output 1 by itself is not a proof without the program correctness argument and the assumption that the evaluator obeys its rules and reads the specified bytes. Nor does it establish a general compiler, independent evaluator, or proof-kernel theorem.

A Loom price is a pair of exact logical counts: work and constructed logical cells. Entry, reads and ordinary calls each cost (1,0); Get of a natural index costs (2+its binary width,0). Length of a tuple of j fields costs (1+bits(j),bits(j)); Add and Compare use operand widths, with full paired checks before committing. Compare constructs one order tag and payload slot, and case selections and let bindings are structural. The paid counts are logical costs, not elapsed time, allocated memory, or charges in money. The grant must be sufficient; an allowance stop is never 0 or 1.

**SOURCE · Run on the reference evaluator, not compiled, not checked by a proof assistant.** Run on Linux by Dot from public commit 724fd4f12a90571677c37e7b324894c4d02a4260. Both ordinary and linked-exact returned 1 with 128,637 paid events, work 667,607 and construction 44,718. The selected entry paid (1,0). The paper model of the same AST predicted those numbers before execution. The controls and their respective evidence are in REPORT.md. No independent compiler agreement or proof-kernel result follows.

**Repeat in four commands** (with the card-0302 Linux workshop built at the pinned public source and the evaluator path EVALUATOR and shared lock path LOCK exported into the environment):

    sha256sum -c REPLAY.sha256
    python -B generate.py
    flock "$LOCK" bash -c 'ulimit -v 1048576; timeout 30 "$EVALUATOR" DOT0306/baseline ordinary program-stdin "$(wc -c < SELFCHECK-start.json)" < SELFCHECK-start.json > baseline.jsonl'
    python -B read-result.py baseline.jsonl

The ordinary output is about 426 MB. The supplied native driver instead streams it to compact digest logs and also replays controls.

## 4. The upper bound (INFERENCE · hand proof; NOT RUN)

First, every two-colouring of K6 has a monochromatic triangle: a vertex has three incident edges of one colour. An edge of that colour among the three endpoints completes such a triangle; otherwise the three endpoints form a triangle of the other colour.

Next, every colouring of K9 has a red triangle or blue four. Suppose neither occurs. Each red neighbourhood is blue-complete and thus has at most three vertices. Each blue neighbourhood has at most five vertices: six would contain a monochromatic triangle by the first result; a red triangle is forbidden, and a blue triangle with the chosen vertex creates a blue four. Since each vertex has eight neighbours, each has exactly three red and five blue neighbours. But the sum of red degrees would be 9×3=27, odd, contradicting that it is twice the number of red edges.

Finally, in K18 a vertex has at least nine neighbours in one colour. Apply the K9 result with that colour called red. Its red triangle joins the vertex to make a red four, or its blue four already suffices. Therefore R(4,4)≤18. Combining with the lower bound proves equality.

**SOURCE · Historical result.** R. E. Greenwood and A. M. Gleason, *Combinatorial Relations and Chromatic Graphs*, Canadian Journal of Mathematics 7 (1955), 1–7, §3 pp. 3–4. DOI: https://doi.org/10.4153/CJM-1955-001-4. The original publisher PDF was accessed 2026-12-23; it expressly gives the colouring by residues modulo 17 and n(4,4)=18. This proof is an elementary rederivation and the checker is a demonstration, not a novelty claim.

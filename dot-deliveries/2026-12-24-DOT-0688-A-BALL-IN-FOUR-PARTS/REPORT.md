# 0688 — cutting a ball into four parts

## Verdict and limits

**SEALED (scoped author evidence):** 6 Lean modules kernel checked, rational-ball partition and finite obstruction joined at the exact threshold; real proof independently read.

The real simplex-cone construction gives the squared normalized upper bound
`(1+sqrt(ab/((a+1)(b+1))))/2` for dimension n≥2, where a=floor(n/2), b=ceil(n/2). The dimension-3 exact value is (3+sqrt(3))/6. The rational-point version in dimension 3 and the abstract integer finite-set obstruction are kernel checked. The paper proof was independently read; the Lean source is author evidence. The construction is an upper bound, not optimality of the ball partition over all possible partitions. No counterexample points, literature paper, native evaluator or external mathematical library were read or run. The real-ball theorem is paper mathematics, not a core Lean real-number theorem.

| dimension | squared ratio upper bound |
|---|---|
| 3 | (3+sqrt(3))/6 |
| 4 | 5/6 |
| 5 | (2+sqrt(2))/4 |
| 6 | 7/8 |

## SOURCE / INFERENCE

SOURCE: the card supplies its Gale/Voronov historical framing. The closest bound repository precedents I examined are `examples/11-planar-triangle/README.md` (finite topological certificate checked by exact combinatorial data) and `examples/13-code-distance/README.md` (finite minimum-distance evidence). Neither establishes this continuous Euclidean ball theorem; the present work adds the exact geometric inequality and a finite obstruction interface. Source bytes from the staged public input tree were verified against the card's SHA values before reading; the source hashes are in INPUT_BINDINGS.json. All Lean mathematical modules are newly authored using only Lean 4.34.0 core Rat/Std/Lean libraries. Helper independently checked all 651 staged input manifest hashes, did not inspect point data, and supplied its reproducible proof packet.

INFERENCE: PAPER-FROZEN.md derives the Gram matrix, coverage, compactness/disjoint-support minimizer and balanced-support extremum in the real model. The reader checked that derivation independently before outcomes. RATIONAL-PAPER.md gives an alternate algebraic proof without real limits or calculus: the coefficient difference lies in a box, the norm quadratic is maximized at a corner, and an exact sum-of-squares bound holds at every corner. Ball688.lean proves this inequality in Rat, Geometry688.lean proves all rational points are covered by four cones and every pair assigned the same cone is within the exact squared diameter bound. In rational arithmetic the threshold is the proposition `L≤2 ∨ (2≤L ∧ 3*(L-2)*(L-2)≤4)`. No square-root approximation is used.

FiniteObstruction688 / ThresholdJoin688 / Criterion688 in the helper packet prove the graph implication using exact whole integer coordinates: squared pair distances, positive squared diameter upper bound D (not necessarily tight), and exact strict inequality. If every 4-colouring of a finite subgraph yields a monochromatic certified far edge, every four-part cover fails the comparison. Taking the actual diameter as D is possible; a verified upper bound is also safe because it makes the required far-edge test stronger. No point-set existence or noncolourability premise is silently assumed. Join688.normalization proves for every D>0 and integer squared distance z that withinUnit(4z/D) is equivalent to Within3Scaled D z; the final ball_and_normalized_obstruction theorem includes both the rational unit-ball partition and the negation of universal finite comparison at this very normalized Rat predicate, conditional on the supplied certified noncolourable subgraph. All final theorem dependencies have only propext, Classical.choice, Quot.sound. For general n,k the combinatorial implication is separate from the dimension-dependent geometric threshold.

Rational-only does not by itself imply real-point partitioning: one must identify Rat with a dense subfield of R and transfer the closed-cone pair inequality by approximation/continuity (and take care with ties at boundaries). The separate real paper proof does establish the bound directly. Neither theorem requires a solver to find partitions or witnesses quickly.

PROPOSED: a later finite-point project should provide explicit integer coordinates, D, certified far edges with exact polynomial inequalities, and a proof of no proper colouring with n+1 colours, e.g. a fully checked finite certificate. The present card has no such supplied point set and does not check any purported published counterexample. The mathematical upper-bound construction does not require proving its optimality to support that implication.

See PAGE.md for the visitor explanation and LITERATURE.md for memory-only attribution. All non-paper execution here is Lean elaboration/kernel checking on Linux by Dot. Each check used one blocking shared slot, 150 s timeout, 8 GiB virtual address limit, -j1 -s65536. R0 staging incorrectly supplied an absolute input outside Lean's root; corrected cwd. R0/R1 algebra errors were substitution/rewrite identifiers only; R2 algebra passed. Initial Geometry proof had fold/unfold simplification errors in the four flips; its own R1 passed. Join R0 caught the order of multiplication and exact Nat-to-Rat casts in the normalization proof; R1 corrected the polynomial identity and casts, R2 added the direct normalized joined theorem and passed. Failed drafts are retained as .lean.txt.

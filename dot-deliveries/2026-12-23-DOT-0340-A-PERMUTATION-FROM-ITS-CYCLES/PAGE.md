# A permutation from its cycles

**Theorem.** Every partition of a positive integer n is the cycle type of a permutation whose inversion number equals its major index. An inversion is an earlier larger value; the major index adds the positions of descents, starting at 1.

Example: partition 3+2+1. The program returns the permutation below.

```
index:   1 2 3 4 5 6
value:   4 3 2 5 1 6
cycles:  1 → 4 → 5 → 1     2 ↔ 3     6 → 6
```

Its inversions total 3+2+1+1+0+0=7. Its descents are positions 1,2,4, so major index is also 7.

## How the construction works

Consider g(x)=|2x−1|. It goes down on the left half and up on the right. For k≥3 its chosen orbit has denominator N=2^k−1 and points 1/N and (N−2^i)/N, i=1,...,k−1. It has k distinct points and exactly two are on the left. Repeat these as blocks for repeated parts. Fixed points use 1, and each 2-part uses two places at 1/3.

Sort the points exactly. Loom stores each point as two natural numbers a,k representing a/(2^k−1), not a floating point number. Multiplication by 2^k−1 means k doublings minus the original number. Exact crossproducts compare the points.

At a left-side point, reverse the block when mapping to its next point; on the right keep order. The resulting permutation v has the desired cycles and decreases then increases. Its inverse w has every prefix an interval of consecutive labels. Appending a new minimum adds the same amount to inversions and major index; appending a new maximum adds zero to both. The two totals therefore agree.

For 3+2+1 the points are 1/7,1/3,3/7,5/7,1 with block sizes 1,2,1,1,1. We obtain v=[5,3,2,1,4,6]. The inverse is exactly the word above.

## What ran

The E3 constructor produces the inverse directly from left/right predecessor flags and two label counters. It returned the linked tuple `⟨4,⟨3,⟨2,⟨5,⟨1,⟨6,⟨⟩⟩⟩⟩⟩⟩⟩`. Re-encoding into a flat tuple supplies the separate checker, which knows nothing about these points. It independently tests range, uniqueness, cycles, inversions and major index and returns `truth.1(⟨⟩)` only on success.

On the actual Linux reference evaluator (ordinary observer), this example used 7,210 work units, 583 construction cells and 1,235 paid events to construct. The checker used 6,973 work units, 472 construction cells and 1,117 events. Both matched a separately written exact tariff model. Across the entire panel, all 507 partitions through n=14 ran in both actual programs, and all 110 wrong checker inputs were refused. These are logical prices, not memory or wall-time measurements. Raw capture hashes and replayable starts are supplied.

## What is proved by whom

The independent short proof uses the tent-map blocks, not a table or a theorem as an assumption. A fresh reader followed this example by hand to the actual records. Card 0329 proved the full universal theorem in Lean 4.19.0 with only Lean's three standard axioms; it uses a closely related signed-phase construction. The exact E3 algorithm is a separate implementation; no formal proof connecting its runtime to Lean is claimed. The 271 actual frozen Lean words up to size 12 agree word-for-word with the short proof's direct inverse; the comparison is not a new Lean compilation or proof review.

This is known as a consequence of Jean-Yves Thibon's *The Cycle Enumerator of Unimodal Permutations* (2001), Theorem 1.1 and Corollary 1.2, https://arxiv.org/pdf/math/0102051 (read in the prior bound literature card, 2026-12-23). The educational example is not a novelty claim. All actual execution here is author evidence run on Linux by Dot; independent outside-machine execution and installed Windows acceptance were not run.

See REPORT.md for complete panel results and limits; METHOD.md for the two algorithms; COMMANDS.md for replaying the exact starts; PROOF-REVIEW.md for the mathematics review.

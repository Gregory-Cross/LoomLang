# Can the step itself be proposed?

PROPOSED, not run except the one worked case below. A representation proposal must have both a mathematical declaration (what the objects are, concrete map and what relation survives) and a discriminating benefit (smaller witness, fewer decision obligations, genuine new signal). A program or model may propose any of the eight kinds within a restricted grammar or searchable library. No candidate gets a universal theorem from empirical counts. The question is whether a proposal can earn the next hour of mathematics.

| Kind | How to propose | Within one hour, keep only if... |
|---|---|---|
| A | For a fixed small finite family, suggest a local decomposition or a bounded set of labels/obligations (e.g. first column of a strip) | Give a disjoint exhaustive split argument or explicit coverage map; compare complete direct counts on at least six sizes and two held-out sizes; require fewer actual obligations on holdouts and no missed cases. |
| B | An LLM may match formal statement shapes to a known ambient space: group action, finite matrices, finite linear chain complex | On a tiny stated domain, define forward map and reconstruction/faithfulness obligation; hand or kernel verify one composition, one preserved relation and one explicit limitation. Keep if at least one computation becomes simpler while the map theorem remains stated and checkable. General ambient choice still hard. |
| C | Given a known scale symmetry and family of functions, propose a normalized repeated operator with fixed-point ansatz | Check normalization/closure on three named family members, evaluate two distinct initial approximations, derive a fixed-member equation and local derivative at a candidate. Keep only if the new operator yields a previously obscured exact equation or a rigorous contraction/expansion premise; convergence plots alone don't suffice. |
| D | Form integer-relation/lattice candidates from declared finite basis and explicit precision/error model | Freeze a coefficient bound and independent numerical precision. Require exact symbolic check of one nontrivial identity or a certified discrete relation and a simple competing direct basis calculation. Existing PSLQ/LLL style methods establish precedent; do not infer a theorem merely from small remainder. |
| E | Enumerate a finite declared group action and canonicalize labelled small objects | For six small ordinary objects compute orbits by direct action, check representative equivalence and check that one specific property is invariant (or transformed explicitly). Keep if the number of distinct decision objects drops by ≥2 without losing that property. |
| F | Propose small low-rank, block or bilinear decomposition grammar; score by number of factors | Validate all tensor coefficients by exact expansion for one nontrivial small object, compare factor count to direct expansion and keep only if equality holds and at least one genuine work/description improvement. No inference of optimality or general solver agenda. |
| G | Symbolic rearrangement of one named low-degree Diophantine identity, choose derived variable such as a sum or product | Give exact reconstruction conditions including signs, divisibility, exceptional zero cases. Enumerate a small bounded family and show both formulations cover exactly the same selected solutions using forward/back maps. Keep if independent parameter count falls or a useful arithmetic invariant emerges. |
| H | Propose finite candidate features or interpret a small learned/observed pattern into one precise symbolic law | Freeze one heldout structural family and a rival simple feature. Require a worked separating example plus proof of a structural statement or a genuine counterexample giving a refined hypothesis. If features only improve correlation, retain as a conjecture, not exact law. |

A one-hour clock should include writing the representation map and checking its meaning, not merely measuring the fastest evaluation. Proposed allocation: first 10 minutes freeze domain, target and rival; 20 minutes build/check one map; 20 minutes run small exact hand/census comparisons and attempt proof; final 10 minutes record what was preserved, counterexamples, and what decision changed. Stop if semantics undefined, test not discriminating, or improvement arises from deleting a case that should be covered.

## Worked known example: domino tilings of a 2×n strip (A, overlaps F)
Before: placements of all dominoes on a 2n-cell rectangle, no reuse of equivalent residual area. A direct recursive search picks the lexicographically first uncovered cell, and tries each adjacent remaining cell. Every tiling is counted once: its unique domino containing the chosen cell determines a unique branch. No memoization. The candidate alternative is to count by first-column boundary state.

After: in a complete 2×n tiling, the top-left cell is covered either by a vertical domino or by one horizontal domino to the right. In the former case remove the first column; in the latter the bottom-left cell must also use a horizontal domino because the upper-left cell is already used and there is no other possible neighbour. Remove the first two columns. Both cases are disjoint, and any remaining strip tiling extends in exactly one corresponding way. Thus T(0)=T(1)=1 and for n≥2, T(n)=T(n−1)+T(n−2). This is a direct proof of the recurrence over every natural n, independent of the case enumeration. It doesn't use induction on a fitted relation. For n=3, vertical then either tiling of 2×2 (2) or two horizontal then vertical (1): total 3.

Candidate generation/prediction frozen before execution: use direct T(0)..T(5), infer integer coefficients a,b in {0,1,2} via T(n)=a*T(n−1)+b*T(n−2); demand exactly one pair (1,1). This is a tiny selector, not a general solver. Direct T(2)=2 and T(3)=3 imply a+b=2 and 2a+b=3, so a=b=1. Holdouts n=6..10 frozen separately.

Actual Python run (Python 3.12.16), direct exact enumeration vs recurrence:
| n | count | raw recursive calls |
|---:|---:|---:|
|0|1|1|
|1|1|2|
|2|2|5|
|3|3|9|
|4|5|17|
|5|8|30|
|6|13|53|
|7|21|92|
|8|34|159|
|9|55|273|
|10|89|467|

Nine possible coefficient pairs tried, exactly one matched training. All five holdout counts equal the predicted recurrence. At n10 direct search 467 calls including terminal/dead cases; recurrence to 10 uses nine additions, stores constant prior-state information if implemented streaming. These are different operation units, not a 52× wall-time claim. Actual script stores all 11 values for transparency. Measured n10 direct 0.000324697s, recurrence all through n10 0.00000275399s; one run on small data, timers noisy. Exact report WORKED-RUN.json, exit0, no cap. No larger sizes, native solver, proof assistant or external packages needed. Hand proof is universal, finite check alone isn't.

Why keep? Representation transforms a rapidly expanding enumeration of tilings into a linear recurrence with an explicit disjoint covering proof. Future strip variants would require additional boundary states and exact transitions; no claim that every tiling problem reduces to two numbers. Reject the analogous proposal if first-column boundary states fail to preserve available completions. For example a missing cell or differently coloured edge can distinguish two partial tilings with the same remaining length. This is a limitation of the mathematical representation, not a run on altered runtime or a proposed general-purpose tool.

# 0688 finite-obstruction author component — PASS

**INFERENCE / actual kernel.** A finite integer-point graph with
certified strict-distance edges, positive squared diameter upper
bound, and no (n+1)-colouring forbids even an overlapping cover
by n+1 parts of the specified squared-distance threshold.
It is sufficient to supply a non-colourable verified subgraph.
For n=3, the exact natural test uses only sums, subtraction,
products and inequalities. Three modules kernel-checked with
Lean 4.34.0 core, only propext, Classical.choice, Quot.sound
(or subsets). No sorry, native_decide, real library or new axiom.
No particular point configuration read, verified or sought.
This is the finite obstruction/conditional join, not proof of
a real ball upper cap or of a particular counterexample.

**SOURCE.** All 651 manifest-bound files of 0688 current base
245002522a91d8e6eb3c36109ffcab9914420c83 rehashed before use;
INPUT-CHECK.json records verification. This pure math component
needs only the mathematical question in the card, Lean's core
integer/natural/list/choice library, and our own theorem source.
No extra source, no external literature, no point author's text.
Lead's shared threshold convention was supplied as a mathematical
interface, not a proof or point configuration.

**INFERENCE.** Exact theorem names:
- FiniteObstruction688.dist2_symm, dist2_self: whole-point squared
  distance from signed coordinate differences in Nat.
- obstruction_not_proper: the predicate Obstructs N k edge is
  equivalent to absence of proper k-colouring.
- obstruction_of_colouring: no small-diameter cover if graph
  cannot be coloured and forbidden edges cannot coexist in a part;
  choice selects one part per vertex even in overlapping cover.
  fits_of_colouring gives the converse using colour fibres.
- within3_iff_not_far3, far3_monotone, within3_antitone,
  far3_scale: exact strict-complement, threshold monotonicity in
  squared distance and diameter, and common positive-scale invariance.
- finite_obstruction3, rational_obstruction, refute_universal3:
  any finite set, D positive and a verified upper bound, noncolorable
  strict-distance graph. The abstract finite necessary consequence
  of a comparison is refuted; not yet an actual geometric example.
- ThresholdJoin688.scaled_iff_within3, scaled_radius_iff, unit_iff:
  the threshold (3+sqrt(3))/6 has the integer-only predicate
  6z≤3D or (6z−3D)^2≤3D^2, equivalent to
  2z≤D or 3(2z−D)^2≤D². With D=4R2 this is precisely
  z≤2R2 or [z≥2R2 and 3(z−2R2)^2≤4R2²]. The unit R2=1
  test agrees with the ball component's squared-distance notation.
  no_scaled_partition, far3_no_loop are additional exact corollaries.
- Criterion688.refute_universal_of_subgraph / refute_scaled3_of_subgraph:
  abstract normalized within-distance predicate for any n; only the
  evidence's supplied forbidden-edge subgraph needs to be checked.
  join_ball_premise takes the independent ball-cap proposition as
  a premise and pairs it with refutation of the finite comparison.
  It does not assert or prove the premise. The lead may instantiate
  it with the independently established ball theorem.

No lower bound on optimal ball ratio needed: if the demonstrated
upper cap is already smaller than the least achievable diameter
ratio of the point set, the comparison fails. An actual claim
about the real ball still owes a real upper partition theorem
(or lifting from a rational partition), and an actual finite
counterexample still owes the exact point/diameter/noncolourability
evidence. None of those are silently supplied here.

**RUNS.** Own Lean 4.34.0, one shared exclusive lock, one thread,
8 GiB virtual-address cap, 120 CPU/150 wall seconds per invocation.
R0 had a sum-zero lemma, scaling distributivity rewrite, and local
tactic syntax errors; R1 remained with only sum-zero simplification.
R2 PASS all; ThresholdJoin and Criterion PASS on their first builds.
Failed proof logs with sorryAx are diagnostics of rejected manuscripts,
not axioms in the final closure. No actual coordinate data runs,
no finite witness search, no external literature, no native or
installed evaluator run, no independent kernel execution in this
component. Pure theorem checking only.

**Reproduce** with the three final .lean files in a fresh directory,
LEAN_PATH set to it and exact Lean4.34.0 executable. Under the
shared lock, one at a time:
    lean -j1 -s65536 -o FiniteObstruction688.olean FiniteObstruction688.lean
    lean -j1 -s65536 -o ThresholdJoin688.olean ThresholdJoin688.lean
    lean -j1 -s65536 -o Criterion688.olean Criterion688.lean
Use the above caps. Object hashes in CHECKED-MODULES.json bind this
author evidence; objects are not required to publish/rebuild.

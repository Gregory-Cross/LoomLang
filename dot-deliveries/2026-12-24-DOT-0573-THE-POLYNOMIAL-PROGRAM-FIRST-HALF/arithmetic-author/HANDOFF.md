Status: AUTHOR evidence of kernel-checked source arithmetic and monic Horner arithmetic, conditional typed input scope only.

Files in work/Shelf/Poly:
- Signed.lean: ZRow representation and sizeVal/mixedVal/addVal, Int wrappers sizeIntVal/addIntVal.
- Ladder.lean: positive-step doubling ladder invariant, source ladderVal, natural nmulVal. The model's step=0 branch is totalization only and not a source claim.
- SignedMore.lean: cmpIntVal (zorder), mulIntVal; direct source bodies.
- NatRemainder.lean: qRemVal for positive divisor.
- PolyMath.lean: low-degree first natural coefficient lists; modular coefficientwise equality, monic division quotient/decomposition, zero remainder implies factor, monic degree.
- PolyConverse.lean: monic coefficient high-part injectivity implies uniqueness of quotient modulo p; factor implies zero remainder. Valid for p>0, reduced coefficients and nonempty low-coefficient list.

These establish value-relation/bare source meaning, not an automatically funded metered evaluation or accepted installed run. The arithmetic library is not a proof of whole program12 claim admission/completeness. In particular, malformed input branches, factor degree restriction, Eisenstein and modular row degree/exclusion coverage belong to separate proofs.

Final verified direct/cache logs MATH-R1/CACHE, SIGNED-R1/CACHE, LADDER-R3/CACHE, SIGNEDMORE-R5/CACHE, REM-R0/CACHE, CONVERSE-R1/CACHE. All successful final cache exit files contain 0. Standard kernel axioms only were printed by the key audited lemmas. Intermediate failed attempts are preserved, not evidence of proof. Lean4.34 core; one shared lock, 8GiB process virtual limit, 180s timeout, -j1 -s65536. No Mathlib imports.

RemInt.lean: source f_remint ID23 computes Euclidean nonnegative signed remainder, via the signed-row representation, source size, positive q_rem certificate and core Int.neg_emod. Wrapper remIntVal holds for all integer a and positive natural p; REMINT-R2 direct kernel exit0, standard axioms only. Cache requested separately.

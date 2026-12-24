# Candidate local E3 lemma interfaces (NOT RUN)

Prep13.lean is a source-shaped Lean candidate, not checked. It ports the already proved E4 rows to the exact old E3 graph and strengthens get_inside_bound to B+2 (necessary for the frozen 0637 binary formula). It includes geometric prefix (sum of block lengths), pair indices in bounds, and one-bit weight accumulator. This is preliminary reusable arithmetic only; the proof order 20 then 13 then 09 then 11 has not been advanced.

A source-inductive proof should build Computes (or a price-indexed Gives relation) per helper and retain a natural/result-kind invariant. Suggested return interface for 13 old graph:

    ∀ n d G coef word W, Right13 n d G coef word W →
      ∃ v p, Returns LoomE3.ShelfCode.program (question n G d (rows [coef,word]) (rows W)) v p ∧ p ≤ grant13 n G.length d

Here Right13 and grant13 must be newly defined exactly from bound 0637; this is intended syntax, not an existing theorem. An accepted wrong certificate may produce false or none, but it must *return* rather than fail or cut with the grant. The partial value equality theorem for pow2/weight is usable for functional invariants, not metering; a priced loop induction combines base Compute for terminal guard and step Compute for true branch, using Computes.cast to sum exact prices. All raw reference body definitions must remain unchanged.

Alternative efficient infrastructure: enrich Price631's Priced with a tagged list of actual paid rows: each entry/local/lit constructor inserts its real quote, each event constructor inserts the actual op.event quote, and child/let/case constructors concatenate lists. Prove the enriched relation erases to Priced and debitSum=exact p by induction. Then each actual-source loop need only establish its typed output, per-row envelope, and vector counts under list concatenation; AllowanceLemmas637.count_sum finishes a bound. Never supply an arbitrary list of the desired length without proving the priced derivation generated it. In Price631 the final nK_grant_returns receives hs : debitSum xs = p, tariffs, counts separately. These are legitimate mathematical hypotheses, but the source-specific proof must connect them. The 0637 proof supplies the hand invariants and coefficients, not this mechanized connection.

The E4 joined replacement xorBody is .bxor and has exact (23,1) vs old (31,2) for bits; an old-graph formula may overbound the new helper, but a separate exact graph relation and price comparison are needed. The existing same_yes only compares existence of yes runs and cannot support substituting its price. Keep E3 graph theorem if that's the actual command target, or formalize newest E4 graph directly with its own source/hash and count tags.

Potential wrong-result branch: E3 Run.analyse returns some (.ret .none) for nonmatching case kind or noncase, but returns none for matching case with no arm and no else. The three proof routes' comparison/truth branches enumerate the expected ordinals, so wrong-kind arithmetic can return none; a source proof must nevertheless establish this branch behavior (and corresponding lack of extra recursion) rather than assume all wrong inputs terminate.

No heavy run, no kernel call. Source bindings checked in INPUTS.sha256. No change to any established theorem or price row.

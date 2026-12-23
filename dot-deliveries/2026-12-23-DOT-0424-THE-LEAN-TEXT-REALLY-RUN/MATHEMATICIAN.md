# Edition 3: model, experiment and boundary
1. The Lean model builds in Lean 4.34.0 under an 8 GiB address-space cap with a smaller thread stack.
2. The axiom audit checks 1,151 non-internal theorems, including generated theorems.
3. Every audited theorem depends on at most Lean's propext, Classical.choice and Quot.sound.
4. Theorem run_exactly_one proves existence AND uniqueness for every value of the Lean Program, Schedule, Value and Pair types, even malformed resolved terms; no document admission premise.
5. That outcome may return, fail, cut, interrupt or be malformed; it need not succeed.
6. For the same Lean program/input/schedule, two finished runs (return OR unmatched-call failure) have the same logical price (price_independent).
7. If a finished model run exists with price p, a grant finishes iff both components cover p (finishes_iff); no promise of such a price for every program or of successful return.
8. For fixed Lean program/input/schedule and componentwise larger grant, larger_allowance preserves the outcome kind and base Event trace when the original outcome is not a cut; not all physical records.
9. Amount paid plus balance left equals the grant, componentwise.
10. With typed admission and an admitted value, a Runs outcome is not malformed.
11. Naming policy leaves the erased mathematical outcome unchanged.
12. Fresh names and held logical formed values have counting and construction bounds.
13. Those bounds are not byte, RSS, memory-release or machine-time guarantees.
14. The three worked model programs compute sum, gcd and search at proved logical prices.
15. A new checked inversion lemma says a returning plain-entry model run pays entry and proceeds to its body's precisely determined start.
16. Full context-polymorphic completeness of the compositional rules remains unproved.
17. The unchanged peer fixed comparison matches 132 documents and 360 events on its selected projection.
18. Executed trial: 316/320 agree, four malformed UTF-8 inputs wrongly returned. Draws: 2,000/2,000 common projection, 45 coarse refusal-only observer outcomes.
19. Tests of the projection are not proofs of the JSON reader, edition text correspondence or full-record correctness.
20. The older trial page digest differs from the current page digest: it cannot be a current-page seal.
21. Missing activation identities, digit reads, argument-payment evidence and physical storage/delivery are outside most model statements.
22. The actual compiled image, installed or accepted run, and end-to-end theorem remain outside this card.

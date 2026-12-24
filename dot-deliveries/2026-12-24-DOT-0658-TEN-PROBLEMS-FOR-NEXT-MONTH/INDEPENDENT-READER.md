# 0658 independent owner-page reader

**PASS: choose candidate 01 (exact sum of squares) first.** I read ONLY OWNER-PAGES.md, verified SHA-256 `14b9fd95bb8c69155a86aac87cb9ca44e33095f4a9ac40042b49fdabf857d917`, and made the following proposed selection. No implementation, proofs, prior results or external sources inspected; no execution.

## What a legitimate small run should teach us

Take a hand-checkable rational identity with two affine-linear squares, e.g.

\[
\frac54 x^2+\frac54 y^2=(x+\tfrac12y)^2+(\tfrac12x-y)^2.
\]

On expansion the mixed term +xy cancels −xy, and both pure-square coefficients are exactly 5/4. The submitted polynomials and displayed target are public mathematical data; the checker must multiply, add and compare exact rational coefficient maps, including an absent/cancelled mixed coefficient. A completed accepted check coupled with a source-bound soundness theorem should establish this identity and hence nonnegativity for the declared domain with ordinary ordered rational/real arithmetic. It would not prove that all nonnegative polynomials are SOS. This is my own tiny teaching example, not an assertion of a published novel identity. I would separately use a published rational decomposition in the next increment per the proposal.

An ordinary mathematically wrong identity, e.g. target coefficient 6/4 instead of 5/4 on x² with the same squares, should reject. Rejection says the offered decomposition does not prove the target, not that the target polynomial is negative somewhere or has no other SOS decomposition. A resource stop is no verdict. This particularly tests exact rational arithmetic, canonical coefficient representation and cancellation, and separates checking from guessing a decomposition. No large search or solver is needed to evaluate this certificate.

I expect three different things from the run: (1) a precise accepted mathematical statement linked to the actual input encoding and source graph, (2) exact logical work and construction totals for that finite check, and (3) record bytes/wall time for this observer and exact environment, clearly separate from logical price. The full-record ordinary case should be small enough to audit cheaply; no-record timing is not a substitute. Nothing in the page commits to a universal price or guarantees a supplied allowance; an actual bounded comparison is needed.

## What changes my choice

The decision is *not* conditional on beating an existing SOS checker in elapsed time. The useful gain is a reusable, precise source-to-math coefficient-identity proof with honest paid bounds. I would continue after a small sound proof and exact run if the next modest increase in polynomial support/certificate length is both checkable and explainable in the logical bill. If coefficient normalization, variable/monomial order, or zero cancellation remains an unproved correspondence, or if ordinary replay caps on these two small squares, I would not scale the claim or present the example as independently established. Fix the narrow representation/price question first; if that repeatedly consumes the pilot without yielding a reusable theorem, switch to candidate 05 (triangle convex hull, a short sum-of-weights plus coordinate-equations check). It has the same useful rational checking interface but fewer coefficient-map operations. Larger SOS examples can await the representation proof. No new mathematics or solver performance claim is warranted by this first run.

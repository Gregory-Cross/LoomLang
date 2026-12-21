# Predictions fixed before executing the synthetic models

Frozen UTC: 2026-12-21T22:39:31.937077996Z. Documentary reading and hand derivation only; no model or threshold census had run.

- INFERENCE: For the fixed finite set, both completed results agree, including builtin none. Replacing a local read by the raw argument does not preserve caller/callee ownership, positive payments or covered returns.
- INFERENCE: Write p for the tariff of A (excluding entry, named call and covered return) and r for the number of t uses in B. Substitution minus call fuel should be (r−1)p−r−1: each replaced read removes its one unit, each inserted A contributes p, and the original pays p and a one-unit call. This predicts inline cheaper in 72 pairs, dearer in 36 and equal in none.
- INFERENCE: With A=x and B=t at budget 1 both stop on a one-unit Local_slot read with zero remaining and with the same accounting. The written caller child path [0], offset 14 differs from the inline root [], offset 12, before any call payment.
- INFERENCE: A=x, B=0 at budget 2 gives an inline result but a call-site shortfall in the original. An argument with large or nonnatural intermediates can make the discrepancy larger without changing the completed result.
- INFERENCE: The lack of an invoice on a free return does not make it an absent trace event. Wrong-kind operations retain their actual primitive and pay before delivering builtin none.
- PROPOSED: No inliner is proposed. A transform preserving exact agreed observations would need independently checked ownership, reuse, debit and first-stop correspondence.

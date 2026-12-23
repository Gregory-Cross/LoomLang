# Check a total
truth.1(empty) confirms the claimed total of the supplied tuple of naturals.
truth.0 rejects the supplied total; a stop has no verdict.
This is checking a certificate, not finding a new formula.

Data has shape [tuple,claimed_total]. The program uses two lets, then
the position-by-position walk of example 04, comparing its result to
the claimed total. Empty suffix contributes zero. Adding the first
field to the exact remainder proves the full sum by induction.

For [[2,5,2],9] it accepts; for [[2,5,2],8] it rejects.
Change the middle field to 4 while retaining claim 9: now the sum is 8.
The checker should reject if it completes, not repair your claim.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"truth.1(⟨⟩)"}`, [377, 32].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [377, 32].

Run from root: `python -B examples/run.py 07-total-witness --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

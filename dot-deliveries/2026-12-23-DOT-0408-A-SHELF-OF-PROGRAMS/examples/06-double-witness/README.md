# Check a double
truth.1(empty) says that the supplied natural pair [n,q] obeys n=2q.
truth.0 rejects that q; it does not prove n is odd. A stop decides neither.
Only the stated two-natural input shape has this interpretation.

Two lets obtain n and q by position. Add q to q, then compare with n.
Only equality returns truth.1. The shelf shows both accepting [6,3]
and rejecting [6,2]. No search for a better q takes place.

Change the first number 6 to 5 in the first input, keeping q=3:
2q=6 is not 5. Expect truth.0, not a positive claim just because 5≤6.
This corrects the misleading weaker-check exercise trap.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"truth.1(⟨⟩)"}`, [80, 5].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [80, 5].

Run from root: `python -B examples/run.py 06-double-witness --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

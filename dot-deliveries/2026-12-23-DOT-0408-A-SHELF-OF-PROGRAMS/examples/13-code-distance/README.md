# Binary code distance
code.0(empty) proves that the span of the supplied binary generator table
has minimum distance exactly the supplied d. It does not certify dimension.
A rejected witness or stop gives no distance verdict.

G=[[1,1,1]] generates two words, 000 and 111. The minimum weight among
nonzero words is 3; binary linear-code distances are weights of differences.
witness contains generator coefficients [1] and resulting word [1,1,1].
lower is the complete table of all XOR combinations in coefficient order.
The checker compares each, skipping zero for minimum distance, and
also checks that the claimed distance is attained by the witness.
This is the plain exhaustive arm, not the stronger syndrome bound
whose separate proof needs additional conditions.

Input 2 claims d=4 with the same witness; weight 3 contradicts it.
A changed G bit would require updated witness and enumeration. Try
changing the first G bit to 0 while keeping the old certificate: reject.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"code.0(⟨⟩)"}`, [4115, 256].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [2293, 143].

Run from root: `python -B examples/run.py 13-code-distance --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

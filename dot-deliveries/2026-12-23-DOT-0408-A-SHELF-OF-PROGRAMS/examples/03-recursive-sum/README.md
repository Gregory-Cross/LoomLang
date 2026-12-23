# Recursive sum
For natural n this returns 1+2+...+n if it finishes; n=0 gives 0.
It isn't a proof of termination for arbitrary recursive Loom definitions.

main calls sum(n). The zero branch is the base; otherwise the program
forms n−1, calls sum again, obtains that answer and adds n.
The pending additions still have to finish; this is not a tail jump.

For n=3 the returns unwind 0,1,3,6. Entry plus calls and actual reached
events pay separately. Change the 3 to 2: expect 3 if it finishes.
Larger n may exhaust the allowances or host bounds.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":0}`, [30, 2].
- [input-2.json](input-2.json): `{"result":6}`, [276, 18].

Run from root: `python -B examples/run.py 03-recursive-sum --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

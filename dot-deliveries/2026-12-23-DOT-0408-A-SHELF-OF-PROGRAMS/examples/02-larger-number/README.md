# Choose the larger
For natural x the answer is max(x,6). It does not sort a list or certify
anything about other value kinds.

The compare yields an order case. Only order.0 (less) chooses the
literal 6; the other branch reads x. The branch selection is not another
paid arithmetic operation. The unchosen body does not run.

Input 2 gives 6; input 9 gives 9. Try changing 2 to 6.
The result remains 6, but an equal-width comparison has a different price.
This is why the actual paid pair matters even when the answer agrees.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":6}`, [29, 2].
- [input-2.json](input-2.json): `{"result":9}`, [35, 2].

Run from root: `python -B examples/run.py 02-larger-number --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

# Addition and its budget
A returned natural is x+2 for a natural input. A stop is no number, not zero.
It does not prove a compiler or the behavior on other shapes.

Read main: local x, literal 2, then add. Entry and the two reads cost
(1,0) each. For x=3 both operands have two bits, and 5 has three.
The add costs (29,3), giving total (32,3).

Try the second file: the same x=3, W=31 instead of 32.
The three earlier charges stand, but work cannot buy the addition.
It stops at (3,0), with no returned sum.

Edit practice data from 3 to 4: the mathematical result would be 6.
Under the exact old grant the wider operand may make it stop;
give more W and C to see the result. Predict before running.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":5}`, [32, 3].
- [input-2.json](input-2.json): `{"stop":{"axis":"work"}}`, [3, 0].

Run from root: `python -B examples/run.py 01-add-and-budget --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

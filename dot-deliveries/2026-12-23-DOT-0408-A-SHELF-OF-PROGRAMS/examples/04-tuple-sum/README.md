# Walk a tuple
A returned natural is the total of the ordered fields, when all fields
are naturals. It does not check that an arbitrary input is a tuple of numbers.

The data array is an admitted tuple, not a constructed result.
walk(t,i) compares i with length(t); at the end returns 0.
Otherwise get selects position i (zero-based), recursively walks i+1,
and adds the two values. Equal values at different positions count twice.

The empty tuple gives 0 and [2,5,2] gives 9. Change the middle 5 to 4:
the intended result is 8 if the grant suffices. Repeated 2s still count.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":0}`, [33, 3].
- [input-2.json](input-2.json): `{"result":9}`, [325, 30].

Run from root: `python -B examples/run.py 04-tuple-sum --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.

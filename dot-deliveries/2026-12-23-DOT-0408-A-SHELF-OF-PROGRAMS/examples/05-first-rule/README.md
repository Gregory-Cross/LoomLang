# First matching rule
For option.1(v) the answer is v; for any other admitted value this exact
program returns 0. It is a rule demonstration, not a validator that every
other input is malformed.

main calls pick. The first rule matches the constructor option.1 and
binds its payload. The second rule matches anything and returns zero.
In the file, case is the declared choice name, number is its alternative,
payload is the nested value. Empty array means the empty tuple.

The first input contains 7; the second is option.0(empty).
Change payload 7 to 8 in a practice copy: the expected result is 8.
Changing the first rule's match would be a different program, not an input edit.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":7}`, [4, 0].
- [input-2.json](input-2.json): `{"result":0}`, [4, 0].

Run from root: `python -B examples/run.py 05-first-rule --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.
